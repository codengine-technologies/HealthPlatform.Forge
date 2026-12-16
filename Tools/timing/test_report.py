"""Tests de Tools/timing/report.py — régénération de la section ## Timings d'un task file.

    python -m unittest Tools/timing/test_report.py
"""
import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("report", os.path.join(HERE, "report.py"))
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)

# Le cas de task-470 (2026-12-16) : forge-3 avait mesuré tout le cycle, mais ses lignes n'étaient pas dans le
# journal partagé. Le poste a régénéré la section avec deux étapes et effacé les sept autres.
VM_SECTION = """## Timings

*(généré par `tools/timing/report.sh --task task-900 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 00 s | — | — | — | 3 branches |
| /develop | ok | 8 min 57 s | 29 (16 min 17 s) | 37 (4 h 07 min) | — | reprise 8 |
| /sonar | skipped | 0.1 s | — | — | — | inchangé |
| /e2e | ok | 3 min 42 s | — | — | — | vert |
| /review | ok | 34 min 04 s | 2 (1 min 31 s) | 2 (27 min 14 s) | — | PR |
| /tech-writer | ok | 1 min 00 s | — | — | — | E025 |
| **Total cycle** | | **48 min 43 s** | **31 (17 min 48 s)** | **39 (4 h 34 min)** | **0 (0.0 s)** | |

## Branches

- api-mail
"""

EVENTS = [
    {"type": "step", "task": "task-900", "step": "start", "status": "ok", "duration_ms": 60000},
    {"type": "step", "task": "task-900", "step": "recette", "status": "failed", "duration_ms": 65000},
]


class SyncTaskFileTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, "tasks"))
        self.path = os.path.join(self.root, "tasks", "wip-task-900_essai.md")

    def write(self, timings):
        with io.open(self.path, "w", encoding="utf-8", newline="") as fh:
            fh.write("# task-900\n\n**Repos**: api-mail\n\n" + timings)

    def sync(self, events):
        err = io.StringIO()
        with redirect_stderr(err):
            report.sync_task_file(self.root, "task-900", report.task_table(events, "task-900"))
        with io.open(self.path, encoding="utf-8") as fh:
            return fh.read(), err.getvalue()

    def test_AStepAbsentFromTheLedger_IsKeptNotErased(self):
        self.write(VM_SECTION)
        content, err = self.sync(EVENTS)
        for step in ("/develop", "/sonar", "/e2e", "/review", "/tech-writer"):
            self.assertIn("| %s |" % step, content, step)
        self.assertIn("| /develop | ok | 8 min 57 s | 29 (16 min 17 s)", content)
        self.assertIn("| /recette | failed |", content)
        self.assertIn("/develop", err)

    def test_AKeptStep_KeepsItsPlaceAndANewStepComesLast(self):
        self.write(VM_SECTION)
        content, _ = self.sync(EVENTS)
        order = [content.index("| /%s |" % s) for s in ("start", "develop", "tech-writer", "recette")]
        self.assertEqual(sorted(order), order)

    def test_TheTotal_SaysWhatItDoesNotCount(self):
        self.write(VM_SECTION)
        content, _ = self.sync(EVENTS)
        total = [l for l in content.splitlines() if l.startswith("| **Total cycle**")][0]
        self.assertIn("absentes du journal", total)
        self.assertIn("/develop", total)

    def test_TheSectionsAfterTimings_AreUntouched(self):
        self.write(VM_SECTION)
        content, _ = self.sync(EVENTS)
        self.assertTrue(content.endswith("## Branches\n\n- api-mail\n"))
        self.assertEqual(1, content.count("## Timings"))

    def test_ALedgerThatHasEveryStep_ReplacesTheSectionAsBefore(self):
        self.write(VM_SECTION.replace(
            "| /develop | ok | 8 min 57 s | 29 (16 min 17 s) | 37 (4 h 07 min) | — | reprise 8 |\n"
            "| /sonar | skipped | 0.1 s | — | — | — | inchangé |\n"
            "| /e2e | ok | 3 min 42 s | — | — | — | vert |\n"
            "| /review | ok | 34 min 04 s | 2 (1 min 31 s) | 2 (27 min 14 s) | — | PR |\n"
            "| /tech-writer | ok | 1 min 00 s | — | — | — | E025 |\n", ""))
        content, err = self.sync(EVENTS)
        self.assertEqual("", err)
        self.assertNotIn("absentes du journal", content)
        self.assertIn("| /recette | failed |", content)

    def test_NoSectionYet_IsAppended(self):
        self.write("## Branches\n\n- api-mail\n")
        content, err = self.sync(EVENTS)
        self.assertEqual("", err)
        self.assertIn("## Timings", content)


if __name__ == "__main__":
    unittest.main()

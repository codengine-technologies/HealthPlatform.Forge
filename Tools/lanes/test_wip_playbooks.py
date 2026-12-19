"""Contrôle du périmètre des wip dans les playbooks de la forge."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LANE_ID = "Tools/lanes/lane.sh id"
# Un décompte doit préciser son périmètre dans la même phrase.
COUNT = re.compile(
    r"\b(?:only|single|one|two|multiple|several|parallel|"
    r"seule?|unique|deux|plusieurs|plus d[’']une?|[12])\b"
    r"(?:\s+(?:tasks?|tâches?|fichiers?|fiches?|des?|en|in)){0,3}\s+(?:tasks/)?wip\b"
    r"|\bwip\b[^.!?]{0,60}(?:\b(?:unique|coexist|coexistent|at most one|au plus une?)|[>=]\s*1)\b",
    re.IGNORECASE,
)
SCOPE = re.compile(
    r"\b(?:(?:this|your|current|same|per|each) lane|"
    r"(?:par|du|ce|même|chaque) couloir|couloir courant)\b",
    re.IGNORECASE,
)


def unscoped_counts(text):
    plain = re.sub(r"[`*]", "", text)
    for sentence in re.split(r"\n\s*\n|(?<=[.!?])\s+", plain):
        sentence = " ".join(sentence.split())
        if COUNT.search(sentence) and not SCOPE.search(sentence):
            yield sentence


class WipPlaybooksTests(unittest.TestCase):
    def test_scope_must_qualify_the_count(self):
        for text in ("If multiple `wip-*` files coexist, abort.",
                     "Une seule fiche `wip-*` dans le workspace.",
                     "Si plusieurs fichiers `wip-*` existent, arrêter.",
                     "Stop if wip-* count > 1.",
                     "At most one\n`tasks/wip-*.md`. Other lanes exist."):
            self.assertTrue(list(unscoped_counts(text)), text)
        self.assertFalse(list(unscoped_counts("Une seule `wip-*` par couloir.")))

    def test_counts_are_scoped_to_a_lane(self):
        for folder in ("agents", ".claude/commands"):
            for path in (ROOT / folder).rglob("*.md"):
                with self.subTest(playbook=path.relative_to(ROOT)):
                    self.assertEqual([], list(unscoped_counts(path.read_text(encoding="utf-8"))))

    def test_both_preflights_define_the_same_scope(self):
        for name, limit in (("develop", "only `wip-*` in this lane"),
                            ("orchestrator", "at most one")):
            text = (ROOT / "agents" / f"{name}.md").read_text(encoding="utf-8")
            with self.subTest(playbook=name):
                rules = [" ".join(p.split()) for p in text.split("\n\n")
                         if LANE_ID in p and "wip-" in p and "**Couloir**:" in p]
                self.assertEqual(1, len(rules))
                for phrase in (limit, "other lanes", "not counted", "without `**Couloir**:`",
                               "workstation lane", "offender list"):
                    self.assertIn(phrase, rules[0])

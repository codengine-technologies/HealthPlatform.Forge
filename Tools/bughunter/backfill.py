"""Enrichissement local uniquement. Simulation par défaut, aucune écriture dans la mémoire."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import business as b, night, qualification as q

ORIGIN = re.compile(r'^\*\*Origine\*\*: BugHunter (BH-[a-f0-9]{16}) \(P[012]\)$', re.M)
QUESTION = re.compile(r'^\*\*Anomalie\*\*: (BH-[a-f0-9]{16}) — investigation [a-f0-9]{32}$', re.M)
FROZEN = re.compile(r'^\*\*(?:Gel(?:ée?)?|Frozen|Freeze|Verrouillée?)\*\*:', re.I | re.M)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identify(text, question):
    head = text.partition('\n\n')[2].partition('\n\n')[0]
    if question:
        match = QUESTION.search(head)
        if match and '**Catégorie**: BUG_CONFIRMATION' in head and text.startswith('# BugHunter '+match[1]+' '):
            return match[1]
    else:
        match = ORIGIN.search(head)
        if match and '**Catégorie**: BUGFIX' in head:
            return match[1]


def render(entry, question):
    story = b.section(entry[b.KEY], confirmed=not question, fixed=entry.get('fixed') is True)
    return story+'\n\n'+(b.REQUEST if question else b.SCOPE)


def change(raw, entry, question, undo):
    """La recette n’est valable que pour les preuves relues. Conserver BOM, CRLF et tout ajout humain."""
    text = raw.decode('utf-8-sig')
    newline = '\r\n' if '\r\n' in text else '\n'
    if FROZEN.search(text) or (not question and re.search(r'(?m)^\*\*Couloir\*\*:', text) and
                              '## Code Review Summary' not in text):
        return 'gel ou réservation', raw
    if not undo and re.search(r'(?im)^## .*explication métier', text):
        return 'déjà présente', raw
    if not entry:
        return 'preuves à compléter', raw
    block = (render(entry, question)+'\n\n').replace('\n', newline).encode()
    separator = (newline*2).encode()
    start = raw.find(separator, raw.find(separator)+len(separator))
    if start < 0:
        return 'entête incomplet', raw
    start += len(separator)
    if undo and not raw.startswith(block, start):
        return 'section absente ou modifiée', raw
    source = raw[:start]+raw[start+len(block):] if undo else raw
    if digest(source.replace(b'\r\n', b'\n')) != entry['source_sha256']:
        return 'source modifiée ou preuves à compléter', raw
    return ('retirer', source) if undo else ('insérer', raw[:start]+block+raw[start:])


def resolve(root, path):
    match = re.fullmatch(r'(todo|done)-(task-\d+)(?:_.*)?\.md', path.name)
    if not match:
        return False
    result = subprocess.run([q.BASH if os.name == 'nt' else 'bash', 'Tools/tasks/task-file.sh',
                             'path', match[2]], cwd=root, capture_output=True, encoding='utf8', timeout=15)
    return result.returncode == 0 and root/result.stdout.strip() == path


def replace(path, raw, updated):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(updated)
        shutil.copymode(path, tmp)
        if path.is_symlink() or path.read_bytes() != raw:
            raise RuntimeError('modification concurrente')
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def process(root, path, catalog, apply, undo):
    question = path.parent.name == 'questions'
    if path.parent not in (root/'tasks', root/'questions') or path.resolve() != path or not path.is_file():
        return
    raw = path.read_bytes()
    text = raw.decode('utf-8-sig').replace('\r\n', '\n')
    aid = identify(text, question)
    if not aid:
        if not question and re.search(r'^Empreinte BugHunter [a-f0-9]{64}$', text, re.M):
            return 'origine à vérifier'
        return
    if question:
        if path.stem != aid.lower():
            return 'identifiant incohérent'
    elif not resolve(root, path):
        return 'en cours ou identifiant ambigu'
    elif not re.search(r'^Empreinte BugHunter '+aid[3:]+r'[a-f0-9]{48}$', text, re.M):
        return 'empreinte incohérente'
    status, updated = change(raw, catalog.get(aid), question, undo)
    if updated == raw:
        return status
    receipt = root/'Tools/bughunter/state/business'/aid
    if undo:
        if not receipt.is_file() or receipt.read_text('ascii') != digest(raw):
            return 'aucune migration locale correspondante'
    else:
        dirty = subprocess.check_output(['git', 'status', '--porcelain', '--', str(path)], cwd=root)
        if dirty and not (question and dirty.startswith(b'?? ')):
            return 'modifications locales'
    if not apply:
        return status+' (simulation)\n'+render(catalog[aid], question)
    if not undo:
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(digest(updated), 'ascii')
    replace(path, raw, updated)
    if undo:
        receipt.unlink()
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--undo', action='store_true')
    args = parser.parse_args()
    root = q.ROOT.resolve()
    catalog = json.loads(Path(__file__).with_name('stories.json').read_text('utf8'))
    with night.lock():
        for directory in ('tasks', 'questions'):
            for path in sorted((root/directory).glob('*.md')):
                result = process(root, path, catalog, args.apply, args.undo)
                if result:
                    print(path.name, result)


if __name__ == '__main__':
    main()

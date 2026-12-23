#!/usr/bin/env python3
"""Porte de contre-analyse des fiches BugHunter (décision humaine du 2026-12-23).

Une task dont l'en-tête porte « **Origine**: BugHunter BH-… » ne part en cycle que si elle a été
contre-analysée par Claude (`/contre-analyse`) et que le verdict permet de la développer.

    python Tools/contre-analyse/gate.py check {task-file}
    python Tools/contre-analyse/gate.py matrix {gravité} {fréquence}

Codes de `check` :
    0  task hors BugHunter, ou verdict qui permet de développer, ou décision humaine « développer » ;
    3  task BugHunter sans contre-analyse : lancer /contre-analyse avant /start ;
    4  verdict qui ne permet pas de développer (registre, doublon, écarter, à trancher)
       sans décision humaine « développer » : arrêt, questions/{task-id}.md ;
    2  erreur d'outil (fichier illisible, champ mal formé).

`matrix` imprime l'issue de la matrice gravité × fréquence : task, humain ou registre.
"""
import re
import sys

ORIGIN = re.compile(r'(?m)^\*\*Origine\*\*:\s*BugHunter\s+BH-[0-9a-f]{16}\b')
FIELD = re.compile(r'(?m)^\*\*Contre-analyse\*\*:\s*(.+?)\s*$')
HUMAN = re.compile(r'décision humaine du \d{4}-\d{2}-\d{2}\s*:\s*(développer|registre|écarter)', re.I)

# Verdicts que la contre-analyse peut écrire, en tête du champ.
PASS = ('développer', 'élargie')
HOLD = ('registre', 'doublon', 'écarter', 'à trancher')

SEVERITIES = ('critique', 'majeur', 'mineur', 'cosmétique')
FREQUENCIES = ('courant', 'occasionnel', 'rare', 'théorique')
ALIASES = {'critical': 'critique', 'major': 'majeur', 'minor': 'mineur', 'cosmetic': 'cosmétique',
           'cosmetique': 'cosmétique', 'theorique': 'théorique'}

# Lignes : gravité ; colonnes : fréquence (courant, occasionnel, rare, théorique).
MATRIX = {
    'critique':   ('task', 'task', 'task', 'humain'),
    'majeur':     ('task', 'task', 'humain', 'registre'),
    'mineur':     ('task', 'task', 'registre', 'registre'),
    'cosmétique': ('task', 'registre', 'registre', 'registre'),
}


def norm(word):
    w = word.strip().lower()
    return ALIASES.get(w, w)


def matrix(severity, frequency):
    s, f = norm(severity), norm(frequency)
    if s not in MATRIX or f not in FREQUENCIES:
        raise ValueError(f'gravité ou fréquence inconnue : {severity} / {frequency}')
    return MATRIX[s][FREQUENCIES.index(f)]


def check(text):
    """Rend (code, message) pour le contenu d'un task file."""
    if not ORIGIN.search(text):
        return 0, 'hors BugHunter : pas de contre-analyse requise'
    fields = FIELD.findall(text)
    if not fields:
        return 3, 'task BugHunter sans contre-analyse : lancer /contre-analyse'
    if len(fields) > 1:
        return 2, 'champ **Contre-analyse** présent plusieurs fois'
    value = fields[0]
    human = HUMAN.search(value)
    if human:
        decision = human.group(1).lower()
        if decision == 'développer':
            return 0, f'décision humaine : développer ({value})'
        return 4, f'décision humaine : {decision} — la task ne part pas en cycle'
    head = value.split('—')[0].strip().lower()
    if head.startswith(PASS):
        return 0, f'contre-analyse : {value}'
    if head.startswith(HOLD):
        return 4, f'contre-analyse : {value} — décision humaine requise'
    return 2, f'verdict de contre-analyse inconnu : {value}'


def main(argv):
    if len(argv) == 3 and argv[1] == 'check':
        try:
            with open(argv[2], encoding='utf-8') as fh:
                text = fh.read()
        except OSError as exc:
            print(f'gate: {exc}', file=sys.stderr)
            return 2
        code, message = check(text)
        print(message)
        return code
    if len(argv) == 4 and argv[1] == 'matrix':
        try:
            print(matrix(argv[2], argv[3]))
        except ValueError as exc:
            print(f'gate: {exc}', file=sys.stderr)
            return 2
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))

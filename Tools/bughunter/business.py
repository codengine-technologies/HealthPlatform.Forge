"""Texte destiné au médecin. La preuve et la gravité restent du ressort du coordinateur."""
import re
from Tools.audit import audit

HEADER = '## 🩺 Explication métier — Point de vue du médecin'
SCOPE = '## Périmètre du correctif'
REQUEST = '## Demande de confirmation'
KEY = 'business_explanation'
STEPS = 'user_verification_steps'
SUMMARY = 'evidence_summary'
LABELS = {'situation': 'Imaginez la situation', 'problem': 'Le problème',
          'user_risk': 'Le risque pour vous', 'expected_behavior': 'Le comportement attendu',
          STEPS: 'Comment vérifier la correction', SUMMARY: 'Niveau de preuve'}
FORBIDDEN = re.compile(
    r'[\\{}<>#*_\x60@\[\]\x00-\x1f]|\b(?:DTOs?|UID\w*|endpoints?|caches?|exceptions?|'
    r'protocoles?|HTTP\w*|IMAP|SMTP|SQL|API|Redis|xUnit|JSON|classes?|méthodes?|'
    r'décès|décédé\w*|mortel\w*|hospitalisation|pronostic vital|erreur médicale|'
    r'retard de diagnostic|perte de chance)\b|'
    r'(?:validé|vérifié|confirmé|reproduit|constaté|observé)e?s? (?:visuellement|à l.écran)', re.I)


def clean(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 500:
        raise ValueError(KEY)
    if FORBIDDEN.search(value) or any(rx.search(value) for _, rx in audit.SENSITIVE):
        raise ValueError(KEY)
    return ' '.join(value.split())


def section(story, *, confirmed=True, fixed=False):
    if not isinstance(story, dict):
        raise ValueError(KEY)
    steps = story.get(STEPS)
    if not isinstance(steps, list) or not 1 <= len(steps) <= 7:
        raise ValueError(STEPS)
    fields = {k: clean(story.get(k)) for k in LABELS if k != STEPS}
    actions = [clean(s) for s in steps]
    # 170 mots écrits par l'auteur, comme le dit le brief (« sans numéros ») : les numéros que l'outil ajoute ne
    # comptent pas. Sinon sept étapes de 166 mots passent à 173 (BH-d285080752cc8529, refusé le 2026-12-23).
    if len(' '.join([*fields.values(), *actions]).split()) > 170:
        raise ValueError(KEY)
    fields[STEPS] = '\n'.join(f'{i}. {s}' for i, s in enumerate(actions, 1))
    if not re.search(r'\b(vous|votre|vos)\b', fields['situation'], re.I):
        raise ValueError('situation')
    if not re.search(r'\b\w+r(?:iez|ait|aient|ions|ais)\b', fields['user_risk'], re.I):
        raise ValueError('user_risk')
    if confirmed:
        proof = 'Défaut reproduit lors de deux essais automatisés.'
        if fixed:
            proof += ' Le test a ensuite réussi après correction.'
    else:
        fields['problem'] = 'Hypothèse à confirmer. ' + fields['problem']
        proof = 'La reproduction indépendante reste à faire.'
        if re.search(r'\b(confirmé|prouvé|démontré|établi)e?s?\b', fields[SUMMARY], re.I):
            raise ValueError(SUMMARY)
    fields[SUMMARY] += f' {proof} Le résultat à l’écran reste à vérifier.'
    return '\n\n'.join([HEADER, *(f'### {label}\n\n{fields[k]}' for k, label in LABELS.items())])


def confirmation(candidate):
    try:
        return section(candidate.get(KEY), confirmed=False)
    except ValueError:
        return section(dict(situation='Vous souhaitez vérifier le signalement ci-dessous.',
                            problem='Le geste précis et son résultat restent à décrire.',
                            user_risk='Il serait prématuré de conclure à un effet sur votre travail.',
                            expected_behavior='Le résultat attendu est à préciser avec vous.',
                            user_verification_steps=['Sur des données fictives, indiquez le geste effectué.',
                                                     'Précisez le résultat attendu et ce que vous voyez.'],
                            evidence_summary='Récit à compléter avant toute conclusion.'), confirmed=False)


def reviewed(candidate, decision):
    """Le relecteur peut fournir une version corrigée, sans toucher aux champs techniques."""
    if decision.get('business_approved') is not True:
        return None
    story = decision.get(KEY, candidate.get(KEY))
    try:
        section(story)
    except ValueError:
        return None
    return {k: story[k] for k in LABELS}

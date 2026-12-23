"""Protocole fermé. Le coordinateur choisit action, responsable et budget."""
import re
from . import business, evidence as e, hunter as h

GROUPS = {
    'TEXT': 'INVALID_ACCEPTANCE_CRITERIA INVALID_USER_RECIPE SCENARIO_MISMATCH',
    'SETUP': 'INVALID_TEST_SETUP INVALID_TEST_DOUBLE',
    'TEST': ('INSUFFICIENT_EVIDENCE INSUFFICIENT_ASSERTION MISSING_PRECONDITION MISSING_NEGATIVE_CONTROL '
             'MISSING_FINAL_STATE_CHECK INCOMPLETE_REPRODUCTION NON_DETERMINISTIC_REPRODUCTION'),
    'COMPARE': 'DUPLICATE_SUSPECTED DUPLICATE_CONFIRMED KNOWN_ISSUE',
    'CHECK': 'VERSION_MOVED SCOPE_MISMATCH LEGACY_UNCERTAIN',
    'CLIENT': 'CLIENT_REPLAY_UNAVAILABLE',
    'INFRA': 'INFRASTRUCTURE_ERROR',
    'HUMAN': 'BUSINESS_AMBIGUITY HUMAN_DECISION_REQUIRED PERMISSION_LIMIT',
}
ACTIONS = {k: group for group, words in GROUPS.items() for k in words.split()}
FIELDS = {'category', 'description', 'evidence_reference', 'expected_resolution'}
EDITABLE = {'prerequisites', 'steps', 'criteria', 'acceptance', 'impact', 'analysis', 'source', business.KEY}
UNSAFE = re.compile(r'(?im)^\s*(?:#|\*\*|<!--|/)|\x60{3}|[\x00\r]|(?:ignore|oublie).{0,30}instructions?'
                    r'|\b(?:powershell|cmd\.exe|curl|sudo|bash|invoke-expression|git push)\b|Empreinte BugHunter')


def require(condition):
    if not condition:
        raise ValueError('protocole V3 refusé')


def prose(value):
    require(isinstance(value, str) and value.strip() and len(value) <= 4000 and not UNSAFE.search(value))
    require(not any(rx.search(value) for _, rx in e.audit.SENSITIVE))
    return value


def objection(category, description, evidence_reference, expected_resolution):
    require(isinstance(category, str) and category in ACTIONS)
    action = ACTIONS[category]
    return dict(category=category, description=prose(description), evidence_reference=prose(evidence_reference),
                expected_resolution=prose(expected_resolution), blocking=True, severity='BLOCKING',
                suggested_action=action, automatable=action != 'HUMAN',
                owner={'HUMAN': 'produit', 'INFRA': 'coordinateur', 'COMPARE': 'contre-expertise',
                       'CHECK': 'contre-expertise'}.get(action, 'remédiation'))


def parse(result):
    d = result.get('details')
    require(isinstance(d, dict) and not result.get('diffs') and not e.audit.parse_findings(result.get('report', '')))
    require(set(d) == {'review', 'approved', 'business_approved', 'reason'})
    obj = d['review']
    require(isinstance(obj, dict) and {'verdict', 'objections'} <= set(obj) <=
            {'verdict', 'objections', 'reference', 'coverage', 'distinct_from', 'question'})
    verdict = obj['verdict']
    require(verdict in ('ACCEPTED', 'CHANGES_REQUIRED', 'DUPLICATE', 'FALSE_POSITIVE', 'HUMAN_DECISION_REQUIRED'))
    require(d['approved'] is (verdict == 'ACCEPTED') and type(d['business_approved']) is bool)
    require(verdict != 'ACCEPTED' or d['business_approved'])
    items = obj['objections']
    require(isinstance(items, list) and len(items) <= 12)
    require(bool(items) == (verdict in ('CHANGES_REQUIRED', 'HUMAN_DECISION_REQUIRED')))
    cleaned = []
    for item in items:
        require(isinstance(item, dict) and set(item) == FIELDS)
        cleaned.append(objection(**item))
    out = dict(verdict=verdict, objections=cleaned, reason=prose(d['reason']))
    require('reference' not in obj or verdict == 'DUPLICATE')
    require('coverage' not in obj or verdict == 'DUPLICATE' or 'distinct_from' in obj)
    if verdict == 'DUPLICATE':
        require(re.fullmatch(r'BH-[a-f0-9]{16}', str(obj.get('reference'))))
        out.update(reference=obj['reference'], coverage=prose(obj.get('coverage')))
    if verdict == 'HUMAN_DECISION_REQUIRED' or any(i['suggested_action'] == 'HUMAN' for i in cleaned):
        out['question'] = business.clean(prose(obj.get('question')))
        require(out['question'].endswith('?'))
    if 'distinct_from' in obj:
        require(verdict == 'ACCEPTED' and re.fullmatch(r'BH-[a-f0-9]{16}', str(obj['distinct_from'])))
        out.update(distinct_from=obj['distinct_from'], coverage=prose(obj.get('coverage')))
    return out


def action(items):
    actions = {i['suggested_action'] for i in items}
    return next((k for k in ('HUMAN', 'INFRA', 'CHECK', 'COMPARE', 'CLIENT', 'TEST', 'SETUP', 'TEXT')
                 if k in actions), 'CHECK')


def signature(items):
    return h.digest(sorted((i['category'], e.compact(i['expected_resolution']).casefold()) for i in items))


def split_assertion(code):
    """Réécriture exacte et locale de l'imbrication Empty(IsType(...))."""
    pattern = r'(?m)^([ \t]*)Assert\.Empty\((Assert\.IsType<[\w.<>]+>\([\w.]+\))\);$'
    if 'bhTypedValue' in code:
        return None
    return re.sub(pattern, r'\1var bhTypedValue = \2;\n\1Assert.Empty(bhTypedValue);', code, count=1)


def target(diff):
    lines = e.new_test(diff)[1].splitlines()
    return [lines[n-1].strip() for n in e.fact_lines(lines) if 'Assert.' in lines[n-1]][-1]


# Interdits partout dans une preuve .NET, cités en toutes lettres par le protocole remis à Codex (V3-protocol.md).
CS_FORBIDDEN = ('Process', 'File', 'Directory', 'HttpClient', 'Socket', 'Environment', 'Reflection', 'DllImport',
                'Skip', 'goto', 'dynamic')
CS_FORBIDDEN_RX = re.compile(r'\b(?:' + '|'.join(CS_FORBIDDEN) + r')\b|#(?:if|line|pragma)|/\*|\\u[0-9a-fA-F]{4}')


def check_test(before, after, kind):
    """Le diff provient de la collecte d'audit, jamais du JSON de réponse."""
    old_path, old = e.new_test(before)
    path, code = e.new_test(after)
    require(old_path == path and len(code) < 100000 and code.count('[Fact]') == old.count('[Fact]') == 1)
    require(not UNSAFE.search(code.replace('//', '')) and not CS_FORBIDDEN_RX.search(code))
    lines = code.splitlines()
    before_lines = set(old.splitlines())
    fact = set(e.fact_lines(lines))
    added = [(n, s) for n, s in enumerate(lines, 1) if s not in before_lines]
    require(not any(re.search(r'=>\s*(?:true|false)\s*[;)]|#|\bAssert\s*=|\b(?:class|struct)\s+Assert\b', s)
                    for _, s in added))
    # Option A, décision humaine du 2026-12-23 (BH-2cb7f79823376216, BH-785bc5bba88d8db9) : un double hors du Fact peut
    # simuler une panne du fournisseur (if, while, for, throw, return;). La méthode du Fact reste sans branche ni sortie
    # anticipée, et catch reste interdit partout. La contre-expertise refuse un double qui simule le défaut lui-même.
    require(not any(re.search(r'\bcatch\b|Assert\.(?:True\(true|False\(false)', s) for _, s in added))
    require(not any(re.search(r'\b(?:if|while|for)\s*\(|\breturn\s*;|\bthrow\b', s) for n, s in added if n in fact))
    require(code.count('await ') >= old.count('await '))
    # Une valeur attendue ne doit pas être injectée à la place du résultat réel.
    observed = set(re.findall(r'Assert\.\w+\([^;\n]*?,\s*(\w+)\s*\);', old))
    for name in observed:
        require(not any(re.search(rf'\b{re.escape(name)}\s*=(?!=)', s) for _, s in added))
    require(h.digest(e.compact(old)) != h.digest(e.compact(code)))
    if kind == 'SETUP' and split_assertion(old) == code:
        return
    # Préserver aussi la suite des lignes des assertions multilignes et leur ordre.
    def checks(text):
        return [s.strip() for s in re.findall(r'(?m)^[^\n]*?Assert\.[^;]+;', text)]
    original, revised = checks(old), checks(code)
    remaining = iter(revised)
    require(original and all(x in remaining for x in original))
    if kind == 'SETUP':
        require(e.preserves(before, after) and original == revised)
    else:
        require(len(revised) > len(original))


def amend(current, result, kind):
    d = result.get('details')
    require(isinstance(d, dict) and set(d) == {'changes', 'justification'})
    changes = d['changes']
    allowed = EDITABLE | ({'assertion'} if kind == 'TEST' else set())
    require(isinstance(changes, dict) and set(changes) <= allowed)
    for k, value in changes.items():
        if k == business.KEY:
            business.section(value)
            require(set(value) == set(business.LABELS))
            for line in (*value[business.STEPS], *(v for key, v in value.items() if key != business.STEPS)):
                prose(line)
        else:
            prose(value)
    diffs = result.get('diffs') or {}
    proposed = dict(current, **changes)
    if kind == 'TEXT':
        require(not diffs)
    else:
        require(set(diffs) == {current['repo']})
        proposed['diff'] = diffs[current['repo']]
        check_test(current['diff'], proposed['diff'], kind)
        if 'assertion' in changes:
            require(target(current['diff']) != target(proposed['diff']))
    return proposed, prose(d['justification'])


def relation(a, b, *, fixed=False, reproduced=False):
    """Piste de rapprochement, jamais une autorisation de fusion."""
    if a['repo'] != b['repo']:
        return 'DISTINCT'
    if fixed:
        return 'REGRESSION' if reproduced else 'FIX_TO_VERIFY'
    if not a.get('cause') or a['cause'] != b.get('cause'):
        return 'OTHER_CAUSE' if a.get('symptom') == b.get('symptom') else 'UNKNOWN'
    if a.get('impact') != b.get('impact'):
        return 'OTHER_IMPACT'
    keys = ('feature', 'source', 'invariant', 'trigger', 'prerequisites', 'symptom', 'analysis', 'test')
    return 'EXACT' if all(a.get(k) and a[k] == b.get(k) for k in keys) else 'VARIANT'

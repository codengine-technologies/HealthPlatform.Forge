"""Qualification V2. La gravité et la confiance sont deux dimensions indépendantes.

Une observation déclarée par le chercheur (Codex) plafonne à PROBABLE : seuls les rejeux exécutés
par le coordinateur, dans des campagnes distinctes, peuvent établir CONFIRMED.
"""
import re
import subprocess
from xml.etree import ElementTree
from Tools.audit import audit
from . import hunter as h
from .worker import new_test

LEVELS = ('CRITICAL', 'MAJOR', 'MINOR', 'COSMETIC')
CONFIDENCE = ('CONFIRMED', 'PROBABLE', 'SUSPECTED', 'REJECTED')
SEVERITY = dict(zip(('critique', 'majeur', 'mineur', 'cosmétique'), LEVELS))
# Matrice gravité × confiance (REJECTED donne toujours ARCHIVE).
MATRIX = {
    'CRITICAL': ('BUGFIX', 'BUG_CONFIRMATION', 'REINVESTIGATE'),
    'MAJOR': ('BUGFIX', 'BUG_CONFIRMATION', 'REINVESTIGATE'),
    'MINOR': ('BUGFIX', 'REINVESTIGATE', 'KEEP'),
    'COSMETIC': ('GROUP', 'KEEP', 'ARCHIVE'),
}
# Niveau BugHunter, puis champ **Priorité** des task files de la forge (1 = la plus haute).
PRIORITY = {'CRITICAL': ('P0', '1'), 'MAJOR': ('P1', '2'), 'MINOR': ('P2', '3')}
REPLAYABLE = ('api-mail', 'api-mcp')

# Catégories d'issue d'une étape : (famille, libellé). La famille décide du traitement.
CATEGORIES = {
    'ASSERTION': ('applicatif', 'assertion applicative réellement en échec'),
    'PASSED': ('applicatif', 'test vert, comportement conforme'),
    'COMPILE': ('montage', 'erreur de compilation du test ajouté'),
    'SETUP': ('montage', 'précondition du test non satisfaite'),
    'NOT_REACHED': ('montage', 'assertion cible non atteinte'),
    'NOT_STARTED': ('montage', 'test non démarré'),
    'DEPENDENCY': ('infra', 'dépendance indisponible'),
    'PREPARATION': ('infra', 'échec de préparation du test'),
    'CONFIGURATION': ('infra', 'erreur de configuration'),
    'TIMEOUT': ('infra', 'délai dépassé'),
    'VM_UNAVAILABLE': ('infra', 'VM indisponible'),
    'LOCKED': ('infra', 'verrou de la VM pris'),
    'ISOLATION': ('infra', 'isolement non prouvé'),
    'COORDINATOR': ('infra', 'erreur du coordinateur'),
    'REPLAY_FAILED': ('infra', 'échec du rejeu'),
    'INTERRUPTED': ('infra', 'investigation interrompue'),
    'DEADLINE': ('planning', 'fin de fenêtre atteinte'),
    'VERSION_MOVED': ('version', 'référence déplacée pendant l’investigation'),
    'REPORT_REFUSED': ('protocole', 'rapport refusé par le contrôle audit'),
}
# Rejouables automatiquement (deux fois au plus, temporisation progressive).
TRANSIENT = {'DEPENDENCY', 'PREPARATION', 'TIMEOUT', 'VM_UNAVAILABLE', 'LOCKED', 'REPLAY_FAILED',
             'INTERRUPTED'}
# Pour celles-ci, une autre VM libre est préférable à la même.
OTHER_VM = {'VM_UNAVAILABLE', 'LOCKED', 'TIMEOUT', 'PREPARATION', 'DEPENDENCY', 'REPLAY_FAILED'}
# Jamais contournées : la protection ou la configuration doit être réparée par l'humain.
BLOCKING = {'ISOLATION', 'CONFIGURATION', 'COORDINATOR'}
# Causes connues, levées par notre propre code. Tout autre message est réduit au type.
CAUSES = {
    'version déplacée': 'VERSION_MOVED', 'verrou perdu': 'LOCKED', 'rejeu indisponible': 'CONFIGURATION',
    'interface audit modifiée': 'CONFIGURATION', 'racine Git incorrecte': 'CONFIGURATION',
    'preuve de campagne manquante': 'REPLAY_FAILED', 'sortie sensible': 'CONFIGURATION',
    'test modifié': 'ISOLATION', 'entrée sensible': 'CONFIGURATION', 'révision': 'CONFIGURATION',
    'outillage local non commité': 'CONFIGURATION',
}
# Ancien format, avant le champ structuré experiment : verbes de reproduction positive seulement.
EXPERIMENT = re.compile(r"(?i)\b(?:essai|exp[ée]rience|ex[ée]cution)\b[^.\n]{0,80}?(?<![nN][’'])\ba (?:reproduit|produit)\b")


def route(severity, confidence):
    """(action, niveau BugHunter) selon la matrice. Le niveau n'existe que pour BUGFIX et BUG_CONFIRMATION."""
    if confidence == 'REJECTED' or severity not in MATRIX:
        return 'ARCHIVE', None
    action = MATRIX[severity][CONFIDENCE.index(confidence)]
    return action, (PRIORITY[severity][0] if action.startswith('BUG') else None)


def compact(text):
    return ' '.join((text or '').split())


def prose(body):
    """Le texte d'un finding sans les blocs diff et code source : une assertion écrite n'est pas observée."""
    return re.sub(r'```(?:diff|csharp|cs|typescript|ts)\n.*?```', ' ', body or '', flags=re.S)


def observation(body, details, candidate):
    """Confiance de la découverte seule, jamais au-dessus de PROBABLE."""
    text = compact(prose(body))
    assertion = compact(candidate.get('assertion'))
    if assertion.startswith('Assert.') and assertion in text:
        return 'PROBABLE', 'ONE_EXPERIMENT'
    if details.get('experiment') in ('isolated', 'unit') and details.get('observed'):
        return 'PROBABLE', 'ISOLATED'
    if EXPERIMENT.search(text):
        return 'PROBABLE', 'ISOLATED'
    other = re.findall(r'Assert\.\w+\(\) Failure', text)
    if other:
        return 'SUSPECTED', 'SETUP'
    return 'SUSPECTED', 'UNPROVEN'


def assess(d, index=0):
    """Qualifie le finding `index` d'un rapport de découverte. {} si aucun finding."""
    findings = audit.parse_findings(d.get('report', ''))
    if not findings:
        return {}
    f = findings[index]
    fields = f['fields']
    details = d.get('details') or {}
    repo = fields.get('dépôt')
    level = SEVERITY.get(fields.get('gravité', '').lower())
    p = details.get('candidate') or {}
    if level == 'MINOR' and details.get('cosmetic') is True:
        level = 'COSMETIC'
    if fields.get('verdict') == 'écarté':
        confidence, reason = 'REJECTED', 'REFUTED'
    else:
        confidence, reason = observation(f['body'], details, p)
    complete = len(findings) == 1 and all(p.get(k) for k in ('feature', 'invariant', 'trigger', 'symptom'))
    fp = h.fingerprint(dict(p, components=[repo])) if complete else h.digest([repo, f['title'], fields.get('site')])
    diff = (d.get('diffs') or {}).get(repo)
    runnable = bool(diff and repo in REPLAYABLE and p.get('test') and p.get('assertion'))
    if runnable:
        try:
            new_test(diff)
        except ValueError:
            runnable = False
    return dict(repo=repo, severity=level, confidence=confidence, reason=reason, fp=fp,
                known=fields.get('déjà connu') != 'non', multiple=len(findings) > 1, runnable=runnable,
                code=f['id'], site=fields.get('site', ''))


def redact(text, limit=240):
    """Diagnostic expurgé, sur une ligne : ni secret, ni jeton, ni adresse, ni chemin personnel."""
    text = str(text or '')
    for _, rx in audit.SENSITIVE:
        text = rx.sub('[masqué]', text)
    text = re.sub(r'(?i)\b(?:bearer|basic|token|authorization)\b[\s:=]+\S+', '[masqué]', text)
    text = re.sub(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', '[adresse]', text)
    text = re.sub(r'(?i)(?:/home/|/Users/|[A-Z]:[\\/]Users[\\/])[^\s/\\]+', '~', text)
    text = re.sub(r'\b\d{9,}\b', '[nombre]', text)
    return ' '.join(text.split())[:limit]


def diagnose(exc, phase):
    """(catégorie, code retour, cause expurgée) d'une exception. Jamais le texte brut d'un tiers."""
    rc = getattr(exc, 'returncode', None)
    message = str(exc.args[0]) if getattr(exc, 'args', None) and isinstance(exc.args[0], str) else ''
    if isinstance(exc, (TimeoutError, subprocess.TimeoutExpired)) or rc in (124, 137):
        return 'TIMEOUT', rc, 'délai dépassé'
    if isinstance(exc, subprocess.CalledProcessError):
        if rc == 255:
            return 'VM_UNAVAILABLE', rc, 'connexion SSH impossible'
        if rc == 3:
            return 'LOCKED', rc, 'verrou de campagne pris'
        return ('REPLAY_FAILED' if phase == 'replay' else 'COORDINATOR'), rc, 'commande distante en échec'
    if isinstance(exc, (FileNotFoundError, ConnectionError)):
        return 'DEPENDENCY', rc, type(exc).__name__
    if isinstance(exc, BlockingIOError):
        return 'LOCKED', rc, 'verrou de campagne pris'
    if isinstance(exc, ValueError) and message in CAUSES:
        return CAUSES[message], rc, message
    if isinstance(exc, ValueError):
        return 'CONFIGURATION', rc, 'ValueError'
    return 'COORDINATOR', rc, type(exc).__name__


def trx(data):
    """Un seul résultat VSTest. Ne pas confondre une trace console avec l'assertion."""
    if len(data) > 4_000_000 or b'<!DOCTYPE' in data.upper():
        return {}
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError:
        return {}
    results = root.findall('./{*}Results/{*}UnitTestResult')
    if len(results) != 1:
        return {}
    result = results[0]
    stack = result.findtext('.//{*}StackTrace', '')
    target = re.search(r'[/\\]([\w-]+Tests\.cs):line (\d+)', stack)
    return dict(test=result.get('testName'), outcome=result.get('outcome'),
                message=result.findtext('.//{*}Message', '')[:3000],
                file=target[1] if target else '', line=int(target[2]) if target else 0)


def verdict(run, test, assertion, diff):
    """Issue d'un rejeu. ASSERTION seulement si l'assertion cible, dernière du Fact, échoue avec le message attendu
    après au moins une précondition vérifiée."""
    out = run.get('output', '')
    if re.search(r'error NU\d|ECONNREFUSED|ENOTFOUND|NU1301', out, re.I):
        return 'DEPENDENCY'
    if re.search(r'error (CS|TS|MSB)\d|Build FAILED|Compilation failed', out, re.I):
        return 'COMPILE'
    if run.get('test') != test:
        return 'NOT_STARTED'
    if run.get('outcome') == 'Passed' and run.get('exit') == 0:
        return 'PASSED'
    if run.get('outcome') != 'Failed' or run.get('exit') != 1:
        return 'REPLAY_FAILED'
    path, code = new_test(diff)
    lines = code.splitlines()
    line = run.get('line', 0)
    if run.get('file') != path.split('/')[-1] or not 1 <= line <= len(lines):
        return 'NOT_REACHED'
    # Les assertions du Fact seulement : un assistant placé après lui peut en contenir (BH-2532aa98, 2026-12-21).
    asserts = [i for i in fact_lines(lines) if 'Assert.' in lines[i - 1]]
    match = re.match(r'Assert\.(\w+)\(\) Failure', assertion or '')
    if not (assertion or '').strip() or compact(run.get('message')) != compact(assertion):
        # Une assertion antérieure à la cible est une précondition du montage.
        return 'SETUP' if asserts and line in asserts and line < asserts[-1] else 'NOT_REACHED'
    # Un message personnalisé (Assert.True(condition, message)) n'a pas le préfixe xUnit : le message exact et la
    # ligne de la dernière assertion du Fact suffisent ; avec le préfixe, la méthode doit aussi être celle de la ligne.
    if line != asserts[-1] or len(asserts) < 2 or (match and 'Assert.' + match[1] + '(' not in lines[line - 1]):
        return 'NOT_REACHED'
    return 'ASSERTION'


def fact_lines(lines):
    """Numéros (base 1) des lignes du premier [Fact], de l'attribut à l'accolade fermante de sa méthode."""
    start = next((i for i, s in enumerate(lines) if '[Fact' in s), None)
    if start is None:
        return range(1, len(lines) + 1)
    depth, opened = 0, False
    for j in range(start, len(lines)):
        depth += lines[j].count('{') - lines[j].count('}')
        opened = opened or '{' in lines[j]
        if opened and depth <= 0:
            return range(start + 1, j + 2)
    return range(start + 1, len(lines) + 1)


def assertions(code):
    """Les lignes d'assertion, normalisées. Une réparation ne doit jamais les changer."""
    return [compact(s) for s in code.splitlines() if 'Assert.' in s]


def preserves(before, after):
    """Garde de toute réparation : mêmes assertions, même nombre de Fact, ni Skip, ni sortie anticipée, ni capture."""
    _, a = new_test(before)
    _, b = new_test(after)
    added = set(b.splitlines()) - set(a.splitlines())
    return (assertions(a) == assertions(b) and a.count('[Fact]') == b.count('[Fact]')
            and not any(re.search(r'\breturn\s*;|\bcatch\b|\bSkip\b|#if\b|\bthrow\b', s) for s in added))


def _redis_six(diff):
    """StackExchange.Redis 2.7 : StringSetAsync à six arguments (keepTtl). Cas du 21 décembre 2026."""
    pattern = (r'(?m)^(\+\s*db\.StringSetAsync\(Arg\.Any<RedisKey>\(\), Arg\.Any<RedisValue>\(\), '
               r'Arg\.Any<TimeSpan\?>\(\),(?:\n\+)?[ \t]*)(Arg\.Any<When>\(\), Arg\.Any<CommandFlags>\(\)\))')
    fixed, count = re.subn(pattern, r'\g<1>Arg.Any<bool>(), \g<2>', diff)
    return fixed if count == 1 else None


# Catalogue fermé : jamais de patch arbitraire du modèle. Chaque entrée est nommée et testée.
REPAIRS = {'SETUP': [('redis-stringset-6', _redis_six)], 'COMPILE': [('redis-stringset-6', _redis_six)]}


def repair(diff, category, done=()):
    """(nom, diff réparé) ou None. Une réparation déjà appliquée ne se rejoue pas."""
    for name, transform in REPAIRS.get(category, ()):
        if name in done:
            continue
        fixed = transform(diff)
        if fixed and fixed != diff and preserves(diff, fixed):
            return name, fixed
    return None

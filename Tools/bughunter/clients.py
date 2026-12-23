"""Rejeux de clients sur les seuls clones vérifiés. Aucun téléchargement, aucun navigateur du poste."""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from Tools.audit import audit
from .isolation import protected
from .review3 import prose, require

SPEC = 'src/bughunter-proof.spec.ts'
TARGET = 'BugHunter observable'
# Mots refusés dans une preuve client. Le protocole remis à Codex (V3-protocol.md, mode CLIENT) les cite tous :
# une liste qu'il ne voit pas lui fait écrire un test refusé (HttpClient, BH-d285080752cc8529, 2026-12-23).
FORBIDDEN = ('process', 'require', 'fetch', 'eval', 'Function', 'skip', 'pending', 'xit', 'fit', 'spawn', 'exec',
             'HttpClient', 'WebSocket', 'XMLHttpRequest')
FORBIDDEN_MARKS = ('node:', 'http://', 'https://', '/*', '\x60\x60\x60')
FORBIDDEN_RX = re.compile(r'\b(?:' + '|'.join(FORBIDDEN) + r')\b|node:|https?://|/\*|\x60{3}')
PROFILES = {'mss': ('client-angular', 'front/libs/mss'), 'weda2': ('client-angular', 'front/apps/weda2'),
            'mobile': ('client-mobile', '.')}
PORTEES = ('STATIC', 'UNIT', 'COMPONENT', 'INTEGRATION', 'JOURNEY')
BROWSERS = (Path('/usr/bin/google-chrome'), Path('/usr/bin/chromium'))


def browser(root, home):
    """Karma dans la cage : dist/ inscriptible, navigateur du système en lecture seule, sans sandbox imbriquée.

    Recette V3 du 2026-12-23 : la cage d'audit monte /opt en tmpfs vide et efface l'environnement. Sans ces
    montages, Angular ne peut pas créer dist/test-out (ENOENT), puis Karma ne trouve pas Chrome
    (/opt/google/chrome), et aucun rapport n'est lu. Chrome ne peut pas créer sa sandbox dans bubblewrap, qui
    en tient lieu (--unshare-all, sans réseau).
    """
    found = [b for b in BROWSERS if b.exists()]
    if not found:
        return None
    binary = found[0].resolve()
    folder = binary.parent
    exe = folder / 'chrome' if (folder / 'chrome').is_file() else binary
    dist = root / 'dist'
    require(not dist.is_symlink())
    dist.mkdir(exist_ok=True)
    launcher = home / 'chrome'
    launcher.write_text(f'#!/bin/sh\nexec {exe.as_posix()} --no-sandbox "$@"\n', 'utf8')
    launcher.chmod(0o755)
    return ['--bind', str(dist), str(dist), '--ro-bind', str(folder), str(folder),
            '--setenv', 'CHROME_BIN', str(launcher)]


def spec(code):
    require(isinstance(code, str) and len(code) < 40000 and len(re.findall(r'\bit\s*\(', code)) == 1 and
            "it('BugHunter observable'," in code and code.count('expect(') >= 2)
    require(not FORBIDDEN_RX.search(code))
    return code


VITE_DIRS = ('.vite-temp', '.vite')


def vite(root):
    """Vite compile vitest.config.ts dans node_modules/.vite-temp et garde son cache dans node_modules/.vite : le clone
    est en lecture seule dans la cage (ENOENT sur mkdir, profil weda2, BH-7cb3d54a71e0cdc0, 2026-12-23). Seuls ces
    deux dossiers sont rendus inscriptibles."""
    modules = root / 'front' / 'node_modules'
    require(modules.is_dir() and not modules.is_symlink())
    binds = []
    for name in VITE_DIRS:
        folder = modules / name
        require(not folder.is_symlink())
        folder.mkdir(exist_ok=True)
        binds += ['--bind', str(folder), str(folder)]
    return binds


def tail(result):
    """Fin expurgée de la sortie d'un rejeu client sans rapport : sans elle, l'échec reste inexplicable
    (profil weda2, 2026-12-23). La cause est encore expurgée par le coordinateur."""
    out = re.sub(r'\x1b\[[\d;]*m', '', (result.stdout or '') + '\n' + (result.stderr or ''))
    if any(rx.search(out) for _, rx in audit.SENSITIVE):
        return f'code {result.returncode}, sortie sensible écartée'
    lines = [s.strip() for s in out.splitlines() if s.strip()][-6:]
    return f'code {result.returncode} : ' + ' / '.join(lines)[-200:]


def proposal(p, result):
    d = result['details']
    require(not result.get('diffs') and set(d) == {'profile', 'level', 'code', 'assertion', 'justification', 'business_explanation'})
    from . import business
    business.section(d[business.KEY])
    repo, sub = PROFILES[d['profile']]
    require(repo == p['repo'] and d['level'] in PORTEES[1:4])
    code = spec(d['code'])
    if p.get('level'):
        prior = [line.strip() for line in p['diff'].splitlines()[2:] if 'expect(' in line]
        revised = [line.strip() for line in code.splitlines() if 'expect(' in line]
        require(all(line[1:].strip() in revised for line in prior))
    path = (Path(sub) / SPEC).as_posix()
    diff = f'--- /dev/null\n+++ b/{path}\n' + ''.join('+' + s + '\n' for s in code.splitlines())
    cmd = ('npm test -- --watch=false --browsers=ChromeHeadless --include=' + SPEC if repo == 'client-mobile'
           else 'vitest run ' + SPEC + ' --config vitest.config.ts')
    return dict(p, business_explanation=d[business.KEY], diff=diff, test=TARGET, assertion=prose(d['assertion']), path=path,
                command=cmd, level=d['level']), prose(d['justification'])


def verdict(run, a):
    if run.get('test') != TARGET:
        return 'NOT_STARTED'
    if run.get('outcome') == 'Passed' and run.get('exit') == 0:
        return 'PASSED'
    code = a['diff'].splitlines()[2:]
    checks = [i for i, line in enumerate(code, 1) if 'expect(' in line]
    if (run.get('outcome') == 'Failed' and run.get('exit') == 1 and len(checks) >= 2
            and run.get('line') == checks[-1] and run.get('message') == a['assertion']):
        return 'ASSERTION'
    return 'NOT_REACHED'


def read_report(data):
    require(data['numTotalTests'] == 1 and len(data['testResults']) == 1)
    item, = data['testResults'][0]['assertionResults']
    require(item['title'] == TARGET and item['status'] in ('passed', 'failed'))
    if item['status'] == 'passed':
        return dict(test=TARGET, outcome='Passed')
    message, = item['failureMessages']
    line = re.search(r'bughunter-proof\.spec\.ts:(\d+):', message)
    return dict(test=TARGET, outcome='Failed', message=message.splitlines()[0], line=int(line[1]) if line else 0)


def replay(request, root, ws):
    lines = request['diff'].splitlines()
    sub, = [sub for repo, sub in PROFILES.values() if repo == request['repo']
            and lines[:2] == ['--- /dev/null', '+++ b/' + (Path(sub) / SPEC).as_posix()]]
    require(all(line.startswith('+') for line in lines[2:]))
    code = spec('\n'.join(line[1:] for line in lines[2:]))
    cwd = root / sub
    target = cwd / SPEC
    require(target.resolve() == target and target.is_relative_to(root) and not target.exists())
    mobile = request['repo'] == 'client-mobile'
    exe = (root if mobile else root / 'front') / 'node_modules/.bin' / ('ng' if mobile else 'vitest')
    if not exe.is_file() or not exe.resolve().is_relative_to(root):
        return dict(error='DEPENDENCY', cause='CLI client absente')
    if mobile and not any(b.exists() for b in BROWSERS):
        return dict(error='DEPENDENCY', cause='ChromeHeadless absent')
    cmd = ([str(exe), 'test', '--watch=false', '--browsers=ChromeHeadless', '--include=' + SPEC,
            '--progress=false'] if mobile else
           [str(exe), 'run', SPEC, '--config', 'vitest.config.ts', '--reporter=json', '--outputFile=/tmp/result.json'])
    with target.open('x', encoding='utf8') as stream:
        stream.write(code)
    with tempfile.TemporaryDirectory() as home:
        report = Path(home) / 'result.json'
        if not mobile:
            cmd[-1] = '--outputFile=' + (Path.home() / '.codex/result.json').as_posix()
        argv = protected(ws, Path(home), cmd, git_dirs=audit.clone_git_dirs(ws))
        argv[argv.index('--chdir') + 1] = str(cwd)
        i = argv.index('--unshare-all')
        argv[i:i] = browser(root, Path(home)) if mobile else vite(root)
        result = subprocess.run(argv, capture_output=True, timeout=300, text=True)
        require(target.read_text('utf8') == code)
        audit.safe_git(root, 'diff', '--exit-code', 'HEAD')
        if mobile:
            out = re.sub(r'\x1b\[[\d;]*m', '', result.stdout)
            match = re.search(r'BugHunter observable FAILED\s*\n\s*([^\n]+).*?bughunter-proof\.spec\.ts:(\d+):', out, re.S)
            if result.returncode == 0 and re.search(r'TOTAL: 1 SUCCESS\s*$', out):
                return dict(runs=[dict(test=TARGET, outcome='Passed', exit=0)], added=True)
            if not match or not re.search(r'TOTAL: 1 FAILED, 0 SUCCESS', out):
                return dict(error='DEPENDENCY', cause='Rapport Karma ciblé indisponible — ' + tail(result))
            run = dict(test=TARGET, outcome='Failed', message=match[1].strip(), line=int(match[2]))
        elif report.is_file() and not report.is_symlink() and report.stat().st_size <= 4000000:
            run = read_report(json.loads(report.read_text('utf8')))
        else:
            return dict(error='DEPENDENCY', cause='Rapport Vitest indisponible — ' + tail(result))
    return dict(runs=[dict(run, exit=result.returncode)], added=True)

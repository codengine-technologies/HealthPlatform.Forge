import json
import re
import subprocess
import threading
from difflib import SequenceMatcher
from datetime import datetime
from Tools.audit import audit
from Tools.azdo import pr
from . import business
from .hunter import HERE,TZ,reproduced,publish,fingerprint
from .mapping import ROOT,REPOS,ANGULAR,git

LOCK = threading.Lock()
TASKS = ROOT/'tasks'
BASH = 'C:/Program Files/Git/bin/bash.exe'
FAIL = 'UNVERIFIED'


def bug_title(title):
    return '[BUG] '+re.sub(r'^(?:\s*\[bug\]\s*)+','',title,flags=re.I)


def task_name(tid,title):
    return subprocess.check_output([BASH,'Tools/tasks/task-file.sh','name',tid,bug_title(title)],
                                   cwd=ROOT,encoding='utf8',timeout=15).strip()


def remote_tasks():
    """Task files publiés sur origin/develop (le plan de contrôle local peut être en retard), après un fetch."""
    git(ROOT,'fetch','-q','origin','develop')
    listing = git(ROOT,'ls-tree','-r','--name-only','origin/develop','--','tasks')
    listing = listing.decode('utf8','replace') if isinstance(listing,bytes) else listing
    # Les task files supprimés comptent aussi : un numéro n'est jamais réattribué (task-582 supprimée sur décision
    # humaine le 2026-12-21, reprise le soir même par BugHunter), et un titre abandonné reste un doublon.
    gone = git(ROOT,'log','origin/develop','--format=','--name-only','--diff-filter=D','--','tasks')
    gone = gone.decode('utf8','replace') if isinstance(gone,bytes) else gone
    names = [line.rsplit('/',1)[-1] for line in (listing+'\n'+gone).splitlines() if line.endswith('.md')]
    return sorted(set(names))


def inventory(versions,remote=None):
    """Titres existants (tasks + PR ouvertes). `remote` : liste de remote_tasks(), qui remplace l'exigence V1
    d'un plan de contrôle local identique à origin/develop (V2 : la publication ne touche pas à l'arbre local)."""
    titles = [p.stem for p in TASKS.rglob('*.md')]
    if remote is not None:
        titles.extend(name[:-3] for name in remote)
    elif git(ROOT,'ls-remote','--exit-code','origin','refs/heads/develop').split()[0]!=git(ROOT,'rev-parse','HEAD').strip():
        raise ValueError('plan de contrôle à synchroniser')
    for key,sha in versions.items():
        repo = ROOT/REPOS[key]
        branch = ANGULAR if key=='client-angular' else 'develop'
        if git(repo,'ls-remote','--exit-code','origin','refs/heads/'+branch).split()[0].decode()!=sha:
            raise ValueError('version déplacée')
        if key=='client-angular':
            response = pr.call('GET','/pullrequests',query={'searchCriteria.status':'active',
                               'searchCriteria.targetRefName':pr.ref(branch),'$top':100})
            names = [p['title'] for p in response['value']]
        else:
            names = [p['title'] for p in json.loads(subprocess.check_output(
                ['gh','pr','list','--state','open','--limit','100','--json','title'],cwd=repo,timeout=40))]
        if len(names)>=100:
            raise ValueError('inventaire tronqué')
        titles.extend(names)
    return sorted(titles)


def similar(title,names):
    def norm(s):
        s = re.sub(r'^(?:wip|review|done|todo|archived)-task-\d+_', '',s,flags=re.I)
        s = re.sub(r'^(?:bug_|\[bug\]\s*)','',s,flags=re.I)
        return re.sub(r'\W+',' ',s.replace('_',' ').casefold()).strip()
    scored = sorted(((SequenceMatcher(None,norm(title),norm(n)).ratio(),n) for n in names),reverse=True)
    return [n for _,n in scored[:25]],bool(scored and scored[0][0]>.86)


def numbered(text):
    """« 1. a 2. b » sur une ligne devient une ligne par étape. Seuls les numéros successifs coupent (« UID 42. »
    reste dans son étape)."""
    n = 2
    while True:
        found = re.search(rf'(?<=\S)[ \t]+(?={n}[.)] )',text)
        if not found:
            return text
        text = text[:found.start()]+'\n'+text[found.end():]
        n += 1


def render(p, *, preview=False):
    for k in ('feature','invariant','source','trigger','symptom','test','assertion','title','impact',
              'prerequisites','steps','expected','criteria','analysis','suggestions','acceptance','launch'):
        if not isinstance(p.get(k),str) or not p[k].strip() or re.search(r'(?m)^\s*(#|\*\*|<!--|\x60{3})',p[k]):
            raise ValueError(k)
    if not re.search(r'(?m)^1[.)] ',p['steps']) or '\n' in p['title']:
        raise ValueError('procédure ou titre')
    try:
        story = business.section(p.get(business.KEY))
    except ValueError:
        if not preview:
            raise
        story = 'Explication métier à compléter par la contre-expertise.'
    fields = dict(p,business_section=story,title=bug_title(p['title']),steps=numbered(p['steps'].strip()),
                  source=p['source'].strip().rstrip('.'))  # le modèle ajoute le point : « Contrat vérifié dans {source}. »
    return (HERE/'task.md').read_text('utf8').replace('{task-id}','{{task-id}}').format_map(fields)


def qualify(job,author,reviewer,discovery,remote,save):
    info = discovery['details']
    findings = audit.parse_findings(discovery['report'])
    if not findings:
        state = info['state']
        if state not in ('NO_DEFECT_CONFIRMED','PARTIAL',FAIL,'NOT_REPRODUCED',
                         'AMBIGUOUS_CONTRACT','INFRASTRUCTURE_ERROR','FLAKY') or not info.get('inspected'):
            return FAIL
        return state
    f, = findings
    fields = f['fields']
    if fields.get('déjà connu')!='non' or fields['verdict']!='confirmé':
        return FAIL
    repo = fields['dépôt']
    if repo not in discovery['diffs']:
        return FAIL
    if not reviewer:
        return 'PARTIAL'
    p = dict(info['candidate'])
    p.update(repo=repo,components=list(job['versions']),sha=job['versions'][repo],
             author=author,reviewer=reviewer,token=job['token'],unit=job['id'],
             date=datetime.now(TZ).date().isoformat(),versions=json.dumps(job['versions']),
             artifact='Tools/bughunter/state/proofs/'+job['token']+'.json',
             severity={'critique':'CRITICAL','majeur':'MAJOR','mineur':'MINOR'}[fields['gravité'].lower()])
    replay = remote(author,'replay',dict(repo=repo,test=p['test'],diff=discovery['diffs'][repo]))
    save('replay',replay)
    p.update(replay)
    p.update(anomaly='BH-'+fingerprint(p)[:16], diff=discovery['diffs'][repo].strip())
    if not reproduced(p):
        return 'NOT_REPRODUCED'
    if p['severity']=='MINOR':
        return 'CONFIRMED_MINOR'
    body = render(p, preview=True)
    before = inventory(job['versions'])
    names,duplicate = similar(p['title'],before)
    if duplicate:
        save('duplicate',True)
        return FAIL
    review = remote(reviewer,'review',dict(draft=body,diff=discovery['diffs'][repo],
                                          runs=p['runs'],titles=names))
    save('review',review)
    decision = review['details']
    if decision.get('approved') is not True or not decision.get('reason') or review['diffs'] or audit.parse_findings(review['report']):
        return FAIL
    p[business.KEY] = business.reviewed(p, decision)
    if not p[business.KEY]:
        return FAIL
    body = render(p)
    with LOCK:
        if before!=inventory(job['versions']):
            return 'PARTIAL'
        p.update(current=True,unique=True,approved=True)
        save('fingerprint',fingerprint(p))
        save('confirmed',p['severity'])
        tid = publish(TASKS,p,p['title'],task_name,body)
        if tid:
            save('task',tid)
            return 'TASK_CREATED'
        save('duplicate',True)
        return 'CONFIRMED_'+p['severity']

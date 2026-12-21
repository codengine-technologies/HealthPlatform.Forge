"""Les liens inter-dépôts sont des candidats à vérifier, jamais des preuves."""
import json
import re
from collections import defaultdict, Counter
from pathlib import Path
from .hunter import CFG, refresh
from .mapping import STATE, snapshot, REPOS, git, ROOT

TERMS = {'brouillons':'draft','recherche':'search','envoi':'send|compose',
         'pièces jointes':'attachment','dossiers':'folder','messages':'mail|message',
         'synchronisation':'sync','annuaire':'directory','notifications':'notif',
         'contacts':'contact','étiquettes':'tag','boîtes':'mailbox','documents':'document',
         'réponse':'reply|forward','journal':'audit','patients':'patient'}


# Fichiers sans logique à chercher (décision humaine du 2026-12-21) : migrations EF et fichiers générés ou
# d'amorçage. Ils restent dans le graphe comme voisins ; ils ne sont plus des unités d'exploration.
EXCLUDED = re.compile(r'/Migrations/|(^|/)\d{14}_\w+\.cs$|ModelSnapshot\.cs$|\.Designer\.cs$|\.g\.cs$'
                      r'|(^|/)(GlobalUsings|AssemblyInfo)\.cs$|(^|/)(index|test|polyfills|main)\.ts$|/environments?/')


def links(graph,blobs):
    nodes = {n['id']:n for n in graph['nodes'] if n.get('source_file') in blobs}
    near, labels = defaultdict(set), defaultdict(list)
    for n in nodes.values():
        labels[n['source_file']].append(n)
    for e in graph['links']:
        if e['source'] in nodes and e['target'] in nodes:
            a,b = [nodes[e[k]]['source_file'] for k in ('source','target')]
            if a!=b:
                near[a].add(b)
                near[b].add(a)
    contracts = defaultdict(set)
    for path in blobs:
        src = (STATE/'ast'/path).read_text('utf8',errors='replace')
        for term in re.findall(r'\b[A-Z]\w{3,}Dto\b|api/v1/[\w-]+',src):
            contracts[term].add(path)
    for paths in contracts.values():
        if 1<len(paths)<=30:
            for a in paths:
                near[a].update(paths-{a})
    return labels,near


def catalog(versions):
    data = git(ROOT/REPOS['api-mail'],'show',versions['api-mail']+':e2e/scenarios.yml').decode()
    return dict(re.findall(r'- id: (E2E-[\w-]+)\s+version: \d+\s+titre: ([^\n]+)',data))


def units(graph,blobs,scenarios):
    labels,near = links(graph,blobs)
    for path in sorted(labels):
        component = path.split('/')[0]
        if component=='dtos-mss' or EXCLUDED.search(path):
            continue
        name = Path(path).stem
        domain = next((k for k,v in TERMS.items() if re.search(v,name,re.I)),name.split('.')[0])
        candidates = [s for s in scenarios if domain in TERMS and re.search(TERMS[domain],s,re.I)]
        deps = sorted(near[path])
        peers = sorted({n.split('/')[0] for n in deps}-{component})
        anchor = sorted(labels[path],key=lambda n:(not n.get('_callable_class'),str(n['label'])))[0]
        for i,axis in enumerate(CFG['axes']):
            scenario = candidates[i%len(candidates)] if candidates else name
            group = 'free' if i==len(CFG['axes'])-1 else 'cross' if peers and i%2 else 'new'
            yield dict(component=component,feature=domain,anchor=path,symbol=anchor['label'],
                       community=anchor.get('community'),axis=axis,scenario=scenario,
                       hypothesis=f"Vérifier {name} sous l’angle {axis} pendant {scenarios.get(scenario,scenario)}",
                       depth=2 if peers else 1,dependencies=[path]+deps,peers=peers,bucket=group,
                       score=min(len(deps),10)+10*bool(peers)+5*(not candidates)
                       +15*(domain in ('envoi','brouillons','messages')))


def index(fetch=False):
    graph,blobs,versions = snapshot(fetch)
    scenarios = catalog(versions)
    items = list(units(json.loads(graph.read_text('utf8')),blobs,scenarios))
    if not items:
        raise ValueError('frontière vide')
    refresh(STATE/'memory.sqlite',items,blobs,versions)
    summary = dict(versions=versions,scenarios=scenarios,units=len(items),
                   components=Counter(u['component'] for u in items),
                   domains=Counter(u['feature'] for u in items),
                   communities=len(set(u['community'] for u in items)),
                   cross=sum(bool(u['peers']) for u in items))
    (STATE/'map.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')
    return summary['components']


if __name__ == '__main__':
    print(index())

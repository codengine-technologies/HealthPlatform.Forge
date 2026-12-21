"""Projection AST des seuls blobs de code versionnés dans les références autorisées."""
from pathlib import Path
import json
import os
import subprocess
import io
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STATE = HERE / 'state'
REPOS = {'api-mail':'Api/Mail','api-mcp':'Api/Mcp','client-angular':'Client/Angular',
         'client-mobile':'Client/Mobile','dtos-mss':'Dtos'}
ANGULAR = 'feature/nova-mss-weda-integration'


def git(repo, *args):
    return subprocess.check_output(['git','-C',repo,*args], timeout=120)


def snapshot(fetch=False):
    base = STATE / 'ast'
    base.mkdir(parents=True, exist_ok=True)
    if not (base/'.git').exists():
        git(base, 'init', '-q', '-b', 'projection')
    blobs, versions = {}, {}
    stamp = STATE / 'index.json'
    old = json.loads(stamp.read_text('utf8')) if stamp.exists() else {}
    for key, path in REPOS.items():
        repo = ROOT / path
        if Path(git(repo,'rev-parse','--show-toplevel').decode().strip()).resolve() != repo:
            raise ValueError(path)
        branch = ANGULAR if key == 'client-angular' else 'develop'
        if fetch:
            git(repo,'fetch','-q','origin',f'refs/heads/{branch}:refs/remotes/origin/{branch}')
        sha = git(repo,'rev-parse','origin/'+branch).decode().strip()
        versions[key] = sha
        scope = {'client-angular':'front/libs/mss', 'dtos-mss':'.'}.get(key,'src')
        files = git(repo,'ls-tree','-r','-z',sha,'--',scope).decode().split('\0')
        changes = []
        for line in filter(None,files):
            meta, name = line.split('\t',1)
            if not meta.startswith('100') or not name.endswith(('.cs','.ts')) or name.endswith('.spec.ts'):
                continue
            relative = key+'/'+name
            target = base / relative
            if not target.resolve().is_relative_to(base):
                raise ValueError(name)
            blobs[relative] = meta.split()[-1]
            if old.get(relative) != blobs[relative] or not target.exists():
                changes.append(name)
        for i in range(0,len(changes),80):
            names = changes[i:i+80]
            data = git(repo,'archive','--format=zip',sha,'--',*names)
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                for name in names:
                    target = base/key/name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(name))
    for name in old.keys()-blobs.keys():
        target = (base/name).resolve()
        if target.is_relative_to(base) and target.suffix in ('.cs','.ts'):
            target.unlink(missing_ok=True)
    graph = base/'graphify-out/graph.json'
    if old != blobs or not graph.exists():
        env = dict(os.environ, PYTHONUTF8='1', GRAPHIFY_NO_TELEMETRY='1')
        for args in [['update','.', '--force','--no-cluster'],['cluster-only','.', '--no-label','--no-viz']]:
            subprocess.run(['graphify',*args], cwd=base, env=env, check=True, timeout=1200)
        if not json.loads(graph.read_text('utf8'))['nodes']:
            raise ValueError('graphe vide')
        stamp.write_text(json.dumps(blobs), 'utf8')
    return graph, blobs, versions


if __name__ == '__main__':
    print(snapshot()[2])

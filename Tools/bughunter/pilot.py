"""Pilote synthétique strictement local. Ni SSH, ni backlog, ni provider."""
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from unittest.mock import patch
from . import hunter as h, qualification as q
from .night import report,STATE

PROJECT = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework><IsTestProject>true</IsTestProject></PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="18.3.0" />
    <PackageReference Include="xunit" Version="2.9.3" />
    <PackageReference Include="xunit.runner.visualstudio" Version="3.1.5" />
  </ItemGroup>
</Project>"""
SOURCE = 'public class Draft { public string Save(string value) => ""; }'
TEST = """using Xunit;
public class DraftTests {
    [Fact] public void Save() { Assert.Equal("fiction", new Draft().Save("fiction")); }
}"""


def pilot(folder):
    started = time.time()
    db = folder/'pilot.sqlite'
    tasks = folder/'synthetic'
    tasks.mkdir()
    project = folder/'tests/unit'
    project.mkdir(parents=True)
    (project/'unit.csproj').write_text(PROJECT)
    prod = project/'Draft.cs'
    prod.write_text(SOURCE)
    (project/'DraftTests.cs').write_text(TEST)
    cmd = ['dotnet','test','--filter','FullyQualifiedName=DraftTests.Save','--no-restore']
    env = dict(os.environ,DOTNET_CLI_UI_LANGUAGE='en',DOTNET_CLI_TELEMETRY_OPTOUT='1')
    subprocess.run(['dotnet','restore','--source',str(folder),'-p:NuGetAudit=false'],
                   cwd=project,check=True,env=env,timeout=60)
    runs = []
    for _ in range(2):
        result = subprocess.run(cmd,cwd=project,env=env,capture_output=True,timeout=90)
        output = (result.stdout+result.stderr).decode('utf8','replace')
        if result.returncode!=1 or 'Assert.Equal() Failure' not in output or 'DraftTests.Save' not in output:
            raise RuntimeError(output[-1500:])
        runs.append(dict(exit=result.returncode,output=output))
    if prod.read_text()!=SOURCE:
        raise RuntimeError('source altérée')
    u = dict(component='api-mail',feature='brouillons',axis='persistance',scenario='save',
             dependencies=['Draft.cs'],bucket='new',score=1,community=1)
    h.refresh(db,[u,dict(u,scenario='read')],{'Draft.cs':'x'},{'api-mail':'a'*40})
    job = h.claim(db,'simulation',started,180,2)
    p = dict(title='Le brouillon fictif est vide',feature='brouillons',symptom='Le texte est vide.',
             trigger='En enregistrant le brouillon.',impact='Texte perdu.',expected='Texte conservé.',
             prerequisites='Compte fictif.',steps='1. Saisir fiction.\n2. Enregistrer et rouvrir.',
             criteria='Le texte reste identique.',acceptance='Relire le brouillon puis une copie.',
             launch='dotnet test',analysis='Draft.Save renvoie une chaîne vide.',suggestions='Restituer le texte.',
             test='DraftTests.Save',assertion='Assert.Equal() Failure',source='Contrat synthétique',
             invariant='sauvegarde fidèle',cause='constante vide')
    p['business_explanation'] = dict(
        situation='Vous enregistrez une réponse en brouillon.', problem='Le brouillon est vide à la réouverture.',
        user_risk='Vous pourriez devoir réécrire votre texte.', expected_behavior='La réponse doit rester intacte.',
        user_verification_steps=['Enregistrez une réponse fictive.', 'Rouvrez-la et comparez le texte.'],
        evidence_summary='Le texte obtenu pendant le test était vide.')
    discovery = dict(report='### CODE-999 — Simulation\n- **Dépôt** : api-mail\n- **Gravité** : majeur\n'
                     '- **Verdict** : confirmé\n- **Déjà connu** : non\n',details=dict(candidate=p),
                     diffs={'api-mail':TEST})
    def remote(host,mode,data):
        if mode=='review':
            return dict(details=dict(approved=True,business_approved=True,reason='simulation uniquement'),diffs={},report='Aucun finding.')
        return dict(path='tests/unit/DraftTests.cs',added=True,command=' '.join(cmd),runs=runs)
    record = dict(discovery=discovery)
    with patch.object(q,'TASKS',tasks),patch.object(q,'inventory',return_value=[]):
        state = q.qualify(job,'simulation-1','simulation-2',discovery,remote,record.__setitem__)
    created = list(tasks.glob('todo-*.md'))
    if state!='TASK_CREATED' or len(created)!=1:
        raise RuntimeError(state)
    task, = created
    if task.name!='todo-task-001_bug_le_brouillon_fictif_est_vide.md' or not task.read_text('utf8').startswith(
            '# task-001 — [BUG] '+p['title']+'\n'):
        raise RuntimeError('Nom ou titre de tâche incorrect')
    record['end'] = time.time()
    h.finish(db,job,state,record)
    other = h.claim(db,'simulation',time.time(),180,2)
    h.finish(db,other,'NO_DEFECT_CONFIRMED',dict(end=time.time()))
    if h.claim(db,'demain',time.time(),180,2):
        raise RuntimeError('répétition')
    report(db,'simulation',folder)
    return (folder/'simulation.md').read_text('utf8'),runs


if __name__=='__main__':
    STATE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STATE) as folder:
        summary,logs = pilot(Path(folder))
    (STATE/'pilot.md').write_text('# SIMULATION — revue et inventaire simulés, backlog temporaire\n\n'+summary,'utf8')
    (STATE/'pilot.json').write_text(json.dumps(logs),'utf8')
    print(summary[:350])

"""Surcouche de la cage audit pour l'archive jetable de la VM uniquement."""
from pathlib import Path
import sys
import subprocess

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Tools.audit import audit

original = audit.cage_argv
CORPUS = Path('tests/mss.mail.application.tests/Conversation/Corpus')


def mounts(root,paths):
    args = ['--ro-bind',str(root),str(root)]
    tests = root/'tests'
    if tests.is_dir() and not tests.is_symlink():
        args.extend(['--bind',str(tests),str(tests)])
    # Le corpus task-487 dérive de courriers réels. Masquer également les
    # objets Git qui permettraient d'en relire une ancienne version.
    for folder in (root/'.git',root/CORPUS):
        if folder.is_dir():
            args.extend(['--tmpfs',str(folder),'--remount-ro',str(folder)])
    for name in paths:
        path = root/name
        if not path.resolve().is_relative_to(root) or path.is_symlink():
            raise ValueError('lien inattendu')
        if path.is_relative_to(root/CORPUS):
            continue
        if path.suffix.casefold() in ('.eml','.msg','.mbox','.pst','.ost'):
            raise ValueError('corpus de messagerie non autorisé')
        if name.startswith('tests/'):
            args.extend(['--ro-bind',str(path),str(path)])
        if name.endswith('.csproj'):
            for sub in ('bin','obj'):
                folder = path.parent/sub
                if folder.is_symlink():
                    raise ValueError(sub)
                folder.mkdir(exist_ok=True)
                args.extend(['--bind',str(folder),str(folder)])
    return args


def protected(workdir,*args,**kwargs):
    argv = original(workdir,*args,**kwargs)
    extra = []
    for gitdir in audit.clone_git_dirs(workdir):
        root = gitdir.parent
        paths = subprocess.check_output(['git','-C',root,'ls-files','-z']).decode().split('\0')
        extra.extend(mounts(root,list(filter(None,paths))))
    i = argv.index('--unshare-all')
    return argv[:i]+extra+argv[i:]


if __name__=='__main__':
    audit.cage_argv = protected
    sys.exit(audit.main())

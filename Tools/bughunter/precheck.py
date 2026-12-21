"""Entrée absolue pour le shell Orca, indépendant du dossier du bot."""
import runpy
import sys
from pathlib import Path

if __name__ == '__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
    sys.argv = ['night','precheck']
    runpy.run_module('Tools.bughunter.night',run_name='__main__')

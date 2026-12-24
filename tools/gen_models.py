"""Writes geometry + textures for every creature and NPC."""
import os, glob
from concurrent.futures import ProcessPoolExecutor
from models import MODELS, NPCS, VARIANTS
from common import RP
def jobs(): return [('m', n, i) for n in MODELS for i in range(1+len(VARIANTS.get(n, [])))]+[('n', i, 0) for i in range(len(NPCS))]
def run(j):
    k, n, i = j; f = NPCS[n] if k == 'n' else ([MODELS[n]['fn']]+VARIANTS.get(n, []))[i]; m = f(); g = m.write(); return (m.name, m.ncubes(), len(m.bones), g['description']['texture_width'], g['description']['texture_height'])
def build():
    with ProcessPoolExecutor(4) as ex: st = list(ex.map(run, jobs()))
    print('models', len(st), 'cubes max/mean', max(s[1] for s in st), round(sum(s[1] for s in st)/len(st))); return st
if __name__ == '__main__': build()

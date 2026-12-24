"""Reachability: flood from each site's arrival point with player movement (jump 1, drop 3, 2-high)."""
import sys
from collections import deque
import numpy as np
SOFT = ('carpet', 'torch', 'candle', 'short_grass', 'fern', 'poppy', 'tulip', 'orchid', 'allium', 'bluet', 'daisy', 'dandelion', 'cornflower', 'lily_of', 'azalea_x', 'roots', 'fungus', 'wheat', 'deadbush', 'mushroom_x', 'web', 'ladder', 'vine', 'door', 'wither_rose', 'mana_cluster', 'waterlily', 'water', 'pointed_dripstone')
def soft(n): return n is None or n == 'air' or any(k in n for k in SOFT) or n in ('brown_mushroom', 'red_mushroom')
def walk(s, extra=()):
    names = [n for n, _ in s.lst]; fl = np.array([soft(n) for n in names]+[True]); half = np.array(['slab' in n or 'stairs' in n for n in names]+[False]); hi = np.array([('fence' in n or n.endswith('_wall')) for n in names]+[False]); lava = np.array([n in ('lava',) for n in names]+[False]); lad = np.array(['ladder' in n for n in names]+[False]); a = s.a
    F = fl[a]; H = hi[a]; L = lava[a]; Ld = lad[a]; HF = half[a]
    def free(x, y, z): return 0 <= x < s.X and 0 <= z < s.Z and (y >= s.Y or y >= 0 and F[x, y, z] and not L[x, y, z])
    def stand(x, y, z): return free(x, y, z) and free(x, y+1, z) and y > 0 and (not F[x, y-1, z] or Ld[x, y, z] or names[a[x, y-1, z]] == 'water' if a[x, y-1, z] >= 0 else False)
    st = [m for m in s.marks if m['k'] == 'arrive'][0]['p']; p = (int(st[0]), int(st[1]), int(st[2])); 
    if not stand(*p): return None, p
    Q = deque([p]); V = {p}
    while Q:
        x, y, z = Q.popleft(); N = []
        if Ld[x, y, z]: N += [(x, y+1, z)]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                q = (x+dx, y+dy, z+dz)
                if not stand(*q): continue
                if dy == 1 and (not free(x, y+2, z) or H[x+dx, y, z+dz]): continue
                if dy < 0 and not all(free(x+dx, y+k, z+dz) for k in range(dy, 2)): continue
                N.append(q)
        for q in N:
            if q not in V and (Ld[q] or stand(*q)): V.add(q); Q.append(q)
    return V, p
def check(name, s):
    V, p = walk(s); bad = []
    if V is None: return [f'{name}: arrival blocked {p} {s.get(*p)} below {s.get(p[0], p[1]-1, p[2])}']
    for m in s.marks:
        x, y, z = (int(v) for v in m['p'])
        near = any((x+a, y+b, z+c) in V for a in (-1, 0, 1) for b in (-2, -1, 0, 1) for c in (-1, 0, 1)) or m.get('id') in ('imp', 'gazer', 'wyvern')
        if not near: bad.append(f"{name}: unreachable {m['k']} {m.get('id', '')} {x},{y},{z} at={s.get(x, y, z)[0]} below={s.get(x, y-1, z)[0]}")
        if m['k'] in ('npc', 'mob', 'arrive', 'boss') and not (soft(s.get(x, y, z)[0]) and soft(s.get(x, y+1, z)[0])): bad.append(f"{name}: buried {m['k']} {m.get('id', '')} {x},{y},{z} in {s.get(x, y, z)[0]}/{s.get(x, y+1, z)[0]}")
        if m['k'] == 'npc' and soft(s.get(x, y-1, z)[0]): bad.append(f"{name}: floating npc {m.get('id')} {x},{y},{z}")
    return bad or [f'{name}: ok, {len(V)} standable, {len(s.marks)} marks']
if __name__ == '__main__':
    import sites_a, sites_b
    from multiprocessing import Pool
    A = {**sites_a.SITES, **sites_b.SITES}
    def f(n): return check(n, A[n]())
    with Pool(4) as P: [print('\n'.join(r)) for r in P.map(f, sys.argv[1:] or list(A), 1)]

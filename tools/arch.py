"""Voxel architecture kit: writes .mcstructure files (split into 64x64 tiles) and an isometric preview."""
import math, json, os, random
import numpy as np
from PIL import Image, ImageDraw
import nbt
from common import BP, wj, shade, hexc, mix
SAMPLES = os.environ.get('BEDROCK_SAMPLES', '/tmp/claude-0/s/642931975772/scratchpad/samples/bs')
_d = json.load(open(SAMPLES+'/metadata/vanilladata_modules/mojang-blocks.json')); PROP = {x['name']: [p['name'] for p in x.get('properties', [])] for x in _d['data_items']}; VAL = {p['name']: [v['value'] for v in p['values']] for p in _d['block_properties']}
OWN = {'waystone', 'quest_board', 'boss_altar', 'mana_cluster', 'rune_lamp', 'rune_floor', 'aether_brick', 'void_brick'}
AIR = 'air'; E, W, S, N = 0, 1, 2, 3   # stair directions: the way they climb
DV = {E: (1, 0), W: (-1, 0), S: (0, 1), N: (0, -1)}; CD = {E: 'east', W: 'west', S: 'south', N: 'north'}; FD = {N: 2, S: 3, W: 4, E: 5}
class Site:
    def __init__(s, name, sx, sy, sz, g=0, seed=1):
        s.name, s.X, s.Y, s.Z, s.g = name, sx, sy, sz, g; s.a = np.full((sx, sy, sz), -1, np.int32); s.pal = {}; s.lst = []; s.marks = []; s.r = random.Random(seed); s.meta = {}
    def pid(s, b):
        if b is None: return -1
        if isinstance(b, str): b = (b, ())
        n, st = b; st = tuple(sorted(st.items())) if isinstance(st, dict) else tuple(st); k = (n, st)
        if k not in s.pal:
            full = ('isekai:' if n in OWN else 'minecraft:')+n
            if n not in OWN:
                assert full in PROP, f'{s.name}: unknown block {full}'
                for q, v in st: assert q in PROP[full] and (v in VAL[q] or isinstance(v, bool)), f'{full} bad state {q}={v}; has {PROP[full]}'
            s.pal[k] = len(s.lst); s.lst.append(k)
        return s.pal[k]
    def ok(s, x, y, z): return 0 <= x < s.X and 0 <= y < s.Y and 0 <= z < s.Z
    def pk(s, b): return s.r.choice(b) if isinstance(b, list) else b
    def set(s, x, y, z, b, soft=False):
        x, y, z = int(round(x)), int(round(y)), int(round(z))
        if s.ok(x, y, z) and not (soft and s.a[x, y, z] > 0 and s.lst[s.a[x, y, z]][0] != AIR): s.a[x, y, z] = s.pid(s.pk(b))
    def get(s, x, y, z): return s.lst[s.a[x, y, z]] if s.ok(x, y, z) and s.a[x, y, z] >= 0 else (None, ())
    def solid(s, x, y, z): n = s.get(x, y, z)[0]; return bool(n) and n != AIR
    def box(s, x0, y0, z0, x1, y1, z1, b):
        x0, x1 = sorted((int(x0), int(x1))); y0, y1 = sorted((int(y0), int(y1))); z0, z1 = sorted((int(z0), int(z1)))
        if not isinstance(b, list): s.a[max(0, x0):max(0, x1+1), max(0, y0):max(0, y1+1), max(0, z0):max(0, z1+1)] = s.pid(b); return
        for x in range(x0, x1+1):
            for y in range(y0, y1+1):
                for z in range(z0, z1+1): s.set(x, y, z, b)
    def walls(s, x0, y0, z0, x1, y1, z1, b): s.box(x0, y0, z0, x1, y1, z0, b); s.box(x0, y0, z1, x1, y1, z1, b); s.box(x0, y0, z0, x0, y1, z1, b); s.box(x1, y0, z0, x1, y1, z1, b)
    def cyl(s, cx, cz, r, y0, y1, b, r2=None, hollow=0, sq=1.):
        for y in range(int(y0), int(y1)+1):
            q = r if r2 is None else r+(r2-r)*(y-y0)/max(1, y1-y0)
            for x in range(int(cx-q-1), int(cx+q+2)):
                for z in range(int(cz-q-1), int(cz+q+2)):
                    d = math.hypot(x-cx, (z-cz)*sq)
                    if d <= q+.35 and (not hollow or d > q-hollow+.35): s.set(x, y, z, b)
    def ball(s, cx, cy, cz, rx, ry, rz, b, keep=1., soft=False, hollow=0):
        for x in range(int(cx-rx-1), int(cx+rx+2)):
            for y in range(int(cy-ry-1), int(cy+ry+2)):
                for z in range(int(cz-rz-1), int(cz+rz+2)):
                    d = ((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2
                    if d <= 1.05 and (not hollow or d > (1-hollow/max(rx, ry, rz))**2) and (keep >= 1 or d < .6 or s.r.random() < keep): s.set(x, y, z, b, soft)
    def line(s, p, q, b, r=0):
        n = int(max(abs(q[i]-p[i]) for i in range(3))*1.6)+1
        for i in range(n+1):
            c = [p[k]+(q[k]-p[k])*i/n for k in range(3)]
            if r <= .5: s.set(*c, b)
            else: s.ball(*c, r, r, r, b)
    # ---- parts
    def st(s, kind, d, up=False): return (kind+'_stairs', {'weirdo_direction': d, 'upside_down_bit': up})
    def slab(s, kind, top=False): return (kind+'_slab', {'minecraft:vertical_half': 'top' if top else 'bottom'})
    def log(s, k, ax='y'): return (k, {'pillar_axis': ax})
    def gable(s, x0, z0, x1, z1, y, kind, plank, ax='x', over=1, fill=None):
        """Stair roof whose ridge runs along ax."""
        if ax == 'x': a0, a1, l0, l1 = z0-over, z1+over, x0-over, x1+over
        else: a0, a1, l0, l1 = x0-over, x1+over, z0-over, z1+over
        k = 0; P = (lambda a, y, l, b: s.set(l, y, a, b)) if ax == 'x' else (lambda a, y, l, b: s.set(a, y, l, b)); up, dn = (S, N) if ax == 'x' else (E, W)
        while a0+k < a1-k:
            for l in range(l0, l1+1):
                P(a0+k, y+k, l, s.st(kind, up)); P(a1-k, y+k, l, s.st(kind, dn))
                if k and l in (l0, l1): P(a0+k, y+k-1, l, s.st(kind, dn, True)); P(a1-k, y+k-1, l, s.st(kind, up, True))
            for a in range(a0+k+1, a1-k):
                for l in (l0+over, l1-over): fill and P(a, y+k, l, fill)
            k += 1
        if a0+k == a1-k:
            for l in range(l0, l1+1): P(a0+k, y+k, l, s.slab(kind.replace('_planks', '')))
        return y+k
    def hip(s, x0, z0, x1, z1, y, kind, over=1, cap=None, curl=False):
        x0 -= over; z0 -= over; x1 += over; z1 += over; k = 0
        while x0+k <= x1-k and z0+k <= z1-k:
            for x in range(x0+k, x1-k+1): s.set(x, y+k, z0+k, s.st(kind, S)); s.set(x, y+k, z1-k, s.st(kind, N))
            for z in range(z0+k, z1-k+1): s.set(x0+k, y+k, z, s.st(kind, E)); s.set(x1-k, y+k, z, s.st(kind, W))
            if curl and k == 0:
                for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): s.set(x, y+1, z, s.slab(kind))
            k += 1
        cap and s.set((x0+x1)//2, y+k, (z0+z1)//2, cap); return y+k
    def cone(s, cx, cz, r, y, h, b, tip=None):
        for i in range(h): q = r*(1-i/h)**.85; s.cyl(cx, cz, max(0, q), y+i, y+i, b)
        tip and s.set(cx, y+h, cz, tip)
    def tower(s, cx, cz, r, y0, h, wall, trim, roof=None, rh=None, win=None, tip=None, batt=None):
        s.cyl(cx, cz, r, y0, y0+h, wall); s.cyl(cx, cz, r-1.2, y0+1, y0+h-1, AIR); s.cyl(cx, cz, r+.7, y0+h, y0+h, trim); s.cyl(cx, cz, r+.5, y0, y0, trim)
        for y in range(y0+4, y0+h-2, 5):
            for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r)): win and (s.set(cx+dx, y, cz+dz, win), s.set(cx+dx, y+1, cz+dz, win))
        if roof: s.cone(cx, cz, r+1.2, y0+h+1, rh or int(r*2.2), roof, tip)
        if batt: [s.set(cx+(r+.7)*math.cos(i*math.pi/6), y0+h+1, cz+(r+.7)*math.sin(i*math.pi/6), batt) for i in range(12)]
    def door(s, x, y, z, d, kind='wooden_door', h=2):
        for i in range(h): s.set(x, y+i, z, (kind, {'minecraft:cardinal_direction': CD[d], 'upper_block_bit': i == 1, 'open_bit': False, 'door_hinge_bit': False}))
    def lamp(s, x, y, z, post='oak_fence', h=3, light=('lantern', {'hanging': False})):
        for i in range(h): s.set(x, y+i, z, post)
        s.set(x, y+h, z, light)
    def hang(s, x, y, z, n=1, light='lantern', chain='iron_chain'):
        for i in range(n): s.set(x, y-i, z, (chain, {'pillar_axis': 'y'}))
        s.set(x, y-n, z, (light, {'hanging': True}))
    def tree(s, x, y, z, log='oak_log', leaf='oak_leaves', h=6, r=3, lean=0):
        lv = (leaf, {'persistent_bit': True, 'update_bit': False}) if leaf.endswith('_leaves') or leaf.startswith('azalea_l') else leaf
        for i in range(h): s.set(x+lean*i/h, y+i, z, s.log(log))
        s.ball(x+lean, y+h, z, r, r*.72, r, lv, .55, True); s.ball(x+lean+s.r.choice((-1, 1)), y+h+r*.5, z, r*.6, r*.5, r*.6, lv, .7, True); s.set(x+lean, y+h, z, s.log(log))
    def path(s, pts, b, w=1.5, y=0):
        for p, q in zip(pts, pts[1:]):
            n = int(math.dist(p, q)*2)+1
            for i in range(n+1):
                x, z = p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n; s.cyl(x, z, w, y, y, b)
    def scatter(s, bs, n, y=1, on=('grass_block',), box=None):
        x0, z0, x1, z1 = box or (0, 0, s.X-1, s.Z-1)
        for _ in range(n):
            x, z = s.r.randint(x0, x1), s.r.randint(z0, z1)
            if s.get(x, y-1, z)[0] in on and s.get(x, y, z)[0] in (None, AIR): s.set(x, y, z, bs)
    def mark(s, k, x, y, z, **o): s.marks.append(dict(k=k, p=[x+.5, y, z+.5], **o))
    def npc(s, id, x, y, z, yaw=0): s.mark('npc', x, y, z, id=id, yaw=yaw)
    def mob(s, id, x, y, z, n=1): s.mark('mob', x, y, z, id=id, n=n)
    def chest(s, x, y, z, d=S, tier=1, kind='chest'): s.set(x, y, z, (kind, {'minecraft:cardinal_direction': CD[d]} if kind != 'barrel' else {'facing_direction': 1, 'open_bit': False})); s.marks.append(dict(k='chest', p=[x, y, z], tier=tier))
    def way(s, x, y, z, base='polished_andesite'):
        s.box(x-1, y-1, z-1, x+1, y-1, z+1, base); s.set(x, y, z, 'waystone'); s.marks.append(dict(k='way', p=[x, y, z]))
    def arrive(s, x, y, z, yaw=0): s.mark('arrive', x, y, z, yaw=yaw)
    def boss(s, id, x, y, z, r=14): s.set(x, y-1, z, 'boss_altar'); s.marks.append(dict(k='boss', p=[x+.5, y, z+.5], id=id, r=r))
    def ground(s, b, sub='dirt', y=0, rnd=0, clear=None):
        """Round-cornered ground plate, plus cleared air above."""
        for x in range(s.X):
            for z in range(s.Z):
                dx, dz = max(0, rnd-x, x-(s.X-1-rnd)), max(0, rnd-z, z-(s.Z-1-rnd))
                if math.hypot(dx, dz) > rnd: continue
                s.a[x, y, z] = s.pid(s.pk(b))
                if y > 0: s.a[x, max(0, y-3):y, z] = s.pid(sub)
                if clear: s.a[x, y+1:y+1+clear, z] = s.pid(AIR)
    def land(s, top, sub, M, clear=None, depth=3, rnd=None, core='stone', air=True):
        """Blend into terrain: flat plate inside margin M, then a ring that slopes down (filled) and up (cleared)."""
        rnd = rnd or M*2; g = s.g; hx, hz = (s.X-1)/2, (s.Z-1)/2; r2 = random.Random(5); A = s.pid(AIR); Q = s.pid(core); U = s.pid(sub)
        for x in range(s.X):
            for z in range(s.Z):
                qx, qz = abs(x-hx)-(hx-M-rnd), abs(z-hz)-(hz-M-rnd); k = (math.hypot(max(qx, 0), max(qz, 0))+min(max(qx, qz), 0))-rnd
                if k > M: continue
                k = max(0, int(k+r2.random()*.8)); h = g-k if k else g
                if h < 1: continue
                lo = max(0, h-(9 if k else 12)+(k//2)); s.a[x, lo:h, z] = Q; s.a[x, max(0, h-depth):h, z] = U; s.a[x, h, z] = s.pid(s.pk(top))
                if air: s.a[x, min(s.Y, g+1+(k*3//2)):min(s.Y, g+1+(clear or s.Y)), z] = A
    def inside(s, x, z, M): return M <= x < s.X-M and M <= z < s.Z-M
    # ---- output
    def finish(s):
        """Work out fence, wall and pane connections the way the game would."""
        def full(n): return n and n != AIR and not any(k in n for k in ('fence', 'wall', 'pane', 'bars', 'slab', 'stairs', 'lantern', 'chain', 'carpet', 'leaves', 'torch', 'flower', 'bush', 'grass', 'fern', 'rod', 'candle', 'door', 'web', 'vine', 'campfire', 'banner', 'skull', 'cluster', 'water', 'lava', 'waystone', 'board', 'altar', 'lamp')) or n in ('grass_block', 'redstone_lamp')
        for x, y, z in np.argwhere(s.a >= 0):
            n, st = s.lst[s.a[x, y, z]]; f = 'fence' in n; w = n.endswith('_wall'); p = 'pane' in n or n == 'iron_bars'
            if not (f or w or p) or 'gate' in n: continue
            o = {}; c = 0
            for d, (dx, dz) in DV.items():
                m = s.get(x+dx, y, z+dz)[0] or ''; j = full(m) or (f and 'fence' in m) or (w and (m.endswith('_wall') or 'gate' in m)) or (p and ('pane' in m or m == 'iron_bars')); c += j
                if w: o['wall_connection_type_'+CD[d]] = ('tall' if s.solid(x, y+1, z) else 'short') if j else 'none'
                else: o['minecraft:connection_'+CD[d]] = bool(j)
            if w: e = o; o['wall_post_bit'] = not (c == 2 and (e['wall_connection_type_east'] != 'none') == (e['wall_connection_type_west'] != 'none')) or s.solid(x, y+1, z)
            s.a[x, y, z] = s.pid((n, {k: v for k, v in o.items() if n in OWN or k in PROP['minecraft:'+n]}))
    def write(s):
        s.finish(); T = []
        for tx in range(0, s.X, 32):
            for tz in range(0, s.Z, 32):
                a = s.a[tx:tx+32, :, tz:tz+32]; ys = np.where((a >= 0).any((0, 2)))[0]
                if not len(ys): continue
                y0, y1 = int(ys[0]), int(ys[-1])+1; a = a[:, y0:y1]; n = f'{s.name}_{tx//32}{tz//32}'; pal = []; used = [int(u) for u in np.unique(a) if u >= 0]; re_ = np.full(len(s.lst)+1, -1); re_[used] = range(len(used)); a = np.where(a >= 0, re_[a], -1)
                for b, st in (s.lst[u] for u in used): pal.append({'name': ('isekai:' if b in OWN else 'minecraft:')+b, 'states': {k: (nbt.B(int(v)) if isinstance(v, bool) or k.endswith('_bit') else nbt.I(v) if isinstance(v, int) else v) for k, v in st}, 'version': nbt.I(18168865)})
                idx = nbt.IntList(int(v) for v in a.reshape(-1)); d = {'format_version': nbt.I(1), 'size': nbt.IntList(int(v) for v in a.shape), 'structure': {'block_indices': [idx, nbt.IntList([-1]*a.size)], 'entities': [], 'palette': {'default': {'block_palette': pal, 'block_position_data': {}}}}, 'structure_world_origin': nbt.IntList([0, 0, 0])}
                p = f'{BP}/structures/isekai/{n}.mcstructure'; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(nbt.dumps(d)); T.append([f'isekai:{n}', tx, y0, tz])
        return dict(size=[s.X, s.Y, s.Z], g=s.g, tiles=T, marks=s.marks, **s.meta)
    def preview(s, path, k=6, cut=None, top=None):
        a = s.a.copy()
        if cut is not None: a[:, :, cut:] = -1
        if top is not None: a[:, top:] = -1
        C = [colour(n, st) for n, st in s.lst]; w, h = int((s.X+s.Z)*k)+20, int((s.X+s.Z)*k/2+s.Y*k*1.1)+20; im = Image.new('RGB', (w, h), (120, 160, 200)); d = ImageDraw.Draw(im); vis = lambda x, y, z: s.ok(x, y, z) and a[x, y, z] >= 0 and C[a[x, y, z]] is not None and C[a[x, y, z]][1]
        for x, y, z in np.argwhere(a >= 0):
            c = C[a[x, y, z]]
            if c is None or vis(x+1, y, z) and vis(x, y+1, z) and vis(x, y, z+1): continue
            col, _ = c; sx, sy = (x-z)*k+s.Z*k+10, (x+z)*k/2-y*k*1.1+s.Y*k*1.1+10; q = k*1.1; hh = q*.5 if 'slab' in s.lst[a[x, y, z]][0] else q
            thin = any(t in s.lst[a[x, y, z]][0] for t in ('fence', 'chain', 'rod', 'candle', 'lantern', 'torch', 'flower', 'poppy', 'fern')); r = k*(.4 if thin else 1); T = shade(col, 1.08); d.polygon([(sx, sy-hh+q-r/2-q), (sx+r, sy-hh+q-q), (sx, sy-hh+q+r/2-q), (sx-r, sy-hh+q-q)], fill=T); d.polygon([(sx-r, sy-hh), (sx, sy-hh+r/2), (sx, sy+r/2), (sx-r, sy)], fill=shade(col, .82)); d.polygon([(sx+r, sy-hh), (sx, sy-hh+r/2), (sx, sy+r/2), (sx+r, sy)], fill=shade(col, .64))
        im.save(path)
_tex = {}
_strip = lambda t: '\n'.join(l for l in t.split('\n') if not l.strip().startswith('//'))
_BJ = json.loads(_strip(open(SAMPLES+'/resource_pack/blocks.json').read())); _TT = json.loads(_strip(open(SAMPLES+'/resource_pack/textures/terrain_texture.json').read()))['texture_data']
def colour(n, st):
    """Approximate block colour: average of the vanilla texture when available."""
    if n == AIR: return None
    if n in _tex: return _tex[n]
    base = n; solid = not any(k in n for k in ('fence', 'wall', 'pane', 'bars', 'slab', 'stairs', 'lantern', 'chain', 'carpet', 'torch', 'rod', 'candle', 'door', 'web', 'glass', 'water', 'leaves'))
    for a, b in (('_stairs', ''), ('_slab', ''), ('_wall', ''), ('_fence', ''), ('_pane', '')): base = base.replace(a, b)
    H = dict(waystone='#8a9aff', quest_board='#a87a4a', boss_altar='#5a3a6a', mana_cluster='#6ad0ff', rune_lamp='#8af0ff', rune_floor='#5a6a9a', aether_brick='#eef0ff', void_brick='#2a1c40', water='#3a6ad8', lava='#ff7a1a', grass_block='#6a9a48', lantern='#ffd87a', soul_lantern='#7ae0f0', torch='#ffd87a', chest='#a87a3a', barrel='#8a6438', grass_path='#a8874e', oak_leaves='#4a8a30', spruce_leaves='#3a6040', birch_leaves='#7a9a48', dark_oak_leaves='#3a6a24', campfire='#ff9a4a', bell='#e8c040', end_rod='#fff4f0', short_grass='#6a9a48', fern='#5a8a48', wooden_door='#9a7440', web='#e0e0e0', vine='#4a7a30', hay_block='#c8a838', bed='#c03a3a', lectern='#a87a4a', skeleton_skull='#e0dcc8', flower_pot='#8a4a38', copper_lantern='#e8a060', candle='#f0e0c0', tall_grass='#6a9a48', iron_chain='#4a5060', soul_campfire='#5ae0f0', soul_torch='#7ae0f0', ladder='#9a7440', portal='#9a4ae0', packed_mud='#8e6b50', snow='#f4faff', moss_block='#5a7a30', cauldron='#4a4a4e', brewing_stand='#8a7a5a', enchanting_table='#6a2a34')
    c = H.get(n) or H.get(base)
    if not c:
        T = SAMPLES+'/resource_pack/'
        for b in (n, base, base+'s', base+'_planks', base+'_block'):
            q = _BJ.get(b, {}).get('textures')
            if q is None: continue
            q = q if isinstance(q, str) else q.get('side') or q.get('north') or q.get('up'); q = _TT.get(q, {}).get('textures'); q = q[0] if isinstance(q, list) else q; q = q.get('path') if isinstance(q, dict) else q
            for e in ('.png', '.tga'):
                if q and os.path.exists(T+q+e): v = np.asarray(Image.open(T+q+e).convert('RGBA'), float).reshape(-1, 4); v = v[v[:, 3] > 60]; c = tuple(int(i) for i in v[:, :3].mean(0)) if len(v) else None; break
            if c: break
    if not c: c = (200, 60, 200); MISS.add(n)
    c = hexc(c) if isinstance(c, str) else c; _tex[n] = (c, solid); return _tex[n]
MISS = set()

"""Sculpting kit for Bedrock geometry.
- geometry: bones + cubes, shaped alpha-cut planes (polygons), jointed humanoid builder
- texturing: every face is painted at D texels per unit from a light field that is quantised onto a hue-shifted
  cel ramp (cool shadows, warm lights), so surfaces read as hand-painted instead of noisy."""
import math, zlib
from functools import lru_cache
from common import *
D = 2                                             # texels per model unit
def M(kind, color, **k): return dict(kind=kind, color=hexc(color) if isinstance(color, str) else tuple(color), **k)
def lin(c): c = np.asarray(c, float)/255; return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.clip(np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)*255, 0, 255)
A1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
A2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
B1, B2 = np.linalg.inv(A1), np.linalg.inv(A2)
def oklab(c): return (np.cbrt(lin(c)@A1.T))@A2.T
def unlab(l): return srgb(((l@B2.T)**3)@B1.T)
def tone(rgb, v, step=.075, shift=.22):
    """rgb (...,3) base colour, v light field (1 = base). Shadows lean violet, lights lean yellow."""
    q = np.round(np.asarray(v, float)/step)*step; lab = oklab(rgb); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]; C = np.hypot(a, b); d = q-1
    L2 = np.clip(L*(1+d*.86), .04, .99); k = np.clip(C, .012, .09)*shift*np.clip(np.abs(d)*3, 0, 1.3)
    a2 = a+np.where(d < 0, .35*k, .05*k); b2 = b+np.where(d < 0, -1.*k, .9*k); sat = np.where(d < 0, 1+.24*np.clip(-d*2, 0, 1), 1-.35*np.clip(d, 0, .6))
    return unlab(np.stack([L2, a2*sat, b2*sat], -1))
def scallop(W, H, pw, ph, r, kind='u', k=1.):
    """Staggered overlapping tufts / scales / feathers -> light field offset."""
    yy, xx = np.mgrid[0:H, 0:W]; out = np.zeros((H, W)); o = int(r.integers(0, pw))
    if kind == 'v': xx = xx+(yy//ph)*2; yy = yy+r.integers(0, ph*2, W+H+pw*2)[(xx+o)//pw]
    row = yy//ph if kind != 'v' else 0*yy
    for sh in (0,):
        x = (xx+o+(row % 2)*(pw//2)) % pw; y = yy % ph; cx = (pw-1)/2; dx = np.abs(x-cx)/(pw/2)
        edge = ph-1-(dx*ph*.75 if kind == 'v' else dx**2.4*ph*.7); out += np.where(y > edge, -.15, np.where(y > edge-1.01, .1, .02*(ph-y)/ph))
        cid = ((xx+o+(row % 2)*(pw//2))//pw*7+(yy//ph)*13) % 11; out += (cid/11-.5)*.09
    return out*k
def voro(W, H, cell, r):
    n = max(2, int(W*H/(cell*cell))); p = np.c_[r.random(n)*W, r.random(n)*H]; yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx[..., None]+.5-p[:, 0], (yy[..., None]+.5-p[:, 1])); s = np.sort(d, -1); return d.argmin(-1), s[..., 1]-s[..., 0], n
FL = {'up': 1.13, 'down': .70, 'north': 1., 'south': .93, 'east': .91, 'west': .91}
def paint(m, w, h, face, seed, canon=None):
    """w,h in units. canon -> alpha-cut plane image."""
    r = np.random.default_rng(seed); d = m.get('d', D); W, H = max(1, math.ceil(w*d-.01)), max(1, math.ceil(h*d-.01)); k = m['kind']; side = face not in ('up', 'down')
    yy, xx = np.mgrid[0:H, 0:W]; u, t = (xx+.5)/W, (yy+.5)/H; n = noise(max(W, 6), max(H, 6), 6, r, 2)[:H, :W]-.5; fine = r.random((H, W))-.5
    base = np.broadcast_to(np.array(m['color'], float), (H, W, 3)).copy(); a = np.full((H, W), 255.); v = np.ones((H, W)); bev = 0
    if m.get('grad') and side: g = np.array(hexc(m['grad']), float); gt = np.clip((t-m.get('grad0', .35))/(1-m.get('grad0', .35)), 0, 1)[..., None]; gt = np.round(gt*5)/5; base = base*(1-gt)+g*gt
    if side: v += (.05-.11*t) if k == 'skin' else (.09-.20*t)
    if k in ('skin', 'plain'): v += .10*n+(0 if k == 'plain' else .03*(fine > .42))
    elif k == 'fur': v += scallop(W, H, m.get('pw', 5), m.get('ph', 5), r, 'v', m.get('tuft', .58))+.10*n
    elif k == 'hair': cl = np.repeat(r.random(W//2+2), 2)[(xx+(yy//5)) % (W+1)]; v += .26*(cl-.5); zz = np.round(H*.3+1.2*np.abs(((xx % 6)-3))); v += np.where((yy >= zz-1) & (yy <= zz) & side & (H > 7), .24, 0)
    elif k == 'feather': v += scallop(W, H, 4, 7, r)+.03*n
    elif k == 'scale': v += scallop(W, H, m.get('pw', 4), m.get('ph', 4), r)*1.1+.06*n
    elif k == 'metal': v += .17*np.exp(-(((xx+yy*.8+r.integers(0, 9)) % max(14, W*.9)-6)/2.6)**2)-.03+.06*n; bev = .24
    elif k == 'cloth': f = max(1, round(W/6)); v += .10*np.sin(u*f*6.283+r.random()*6+t*1.2)*(.5+.6*t)+.04*n
    elif k == 'leather': v += .12*n+.04*(fine > .3); bev = .10
    elif k == 'bone': v += .10*n-.16*((fine > .47)); base = base*(1-.18*t[..., None])+np.array([150, 112, 62])*.18*t[..., None] if side else base; bev = .06
    elif k == 'wood': cl = r.random(W+3); v += .22*(cl[(xx+(np.sin(yy/5+r.random()*6)*.8).astype(int)) % (W+3)]-.5)-.12*((xx % 5 == 2) & (fine > -.3)); bev = .05
    elif k == 'stone': c, e, q = voro(W, H, 7, r); v += (r.random(q)[c]-.5)*.18-.20*(e < .9)+.08*n; bev = .1
    elif k == 'crystal': c, e, q = voro(W, H, 6, r); v += (r.random(q)[c]-.35)*.5+.2*(e < .8); bev = .12
    elif k == 'slime': v += .16-.12*t+.10*(n > .12); a[:] = m.get('alpha', 185); bev = .16
    elif k == 'membrane': v += .06*n-.10*np.cos(u*3.14)*(.5)+.05*np.sin((u*9+t*3)*2)
    v = v*FL[face]
    if canon is None and H > 2 and W > 2:
        if side: v[0] += .07+bev; v[-1] -= .09+bev*.7
        v[:, 0] -= .05 if bev < .1 else -.1; v[:, -1] -= .05+bev*.5
    if m.get('ao') and side: q = min(H, int(m.get('aoh', 1.5)*d)); v[:q] -= np.linspace(.26, .04, q)[:, None]
    if m.get('rivet') and W >= 6 and H >= 6 and side:
        for ry, rx in ((1, 1), (1, W-2), (H-2, 1), (H-2, W-2)): v[ry, rx] = 1.4; v[min(H-1, ry+1), rx] = .62
    col = lambda c: np.array(hexc(c) if isinstance(c, str) else c, float)
    if m.get('frame') and side and W > 4 and H > 4: f = col(m['frame']); q = np.zeros((H, W), bool); q[0] = q[-1] = True; q[:, 0] = q[:, -1] = True; base[q] = f; v[q] = 1.06-.22*t[q]; v[1, 1:-1] -= .16; v[1:-1, 1] -= .1
    if m.get('trim') is not None and side and H > 4: tw = min(H-1, int(max(1, m.get('trimw', 1)*d))); base[-tw:] = col(m['trim']); v[-tw:] = 1.05-.1*n[-tw:]; v[-tw] += .14; v[-1] -= .14; (v.__setitem__((slice(-tw-1, -tw), slice(None)), v[-tw-1:-tw]-.16) if H > tw+1 else None)
    if m.get('top') and side: q = int(max(1, m.get('topw', 1)*d)); base[:q] = col(m['top']); v[:q] = 1.1-.08*t[:q]
    if m.get('stripe') and side: s = (yy+(np.abs(xx-W/2)*.5).astype(int)) % 8 < 2; base[s] = col(m['stripe'])
    if m.get('spots'): c, e, q = voro(W, H, 5, r); s = (e > 1.6) & (r.random(q)[c] > .5); base[s] = col(m['spots'])
    if m.get('moss'): s = (n+.32*(1-t)*(1 if side else 1.4) > .22); base[s] = col(m['moss']); v[s] += .06
    if m.get('glow'): v = 1.05+.35*np.exp(-(((u-.5)/.35)**2+((t-.5)/.4)**2))-.1
    rgb = tone(base, v)
    if m.get('glow'): a[:] = 10
    def put(y0, x0, y1, x1, c, g=False):
        y0, x0 = max(0, y0), max(0, x0)
        if c is None: a[y0:y1, x0:x1] = 0
        else: rgb[y0:y1, x0:x1] = np.maximum(1, col(c)); a[y0:y1, x0:x1] = 10 if g else 255
    hit = lambda f: f == face or (f == 'sides' and side) or f == 'all'
    for e in m.get('deco', []):                       # (face, x, y, w, h, colour, glow?) in units
        if hit(e[0]):
            x, y, dw, dh = e[1:5]; x = x+w if x < 0 else x; y = y+h if y < 0 else y; put(round(y*d), round(x*d), round((y+dh)*d), round((x+dw)*d), e[5], len(e) > 6 and e[6])
    for e in m.get('px', []):                         # (face, x|'c', y, rows, palette) in texels; palette char -> colour or (colour, glow)
        if hit(e[0]):
            rows = e[3]; x0 = (W-len(rows[0]))//2 if e[1] == 'c' else (e[1]+W if e[1] < 0 else e[1]); y0 = e[2]+H if e[2] < 0 else e[2]
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch in '. ' or not (0 <= y0+j < H and 0 <= x0+i < W): continue
                    c = e[4][ch]
                    if isinstance(c, (int, float)): rgb[y0+j, x0+i] = tone(rgb[y0+j, x0+i], np.array(float(c)))
                    else: g = isinstance(c, tuple) and len(c) == 2 and isinstance(c[0], str); put(y0+j, x0+i, y0+j+1, x0+i+1, c[0] if g else c, g)
    if canon is not None:
        im = Image.new('L', (W*4, H*4)); dr = ImageDraw.Draw(im); [dr.polygon([(px*W*4, py*H*4) for px, py in poly], fill=255) for poly in canon['polys']]
        mask = np.asarray(im.resize((W, H), Image.BOX)) > 110; er = mask & np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1); rim = mask & ~er
        if not m.get('glow'): rgb[rim] = tone(col(canon['rim']) if canon.get('rim') else rgb[rim], np.full(int(rim.sum()), 1. if canon.get('rim') else .72))
        for (x0, y0, x1, y1, c, wd) in canon.get('lines', []):
            li = Image.new('L', (W, H)); ImageDraw.Draw(li).line([(x0*W, y0*H), (x1*W, y1*H)], fill=255, width=wd); s = (np.asarray(li) > 0) & mask
            if isinstance(c, (int, float)): rgb[s] = tone(rgb[s], np.full(int(s.sum()), float(c)))
            else: rgb[s] = tone(np.broadcast_to(col(c), (int(s.sum()), 3)), np.full(int(s.sum()), 1.)); a[s] = 10 if canon.get('lglow') else a[s]
        a = np.where(mask, a, 0); rgb = np.where(mask[..., None], np.maximum(rgb, 1), 0)
    return np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8)

# ---- alpha-cut outlines (u: 0 = root/front/-X, v: 0 = top) -----------------------------------------
def lerpf(P, x):
    for (a, b), (c, e) in zip(P, P[1:]):
        if x <= c: return b+(e-b)*(x-a)/max(1e-6, c-a)
    return P[-1][1]
def bat(fingers, rim=None, bone=None, top=((0, .06), (1, .0)), sag=.16, glow=False):
    """fingers: end points (u,v) from root outwards; membrane scallops between them."""
    P = [(u, v) for u, v in top]; F = list(reversed(fingers)); out = P+[F[0]]
    for (a, b), (c, e) in zip(F, F[1:]): mx, my = (a+c)/2, (b+e)/2; out += [((a+mx)/2, (b+my)/2-sag*.75), (mx, my-sag), ((c+mx)/2, (e+my)/2-sag*.75), (c, e)]
    wr = (0, .02); return dict(polys=[out], rim=rim, lines=[(wr[0], wr[1], u, v, bone if bone else .74, 2) for u, v in fingers]+([(0, .03, 1, .03, bone, 2)] if bone else []), lglow=glow)
def featherwing(prof, n, rim=None, w=1.35, layers=((1., 0), (.58, 1))):
    """Row(s) of rounded primaries under a covert band. prof = lower edge (u,v)."""
    polys, lines = [[(0, 0), (1, 0), (1, .16), (0, .3)]], []
    for f, o in layers:
        for i in range(n): c = (i+.5+o*.5)/n; b = lerpf(prof, min(1, c))*f; hw = w/n/2; polys.append([(c-hw, 0), (c+hw, 0), (c+hw, b*.86), (c+hw*.55, b*.97), (c, b), (c-hw*.6, b*.95), (c-hw, b*.82)]); lines.append((c+hw*.72, b*.1, c+hw*.72, b*.92, .80, 1)); lines.append((c-hw*.1, b*.6, c-hw*.1, b*.96, 1.12, 1))
    return dict(polys=polys, lines=lines, rim=rim)
def fringe(n, seed=1, lo=.55, solid=.35, rim=None, lean=0.):
    """Pointed hanging locks / torn hem."""
    r = np.random.default_rng(seed); P = [(0, 0), (1, 0)]; xs = np.linspace(1, 0, n+1)
    for a, b in zip(xs, xs[1:]): tip = lo+(1-lo)*r.random(); P += [(a, solid), ((a+b)/2+lean/n, tip)]
    return dict(polys=[P+[(0, solid)]], rim=rim)
def spikes(n, seed=1, lo=.45, base=.3, lean=.5, prof=None):
    """Upright spines (dorsal fins, manes, flames); u=0 is the front."""
    r = np.random.default_rng(seed); P = [(0, 1)]
    for i in range(n): a, b = i/n, (i+1)/n; hgt = (lerpf(prof, (a+b)/2) if prof else 1)*(lo+(1-lo)*r.random()); P += [(a, 1-base*.6), (min(1, a+(b-a)*(.5+lean)), 1-hgt), (b, 1-base*.6)]
    return dict(polys=[P+[(1, 1)]])
def poly(*p, rim=None, lines=()): return dict(polys=[list(p)], rim=rim, lines=list(lines))
def flipu(c): f = lambda P: [(1-u, v) for u, v in P]; return dict(c, polys=[f(P) for P in c['polys']], lines=[(1-a, b, 1-e, g, cc, w) for a, b, e, g, cc, w in c.get('lines', [])])
FC = lambda sz: {'north': (sz[0], sz[1]), 'south': (sz[0], sz[1]), 'east': (sz[2], sz[1]), 'west': (sz[2], sz[1]), 'up': (sz[0], sz[2]), 'down': (sz[0], sz[2])}

class Model:
    def __init__(s, name): s.name, s.bones = name, {}; s.vis = (3, 3)
    def bone(s, name, pivot=(0, 0, 0), parent=None, rot=None, **k): s.bones.setdefault(name, dict(name=name, parent=parent, pivot=[round(float(x), 3) for x in pivot], rot=[round(float(x), 2) for x in rot] if rot is not None and any(rot) else None, cubes=[], **k)); return s
    def cube(s, bone, origin, size, mat, inflate=0, rot=None, pivot=None, mirror=False, cut=None, skip=()):
        s.bones[bone]['cubes'].append(dict(origin=[round(float(x), 3) for x in origin], size=[round(float(x), 3) for x in size], mat=mat, inflate=inflate, rot=[round(float(x), 2) for x in rot] if rot is not None and any(rot) else None, pivot=[round(float(x), 3) for x in pivot] if pivot is not None else None, cut=cut, skip=skip)); return s
    def cc(s, bone, c, size, mat, **k): return s.cube(bone, (c[0]-size[0]/2, c[1], c[2]-size[2]/2), size, mat, **k)     # centre x,z ; base y
    def ct(s, bone, c, size, mat, **k): return s.cube(bone, (c[0]-size[0]/2, c[1]-size[1], c[2]-size[2]/2), size, mat, **k)     # centre x,z ; top y
    def mid(s, bone, c, size, mat, **k): return s.cube(bone, [c[i]-size[i]/2 for i in range(3)], size, mat, **k)             # true centre
    def both(s, bone, origin, size, mat, rot=None, pivot=None, cut=None, **k):   # mirrored pair across x=0; authored for the +X side
        s.cube(bone, origin, size, mat, rot=rot, pivot=pivot, cut=cut, **k); o = (-origin[0]-size[0], origin[1], origin[2]); p = pivot if pivot is not None else [origin[i]+size[i]/2 for i in range(3)]
        s.cube(bone, o, size, mat, rot=[rot[0], -rot[1], -rot[2]] if rot else None, pivot=[-p[0], p[1], p[2]] if rot else None, cut=flipu(cut) if cut and size[0] > 0 else cut, **k); return s
    def ncubes(s): return sum(len(b['cubes']) for b in s.bones.values())
    def build(s):
        want = {}
        for b in s.bones.values():
            for c in b['cubes']:
                key = json.dumps([c['size'], c['mat'], c['cut']], sort_keys=True, default=str); c['key'] = key; sz = c['size']; thin = [i for i in range(3) if sz[i] <= .01]
                if c['cut'] and not thin: raise ValueError(s.name+': cut needs a plane')
                if thin: c['ax'] = thin[0]; f = {0: 'west', 1: 'up', 2: 'north'}[thin[0]]; w, h = FC(sz)[f]; want.setdefault(key, {}).setdefault('p', (c['mat'], w, h, f, c['cut'])) if key not in want else None
                elif key not in want: want[key] = {f: (c['mat'], w, h, f, None) for f, (w, h) in FC(sz).items()}
                if not thin: [want[key].setdefault(f, (c['mat'], w, h, f, None)) for f, (w, h) in FC(sz).items()]
        ims = {(k, f): np.pad(paint(a[0], a[1], a[2], a[3], zlib.crc32((s.name+k+f).encode()), a[4]), ((1, 1), (1, 1), (0, 0)), mode='edge') for k, d in want.items() for f, a in d.items()}
        items = sorted(((im.shape[0], im.shape[1], k, f, im) for (k, f), im in ims.items()), key=lambda t: (-t[0], -t[1])); area = sum(h*w for h, w, *_ in items); size = 32
        while True:
            for tw, th in ((size, size), (size*2, size)):
                x = y = sh = 0; pos = {}; ok = area < tw*th
                for h, w, k, f, im in items:
                    if not ok: break
                    if x+w > tw: x = 0; y += sh; sh = 0
                    if y+h > th or w > tw: ok = False; break
                    pos[k, f] = (x+1, y+1); x += w; sh = max(sh, h)
                if ok: break
            if ok: break
            size *= 2
        tex = np.zeros((th, tw, 4), np.uint8)
        for h, w, k, f, im in items: X, Y = pos[k, f]; tex[Y-1:Y-1+h, X-1:X-1+w] = im
        out = []
        for b in s.bones.values():
            o = {'name': b['name'], 'pivot': b['pivot']}
            if b['parent']: o['parent'] = b['parent']
            if b['rot']: o['rotation'] = b['rot']
            for x in ('binding', 'locators'):
                if b.get(x): o[x] = b[x]
            if b['cubes']:
                o['cubes'] = []
                for c in b['cubes']:
                    d = c['mat'].get('d', D); q = {'origin': c['origin'], 'size': c['size']}; R = lambda w: round(w*d, 3)
                    if 'ax' in c:   # both faces show the same texels, so either culling mode looks identical
                        p = pos[c['key'], 'p']; w, h = FC(c['size'])[{0: 'west', 1: 'up', 2: 'north'}[c['ax']]]; n, m = {'uv': list(p), 'uv_size': [R(w), R(h)]}, {'uv': [p[0]+R(w), p[1]], 'uv_size': [-R(w), R(h)]}
                        q['uv'] = {0: {'west': n, 'east': m}, 2: {'north': n, 'south': m}, 1: {'up': n, 'down': {'uv': [p[0], p[1]+R(h)], 'uv_size': [R(w), -R(h)]}}}[c['ax']]
                    else: q['uv'] = {f: {'uv': list(pos[c['key'], f]), 'uv_size': [R(w), R(h)]} for f, (w, h) in FC(c['size']).items() if f not in c['skip']}
                    if c['inflate']: q['inflate'] = c['inflate']
                    if c['rot']: q['rotation'] = c['rot']; q['pivot'] = c['pivot'] or [round(c['origin'][i]+c['size'][i]/2, 3) for i in range(3)]
                    o['cubes'].append(q)
            out.append(o)
        geo = {'description': {'identifier': f'geometry.isekai.{s.name}', 'texture_width': tw, 'texture_height': th, 'visible_bounds_width': s.vis[0], 'visible_bounds_height': s.vis[1], 'visible_bounds_offset': [0, s.vis[1]/2, 0]}, 'bones': out}
        return geo, Image.fromarray(tex, 'RGBA')
    def write(s, folder='entity', tex=None):
        g, t = s.build(); wj(f'{RP}/models/entity/isk_{s.name}.geo.json', {'format_version': '1.16.0', 'minecraft:geometry': [g]}); save(t, f'{RP}/textures/entity/isekai/{tex or s.name}.png'); return g

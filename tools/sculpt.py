"""Reusable anatomy, hair, armour, cloth and weapon sculpting on top of modelkit."""
from modelkit import *
S_, F_, C_, T_, B_, W_, L_, K_, H_ = 'skin', 'fur', 'cloth', 'metal', 'bone', 'wood', 'leather', 'crystal', 'hair'
STEEL, IRON, DARK, GOLD = M(T_, '#a9b6c6'), M(T_, '#7f8792'), M(T_, '#3d4252'), M(T_, '#dca63a')
WOOD, LEATH, BONE, STRAP = M(W_, '#74502f'), M(L_, '#7a4f2e'), M(B_, '#e6dcc2'), M(L_, '#4a3120')
def rotm(r):
    x, y, z = [math.radians(a) for a in (r if r is not None else (0, 0, 0))]; cx, sx, cy, sy, cz, sz = math.cos(-x), math.sin(-x), math.cos(y), math.sin(y), math.cos(-z), math.sin(-z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def horn(m, bone, base, rot, segs, mat, curl=(0, 0, 0), both=True, tip=None, ov=.35):
    """Curved tapering chain (horns, tusks, claws, hair spikes, branches). segs = [(w, d, length)...]; authored for +X side."""
    p = np.array(base, float); r = np.array(rot, float)
    for i, (w, d, l) in enumerate(segs):
        o = (p[0]-w/2, p[1]-(ov if i else 0), p[2]-d/2); mm = tip if tip and i == len(segs)-1 else mat
        (m.both if both else m.cube)(bone, o, (w, l+(ov if i else 0), d), mm, rot=list(r), pivot=list(p)); p = p+rotm(r)@np.array([0, l, 0]); r = r+np.array(curl, float)
    return p
def mt(k, **o): return dict(k, **o)
# ---- humanoid ------------------------------------------------------------------------------------
def hum(name, skin, hip=12, hips=(7.2, 2.6, 4.2), waist=(6.4, 3.8, 3.7), chest=(8, 6.6, 4.6), head=(8, 8, 8), neck=(3.4, .8, 3.4), arm=(3.2, 11, 3.4), leg=(3.6, 3.8), hunch=0, headz=0, headm=None, stance=3, out=7, bend=20, knee=9, mats=None, toe=1.2, foot=2.6, hand=True, splay=5, vis=(3, 3), armz=0, bare=False):
    m = Model(name); m.vis = vis; g = lambda k, d=None: (mats or {}).get(k, d or skin); y0 = hip-1; y1 = y0+hips[1]; y2 = y1+waist[1]; y3 = y2+chest[1]
    m.bone('root'); m.bone('waist', (0, hip, 0), 'root'); m.cc('waist', (0, y0, 0), hips, g('hips')); m.bone('body', (0, y1, 0), 'waist', rot=[hunch, 0, 0])
    m.cc('body', (0, y1-.3, 0), (waist[0], waist[1]+.6, waist[2]), g('waist')); m.cc('body', (0, y2, 0), chest, g('chest'))
    if neck: m.cc('body', (0, y3-.4, headz*.5), (neck[0], neck[1]+1, neck[2]), mt(skin, ao=1))
    hy = y3+(neck[1] if neck else 0)-(.2); m.bone('head', (0, hy, headz), 'body', rot=[-hunch*.9, 0, 0]); 
    if head: m.cc('head', (0, hy, headz), head, headm or skin)
    ax = chest[0]/2+arm[0]/2-.35; ay = y3-1.4; ul = arm[1]*.48; fl = arm[1]*.52
    for sg, n in ((-1, 'right'), (1, 'left')):
        m.bone(n+'Arm', (sg*(ax-.3), ay, armz), 'body', rot=[hunch*-.5+3, 0, -sg*out]); m.ct(n+'Arm', (sg*ax, y3-.2, armz), (arm[0], ul+1, arm[2]), g('uarm'))
        ey = y3-.2-ul; m.bone(n+'Forearm', (sg*ax, ey, armz), n+'Arm', rot=[-bend, 0, sg*2]); hh = 1.9 if hand else 0; m.ct(n+'Forearm', (sg*ax, ey+.4, armz), (arm[0]*.94, fl-hh+.6, arm[2]*.94), g('farm'))
        by = ey-fl+hh
        if hand: h = g('hand'); m.ct(n+'Forearm', (sg*ax, by+.3, armz-.1), (arm[0]*.82, 1.7, arm[2]*.9), h); m.ct(n+'Forearm', (sg*ax, by-1.1, armz-.35), (arm[0]*.8, 1.3, arm[2]*.62), h, rot=[-24, 0, 0], pivot=(sg*ax, by-1.1, armz)); m.mid(n+'Forearm', (sg*(ax-arm[0]*.42), by-.7, armz-arm[2]*.42), (.9, 1.6, 1), h, rot=[-18, 0, sg*-16])
        m.bone(n+'Item', (sg*ax, by-.9, armz-.4), n+'Forearm')
    lx = max(leg[0]/2+.12, hips[0]/2-leg[0]/2+.05); tl = hip*.48; sl = hip-tl
    for sg, n in ((-1, 'right'), (1, 'left')):
        m.bone(n+'Leg', (sg*lx, hip, 0), 'root', rot=[-knee*.5, -sg*splay, -sg*stance]); m.ct(n+'Leg', (sg*lx, hip+.2, 0), (leg[0], tl+.6, leg[1]), g('thigh')); ky = hip-tl
        m.bone(n+'Shin', (sg*lx, ky, 0), n+'Leg', rot=[knee, 0, sg*stance*.6]); m.ct(n+'Shin', (sg*lx, ky+.3, .1), (leg[0]*.9, sl-foot+.5, leg[1]*.9), g('shin'))
        if foot: b = g('boot', g('shin')); m.bone(n+'Foot', (sg*lx, foot*.6, .1), n+'Shin', rot=[-knee*.5, 0, sg*stance*.4]); m.cc(n+'Foot', (sg*lx, 0, .1-toe/2), (leg[0]*.98, foot, leg[1]*.98+toe), b); 
        if foot and toe and bare: [m.cc(n+'Foot', (sg*lx+k*leg[0]*.31, 0, .1-toe-leg[1]*.5), (leg[0]*.27, foot*.5, 1.1), g('claw', b)) for k in (-1, 0, 1)]
    m.__dict__.update(hip=hip, by=y1, wy=y1, cy=y2, sh=y3, hy=hy, hz=headz, H=head, C=chest, W=waist, P=hips, A=arm, L=leg, ax=ax, ay=ay, ey=y3-.2-ul, wr=y3-.2-ul-fl+(1.9 if hand else 0), lx=lx, ky=hip-tl, az=armz, foot=foot, hand=(-ax, (y3-.2-ul-fl+1.9)-.9 if hand else y3-arm[1], armz-.4)); m.top = hy+(head[1] if head else 0); return m
SG = ((-1, 'right'), (1, 'left'))
# ---- faces: 16x16 texel front for an 8x8 head ------------------------------------------------------
def aface(skin, iris='#3a7ad8', hair='#4a3020', mood='calm', lash='#2a1a1c', blush=True, sk=None, glow=False, scar=False, lip='#b0605a', fem=False, old=False):
    lt = '#%02x%02x%02x' % shade(mix(hexc(iris), (255, 255, 255), .45), 1); dk = '#%02x%02x%02x' % shade(hexc(iris), .52); hb = '#%02x%02x%02x' % shade(hexc(hair), .62)
    P = {'K': lash, 'W': '#f7f4f4', 'w': '#cfd2e2', 'D': (dk, True) if glow else dk, 'I': (iris, True) if glow else iris, 'L': (lt, True) if glow else lt, 'H': '#ffffff', 'B': hb, 'b': '#ec9a8c', 'M': lip, 's': .91, 'S': .84}
    R = {'calm': ['KKKK', 'WDHD', 'WIDI', 'WLLL', '.ss.'], 'keen': ['KKK.', 'WKKK', 'WDHI', 'wLLK', '.ss.'], 'kind': ['.KKK', 'KDHD', 'WIII', 'WLLL', '.ss.'], 'stern': ['KKK.', 'wKKK', 'wDHI', '.sss', '....'], 'closed': ['....', '....', 'K..K', '.KK.', '....']}[mood]
    if fem: R = [('K'+R[0][1:])]+['K'+R[1][1:]]+R[2:]
    mir = lambda Q: [q[::-1].replace('HD', 'DH') if 'HD' in q[::-1] else q[::-1] for q in Q]
    ey = 7; brow = {'calm': ['BBB.'], 'keen': ['BBB.', '..BB'], 'kind': ['.BB.'], 'stern': ['BBB.', '..BB'], 'closed': ['.BB.']}[mood]
    px = [('north', 2, ey, R, P), ('north', 10, ey, mir(R), P), ('north', 2, ey-2-(len(brow) > 1)*0, brow, P), ('north', 10, ey-2, [b[::-1] for b in brow], P), ('north', 7, 11, ['sS'], P)]
    px += [('north', 'c', 13, {'calm': ['MMMM'], 'keen': ['.MMM'], 'kind': ['M..M', '.MM.'], 'stern': ['MMMM'], 'closed': ['.MM.']}[mood], P)]
    if blush: px += [('north', 1, 12, ['bb'], P), ('north', 13, 12, ['bb'], P)]
    if scar: px += [('north', 11, 5, ['r..', 'r..', '.r.', '.r.', '.r.', '..r', '..r'], {'r': '#b5564a'})]
    if old: px += [('north', 1, 12, ['s.', '.s'], P), ('north', 13, 12, ['.s', 's.'], P)]
    px += [('north', 0, 14, ['s'*16, 'S'*16], P)]
    return dict(M(S_, skin), px=px)
def hair(m, col, style='short', acc=None, bangs=5, seed=3, part=0):
    h = M(H_, col); T, B, z = m.top, m.hy, m.hz; w = m.H[0]; o = w/2+.4
    m.cube('head', (-o, T-1.7, z-w/2-.35), (2*o, 2.4, w+.8), h); m.cube('head', (-o+.8, T+.5, z-w/2+.8), (2*o-1.6, .7, w-1.6), h); m.cube('head', (-o, B+1.2, z+.4), (2*o, T-B-2.6, w/2+.1), h)
    m.both('head', (w/2-.3, B+3.2, z-w/2+1.1), (.75, T-B-4.6, 3.2), h)
    m.cube('head', (-o, T-5.2, z-w/2-.5), (2*o, 4.2, 0), h, cut=fringe(bangs, seed, .62, .42, lean=part)); m.cube('head', (-o-.1, T-4.3, z-w/2-.85), (2*o+.2, 3.6, 0), h, cut=fringe(max(3, bangs-1), seed+4, .55, .4, lean=part)); m.cube('head', (-o, T-1.2, z-w/2-.9), (2*o, 1.7, 1.2), h)
    lock = lambda x, ln, wd=1.3: (m.both('head', (x, T-2.2-ln, z-w/2-.55), (wd, ln, 1.2), h), m.both('head', (x+.25, T-3.4-ln, z-w/2-.4), (wd-.5, 1.4, .8), h))
    if style in ('long', 'pony', 'twin', 'bob', 'braid'): lock(w/2-.75, 6.4 if style != 'bob' else 5.4)
    else: lock(w/2-.75, 3)
    if style in ('long',):
        m.bone('hair', (0, B+4, z+3.6), 'head', rot=[6, 0, 0]); m.cube('hair', (-o+.1, B-6.5, z+2.8), (2*o-.2, 9.5, 1.9), h); m.cube('hair', (-o+.9, B-9, z+3.1), (2*o-1.8, 3, 1.3), h); m.cube('hair', (-o-.2, B-11, z+4.8), (2*o+.4, 13, 0), h, cut=fringe(6, seed, .7, .72)); m.both('hair', (o-1.6, B-5, z+1.4), (1.7, 8, 1.8), h, rot=[0, 0, 5])
    if style == 'bob': m.cube('head', (-o-.3, B-.6, z-.6), (2*o+.6, 3.2, 5.4), h); m.both('head', (o-.5, B-.4, z-3), (.9, 4.6, 3), h)
    if style == 'pony':
        m.mid('head', (0, B+6.4, z+w/2+.9), (2.6, 2.4, 1.8), acc or M(C_, '#c83a4a')); m.bone('hair', (0, B+6.4, z+w/2+1.4), 'head', rot=[16, 0, 0]); m.cube('hair', (-1.7, B+1.4, z+w/2+.9), (3.4, 5.4, 2.6), h); m.cube('hair', (-1.35, B-3.6, z+w/2+1.2), (2.7, 5.4, 2), h); m.cube('hair', (-.8, B-6.4, z+w/2+1.5), (1.6, 3, 1.3), h)
    if style == 'twin':
        for s in (-1, 1): m.mid('head', (s*(o+.5), B+6.3, z+1.4), (1.4, 2, 2), acc or M(C_, '#c83a4a')); b = 'hair' if s > 0 else 'hair2'; m.bone(b, (s*(o+.9), B+6.3, z+1.4), 'head', rot=[4, 0, -s*12]); m.cc(b, (s*(o+1.5), B, z+1.4), (2.4, 6.6, 2.6), h); m.cc(b, (s*(o+1.5), B-5, z+1.4), (1.9, 5.4, 2), h); m.cc(b, (s*(o+1.5), B-7.4, z+1.4), (1, 2.8, 1.1), h)
    if style == 'braid': m.bone('hair', (0, B+2, z+4), 'head', rot=[5, 0, 0]); [m.cc('hair', (0, B-.6-i*2.5, z+4.6), (2.9-i*.25, 2.3, 2.1-i*.15), h, rot=[0, 0, (-1)**i*9]) for i in range(5)]; m.cc('hair', (0, B-13.4, z+4.6), (1.3, 2.2, 1), acc or M(C_, '#c83a4a'))
    if style == 'spiky':
        for x, y, zz, rx, rz, s in ((0, T+.4, -2.6, 24, 0, 1), (2.2, T, -2.4, 18, 28, .95), (-2.4, T+.1, -2, 20, -30, 1), (1, T+.6, .6, -14, 12, 1.1), (-1.6, T+.4, 1, -20, -18, 1.1), (3.6, T-1.4, 1, -14, 58, 1), (-3.6, T-1.4, 1, -14, -58, 1), (0, T-1, 3.6, -62, 0, 1.1), (2.6, T-2.6, 3.4, -74, 24, 1), (-2.6, T-2.6, 3.4, -74, -24, 1), (0, T-4.4, 3.8, -98, 0, .9)): horn(m, 'head', (x, y, z+zz), (rx, 0, rz), [(3*s, 2.6*s, 1.8*s), (1.9*s, 1.7*s, 1.5*s), (.9*s, .8*s, 1.2*s)], h, curl=(6, 0, 0), both=False)
    if style == 'slick': m.cube('head', (-o+.3, B+.2, z+3.2), (2*o-.6, 4, 1.6), h); horn(m, 'head', (0, T-.6, z-3.6), (-58, 0, 0), [(4.6, 1.5, 3), (3.2, 1.2, 2)], h, curl=(-16, 0, 0), both=False)
    if style == 'short': horn(m, 'head', (.6, T+.6, z+.4), (-30, 0, 14), [(1.2, 1, 1.3), (.7, .6, 1.1)], h, curl=(-26, 0, 8), both=False); m.cube('head', (-o+.2, B-.2, z+w/2-.3), (2*o-.4, 2.6, 0), h, cut=fringe(5, seed+9, .6, .3))
    return h
def mane(m, mat, k=1., tip=None, bone='head'):
    """Layered swept-back locks around the head instead of one solid block."""
    T, B, z = m.top, m.hy, m.hz; W = m.H[0]/2; m.cube(bone, (-W-.5, B+.6, z-.6), (2*W+1, T-B+.6, W+1.2), mat)
    for x, y, zz, rx, rz, s in ((0, T-.2, -3, 8, 0, 1), (2.4, T-.4, -2.4, 0, 26, 1), (-2.4, T-.4, -2.4, 0, -26, 1), (1.4, T, .8, -30, 12, 1.15), (-1.4, T, .8, -30, -12, 1.15), (4, T-2, -1, -14, 66, 1), (-4, T-2, -1, -14, -66, 1), (4.2, T-5, -1, -20, 96, 1), (-4.2, T-5, -1, -20, -96, 1), (3.6, B+1, .6, -40, 132, 1), (-3.6, B+1, .6, -40, -132, 1), (0, T-2, 4, -78, 0, 1.25), (2.6, T-4, 4, -88, 28, 1.15), (-2.6, T-4, 4, -88, -28, 1.15), (0, B+2, 4, -120, 0, 1.25), (2.6, B+.6, 3.6, -136, 22, 1.1), (-2.6, B+.6, 3.6, -136, -22, 1.1)):
        q = s*k; horn(m, bone, (x*W/4, y, z+zz), (rx, 0, rz), [(3.2*q, 2.8*q, 1.6*q), (2.3*q, 2*q, 1.6*q), (1.2*q, 1.1*q, 1.4*q)], mat, curl=(-8, 0, 0), both=False, tip=tip)
def beard(m, col, ln=4, wide=6.4, must=True):
    h = M(H_, col); z = m.hz-m.H[2]/2; m.cube('head', (-wide/2, m.hy-.6, z-.9), (wide, 2.7, 1.6), h); m.cube('head', (-wide/2, m.hy-1-ln, z-1), (wide, ln+1, 0), h, cut=fringe(4, 2, .7, .45)); m.cube('head', (-wide*.32, m.hy-ln*.7, z-.8), (wide*.64, ln*.8, 1.2), h)
    if must: m.both('head', (.1, m.hy+1.9, z-1.15), (2.8, .95, .8), h, rot=[0, 0, 12], pivot=[0, m.hy+2.3, z])
def ears(m, mat, ln=4, h=2.4, y=None, back=22, up=16, inner=None):
    y = y or m.hy+m.H[1]*.45; w = m.H[0]/2; mm = mt(mat, **({'px': [('north', 1, 1, ['i'*int(ln*D-3)]*int(max(1, h*D-3)), {'i': inner})]} if inner else {}))
    m.both('head', (w-.4, y-h/2, m.hz-.4), (ln+.4, h*1.9, 0), mm, cut=poly((0, .28), (.45, .06), (1, 0), (.62, .55), (.25, .9), (0, .95)), rot=[0, -back, up*.4], pivot=[w, y, m.hz]); m.both('head', (w-.3, y-h*.32, m.hz-.35), (ln*.42, h*.95, .8), mat, rot=[0, -back, up], pivot=[w, y, m.hz])
def catears(m, mat, inner='#e8a8a0', h=3.4, w=2.8, x=2.6, tilt=14):
    m.both('head', (x-w/2, m.top-.4, m.hz-.9), (w, h*.6, 1.5), mt(mat, px=[('north', 'c', 1, ['i'*max(2, int(w*D-3))]*9, {'i': inner})]), rot=[0, -8, tilt], pivot=[x, m.top, m.hz]); m.both('head', (x-w/2+w*.2, m.top-.4+h*.55, m.hz-.75), (w*.62, h*.32, 1.2), mt(mat, px=[('north', 'c', 0, ['i'*max(1, int(w*.62*D-2))]*2, {'i': inner})]), rot=[0, -8, tilt], pivot=[x, m.top, m.hz]); m.both('head', (x-w/2+w*.36, m.top-.4+h*.83, m.hz-.6), (w*.3, h*.26, .9), mat, rot=[0, -8, tilt], pivot=[x, m.top, m.hz])
# ---- body details ---------------------------------------------------------------------------------
def abspx(): return [('north', 'c', 0, ['s.s..s.s', '...SS...', '.ssSSss.', '...SS...', '.ssSSss.', '...SS...'], {'s': .86, 'S': .74})]
def pecs(m, mat, big=1.):
    c = m.C; m.both('body', (.1, m.sh-c[1]*.66, -c[2]/2-.7*big), (c[0]*.43, c[1]*.46, 1.2), mat, rot=[7, 4, 0]); m.both('body', (c[0]/2-1.1, m.cy+.3, -c[2]*.36), (1.5, c[1]*.62, c[2]*.74), mat, rot=[0, 0, -8])
    [m.ct(n+'Arm', (sg*(m.ax+.15), m.sh+.35, m.az), (m.A[0]*1.18, m.A[1]*.27, m.A[2]*1.18), mat, rot=[0, 0, sg*8]) for sg, n in SG]
def belt(m, mat=STRAP, buckle=GOLD, y=None, pouch=True):
    y = y or m.by-.9; p = m.P; m.cc('waist', (0, y, 0), (p[0]+.7, 1.4, p[2]+.7), mat)
    if buckle: m.mid('waist', (0, y+.7, -p[2]/2-.5), (1.9, 1.7, .5), buckle)
    if pouch: m.cc('waist', (p[0]/2-.4, y-1.9, -p[2]/2+.6), (1.9, 2.4, 1.6), LEATH, rot=[0, -14, 0]); m.cc('waist', (p[0]/2-.4, y-.4, -p[2]/2+.5), (2.1, .9, 1.9), STRAP, rot=[0, -14, 0])
def skirt(m, mat, ln=5, flare=12, open=0, lining=None, bone='waist', y=None, back=None, t=.5):
    """Four flared panels (coat tails, robes, tassets) hung from the belt line."""
    p = m.P; y = y or m.by-.6; w, d = p[0]+.8, p[2]+.8; bl = back or ln
    if open: m.both(bone, (open/2, y-ln, -d/2-.1), (w/2-open/2+.3, ln, t), mat, rot=[-flare, 0, 2], pivot=[w/2, y, -d/2])
    else: m.cube(bone, (-w/2-.3, y-ln, -d/2-.1), (w+.6, ln, t), mat, rot=[-flare, 0, 0], pivot=[0, y, -d/2])
    m.cube(bone, (-w/2-.3, y-bl, d/2-t+.1), (w+.6, bl, t), mat, rot=[flare*1.15, 0, 0], pivot=[0, y, d/2]); m.both(bone, (w/2-t+.1, y-(ln+bl)/2, -d/2-.3), (t, (ln+bl)/2, d+.6), mat, rot=[0, 0, -flare], pivot=[w/2, y, 0])
def robe(m, mat, y=.6, flare=9): ln = m.by-.6-y; skirt(m, mat, ln, flare); m.cc('waist', (0, y+ln*.35, 0), (m.P[0]+1.2, ln*.62, m.P[2]+1.6), mt(mat, trim=None))
def sleeves(m, mat, w=1.7, ln=None, trim=True):
    ln = ln or m.A[1]*.36
    for sg, n in SG: a = m.A[0]; m.ct(n+'Forearm', (sg*m.ax, m.wr+ln+.2, m.az), (a+w*.6, ln*.55, a+w*.7), mt(mat, trim=None)); m.ct(n+'Forearm', (sg*m.ax, m.wr+ln*.5+.1, m.az+.3), (a+w, ln*.5, a+w*1.3), mat)
def cape(m, mat, ln=17, w=None, lining=None, torn=False, collar=None, fur=None, tilt=9, z=None):
    w = w or m.C[0]+1; z = z or m.C[2]/2+.3+getattr(m, 'bz', 0); m.bone('cape', (0, m.sh-.3, z), 'body', rot=[tilt, 0, 0]); c = 'cape'; a = ln*.45; n = mt(mat, trim=None, frame=None)
    m.cube(c, (-w/2, m.sh-.3-a, z), (w, a, .6), n); m.cube(c, (-w/2-.6, m.sh-.2-a-ln*.32, z+.1), (w+1.2, ln*.33, .6), n, rot=[5, 0, 0], pivot=[0, m.sh-a, z])
    if torn: m.cube(c, (-w/2-.9, m.sh-.3-ln-2, z+1.15), (w+1.8, ln*.36+2, 0), mat, rot=[6, 0, 0], pivot=[0, m.sh-a, z], cut=fringe(6, 5, .5, .4))
    else: m.cube(c, (-w/2-1.1, m.sh-.3-ln, z+.5), (w+2.2, ln*.26, .6), mat, rot=[6, 0, 0], pivot=[0, m.sh-a, z])
    if collar: m.cube('body', (-w/2+.6, m.sh-.4, z-1.2), (w-1.2, 4, .6), collar, rot=[-16, 0, 0]); m.both('body', (w/2-1.2, m.sh-.6, z-4), (.6, 3.4, 3.4), collar, rot=[0, 14, 14])
    if fur: m.cc('body', (0, m.sh-1.4, .3), (w+1.6, 2.6, m.C[2]+1.8), fur); m.both('body', (m.C[0]*.3, m.sh-2.8, -m.C[2]/2-1), (2.6, 2.6, 1.8), fur, rot=[0, 0, 16])
def chestplate(m, mat, trim=GOLD, gem=None, tass=True, gorget=True, ridge=True):
    c = m.C; m.bz = .8; m.cc('body', (0, m.cy+.4, 0), (c[0]+.8, c[1]-.2, c[2]+.9), mat)
    if ridge: m.both('body', (.05, m.cy+1.1, -c[2]/2-1), (c[0]*.44, c[1]*.66, 1.1), mat, rot=[5, 11, 0], pivot=[0, m.cy+2, -c[2]/2-.4])
    m.cc('body', (0, m.cy-1.5, 0), (m.W[0]+.9, 2.2, m.W[2]+1), mt(mat, rivet=None)); m.cc('body', (0, m.cy-.1, -.05), (c[0]+.4, .9, c[2]+1.2), trim)
    if gorget: m.cc('body', (0, m.sh-.7, 0), (5.8, 1.9, 5.4), trim if gorget is True else gorget)
    if gem: m.mid('body', (0, m.cy+c[1]*.55, -c[2]/2-1.35), (1.7, 1.7, .8), gem, rot=[0, 0, 45])
    if tass: tassets(m, mat)
def tassets(m, mat, ln=3.6):
    p = m.P; y = m.by-.8; m.both('waist', (.5, y-ln, -p[2]/2-.9), (p[0]*.42, ln, .8), mat, rot=[-13, 0, -3], pivot=[1, y, -p[2]/2]); m.both('waist', (p[0]/2-.1, y-ln*.95, -p[2]*.42), (.8, ln, p[2]*.86), mat, rot=[0, 0, -16], pivot=[p[0]/2, y, 0]); m.cube('waist', (-p[0]*.42, y-ln, p[2]/2+.1), (p[0]*.84, ln, .8), mat, rot=[14, 0, 0], pivot=[0, y, p[2]/2])
def pauldrons(m, mat, trim=None, layers=2, size=1., spike=None, only=None):
    for sg, n in SG:
        if only and n != only: continue
        a = m.A[0]*size; x = sg*(m.ax+.3); piv = [sg*(m.ax-1.4), m.sh, m.az]
        m.ct(n+'Arm', (x, m.sh+1.3, m.az), (a+2.1, 2.7*size, m.A[2]*size+2.1), mat, rot=[0, 0, sg*10], pivot=piv); m.ct(n+'Arm', (x+sg*.2, m.sh+2.1, m.az), (a+.7, 1.1, m.A[2]*size+.8), trim or mat, rot=[0, 0, sg*10], pivot=piv)
        for k in range(1, layers): m.ct(n+'Arm', (x+sg*(.25*k), m.sh+1.1-2.1*k*size, m.az), (a+1.7-.35*k, 2.1*size, m.A[2]*size+1.7-.3*k), mat, rot=[0, 0, sg*(4-4*k)], pivot=piv)
        if spike: horn(m, n+'Arm', (x+sg*.9, m.sh+1.8, m.az), (0, 0, sg*30), [(1.6, 1.6, 1.6), (1.1, 1.1, 1.5), (.6, .6, 1.2)], spike, curl=(0, 0, -sg*12), both=False)
def gauntlets(m, mat, trim=None, flare=1.1):
    for sg, n in SG: m.ct(n+'Forearm', (sg*m.ax, m.ey-.7, m.az), (m.A[0]+.9, m.ey-m.wr-.5, m.A[2]+.9), mat); m.ct(n+'Forearm', (sg*m.ax, m.ey-.2, m.az), (m.A[0]+flare+.5, 1.2, m.A[2]+flare+.5), trim or mat); m.ct(n+'Forearm', (sg*(m.ax+.25), m.wr+.5, m.az), (m.A[0]*.95, 1.3, m.A[2]+.4), mat)
def greaves(m, mat, trim=None, boots=True):
    for sg, n in SG:
        l = m.L; m.ct(n+'Shin', (sg*m.lx, m.ky-.8, -.1), (l[0]+.5, m.ky-m.foot-.5, l[1]+.5), mat); m.mid(n+'Shin', (sg*m.lx, m.ky+.1, -l[1]/2-.2), (l[0]*.82, 2.5, 1.5), trim or mat, rot=[-8, 0, 0])
        if boots: m.cc(n+'Foot', (sg*m.lx, -.02, -.5), (l[0]+.5, m.foot*.82, l[1]+1.4), mat); m.cc(n+'Foot', (sg*m.lx, 0, -l[1]/2-1.5), (l[0]*.76, m.foot*.55, 1.4), mat)
def boots(m, mat, cuff=None):
    for sg, n in SG: m.ct(n+'Shin', (sg*m.lx, m.ky-1.6, .1), (m.L[0]+.35, m.ky-m.foot-1, m.L[1]+.35), mat); m.ct(n+'Shin', (sg*m.lx, m.ky-1, .1), (m.L[0]+.9, 1.3, m.L[1]+.9), cuff or mat)
def helm(m, mat, trim=None, visor='#ff5a2a', crest=None, slit='T', wingm=None):
    w, h, d = m.H; g = '#0b0b12'; r = {'T': ['gggggggggggg', 'gVVVg..gVVVg', 'gggggggggggg', '.....gg.....', '..g..gg..g..', '..g..gg..g..'], 'slit': ['gggggggggggg', 'gVVVVggVVVVg', 'gggggggggggg'], 'grill': ['gggggggggggg', 'gVVVggggVVVg', '............', 'g.g.g..g.g.g', 'g.g.g..g.g.g', 'g.g.g..g.g.g']}[slit]
    m.cc('head', (0, m.hy-.2, m.hz), (w+.9, h+.5, d+.9), mt(mat, px=[('north', 'c', int(h*D*.42), r, {'g': g, 'V': (visor, True)})])); m.cc('head', (0, m.top-.1, m.hz), (w-.6, 1.1, d-.4), mat); m.cc('head', (0, m.hy+h*.62, m.hz-.1), (w+1.5, 1.1, d+1.3), trim or mat)
    m.both('head', (.05, m.hy-.6, m.hz-d/2-1.1), (w*.36, h*.42, 1), mat, rot=[6, 16, 0], pivot=[0, m.hy, m.hz-d/2-.4]); m.mid('head', (0, m.hy+h*.62, m.hz-d/2-.8), (1.1, h*.55, .9), trim or mat)
    if crest: plume(m, crest)
    if wingm: m.both('head', (w/2+.4, m.hy+h*.5, m.hz-.2), (0, 5, 7), wingm, cut=poly((0, .6), (.35, .3), (1, 0), (.8, .3), (1, .35), (.7, .6), (.8, .7), (.3, 1), (0, .9)), rot=[0, 16, 14])
def plume(m, mat, k=1.): horn(m, 'head', (0, m.top+.6, m.hz-m.H[2]*.32), (-14, 0, 0), [(1.5*k, 2.2*k, 2.6*k), (1.8*k, 3*k, 2.8*k), (2*k, 3.2*k, 3*k), (1.8*k, 2.8*k, 3*k), (1.3*k, 2*k, 2.8*k), (.7*k, 1.1*k, 2*k)], mat, curl=(-34, 0, 0), both=False)
def sym(w, x, y, rows, P, f='north'): return [(f, x, y, rows, P), (f, int(w*D)-x-len(rows[0]), y, [r[::-1] for r in rows], P)]
def eyes(w, x, y, col, kind='slant', dark='#1c1416'):
    R = {'slant': ['KKK..', 'KYYKK', '.KYYK'], 'big': ['KKKK', 'KYYK', 'KYPK', '.KK.'], 'slit': ['KKKKK', 'KYYYK', '.KKK.'], 'round': ['.KK.', 'KYYK', 'KYYK', '.KK.'], 'dot': ['KK', 'YY', 'KK'], 'pit': ['KKKK', 'KKKK', 'KYYK', 'KKK.'], 'fierce': ['KK...', 'KYKK.', 'KYYYK', '.KKK.']}[kind]
    return sym(w, x, y, R, {'K': dark, 'Y': (col, True), 'P': dark})
def mouth(w, y, wd, teeth='#efe6cc', dark='#2a1012', kind='fangs'):
    q = {'fangs': ['k'*wd, 't'+'k'*(wd-2)+'t', 't'+'k'*(wd-2)+'t'], 'row': ['k'*wd, ('tk'*wd)[:wd], 'k'*wd, ('kt'*wd)[:wd]], 'line': ['k'*wd], 'grin': ['k'+'.'*(wd-2)+'k', 'k'+('tk'*wd)[:wd-2]+'k', '.'+'k'*(wd-2)+'.']}[kind]
    return [('north', 'c', y, q, {'k': dark, 't': teeth})]
def brow(m, mat, y=.6, w=.44, tilt=-14, t=1.2): h = m.H; m.both('head', (.2, m.hy+h[1]*y, m.hz-h[2]/2-.55), (h[0]*w, t, 1.1), mat, rot=[0, 0, tilt], pivot=[0, m.hy+h[1]*y, m.hz-h[2]/2])
def jaw(m, mat, w=.8, h=2.4, d=1.8, tusk=None, y=-.4, rot=4): H = m.H; m.cc('head', (0, m.hy+y, m.hz-H[2]/2-d/2+.7), (H[0]*w, h, d), mat, rot=[rot, 0, 0]); tusk and horn(m, 'head', (H[0]*w*.4, m.hy+y+h*.62, m.hz-H[2]/2-d*.62), (10, 0, 26), [(1.1, 1.1, tusk*.36), (.7, .7, tusk*.34)], BONE, curl=(-12, 0, -34))
def fingers(m, mat, ln=2.2): [horn(m, n+'Forearm', (sg*m.ax+k*m.A[0]*.27, m.wr-.9, m.az-m.A[2]*.2), (184, 0, 0), [(.7, .8, ln*.6), (.45, .5, ln*.6)], mat, curl=(-26, 0, 0), both=False) for sg, n in SG for k in (-1, 0, 1)]
def wraps(m, mat, part='Forearm', n=3):
    for sg, s in SG:
        for i in range(n): m.ct(s+part, (sg*(m.ax if part == 'Forearm' else m.lx), (m.ey if part == 'Forearm' else m.ky)-.9-i*1.5, m.az if part == 'Forearm' else .1), ((m.A if part == 'Forearm' else m.L)[0]+.35, .9, (m.A[2] if part == 'Forearm' else m.L[1])+.35), mat, rot=[0, 0, sg*(5 if i % 2 else -5)])
def furcuff(m, mat, part='Forearm', y=None):
    for sg, s in SG: a = part == 'Forearm'; m.ct(s+part, (sg*(m.ax if a else m.lx), y or ((m.ey if a else m.ky)-.4), m.az if a else .1), ((m.A if a else m.L)[0]+1.3, 1.9, (m.A[2] if a else m.L[1])+1.3), mat)
def hood(m, mat, point=True, shadow='#14101c'):
    w, h, d = m.H; z = m.hz; m.cube('head', (-w/2-.7, m.top-.6, z-d/2-.9), (w+1.4, 1.5, d+1.6), mat); m.both('head', (w/2-.05, m.hy-.4, z-d/2-.7), (.9, h, d+1.3), mat); m.cube('head', (-w/2-.6, m.hy-.4, z+d/2-.2), (w+1.2, h+.6, 1), mat)
    m.both('head', (w/2-1.1, m.hy-.3, z-d/2-1.1), (1.5, h+.4, .8), mat, rot=[0, 0, 5]); m.cube('head', (-w/2-.4, m.top-1.3, z-d/2-1.3), (w+.8, 1.7, 1), mat, rot=[-10, 0, 0])
    if point: horn(m, 'head', (0, m.top-1.4, z+d/2-.6), (-66, 0, 0), [(w*.7, 4.4, 2.6), (w*.42, 3, 2.4), (w*.2, 1.6, 2)], mat, curl=(-24, 0, 0), both=False)
    m.cc('body', (0, m.sh-1.5, 0), (m.C[0]+1.6, 2.4, m.C[2]+1.8), mat)
def ribs(col, gap=None): return dict(M(B_, col), px=[(f, 0, y, ['g'*3+'.'+'g'*3+'..'+'g'*3+'.'+'g'*3] if f in ('north',) else ['.'+'g'*20], {'g': gap}) for f in ('north', 'south', 'east', 'west') for y in (3, 4, 7, 8, 11)])
# ---- weapons: built along -Z from the right hand ----------------------------------------------------
def wp(m, side='right'):
    h = m.hand; x = h[0] if side == 'right' else -h[0]; return side+'Item', np.array([x, h[1], h[2]])
def sword(m, ln=13, w=2.4, col='#c4d2e2', guard=GOLD, grip=STRAP, gem=None, glow=None, side='right', tilt=0, style='cross', t=.8, edge=None):
    b, p = wp(m, side); x, y, z = p; R = dict(rot=[tilt, 0, 0], pivot=[x, y, z]); bl = M(T_, col, px=[('east', 0, int(w*D*.5)-1, ['c'*int(ln*D)]*max(1, int(w*D*.3)), {'c': (glow, True) if glow else .74}), ('west', 0, int(w*D*.5)-1, ['c'*int(ln*D)]*max(1, int(w*D*.3)), {'c': (glow, True) if glow else .74})]); q = M(T_, col, glow=bool(glow and edge))
    m.cube(b, (x-.5, y-.55, z-1.6), (1, 1.1, 4.2), grip, **R); m.mid(b, (x, y, z+3), (1.5, 1.5, 1.2), guard, **R); g = z-2.2
    if style == 'cross': m.mid(b, (x, y, g), (1.5, w+3.4, 1.1), guard, **R); [m.mid(b, (x, y+s*(w/2+1.9), g-.5), (1.2, 1.2, 1.7), guard, **R) for s in (-1, 1)]
    if style == 'katana': m.mid(b, (x, y, g), (2.2, w+1.3, .6), guard, **R)
    if style == 'crude': m.mid(b, (x, y, g), (1.4, w+1.2, 1), guard, **R)
    if gem: m.mid(b, (x, y, g), (1.9, 1.3, 1.3), M(K_, gem, glow=True), **R)
    m.cube(b, (x-t/2, y-w/2, g-ln), (t, w, ln), bl, **R); f = g-ln; m.cube(b, (x-t/2+.08, y-w*.36, f-w*.55), (t-.16, w*.72, w*.6), M(T_, col), **R); m.cube(b, (x-t/2+.16, y-w*.18, f-w*.95), (t-.32, w*.36, w*.5), M(T_, col), **R)
    if style == 'crude': [m.cube(b, (x-t/2+.1, y+w/2-.2, g-ln*k), (t-.2, .8, 1.2), M(T_, col), **R) for k in (.35, .7)]
def katana(m, ln=15, col='#d4dfec', guard=GOLD, grip=M(C_, '#2a2a3a'), glow=None, side='right'): sword(m, ln, 1.5, col, guard, grip, None, glow, side, 0, 'katana', .55)
def gsword(m, ln=20, w=4.4, col='#8e9aac', guard=DARK, gem=None, glow=None): droop(m, 40); sword(m, ln, w, col, guard, STRAP, gem, glow, t=1.2)
def spear(m, ln=26, tip='#c4d2e2', shaft=WOOD, glow=None, wing=True, tassel=None):
    b, (x, y, z) = wp(m); s = z-ln*.62; m.cube(b, (x-.5, y-.5, s), (1, 1, ln), shaft); t = M(T_, tip); m.mid(b, (x, y, s-.4), (1.6, 1.6, 1.4), GOLD); m.cube(b, (x-.45, y-1.3, s-4.4), (.9, 2.6, 3.8), t); m.cube(b, (x-.35, y-.85, s-6), (.7, 1.7, 1.8), t); m.cube(b, (x-.25, y-.4, s-7.2), (.5, .8, 1.4), t)
    if wing: [m.mid(b, (x, y+k*1.8, s-1.6), (.7, 1.4, 1.4), t, rot=[k*-32, 0, 0]) for k in (-1, 1)]
    if tassel: m.cube(b, (x, y-3.6, s), (0, 3.4, 2.4), M(C_, tassel), cut=fringe(3, 2))
def axe(m, ln=18, col='#9aa6b4', big=6, both=False, shaft=WOOD, glow=None, trim=IRON):
    b, (x, y, z) = wp(m); s = z-ln*.72; droop(m, 14); m.cube(b, (x-.55, y-.6, s), (1.1, 1.2, ln), shaft); m.mid(b, (x, y, s+big*.4), (1.9, 2, big*.7), trim); e = M(T_, col); c = s+big*.4
    for k in ((1, -1) if both else (1,)):
        m.mid(b, (x, y+k*(1+big*.2), c), (1, big*.42, big*.5), e); m.mid(b, (x, y+k*(1+big*.55), c), (.9, big*.36, big*.85), e); m.mid(b, (x, y+k*(1+big*.8), c), (.7, big*.24, big*1.2), M(T_, col, glow=bool(glow)) if not glow else M(T_, glow, glow=True))
    if not both: horn(m, b, (x, y-.8, c), (0, 0, 180), [(1, 1.8, 1.4), (.8, 1, 1.4)], trim, both=False)
    m.mid(b, (x, y, z+ln*.27), (1.5, 1.6, 1.2), trim)
def droop(m, a, side='right'): m.bones[side+'Item']['rot'] = [a, 0, 0]
def mace(m, ln=14, r=4.4, mat=WOOD, spike=BONE, band=IRON):
    b, (x, y, z) = wp(m); droop(m, 58); s = z-ln*.5; m.cube(b, (x-.7, y-.7, s), (1.4, 1.4, ln*.72), mat); m.mid(b, (x, y, s-ln*.12), (r*.78, r*.78, ln*.3), mat); m.mid(b, (x, y, s-ln*.4), (r, r, ln*.42), mat); m.mid(b, (x, y, s-ln*.28), (r+.4, r+.4, 1), band); m.mid(b, (x, y, s-ln*.5), (r+.4, r+.4, 1), band)
    if spike: [horn(m, b, (x+math.cos(a)*r*.45, y+math.sin(a)*r*.45, s-ln*k), (0, 0, 90-math.degrees(a)), [(1.1, 1.1, 1.1), (.6, .6, 1)], spike, both=False) for k in (.34, .44) for a in [q*1.571+(k > .4)*.785 for q in range(4)]]
def hammer(m, ln=16, w=5, col='#7f8792', glow=None, trim=GOLD):
    b, (x, y, z) = wp(m); s = z-ln*.62; m.cube(b, (x-.6, y-.6, s), (1.2, 1.2, ln), WOOD); m.mid(b, (x, y, s-1), (w*.8, w*1.7, w*.8), M(T_, col, rivet=1)); [m.mid(b, (x, y+k*w*.78, s-1), (w, w*.4, w), mt(trim if not glow else M(T_, col, frame='#dca63a'), **({'px': [('sides', 'c', 1, ['gggg']*2, {'g': (glow, True)})]} if glow else {}))) for k in (-1, 1)]
def staff(m, ln=26, orb='#7fe0ff', shaft=WOOD, head='claw', trim=GOLD, r=3):
    b, (x, y, z) = wp(m); lo = y-ln*.38; m.cube(b, (x-.55, lo, z-.55), (1.1, ln, 1.1), shaft, rot=[20, 0, 0], pivot=[x, y, z]); R = dict(rot=[20, 0, 0], pivot=[x, y, z]); t = lo+ln
    m.mid(b, (x, lo+ln*.72, z), (1.7, 1, 1.7), trim, **R); m.mid(b, (x, t, z), (2, 1.2, 2), trim, **R); o = M(K_, orb, glow=True); c = np.array([x, y, z])+rotm([20, 0, 0])@np.array([0, t+r*.5+1.2-y, 0])
    m.mid(b, c, (r, r, r), o, rot=[45, 30, 0]); m.mid(b, c, (r*.72, r*.72, r*.72), M(K_, orb, glow=True), rot=[10, 65, 20])
    if head == 'claw': [horn(m, b, np.array([x, y, z])+rotm([20, 0, 0])@np.array([dx*1.2, t+.4-y, dz*1.2]), (20+dz*-34, 0, dx*34), [(1, 1, 2), (.8, .8, 1.8), (.5, .5, 1.6)], trim, curl=(dz*28, 0, -dx*28), both=False) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if head == 'ring': [m.mid(b, c+rotm([20, 0, 0])@np.array([math.cos(a)*r*1.5, math.sin(a)*r*1.5, 0]), (r*1.05, .8, .8), trim, rot=[20, 0, -math.degrees(a)+90]) for a in [k/8*6.283 for k in range(8)]]
    if head == 'crook': horn(m, b, np.array([x, y, z])+rotm([20, 0, 0])@np.array([0, t-y, 0]), (20, 0, -30), [(1.4, 1.4, 3), (1.3, 1.3, 2.6), (1.2, 1.2, 2.4), (1, 1, 2.2), (.8, .8, 1.8)], shaft, curl=(0, 0, 48), both=False)
def scythe(m, ln=30, col='#9fb0c4', shaft=WOOD, glow=None):
    b, (x, y, z) = wp(m); s = z-ln*.6; m.cube(b, (x-.55, y-.55, s), (1.1, 1.1, ln), shaft); m.mid(b, (x, y, s+.6), (1.8, 2, 2.4), GOLD); horn(m, b, (x, y-.6, s+.6), (12, 0, 180), [(1, 3, 4), (.9, 2.7, 4), (.8, 2.2, 3.6), (.6, 1.6, 3), (.5, .8, 2.4)], M(T_, glow or col, glow=bool(glow)), curl=(-17, 0, 0), both=False)
def bow(m, h=16, mat=WOOD, trim=GOLD, string='#efe8d8'):
    """Limbs run along Z, so the bow stands upright once the arm is raised to shoot."""
    b, (x, y, z) = wp(m, 'left'); m.mid(b, (x, y, z), (1.3, 1.6, 3.8), STRAP)
    for s in (1, -1): horn(m, b, (x, y, z-s*1.6), (s*66, 0, 0), [(1.2, 1.5, h*.2), (1.1, 1.3, h*.2), (.9, 1, h*.15)], mat, curl=(-s*22, 0, 0), both=False, tip=trim)
    m.cube(b, (x-.12, y+h*.19, z-h*.47), (.24, .24, h*.94), M('plain', string))
def shield(m, w=9, h=11, mat=WOOD, rim='#5a6478', boss=IRON, emblem=None, kite=False):
    b, (x, y, z) = wp(m, 'left'); X = x+1.6; f = mt(mat, frame=rim, **({'px': [('west', 'c', int(h*D*.28), emblem[0], emblem[1])]} if emblem else {})); m.cube(b, (X, y-h*.45, z-w/2+.4), (1, h, w), f)
    if kite: m.cube(b, (X+.05, y-h*.45-2, z-w/2+2), (.9, 2.2, w-3.2), mt(mat, frame=rim)); m.cube(b, (X+.1, y-h*.45-3.6, z-w/2+3.4), (.8, 1.8, w-6), mt(mat, frame=rim))
    if boss: m.mid(b, (X+1.2, y+h*.05, z+.4), (1, 3, 3), boss); m.mid(b, (X+1.8, y+h*.05, z+.4), (.8, 1.6, 1.6), boss)
def quiver(m, col='#6a4528', fl='#e8e0d0'):
    z = m.C[2]/2+1.2; R = dict(rot=[0, 0, 28], pivot=[0, m.cy+3, z]); m.mid('body', (0, m.cy+2.6, z), (3, 9, 2.4), M(L_, col, frame='#c89a4a'), **R); [m.cube('body', (-1.2+i*.9, m.cy+6.6, z-.4+(i % 2)*.6), (.5, 2.6, .5), WOOD, **R) or m.cube('body', (-1.6+i*.9, m.cy+8.4, z-.15+(i % 2)*.6), (1.4, 1.8, 0), M('plain', fl), **R) for i in range(3)]
def batwing(m, mat, bone, span=16, h=15, y=None, z=None, parent='body', x0=1.4, names=('rightWing', 'leftWing'), rake=(0, 14, 10), rim=None, n=3, glow=None, claw=True, tipn='Tip', fold=14):
    """Two-segment membrane wing: arm bone, elbow, finger struts, scalloped cut-out membrane."""
    y = y or m.sh-1.4; z = z or m.C[2]/2+.6; s1, s2 = span*.4, span*.6
    for sg, nm in ((-1, names[0]), (1, names[1])):
        F = (lambda c: flipu(c)) if sg < 0 else (lambda c: c); ox = lambda x, w: x if sg > 0 else -x-w
        m.bone(nm, (sg*x0, y, z), parent, rot=[rake[0], -sg*rake[1], -sg*rake[2]]); m.cube(nm, (ox(x0, s1), y-.9, z-.6), (s1, 1.7, 1.4), bone); m.cube(nm, (ox(x0, s1), y-h*.86, z+.2), (s1, h*.86, 0), mat, cut=F(bat([(.06, .92), (.98, 1.)], bone=glow, top=((0, 0), (1, 0)), sag=.2)))
        m.bone(nm+tipn, (sg*(x0+s1), y, z), nm, rot=[0, -sg*fold, sg*6]); T = nm+tipn; m.cube(T, (ox(x0+s1, s2*.9), y-.7, z-.5), (s2*.9, 1.3, 1.1), bone); m.cube(T, (ox(x0+s1+s2*.86, s2*.2), y-.5, z-.4), (s2*.2, .8, .8), bone)
        fs = [((k+1)/n, (1.-.62*((k+1)/n)**1.6)) for k in range(n)]; m.cube(T, (ox(x0+s1, s2), y-h, z+.2), (s2, h, 0), mat, cut=F(bat([(0, .86)]+fs, bone=glow, top=((0, 0), (1, .02)), sag=.13)))
        for u, v in [(0, .86)]+fs[:-1]: L = math.hypot(u*s2, v*h); a = math.degrees(math.atan2(u*s2, v*h)); m.cube(T, (sg*(x0+s1)-.35, y-L, z-.1), (.7, L, .7), bone, rot=[0, 0, -sg*a], pivot=[sg*(x0+s1), y, z])
        if claw: horn(m, T, (sg*(x0+s1), y+.5, z), (24, 0, sg*-14), [(1, 1, 1.4), (.6, .6, 1.4)], bone, curl=(34, 0, 0), both=False)
def birdwing(m, mat, span=16, h=13, y=None, z=None, parent='body', x0=1.4, names=('rightWing', 'leftWing'), rake=(0, 16, 14), rim=None, cov=None, tipn='Tip', prof=None):
    y = y or m.sh-1.2; z = z or m.C[2]/2+.5; s1, s2 = span*.4, span*.6; cov = cov or mat
    for sg, nm in ((-1, names[0]), (1, names[1])):
        F = (lambda c: flipu(c)) if sg < 0 else (lambda c: c); ox = lambda x, w: x if sg > 0 else -x-w
        m.bone(nm, (sg*x0, y, z), parent, rot=[rake[0], -sg*rake[1], -sg*rake[2]]); m.cube(nm, (ox(x0, s1), y-1.4, z-.7), (s1, 2.6, 1.5), cov); m.cube(nm, (ox(x0, s1+.4), y-h*.4, z-.35), (s1+.4, h*.3, .7), cov); m.cube(nm, (ox(x0, s1+.5), y-h*.82, z+.15), (s1+.5, h*.82, 0), mat, cut=F(featherwing(((0, .72), (1, 1)), 4, rim)))
        T = nm+tipn; m.bone(T, (sg*(x0+s1), y, z), nm, rot=[0, -sg*10, sg*-8]); m.cube(T, (ox(x0+s1, s2*.62), y-1.2, z-.6), (s2*.62, 2.2, 1.2), cov); m.cube(T, (ox(x0+s1, s2*.5), y-h*.36, z-.3), (s2*.5, h*.28, .6), cov); m.cube(T, (ox(x0+s1-.3, s2+.3), y-h, z+.25), (s2+.3, h+.4, 0), mat, cut=F(featherwing(prof or ((0, .84), (.35, 1), (.75, .82), (1, .5)), 6, rim))); m.cube(T, (ox(x0+s1, s2*.72), y-h*.62, z-.45), (s2*.72, h*.62, 0), cov, cut=F(featherwing(((0, .9), (.5, 1), (1, .6)), 4)))
def tail(m, mat, n=4, s=2.4, ln=5, y=None, z=2, rot=38, drop=9, parent='body', tip=None, taper=.16, top=None):
    y = y or m.by+.6; p = parent
    for i in range(n):
        b = f'tail{i}'; w = s*(1-taper*i); zz = z+i*ln*.9; m.bone(b, (0, y, zz), p, rot=[-rot if i == 0 else drop, 0, 0]); m.cube(b, (-w/2, y-w/2, zz), (w, w, ln), mat)
        if top: m.cube(b, (0, y+w/2-.2, zz), (0, w*.9, ln), top, cut=spikes(2, i, .7, .3, .6))
        p = b
    if tip: tip(p, y, z+n*ln*.9)
def halo(m, mat, y=None, r=4.4, n=10, bone='orbit', parent='head', z=None, spikes_=0, broken=(), tilt=0):
    y = y or m.top+3; z = m.hz if z is None else z; m.bone(bone, (0, y, z), parent, rot=[tilt, 0, 0])
    for k in range(n):
        if k in broken: continue
        a = k/n*6.283; m.cube(bone, (r*math.cos(a)-r*.34, y-.35, z+r*math.sin(a)-.45), (r*.68, .7, .9), mat, rot=[0, 90-math.degrees(a), 0]); 
        if spikes_ and k % spikes_ == 0: m.mid(bone, ((r+1.3)*math.cos(a), y, z+(r+1.3)*math.sin(a)), (.8, .6, 2), mat, rot=[0, 90-math.degrees(a)+90, 0])

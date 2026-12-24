"""Race / evolution / transformation body parts layered on the vanilla player rig, plus the player entity overrides."""
import re, copy
from sculpt import *
import sculpt as SC
SAMPLES = os.environ.get('BEDROCK_SAMPLES', '/tmp/claude-0/s/642931975772/scratchpad/samples/bs')
RACES = ['human', 'elf', 'dark_elf', 'dwarf', 'beastkin', 'demon', 'vampire', 'oni', 'dragonkin', 'slime', 'angel', 'fallen_angel', 'spirit', 'skeleton', 'lich', 'fairy', 'werewolf', 'automaton']
FORMS = ['none', 'heros_radiance', 'sylvan_avatar', 'eclipse_blade', 'titan_forge', 'beast_king', 'demon_awakening', 'true_vampire', 'oni_rage', 'dragonification', 'slime_sovereign', 'angelic_ascension', 'fallen_descent', 'spirit_avatar', 'bone_emperor', 'lich_ascendant', 'fairy_queen', 'lunar_beast', 'overdrive', 'berserker', 'elemental_manifestation', 'ultimate_awakening']
F_, S_, B_, T_, K_, C_ = 'fur', 'skin', 'bone', 'metal', 'crystal', 'cloth'
class PM(Model):
    def __init__(s, n):
        super().__init__(n); s.vis = (5, 4); s.C, s.A, s.L, s.H, s.P = (8, 12, 4), (4, 12, 4), (4, 4), (8, 8, 8), (8, 2, 4); s.sh, s.hy, s.top, s.hz, s.ax, s.az, s.by = 24, 24, 32, 0, 6, 0, 12; s.bone('root', (0, 0, 0)); s.bone('waist', (0, 12, 0), 'root'); s.bone('body', (0, 24, 0), 'waist'); s.bone('head', (0, 24, 0), 'body')
        s.bone('rightArm', (-5, 22, 0), 'body'); s.bone('leftArm', (5, 22, 0), 'body'); s.bone('rightLeg', (-1.9, 12, 0), 'root'); s.bone('leftLeg', (1.9, 12, 0), 'root')
    def pair(s, b, x, y, z, sz, mat, rot=(0, 0, 0)): return s.both(b, (x, y, z), sz, mat, rot=list(rot), pivot=[x+min(1, sz[0]/2), y, z+sz[2]/2])
    def arms(s, y, sz, mat, dx=0, inflate=.3, rot=0):
        for sg, b in ((-1, 'rightArm'), (1, 'leftArm')): s.cube(b, (sg*(6+dx)-sz[0]/2, y, -sz[2]/2), sz, mat, inflate=inflate, rot=[0, 0, -sg*rot] if rot else None)
    def legs(s, y, sz, mat, inflate=.3):
        for sg, b in ((-1, 'rightLeg'), (1, 'leftLeg')): s.cube(b, (sg*1.9-sz[0]/2, y, -sz[2]/2), sz, mat, inflate=inflate)
    def ears(s, mat, ln, h=2.4): SC.ears(s, mat, ln, h, inner='#%02x%02x%02x' % shade(mix(mat['color'], (200, 110, 100), .4), 1))
    def cat(s, mat, inner, h=3.5): catears(s, mat, inner, h, 3, 2.5)
    def horn(s, mat, x=2.4, n=2, sz=(2, 4, 2), a=26, y=31, z=-2, back=0):
        k = n+2; w, l = sz[0], sz[1]*n/k*1.15; horn(s, 'head', (x, y, z), (-back*14, 0, a*1.5), [(w*(1-.78*i/k), w*(1-.78*i/k), l) for i in range(k+1)], mat, curl=(-back*6, 0, -(a*1.5+6)/k), tip=M(B_, mat['top'], glow=True) if mat.get('top') else None)
    def tail(s, mat, n=3, w=2, ln=5, a=42, tip=None):
        p = 'body'; bushy = mat['kind'] == 'fur'
        for i in range(n):
            b = f'rTail{i}'; q = w*((.8, 1.35, 1.2, .8, .6)[i] if bushy else 1-.17*i); z = 2+i*ln*.9; s.bone(b, (0, 12.6, z), p, rot=[-a if i == 0 else 10, 0, 0]); s.cube(b, (-q/2, 12.6-q/2, z-.3), (q, q, ln+.5), tip if tip and i == n-1 else mat)
            if mat['kind'] == 'scale': s.cube(b, (0, 12.6+q/2-.2, z), (0, q*.9, ln), M('membrane', '#%02x%02x%02x' % shade(mat['color'], .7)), cut=spikes(2, i, .7, .3, .6))
            p = b
    def wings(s, mat, span, h, bone=None, feather=0, y=22, z=2.4, glow=None):
        nm = ('rWingR', 'rWingL'); g = '#%02x%02x%02x' % tuple(glow['color']) if glow else None
        if mat['kind'] == 'membrane': batwing(s, dict(mat, grad='#%02x%02x%02x' % shade(mix(mat['color'], (255, 170, 80), .35), 1.1)), bone or mat, span, h*1.35, y=y, z=z, names=nm, rake=(0, 0, 14), n=4 if span > 20 else 3, glow=g)
        else:
            f = dict(mat, kind='feather' if mat['kind'] == 'fur' else mat['kind']); tr = f.pop('trim', None); f.pop('trimw', None); f = dict(f, grad=tr) if tr else f; birdwing(s, f, span, h*1.4, y=y, z=z, names=nm, rake=(0, 0, 18), rim=g, cov=dict(bone) if bone and bone is not mat else f)
    def halo(s, mat, y=34.5, r=4, broken=False, spikes=0):
        s.bone('rHalo', (0, y, 0), 'head'); n = 12
        return SC.halo(s, mat, y=y, r=r, n=n, bone='rHalo', z=0, spikes_=2 if spikes else 0, broken=(1, 2, 3) if broken else ())
        for k in range(8):
            if broken and k in (1, 2): continue
            a = k/8*6.283; s.cube('rHalo', (r*math.cos(a)-1.6, y, r*math.sin(a)-.5), (3.2, .8, 1), mat, rot=[0, 90-math.degrees(a), 0])
            if spikes and k % 2 == 0: s.cube('rHalo', ((r+1.6)*math.cos(a)-.4, y+.1, (r+1.6)*math.sin(a)-.4), (.8, .6, .8), mat)
    def orbit(s, mat, n=4, r=11, y=18, sz=(2, 3, 2)):
        s.bone('rOrbit', (0, y, 0), 'root')
        for k in range(n): a = k/n*6.283; s.cube('rOrbit', (r*math.cos(a)-sz[0]/2, y-sz[1]/2+(k % 2)*3, r*math.sin(a)-sz[2]/2), sz, mat, rot=[20*(k % 2), -math.degrees(a), 20])
    def flames(s, mat, y=32, sc=1.): s.bone('rFlame', (0, y-1, 1), 'head'); [horn(s, 'rFlame', (x, y-1, z), (rx, 0, rz), [(w, w, h*.36*sc), (w*.8, w*.8, h*.34*sc), (w*.5, w*.5, h*.3*sc), (w*.24, w*.24, h*.24*sc)], mat, curl=(-10, 0, -rz*.5), both=False) for x, z, w, h, rx, rz in ((0, -1, 3.4, 7, 4, 0), (-2.4, 0, 2.6, 5.4, -10, -22), (2.4, 0, 2.6, 5.4, -10, 22), (0, 2.4, 3.2, 7, -34, 0), (-2, 3, 2.2, 5, -46, -18), (2, 3, 2.2, 5, -46, 18))]
    def crown(s, mat, gem, y=32, pts=5): s.cc('head', (0, y-.8, 0), (9.6, 1.7, 9.6), mat); [horn(s, 'head', (4.4*math.cos(a), y+.7, 4.4*math.sin(a)), (math.sin(a)*-10, 0, math.cos(a)*10), [(1.5, 1.5, 1.4), (1, 1, 1.4), (.6, .6, 1)], mat, both=False) for a in [k/(pts+3)*6.283-1.571 for k in range(pts+3)]]; s.mid('head', (0, y+.4, -4.9), (1.8, 1.8, .9), M(K_, gem, glow=True), rot=[0, 0, 45])
    def back(s, mat, y=8, ln=16, w=9):
        z = 2.6; b = 'rCape'; n = {k: v for k, v in mat.items() if k not in ('trim', 'trimw')}; s.bone(b, (0, 24, z), 'body', rot=[8, 0, 0]); s.cube(b, (-w/2, 24-ln*.45, z), (w, ln*.45, .5), n); s.cube(b, (-w/2-.5, 24-ln*.78, z+.1), (w+1, ln*.36, .5), n, rot=[5, 0, 0], pivot=[0, 24-ln*.42, z]); s.cube(b, (-w/2-1, 24-ln, z+.4), (w+2, ln*.27, .5), mat, rot=[6, 0, 0], pivot=[0, 24-ln*.42, z]); s.cc('body', (0, 22.7, .1), (w-.2, 1.6, 5), n)
G = lambda c: M(K_, c, glow=True)
VN = lambda *e: [(0, .7, u, v, 1.18, 1) for u, v in e]
FAIRY_U = poly((0, .75), (.1, .4), (.35, .1), (.65, 0), (.9, .06), (1, .3), (.92, .55), (.7, .78), (.4, .92), (.1, .95), rim='#ffffff', lines=VN((.65, .04), (.95, .3), (.7, .74)))
FAIRY_L = poly((0, .1), (.3, 0), (.7, .1), (.95, .4), (1, .75), (.85, 1), (.6, .92), (.3, .6), rim='#ffffff', lines=[(0, .1, .9, .9, 1.18, 1), (0, .1, .95, .5, 1.18, 1)])
def race(r, st):
    """st 0 = base, 1 = first evolution, 2 = final evolution. Each stage adds silhouette, not just colour."""
    m = PM(f'race_{r}_{st}'); fur, sk, bn = M(F_, '#8a5a34'), M(S_, '#e8c4a0'), M(B_, '#efe6cc')
    if r == 'human':
        if st >= 1: m.cube('body', (-4.4, 21.4, -2.4), (8.8, 2.8, 4.8), M(C_, '#c83a3a', trim='#8c2020')); m.back(M(C_, '#c83a3a', trim='#e8c050'), ln=14)
        if st >= 2: m.halo(G('#ffe28a'), 34, 4.4); m.arms(20.6, (5, 3.4, 5), M(T_, '#f0e8d0', trim='#e8c050'))
    elif r in ('elf', 'dark_elf'):
        d = r == 'dark_elf'; e = M(S_, '#7a6488' if d else '#f2d8bc'); m.ears(e, 5+st*1.3)
        if st >= 1: m.cube('head', (-4.4, 29.4, -4.5), (8.8, 1, 9), M(T_, '#4a3a6a' if d else '#c8d890', deco=[('north', 3, 0, 2, 1, '#c060ff' if d else '#8affa0', 1)]))
        if st >= 2: m.orbit(G('#8a3ae0' if d else '#8affa0'), 5 if d else 6, 10, 20, (1, 4, 1) if d else (2, 1, 3)); m.back(M(C_, '#241a34' if d else '#4f8a4a', trim='#c060ff' if d else '#e8f0a0'), ln=18)
    elif r == 'dwarf':
        b = M(F_, ['#8a481c', '#a8582a', '#e8b050'][st]); m.cube('head', (-3.6, 20.4, -5), (7.2, 5.6, 1.8), b); m.cube('head', (-2.2, 17+(-1.5*st), -4.8), (4.4, 4+1.5*st, 1.4), b)
        if st >= 1: m.arms(20.4, (5.4, 3.6, 5.4), M(T_, '#7a828c', trim='#d9a834')); m.cube('head', (-1, 21, -5.4), (2, 1, .6), M(T_, '#d9a834'))
        if st >= 2: m.crown(M(T_, '#d9a834'), '#ff7a2a'); m.arms(12, (4.8, 2, 4.8), M(T_, '#4a4e58', deco=[('sides', 1, 0, 3, 1, '#ff7a2a', 1)]))
    elif r == 'beastkin':
        fu = M(F_, ['#c8803a', '#d8903a', '#f0b040'][st]); m.cat(fu, '#f4d0b0', 3.5+st*.5); m.tail(fu, 3, 2.2+st*.3, 5, tip=M(F_, '#fff4e0'))
        if st >= 1: m.cube('body', (-5, 20.4, -3), (10, 4, 6), M(F_, '#f4e4c8')); 
        if st >= 2: mane(m, M(F_, '#e09028'), 1.); m.arms(9.4, (4.6, 3, 4.6), M(F_, '#f4e4c8'))
    elif r == 'demon':
        h = M(B_, '#2a1c28', top='#c03a4a'); m.horn(h, n=2+(st > 0), a=30+st*6, sz=(2, 3.4+st*.6, 2)); m.tail(M(S_, '#7a2430'), 3, 1.3, 5, tip=M(S_, '#2a0c14'))
        if st >= 1: m.wings(M('membrane', '#6a1828'), 12+st*4, 8+st*2, bone=h)
        if st >= 2: m.arms(20.6, (5, 3.6, 5), M(B_, '#2a1c28', deco=[('sides', 1, 1, 3, 1, '#ff3f5a', 1)])); m.cube('head', (-1, 29.4, -4.6), (2, 1.4, .6), G('#ff3f5a'))
    elif r == 'vampire':
        m.cube('body', (-5, 23, -2.8), (1.6, 4, 5.6), M(C_, '#2a1020', trim='#c02038')); m.cube('body', (3.4, 23, -2.8), (1.6, 4, 5.6), M(C_, '#2a1020', trim='#c02038')); m.pair('head', .8, 25, -4.7, (.7, 1.2, .7), M('plain', '#ffffff')); m.ears(M(S_, '#d8c8d0'), 3.4, 2)
        if st >= 1: m.back(M(C_, '#1c0c16', trim='#c02038', trimw=2), ln=20, w=10)
        if st >= 2: m.wings(M('membrane', '#4a1024'), 15, 9, bone=M(B_, '#1c0c16')); m.cube('body', (-1, 21, -2.8), (2, 2, .8), G('#ff2a4a'))
    elif r == 'oni':
        h = M(B_, ['#e8dcc0', '#f0d080', '#ffb050'][st]); m.pair('head', 1.2, 31, -4, (1.6, 4+st, 1.6), h, (22, 0, 8)); 
        if st >= 1: m.cube('body', (-5.4, 11.4, -3), (10.8, 2.4, 6), M(C_, '#f0e8e0', trim='#c83a3a')); m.arms(9.6, (4.6, 2.4, 4.6), M(T_, '#4a4048', deco=[('sides', 1, 1, 1, 1, '#d9a834'), ('sides', 3, 1, 1, 1, '#d9a834')]))
        if st >= 2: m.cube('head', (-.9, 30.5, -4.8), (1.8, 5.6, 1.8), G('#ff6a2a'), rot=[18, 0, 0]); [m.cube('body', (8*math.cos(a)-1.4, 20+7*math.sin(a), 4), (2.8, 2.8, 1), M(T_, '#d9a834', deco=[('south', 1, 1, 1, 1, '#ff6a2a', 1)])) for a in (.3, 1.0, 1.57, 2.14, 2.84)]
    elif r == 'dragonkin':
        sc = M('scale', ['#3a7a6a', '#2f6aa0', '#b03028'][st]); h = M(B_, '#e8dcc0'); m.horn(h, 2.6, 2, (1.6, 3.4+st*.6, 1.6), 38, 30.6, 0, back=1.4); m.tail(sc, 4, 3+st*.4, 5, 40)
        m.arms(9.6, (4.4, 4, 4.4), sc)
        if st >= 1: m.wings(M('membrane', ['#3a7a6a', '#6aa8d8', '#e0603a'][st]), 13+st*4, 9+st*1.5, bone=sc)
        if st >= 2: m.arms(20.6, (5, 3.6, 5), sc); m.cube('body', (-2, 18, -2.8), (4, 4, .8), G('#ffb040'))
    elif r == 'slime':
        c = ['#5ab4f0', '#3a90e8', '#7a3ae0'][st]; sl = M('slime', c, alpha=135); m.cube('head', (-4.6, 23.6, -4.6), (9.2, 9.2, 9.2), sl); m.cube('body', (-4.6, 11.6, -2.6), (9.2, 12.6, 5.2), sl); m.arms(10, (4.6, 13.6, 4.6), sl, inflate=0); m.legs(0, (4.6, 12, 4.6), sl, inflate=0); m.cube('head', (-.5, 32.8, -.5), (1.6, 2.6, 1.6), sl, rot=[0, 0, -20])
        if st >= 1: m.orbit(sl, 3, 9, 14, (2.4, 2.4, 2.4))
        if st >= 2: m.crown(M(T_, '#f0c040'), '#ff5af0', 33)
    elif r in ('angel', 'fallen_angel'):
        f = r == 'fallen_angel'; w = M(F_, '#2a2438' if f else '#f8f6f0', trim='#8a2a5a' if f else '#ffe08a'); m.halo(G('#c0304a' if f else '#ffe98a'), 34.4, 3.8+st*.5, broken=f, spikes=st); m.wings(w, 11+st*4, 8+st*2, feather=3)
        if st >= 1: m.back(M(C_, '#1c1826' if f else '#ffffff', trim='#8a2a5a' if f else '#e8c050'), ln=17)
        if st >= 2:
            for sg, n in ((-1, 'rWing2R'), (1, 'rWing2L')): m.bone(n, (sg*1.5, 17, 2.4), 'body', rot=[0, -sg*16, sg*24]); m.cube(n, (1.5 if sg > 0 else -14.5, 7.4, 2.8), (13, 10, 0), M('feather', '#2a2438' if f else '#f8f6f0', grad='#8a2a5a' if f else '#ffe08a'), cut=(flipu if sg < 0 else (lambda c: c))(featherwing(((0, .8), (.4, 1), (1, .5)), 6)))
    elif r == 'spirit':
        c = ['#7ac8ff', '#a0e0ff', '#ffffff'][st]; m.cube('head', (-4.7, 23.5, -4.7), (9.4, 9.4, 9.4), M('slime', c, alpha=95)); m.cube('body', (-4.7, 11.5, -2.7), (9.4, 12.8, 5.4), M('slime', c, alpha=80)); m.orbit(G('#7ac8ff'), 3+st, 10, 17, (1.6, 1.6, 1.6)); m.pair('head', 3.6, 29, 0, (1, 5+st, 2.4), G('#a0e0ff'), (0, 0, 24))
        if st >= 1: m.back(M('slime', '#a0e0ff', alpha=130), ln=18)
        if st >= 2: m.halo(G('#c8f4ff'), 35, 5.4, spikes=1); m.wings(M('slime', '#b8ecff', alpha=130), 16, 10)
    elif r in ('skeleton', 'lich'):
        l = r == 'lich'; b = M(B_, '#e0d8c0' if not l else '#c8c4a8'); ey = '#7dff9a' if l else '#6ad0ff'; m.cube('head', (-4.2, 24, -4.2), (8.4, 8.4, 8.4), dict(b, deco=[('north', 1, 3, 2, 2, '#0b0b10'), ('north', 6, 3, 2, 2, '#0b0b10'), ('north', 2, 4, 1, 1, ey, 1), ('north', 6, 4, 1, 1, ey, 1), ('north', 4, 5, 1, 1, '#1a1814'), ('north', 1, 7, 7, 1, '#4a4538'), ('north', 2, 7, 1, 1, '#fff8e0'), ('north', 4, 7, 1, 1, '#fff8e0'), ('north', 6, 7, 1, 1, '#fff8e0')]), inflate=.1)
        m.cube('body', (-4.2, 15, -2.3), (8.4, 9, 4.6), dict(b, deco=[('north', 0, y, 9, 1, '#1b1812') for y in (2, 4, 6)]))
        if l: m.back(M(C_, '#241438', trim='#58ff8a'), ln=19, w=10); m.cube('body', (-4.7, 6, -2.7), (9.4, 6, 5.4), M(C_, '#2a1a44', trim='#c79a3a'))
        if st >= 1: m.arms(20.6, (5, 3.4, 5), M(T_, '#5a6478' if not l else '#c79a3a')); (m.crown(M(T_, '#c79a3a'), ey, 32.2) if l else m.cube('head', (-4.6, 29.6, -4.6), (9.2, 3.4, 9.2), M(T_, '#5a6478', trim='#8fa2c8')))
        if st >= 2: m.orbit(G(ey) if l else b, 4 if l else 6, 10, 19, (2, 3, 1)); m.flames(M('slime', ey, alpha=170, glow=True), 32 if l else 33, .7)
    elif r == 'fairy':
        w = M('slime', ['#b8f0e0', '#c8d8ff', '#ffd0f0'][st], alpha=140)
        for sg, n in ((-1, 'rWingR'), (1, 'rWingL')):
            m.bone(n, (sg*1, 20, 2.2), 'body'); W = 8+st*2.4; o = lambda x, wd: x if sg > 0 else -x-wd; FL = (lambda c: flipu(c)) if sg < 0 else (lambda c: c); m.cube(n, (o(1, W), 17, 2.4), (W, 10+st*2, 0), w, rot=[0, 0, -sg*8], pivot=[sg, 20, 2.4], cut=FL(FAIRY_U)); m.bone(n+'Tip', (sg*1, 19, 2.2), 'body', rot=[0, 0, 0]); m.cube(n+'Tip', (o(1, W*.75), 11, 2.6), (W*.75, 8+st, 0), w, rot=[0, 0, sg*8], pivot=[sg, 19, 2.6], cut=FL(FAIRY_L))
        m.pair('head', 1, 31.6, -3, (.7, 4.5, .7), M('plain', '#5a4a6a'), (18, 0, 14)); m.pair('head', 1.8, 35.6, -4.8, (1.6, 1.6, 1.6), G(['#8affd0', '#a0c0ff', '#ff9ae0'][st]))
        if st >= 1: m.cube('head', (-4.5, 30.6, -4.5), (9, 1.4, 9), M(F_, '#6fae5a', deco=[('sides', 1, 0, 2, 1, '#ff9ae0'), ('sides', 5, 0, 2, 1, '#ffe08a')]))
        if st >= 2: m.orbit(G('#ffb0f0'), 6, 9, 19, (1, 1, 1))
    elif r == 'werewolf':
        fu = M(F_, ['#5a5048', '#3c4454', '#d8dce8'][st]); m.cat(fu, '#8a6a5a', 4+st*.6); m.tail(fu, 3, 3, 5, 36); m.arms(9.8, (4.7, 5+st*2, 4.7), fu, inflate=.15)
        if st >= 1: m.cube('head', (-2, 24.4, -7.6), (4, 3, 4), dict(fu, deco=[('north', 1, 0, 2, 1, '#1a1414')])); m.cube('body', (-4.8, 19, -2.8), (9.6, 5.4, 5.6), fu)
        if st >= 2: mane(m, fu, 1.); m.cube('head', (-1, 29.6, -4.7), (2, 2, .6), G('#a0c8ff'))
    elif r == 'automaton':
        br = M(T_, ['#a88448', '#9aa8b8', '#e8eef6'][st]); gl = ['#ff9a3a', '#4ae0ff', '#ff5af0'][st]; m.pair('head', 3.9, 26.4, -1.5, (1.4, 3, 3), br); m.cube('head', (3.9, 29, -.4), (.8, 5, .8), br); m.cube('body', (-1.8, 18, -2.7), (3.6, 3.6, .9), M(T_, '#3a3428', deco=[('north', 1, 1, 2, 2, gl, 1)])); m.arms(11.4, (4.7, 1.4, 4.7), M(T_, '#4a4438', deco=[('sides', 0, 0, 5, 1, gl, 1)])); m.arms(17, (4.7, 1.4, 4.7), br)
        if st >= 1: m.arms(20.6, (5.2, 3.6, 5.2), br); m.cube('body', (-3, 13, 2), (6, 10, 3), br); m.pair('body', 1, 11, 2.6, (1.8, 3, 1.8), M(T_, '#4a4438', deco=[('down', 0, 0, 2, 2, gl, 1)]))
        if st >= 2: m.halo(G(gl), 34.5, 4.2, spikes=1); m.wings(M(T_, '#c8d4e4', deco=[('sides', 1, 1, 6, 1, gl, 1)]), 14, 6, bone=br, feather=4)
    return m
def form(k):
    m = PM(f'form_{k}'); W = lambda c, a=165: M('slime', c, alpha=a, glow=False)
    if k == 'heros_radiance': m.halo(G('#ffe28a'), 35, 5.6, spikes=1); m.wings(M('slime', '#ffe9a0', alpha=130), 18, 9, glow=G('#fff4c0')); m.arms(20.4, (5.6, 4, 5.6), M(T_, '#fff4d8', trim='#e8c050')); m.orbit(G('#ffe28a'), 4, 12, 18, (1, 7, 1))
    if k == 'sylvan_avatar': m.pair('head', 2, 31, -1, (1.4, 8, 1.4), M('wood', '#8a6a40'), (-10, 0, 24)); m.pair('head', 5, 36, -1, (1.2, 5, 1.2), M('wood', '#8a6a40'), (0, 0, 58)); m.arms(19.6, (6, 5, 6), M(F_, '#5f9c3c')); m.wings(M('membrane', '#6fc050'), 15, 9); m.orbit(G('#a8ff8a'), 8, 11, 17, (2, 1, 3))
    if k == 'eclipse_blade': m.halo(G('#8a3ae0'), 27, 7.4, spikes=1); m.orbit(M(T_, '#2a1c44', deco=[('sides', 0, 2, 1, 6, '#c060ff', 1)]), 6, 12, 19, (1, 9, 2)); m.back(M(C_, '#120a20', trim='#c060ff'), ln=21, w=11)
    if k == 'titan_forge': a = M(T_, '#4a4e58', trim='#ff7a2a'); m.arms(18.4, (7, 6, 7), a); m.arms(8.6, (6, 6, 6), M(T_, '#4a4e58', deco=[('sides', 1, 2, 4, 1, '#ff7a2a', 1)])); m.cube('body', (-5, 12, -3.2), (10, 12, 6.4), M(T_, '#5a5e68', deco=[('north', 3, 3, 4, 4, '#ff7a2a', 1)])); m.flames(M('slime', '#ff8a2a', alpha=170, glow=True), 33, .9); m.pair('body', 2, 22, 3, (2, 7, 2), M(T_, '#3a3e48', deco=[('up', 0, 0, 2, 2, '#ff7a2a', 1)]))
    if k == 'beast_king': fu = M(F_, '#f0a828'); mane(m, fu, 1.3); m.tail(fu, 4, 3.4, 6, tip=M(F_, '#ffffff')); m.arms(8.4, (5.4, 6, 5.4), fu); [m.cube(b, (s*6-2+i*1.5, 6.4, -2.8), (.9, 3, .9), G('#ffe08a')) for b, s in (('rightArm', -1), ('leftArm', 1)) for i in range(3)]
    if k == 'demon_awakening': h = M(B_, '#1c1018', top='#ff3f5a'); m.horn(h, 2.6, 4, (2.8, 4.4, 2.8), 48); m.wings(M('membrane', '#8a1830'), 26, 15, bone=h, glow=G('#ff3f5a')); m.arms(19.4, (6, 5, 6), M(B_, '#1c1018', deco=[('sides', 1, 2, 4, 1, '#ff3f5a', 1)])); m.tail(M('scale', '#3a0c18'), 4, 2.4, 6, tip=G('#ff3f5a'))
    if k == 'true_vampire': m.wings(M('membrane', '#5a0c20'), 28, 13, bone=M(B_, '#120810'), glow=G('#ff2a4a')); m.orbit(M('slime', '#c01028', alpha=190), 7, 10, 18, (1.6, 1.6, 1.6)); m.back(M(C_, '#0c0408', trim='#ff2a4a', trimw=2), ln=22, w=12); m.halo(G('#ff2a4a'), 34, 4.4, spikes=1)
    if k == 'oni_rage': h = G('#ff6a2a'); m.pair('head', 1.2, 31, -4, (2.4, 8, 2.4), h, (20, 0, 12)); m.arms(9, (5.4, 14, 5.4), M(S_, '#a01c14', deco=[('sides', 1, 3, 1, 8, '#ffb040', 1), ('sides', 4, 2, 1, 5, '#ffb040', 1)]), inflate=.1); m.flames(M('slime', '#ff5a2a', alpha=170, glow=True), 32, 1.2); [m.cube('body', (9*math.cos(a)-1.8, 20+9*math.sin(a), 4), (3.6, 3.6, 1.2), M(T_, '#d9a834', deco=[('south', 1, 1, 2, 2, '#ff6a2a', 1)])) for a in (.1, .75, 1.3, 1.84, 2.4, 3.04)]
    if k == 'dragonification': sc = M('scale', '#a02820'); m.horn(M(B_, '#f0e4c8'), 2.6, 3, (2.4, 5, 2.4), 42, 30.6, 1, back=2); m.wings(M('membrane', '#e0502a'), 30, 17, bone=sc, glow=G('#ffb040')); m.tail(sc, 5, 4.4, 6.4, 34); m.cube('head', (-3, 24, -9), (6, 4.4, 5), sc); m.arms(8.4, (5.6, 9, 5.6), sc); m.cube('body', (-4.8, 12, -2.8), (9.6, 12.4, 5.6), dict(sc, deco=[('north', 3, 3, 4, 4, '#ffb040', 1)])); m.legs(0, (5, 9, 5), sc)
    if k == 'slime_sovereign': sl = M('slime', '#8a4af0', alpha=125); m.cube('body', (-8, 6, -8), (16, 14, 16), sl); m.cube('body', (-6, 2, -6), (12, 4, 12), sl); m.crown(M(T_, '#f0c040'), '#ff5af0', 34); m.orbit(M('slime', '#c08aff', alpha=180), 6, 13, 16, (3.4, 3.4, 3.4)); m.cube('head', (-4.7, 23.5, -4.7), (9.4, 9.4, 9.4), sl)
    if k in ('angelic_ascension', 'fallen_descent'):
        f = k[0] == 'f'; w = M(F_, '#1c1626' if f else '#fffdf4', trim='#ff3f6a' if f else '#ffe08a', trimw=2); g = G('#ff3f6a' if f else '#fff0a0'); m.halo(g, 35, 6, broken=f, spikes=1); m.wings(w, 28, 15, feather=5, glow=g)
        for j in (0, 1):
            for sg, n in ((-1, f'rW{j}R'), (1, f'rW{j}L')): m.bone(n, (sg*1.5, 18-j*4, 2.6), 'body', rot=[0, -sg*18, sg*(20+j*26)]); L = 18-j*4; m.cube(n, (1.5 if sg > 0 else -1.5-L, 7.4-j*4, 3), (L, 11, 0), M('feather', '#1c1626' if f else '#fffdf4', grad='#ff3f6a' if f else '#ffe08a'), cut=(flipu if sg < 0 else (lambda c: c))(featherwing(((0, .8), (.4, 1), (1, .5)), 7)))
        m.orbit(g, 4, 12, 18, (1, 8, 1))
    if k == 'spirit_avatar': m.cube('head', (-5.4, 23, -5.4), (10.8, 10.8, 10.8), W('#8ad4ff', 90)); m.cube('body', (-5.6, 10, -3.6), (11.2, 14.6, 7.2), W('#8ad4ff', 80)); m.flames(M('slime', '#a0e8ff', alpha=160, glow=True), 33, 1.3); m.orbit(G('#a0e8ff'), 9, 12, 18, (1.6, 4, 1.6)); m.back(M('slime', '#a0e0ff', alpha=120), ln=22, w=13)
    if k == 'bone_emperor': b = M(B_, '#efe6cc'); m.crown(b, '#6ad0ff', 33, 7); m.arms(19, (6.4, 5.4, 6.4), dict(b, deco=[('sides', 1, 1, 2, 2, '#101018'), ('sides', 4, 1, 2, 2, '#101018')])); [m.pair('body', 4.6, 13+i*3.4, 1, (7-i*.6, 1.2, 1.2), b, (0, 24, 24)) for i in range(3)]; m.orbit(M(B_, '#d8d0b4'), 6, 12, 18, (1.4, 9, 1.4)); m.back(M(C_, '#1c2a4a', trim='#6ad0ff'), ln=21, w=11)
    if k == 'lich_ascendant': m.crown(M(T_, '#d9a834'), '#58ff8a', 33, 7); m.flames(M('slime', '#58ff8a', alpha=170, glow=True), 34, 1.2); m.orbit(M(C_, '#e8dcb8', deco=[('sides', 1, 1, 2, 1, '#58ff8a', 1), ('sides', 1, 3, 2, 1, '#58ff8a', 1)]), 6, 13, 19, (4, 5, 1)); m.halo(G('#58ff8a'), 24, 9); m.back(M(C_, '#120a24', trim='#58ff8a', trimw=2), ln=23, w=13)
    if k == 'fairy_queen':
        for sg, n in ((-1, 'rWingR'), (1, 'rWingL')):
            m.bone(n, (sg, 20, 2.2), 'body'); o = lambda x, wd: x if sg > 0 else -x-wd
            for ln, h, y, rr, c in ((20, 15, 19, -16, '#ffb8f0'), (16, 10, 9, 14, '#c0c8ff')): m.cube(n, (o(1, ln), y, 2.4), (ln, h, 0), M('slime', c, alpha=170), rot=[0, 0, sg*rr], pivot=[sg, 20, 2.4], cut=(flipu if sg < 0 else (lambda c: c))(FAIRY_U if rr < 0 else FAIRY_L))
        m.crown(G('#ffd0f4'), '#ffffff', 32.6, 7); m.orbit(G('#ffb0f0'), 10, 12, 18, (1.2, 1.2, 1.2))
    if k == 'lunar_beast': fu = M(F_, '#c8d4ec'); m.cat(fu, '#8aa0c8', 6); mane(m, fu, 1.); m.cube('head', (-2.6, 24, -8.6), (5.2, 4, 5), dict(fu, deco=[('north', 2, 0, 2, 1, '#101420')])); m.arms(7.4, (6, 15, 6), fu, inflate=.1); [m.cube(b, (s*6-2.4+i*1.7, 4.4, -3), (1, 4, 1), G('#a0c8ff')) for b, s in (('rightArm', -1), ('leftArm', 1)) for i in range(3)]; m.tail(fu, 4, 4, 6, 30); m.halo(G('#c8e0ff'), 38, 5)
    if k == 'overdrive': a = M(T_, '#d8e0ec', deco=[('sides', 0, 1, 7, 1, '#ff5af0', 1)]); m.arms(18.6, (7, 5.6, 7), a); m.arms(8.6, (6, 7, 6), a); m.wings(M(T_, '#c8d4e4', deco=[('sides', 1, 2, 9, 1, '#ff5af0', 1)]), 22, 8, bone=a, feather=5, glow=G('#ff5af0')); m.halo(G('#ff5af0'), 36, 5, spikes=1); m.legs(0, (5.4, 8, 5.4), a); m.cube('body', (-4.8, 13, -3), (9.6, 11, 6), M(T_, '#d8e0ec', deco=[('north', 3, 3, 4, 4, '#ff5af0', 1)]))
    if k == 'berserker': m.flames(M('slime', '#ff2a1a', alpha=180, glow=True), 32, 1.6); m.arms(9, (5, 14, 5), M('slime', '#ff2a1a', alpha=110), inflate=.4); m.cube('head', (-4.6, 26, -5), (9.2, 3, 1), M(B_, '#2a0c0c', deco=[('north', 1, 1, 2, 1, '#ff3b1f', 1), ('north', 6, 1, 2, 1, '#ff3b1f', 1)])); m.orbit(M('slime', '#a01010', alpha=170, glow=True), 5, 10, 16, (1, 5, 1))
    if k == 'elemental_manifestation': m.bone('rOrbit', (0, 18, 0), 'root'); [m.cube('rOrbit', (12*math.cos(a)-1.8, 16+(i % 2)*4, 12*math.sin(a)-1.8), (3.6, 3.6, 3.6), G(c), rot=[35, 45, 0]) for i, (a, c) in enumerate(zip([k_/6*6.283 for k_ in range(6)], ('#ff6a12', '#2b9be8', '#86dcb4', '#c9a566', '#ffe95c', '#c4f0ff')))]; m.halo(G('#ffffff'), 35, 5.4); m.wings(M('slime', '#c8f0ff', alpha=130), 20, 12, glow=G('#ffb040'))
    if k == 'ultimate_awakening': g = G('#f0e0ff'); m.halo(g, 27, 9.4, spikes=1); m.halo(G('#c090ff'), 35, 5); m.wings(M('slime', '#c8a0ff', alpha=150), 30, 14, feather=5, glow=g); m.orbit(G('#e8d0ff'), 8, 14, 18, (1.4, 8, 1.4)); m.crown(g, '#ffffff', 33, 7)
    return m
def build():
    geo, tex = {}, {}; ids_g, ids_t = [], []
    for r in RACES:
        for st in range(3):
            n = f'race_{r}_{st}'; m = race(r, st)
            if not any(b['cubes'] for b in m.bones.values()): m.cube('body', (0, 20, 0), (.01, .01, .01), M('plain', '#000000'))
            m.write(tex=n); geo[n] = f'geometry.isekai.{n}'; tex[n] = f'textures/entity/isekai/{n}'; ids_g.append(f'Geometry.{n}'); ids_t.append(f'Texture.{n}')
    fg, ft = [], []
    for k in FORMS[1:]: n = f'form_{k}'; form(k).write(tex=n); geo[n] = f'geometry.isekai.{n}'; tex[n] = f'textures/entity/isekai/{n}'; fg.append(f'Geometry.{n}'); ft.append(f'Texture.{n}')
    d = json.load(open(SAMPLES+'/resource_pack/entity/player.entity.json')); e = d['minecraft:client_entity']['description']
    e['geometry'].update(geo); e['textures'].update(tex); e['materials'].update(isk_parts='entity_emissive_alpha', isk_glass='entity_alphablend')
    e['animations']['isk_parts'] = 'animation.isekai.player.parts'; third = "!variable.is_first_person && !variable.map_face_icon && !query.is_spectator && !query.is_invisible"
    e['scripts']['animate'] = [*e['scripts']['animate'], {'isk_parts': f"{third} && (query.property('isekai:look') > 0 || query.property('isekai:form') > 0)"}]
    glass = [RACES.index('slime'), RACES.index('spirit'), RACES.index('fairy')]
    isg = '('+' || '.join(f"math.floor((query.property('isekai:look')-1)/3) == {i}" for i in glass)+')'; gf = [FORMS.index(x) for x in ('heros_radiance', 'slime_sovereign', 'spirit_avatar', 'fairy_queen', 'berserker', 'elemental_manifestation', 'ultimate_awakening', 'true_vampire')]
    fgl = '('+' || '.join(f"query.property('isekai:form') == {i}" for i in gf)+')'
    e['render_controllers'] += [{'controller.render.isekai.race': f"{third} && query.property('isekai:look') > 0"}, {'controller.render.isekai.form': f"{third} && query.property('isekai:form') > 0"}]
    wj(RP+'/entity/player.entity.json', d)
    rc = lambda n, g, t, idx, gl: {'arrays': {'geometries': {'Array.geo': g}, 'textures': {'Array.tex': t}, 'materials': {'Array.mat': ['Material.isk_parts', 'Material.isk_glass']}}, 'geometry': f'Array.geo[{idx}]', 'materials': [{'*': f'Array.mat[{gl}]'}], 'textures': [f'Array.tex[{idx}]']}
    wj(RP+'/render_controllers/isk_player.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': {'controller.render.isekai.race': rc('race', ids_g, ids_t, "query.property('isekai:look')-1", isg), 'controller.render.isekai.form': rc('form', fg, ft, "query.property('isekai:form')-1", fgl)}})
    s = re.sub(r'(?m)^\s*//.*$', '', open(SAMPLES+'/behavior_pack/entities/player.json').read()); b = json.loads(s)
    b['minecraft:entity']['description']['properties'] = {'isekai:look': {'type': 'int', 'range': [0, 54], 'default': 0, 'client_sync': True}, 'isekai:form': {'type': 'int', 'range': [0, len(FORMS)-1], 'default': 0, 'client_sync': True}}
    fam = b['minecraft:entity']['components'].get('minecraft:type_family'); wj(BP+'/entities/player.json', b); print('player parts', len(ids_g), len(fg), fam)
if __name__ == '__main__':
    import sys; build(); base = SAMPLES+'/resource_pack/textures/entity/steve.png'

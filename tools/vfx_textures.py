"""Procedural VFX sprite atlases. One 256x256 atlas per element:
 y   0-31  : 8 x 32px flipbook A (body sprite)
 y  32-63  : 8 x 32px flipbook B (signature debris / motif)
 y  64-127 : 64px shock ring | 64px soft glow | 64px impact star | 64px streak (tall)
 y 128-255 : 128px rune circle | 128px special"""
import math, zlib
from common import *
rng0 = np.random.default_rng(77)

ELEMENTS = {  # palette dark -> hot
 'fire':      ['#4a0d02', '#b32506', '#ff6a12', '#ffb52e', '#fff3b0'],
 'water':     ['#062a5c', '#0f5fae', '#2b9be8', '#7fd6ff', '#eafcff'],
 'wind':      ['#1d5a4a', '#3fa37f', '#86dcb4', '#c9f7de', '#ffffff'],
 'earth':     ['#2e1f12', '#5f4327', '#94703f', '#c9a566', '#f3dfae'],
 'lightning': ['#2a1466', '#5b3be0', '#8f7bff', '#ffe95c', '#ffffff'],
 'ice':       ['#123a66', '#3a82c4', '#7cc8f0', '#c4f0ff', '#ffffff'],
 'light':     ['#7a5412', '#d69a2a', '#ffd766', '#fff1b8', '#ffffff'],
 'darkness':  ['#07030f', '#1d0b36', '#3f1a6e', '#7a3bc2', '#c99bff'],
 'space':     ['#0a0730', '#2a1b8a', '#5a43e6', '#a88cff', '#f1eaff'],
 'gravity':   ['#050510', '#23104a', '#5a2391', '#b14be0', '#ffc9ff'],
 'time':      ['#1c3a3a', '#2f7d78', '#58c9b9', '#e7d48a', '#fffbe0'],
 'healing':   ['#0d4a24', '#1f9447', '#54dc77', '#b2ffb8', '#ffffff'],
 'summoning': ['#4a0a3c', '#a01f82', '#ea4cc0', '#ffa4e6', '#fff0fc'],
 'necromancy':['#0b1f10', '#235c2c', '#5fae3a', '#b6ee5a', '#f3ffd0'],
 'blood':     ['#1f0206', '#5e0712', '#a80f1f', '#e83a44', '#ffb0a8'],
 'spirit':    ['#0a2350', '#2459b8', '#4fa8f5', '#a4e4ff', '#f4ffff'],
 'chaos':     ['#1a0520', '#7a0f5a', '#ff2e6e', '#39f0d0', '#fbff6a'],
}
ELS = list(ELEMENTS)

def grad(name_or_pal, v, a):
    pal = ELEMENTS[name_or_pal] if isinstance(name_or_pal, str) else name_or_pal
    cs = np.array([hexc(c) for c in pal], float); v = np.clip(v, 0, 1)*(len(cs)-1)
    i = np.minimum(v.astype(int), len(cs)-2); f = (v-i)[..., None]
    rgb = cs[i]*(1-f)+cs[i+1]*f
    return Image.fromarray(np.dstack([rgb, np.clip(a, 0, 1)*255]).astype(np.uint8), 'RGBA')

def grid(n):
    c = (np.arange(n)+.5)/n*2-1; return np.meshgrid(c, c)
def rot(x, y, a): return x*math.cos(a)+y*math.sin(a), -x*math.sin(a)+y*math.cos(a)

SS = 4
def draw(n, fn):
    im = Image.new('L', (n*SS, n*SS), 0); d = ImageDraw.Draw(im); fn(d, n*SS); return np.asarray(im.resize((n, n), Image.LANCZOS), float)/255
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float)/255
def glowed(a, r=2.2, k=.9): return np.clip(a+blur(a, r)*k, 0, 1)
def poly(d, pts, s, fill=255): d.polygon([((x+1)/2*s, (y+1)/2*s) for x, y in pts], fill=fill)
def line(d, pts, s, w, fill=255): d.line([((x+1)/2*s, (y+1)/2*s) for x, y in pts], fill=fill, width=max(1, int(w*s/64)), joint='curve')
def circ(d, x, y, r, s, w=None, fill=255):
    b = [(x-r+1)/2*s, (y-r+1)/2*s, (x+r+1)/2*s, (y+r+1)/2*s]
    if w is None: d.ellipse(b, fill=fill)
    else: d.ellipse(b, outline=fill, width=max(1, int(w*s/64)))

# ---- flipbook A: body sprites -------------------------------------------------
def fb_flame(el, i, r):
    x, y = grid(32); t = i/7; n = noise(32, 64, 12, r)[(i*5) % 32:(i*5) % 32+32]
    w = .62*(1-t*.55); body = 1-(np.abs(x+.25*(n-.5)*(1-y))/np.maximum(.05, w*np.clip((1.05+y)*.75, 0, 1)*np.clip(1.3-y*.55, 0, 1)))
    v = np.clip(body*1.5, 0, 1)*np.clip(1.25-t*.9+(n-.5)*1.6*(.3+t), 0, 1)*np.clip((1-y)*3, 0, 1)
    return grad(el, v**.8*(1-t*.35), np.clip(v*2.2, 0, 1)*(1-t*.5))
def fb_drop(el, i, r):
    a = i/7; f = lambda d, s: (circ(d, 0, .25, .42-.1*a, s), poly(d, [(-.36+.1*a, .1), (0, -.75+.2*a), (.36-.1*a, .1)], s))
    m = draw(32, f); x, y = grid(32); hi = np.exp(-((x+.15)**2+(y-.1)**2)*18)
    return grad(el, .45+.25*y*-1+hi*.8, m*.9)
def fb_leafswirl(el, i, r):
    x, y = grid(32); x, y = rot(x, y, i/8*2*math.pi); R = np.hypot(x, y); A = np.arctan2(y, x)
    v = np.exp(-((R-.35-.16*A/math.pi)/.075)**2)*np.clip((A+math.pi)/(2*math.pi), 0, 1)+.8*np.exp(-((R-.68-.12*A/math.pi)/.05)**2)*np.clip((A+math.pi)/(2*math.pi), 0, 1)**2
    return grad(el, .35+v*.65, v)
def fb_rock(el, i, r):
    q = np.random.default_rng(100+i); n = 7; pts = [((.55+.3*q.random())*math.cos(k/n*2*math.pi+i), (.55+.3*q.random())*math.sin(k/n*2*math.pi+i)) for k in range(n)]
    m = draw(32, lambda d, s: poly(d, pts, s)); x, y = grid(32); nn = noise(32, 32, 8, q)
    facet = draw(32, lambda d, s: (poly(d, [pts[0], pts[1], pts[2], (0, 0)], s, 255), poly(d, [pts[3], pts[4], (0, 0)], s, 120)))
    return grad(el, .25+.35*nn+.35*facet-.15*y, (m > .5)*1.)
def bolt(r, x0, y0, x1, y1, depth=5, amp=.35):
    p = [(x0, y0), (x1, y1)]
    for _ in range(depth):
        q = [p[0]]
        for a, b in zip(p, p[1:]):
            q += [((a[0]+b[0])/2+(r.random()-.5)*amp, (a[1]+b[1])/2+(r.random()-.5)*amp*.5), b]
        p = q; amp *= .5
    return p
def fb_arc(el, i, r):
    q = np.random.default_rng(40+i); a = q.random()*6.28; c, s_ = math.cos(a), math.sin(a)
    def f(d, s):
        line(d, bolt(q, -.85*c, -.85*s_, .85*c, .85*s_, amp=.7), s, 3)
        line(d, bolt(q, 0, 0, .7*math.cos(a+1.3), .7*math.sin(a+1.3), amp=.5), s, 2)
    m = draw(32, f); g = glowed(m, 2, 1.1); return grad(el, .3+m*.8, g)
def fb_crystal(el, i, r):
    a = i/8*math.pi; w = .2+.18*abs(math.cos(a)); f = lambda d, s: poly(d, [(0, -.9), (w, -.25), (w*.7, .6), (0, .9), (-w*.7, .6), (-w, -.25)], s)
    m = draw(32, f); x, y = grid(32); side = np.clip(.5+x*1.8*math.cos(a), 0, 1)
    return grad(el, .35+.6*side, m*(.7+.3*side))
def fb_mote(el, i, r):
    x, y = grid(32); R = np.hypot(x, y); k = .5+.5*math.cos(i/8*2*math.pi)
    ray = np.exp(-np.abs(x)*(14-6*k))*np.exp(-np.abs(y)*(2.2+k))+np.exp(-np.abs(y)*(14-6*k))*np.exp(-np.abs(x)*(2.2+k))
    v = np.exp(-(R/.24)**2)+ray*.9; v = v*np.clip((1-R)*3, 0, 1); return grad(el, .35+v*.7, v)
def fb_wisp(el, i, r):
    x, y = grid(32); n = noise(32, 32, 10, np.random.default_rng(9)); n2 = np.roll(n, i*4, 0)
    R = np.hypot(x*1.05+.35*(n2-.5)*(1.2-y), y*.85-.1); t = i/7
    v = np.clip(1.15-R*1.5-(n2-.5)*1.1, 0, 1); return grad(el, v*.95, np.clip(v*1.9, 0, 1)*(1-t*.55))
def fb_star4(el, i, r):
    x, y = grid(32); x, y = rot(x, y, i/8*math.pi/2); v = np.clip(1-(np.abs(x)**.5+np.abs(y)**.5)*1.02, 0, 1)*3; v = np.clip(v, 0, 1)
    g = np.exp(-(np.hypot(x, y)/.35)**2)*.6; return grad(el, .4+v*.6, np.clip(v+g, 0, 1))
def fb_orb(el, i, r):
    x, y = grid(32); R = np.hypot(x, y); A = np.arctan2(y, x)+i/8*2*math.pi
    core = 1/(1+np.exp((R-.42)*26)); rim = np.exp(-((R-.5)/.09)**2)*(.7+.3*np.sin(A*3)); hal = np.exp(-(R/.6)**2)*.35
    return grad(el, np.clip(rim*1.1+hal*.6, 0, 1)*(1-core*.9), np.clip(core+rim+hal, 0, 1)*np.clip((1-R)*4, 0, 1))
def fb_clock(el, i, r):
    a = i/8*2*math.pi
    def f(d, s):
        circ(d, 0, 0, .82, s, 5); line(d, [(0, 0), (.6*math.sin(a), -.6*math.cos(a))], s, 5); line(d, [(0, 0), (.4*math.sin(a/3+1), -.4*math.cos(a/3+1))], s, 5)
        for k in range(12): c, z = math.cos(k*math.pi/6), math.sin(k*math.pi/6); line(d, [(.68*c, .68*z), (.8*c, .8*z)], s, 3)
    m = draw(32, f); return grad(el, .45+m*.45, glowed(m, 1.4, .6))
def fb_petal(el, i, r):
    a = i/8*2*math.pi; w = .18+.2*abs(math.sin(a)); pts = [(w*math.sin(k/12*math.pi), -.8+1.6*k/12) for k in range(13)]+[(-w*math.sin(k/12*math.pi), .8-1.6*k/12) for k in range(13)]
    m = draw(32, lambda d, s: poly(d, pts, s)); x, y = grid(32); vein = np.exp(-(x*14)**2)*.35; return grad(el, .55-.25*y+vein, m)
def fb_sigil(el, i, r):
    a = i/8*math.pi/2
    def f(d, s):
        for k, R in ((0, .85), (1, .5)):
            p = [(R*math.cos(a*(1-2*k)+j*math.pi/2), R*math.sin(a*(1-2*k)+j*math.pi/2)) for j in range(5)]; line(d, p, s, 5)
        circ(d, 0, 0, .14, s)
    m = draw(32, f); return grad(el, .5+m*.4, glowed(m, 1.6, .7))
def fb_skull(el, i, r):
    b = .04*math.sin(i/8*2*math.pi); x, y = grid(32)
    def f(d, s):
        circ(d, 0, -.2+b, .5, s); d.rectangle([s*.34, s*(.55+b/2), s*.66, s*(.78+b/2)], fill=255)
        for ex in (-.2, .2): circ(d, ex, -.12+b, .15, s, fill=0)
        poly(d, [(0, .05+b), (.07, .2+b), (-.07, .2+b)], s, 0)
        for k in range(3): d.line([s*(.42+.08*k), s*.7, s*(.42+.08*k), s*.8], fill=0, width=3)
    m = draw(32, f); w = np.clip(noise(32, 32, 8, np.random.default_rng(i//2+5))*np.exp(-(np.hypot(x, y*.8)/.75)**4)*1.1, 0, 1)
    return grad(el, .25+m*.65, np.clip(m+w*.55, 0, 1))
def fb_blooddrop(el, i, r):
    q = np.random.default_rng(300+i)
    def f(d, s):
        circ(d, 0, 0, .34, s)
        for _ in range(6): a = q.random()*6.28; R = .35+.45*q.random(); circ(d, R*math.cos(a), R*math.sin(a), .06+.1*q.random(), s); line(d, [(0, 0), (R*math.cos(a), R*math.sin(a))], s, 5)
    m = draw(32, f); x, y = grid(32); return grad(el, .4+.45*np.exp(-((x+.12)**2+(y+.14)**2)*30)+.1*-y, m)
def fb_foxfire(el, i, r):
    im = np.asarray(fb_flame(el, i, r), float); x, y = grid(32); core = np.exp(-(((x)/.25)**2+((y-.45)/.3)**2))
    base = grad(el, np.clip(im[..., 3]/255*.55+core*.6, 0, 1), np.clip(im[..., 3]/255*.8+core, 0, 1)*(1-i/14)); return base
def fb_glitch(el, i, r):
    q = np.random.default_rng(900+i); v = np.zeros((32, 32)); a = np.zeros((32, 32))
    for _ in range(9):
        w, h = q.integers(3, 16), q.integers(1, 6); X, Y = q.integers(2, 30-w), q.integers(3, 28-h); c = q.choice([.25, .5, .75, 1.]); v[Y:Y+h, X:X+w] = c; a[Y:Y+h, X:X+w] = 1
    return grad(el, v, a)
# flipbook B secondary motifs
def fb_ember(el, i, r):
    x, y = grid(32); R = np.hypot(x, y*(1+.4*math.sin(i))); v = np.exp(-(R/(.38-.03*i))**2); return grad(el, .4+v*.6, v)
def fb_bubble(el, i, r):
    x, y = grid(32); R = np.hypot(x, y); q = .5+.04*i; v = np.exp(-((R-q)/.07)**2)+np.exp(-((x+.22)**2+(y+.25)**2)*60); return grad(el, .55+.45*v, np.clip(v, 0, 1)*(1 if i < 7 else .3)+.12*(R < q))
def fb_dust(el, i, r):
    x, y = grid(32); n = noise(32, 32, 10, np.random.default_rng(60+i//2)); R = np.hypot(x, y)/(.55+.06*i); v = np.clip(1-R-(n-.5)*.9, 0, 1); return grad(el, .3+.5*n+.15*-y, np.clip(v*1.6, 0, 1)*(1-i/9))
def fb_streaklet(el, i, r):   # horizontal: lookat_direction aligns sprite X to the direction
    y, x = grid(32); v = np.exp(-(x/.2)**2)*np.clip(1-np.abs(y)**1.5, 0, 1); return grad(el, .4+v*.6, v)
def fb_flake(el, i, r):
    a0 = i/8*math.pi/3
    def f(d, s):
        for k in range(6):
            a = a0+k*math.pi/3; c, z = math.cos(a), math.sin(a); line(d, [(0, 0), (.85*c, .85*z)], s, 5)
            for R in (.45, .65):
                for sg in (-1, 1): line(d, [(R*c, R*z), ((R+.18)*math.cos(a+sg*.28), (R+.18)*math.sin(a+sg*.28))], s, 4)
    m = draw(32, f); return grad(el, .6+m*.4, glowed(m, 1.2, .4))
def fb_feather(el, i, r):
    a = (i-4)/8*.8
    def f(d, s):
        for k in range(9):
            y = -.7+k*.16; w = .34*math.sin((k+1.2)/10*math.pi); line(d, [(a*y, y), (a*y+w, y+.16)], s, 5); line(d, [(a*y, y), (a*y-w, y+.16)], s, 5)
        line(d, [(-.8*a, -.8), (.9*a, .9)], s, 3)
    m = draw(32, f); return grad(el, .55+.45*m, m)
def fb_cross(el, i, r):
    k = 1-.05*abs(i-4); f = lambda d, s: (d.rounded_rectangle([s*(.5-.13*k), s*(.5-.38*k), s*(.5+.13*k), s*(.5+.38*k)], s*.05, fill=255), d.rounded_rectangle([s*(.5-.38*k), s*(.5-.13*k), s*(.5+.38*k), s*(.5+.13*k)], s*.05, fill=255))
    m = draw(32, f); return grad(el, .5+.45*m, glowed(m, 2, .7))
def fb_gear(el, i, r):
    a0 = i/8*math.pi/4
    def f(d, s):
        for k in range(8): a = a0+k*math.pi/4; poly(d, [(.9*math.cos(a-.12), .9*math.sin(a-.12)), (.9*math.cos(a+.12), .9*math.sin(a+.12)), (.5*math.cos(a+.25), .5*math.sin(a+.25)), (.5*math.cos(a-.25), .5*math.sin(a-.25))], s)
        circ(d, 0, 0, .64, s); circ(d, 0, 0, .3, s, fill=0)
    m = draw(32, f); x, y = grid(32); return grad(el, .55+.25*-y+.1*x, m)
def fb_bone(el, i, r):
    a = i/8*math.pi; c, z = math.cos(a), math.sin(a)
    def f(d, s):
        line(d, [(-.55*c, -.55*z), (.55*c, .55*z)], s, 11)
        for g in (-1, 1):
            for o in (-.17, .17): circ(d, g*.6*c-o*z, g*.6*z+o*c, .17, s)
    m = draw(32, f); x, y = grid(32); return grad(el, .8+.12*-y, m)
def fb_eye(el, i, r):
    o = [.1, .35, .6, .6, .6, .6, .35, .1][i]
    def f(d, s):
        p = [(-.85+1.7*k/16, -o*math.sin(k/16*math.pi)) for k in range(17)]+[(.85-1.7*k/16, o*math.sin(k/16*math.pi)) for k in range(17)]; poly(d, p, s); circ(d, 0, 0, min(.3, o), s, fill=60); circ(d, 0, 0, min(.12, o), s, fill=255)
    m = draw(32, f); return grad(el, m*.95, np.clip(blur(m, 1)*1.4, 0, 1))

FB = {'fire': (fb_flame, fb_ember), 'water': (fb_drop, fb_bubble), 'wind': (fb_leafswirl, fb_streaklet), 'earth': (fb_rock, fb_dust), 'lightning': (fb_arc, fb_streaklet),
 'ice': (fb_crystal, fb_flake), 'light': (fb_mote, fb_feather), 'darkness': (fb_wisp, fb_eye), 'space': (fb_star4, fb_sigil), 'gravity': (fb_orb, fb_streaklet), 'time': (fb_clock, fb_gear),
 'healing': (fb_petal, fb_cross), 'summoning': (fb_sigil, fb_mote), 'necromancy': (fb_skull, fb_bone), 'blood': (fb_blooddrop, fb_streaklet), 'spirit': (fb_foxfire, fb_star4), 'chaos': (fb_glitch, fb_star4)}

# ---- rune circles: each element has its own geometry -------------------------
GLYPH = [[(-.5, -1), (0, 0), (.5, -1)], [(-.5, 1), (-.5, -1), (.5, 0)], [(0, 1), (0, -1), (.6, -.4)], [(-.5, -1), (.5, 1), (.5, -1), (-.5, 1)], [(-.5, .9), (0, -1), (.5, .9), (-.35, .2), (.35, .2)], [(0, 1), (0, -1)], [(-.6, 0), (0, -1), (.6, 0), (0, 1), (-.6, 0)]]
def rune_circle(el, sides, star, rings, petals=0, n=128, seed=0, pal=None):
    q = np.random.default_rng(seed)
    def f(d, s):
        for R, w in rings: circ(d, 0, 0, R, s, w)
        k = 20
        for j in range(k):
            a = j/k*2*math.pi; g = GLYPH[q.integers(len(GLYPH))]; c, z = math.cos(a), math.sin(a)
            line(d, [(c*(.84+y*.05)-z*x*.05, z*(.84+y*.05)+c*x*.05) for x, y in g], s, .9)
        if sides:
            for off in range(star if star > 1 and sides % star == 0 else 1):
                pts = [(.72*math.cos(-math.pi/2+(j*star+off)*2*math.pi/sides), .72*math.sin(-math.pi/2+(j*star+off)*2*math.pi/sides)) for j in range(sides+1)]; line(d, pts, s, 1.2)
            for j in range(sides): a = -math.pi/2+j*2*math.pi/sides; circ(d, .72*math.cos(a), .72*math.sin(a), .075, s, 1.1)
        for j in range(petals):
            a = j/petals*2*math.pi; p = [(.42*math.sin(t/10*math.pi)*.38, .12+.5*t/10) for t in range(11)]
            for sg in (1, -1): line(d, [(sg*x*math.cos(a)-y*math.sin(a), sg*x*math.sin(a)+y*math.cos(a)) for x, y in p], s, 1.1)
    m = draw(n, f); g = blur(m, 2.4); x, y = grid(n)
    return grad(pal or el, .35+m*.6, np.clip(m*1.1+g*.75, 0, 1)*(np.hypot(x, y) < 1))
CIRC = {'fire': (3, 1, [(.96, 1.6), (.74, 1), (.3, 1)], 6), 'water': (0, 1, [(.96, 1.6), (.74, 1), (.55, .8), (.36, .8)], 5), 'wind': (0, 1, [(.96, 1.4), (.74, 1)], 8), 'earth': (4, 1, [(.96, 2), (.74, 1.2), (.4, 1.4)], 4),
 'lightning': (8, 3, [(.96, 1.6), (.74, 1)], 0), 'ice': (6, 2, [(.96, 1.6), (.74, 1), (.25, 1)], 6), 'light': (12, 5, [(.96, 1.6), (.74, 1)], 0), 'darkness': (5, 2, [(.96, 2), (.74, 1)], 0), 'space': (7, 3, [(.96, 1.6), (.74, .8), (.6, .8), (.2, 1)], 0),
 'gravity': (0, 1, [(.96, 2), (.74, 1.6), (.56, 1.2), (.4, .9), (.27, .7), (.17, .5)], 0), 'time': (12, 1, [(.96, 1.6), (.74, 1), (.15, 2)], 0), 'healing': (0, 1, [(.96, 1.4), (.74, .8), (.16, 1.5)], 6), 'summoning': (6, 2, [(.96, 1.8), (.74, 1), (.42, 1.2)], 0),
 'necromancy': (5, 1, [(.96, 1.8), (.74, 1), (.45, 1)], 5), 'blood': (3, 1, [(.96, 1.6), (.74, 1), (.36, 2)], 3), 'spirit': (0, 1, [(.96, 1.2), (.74, .8), (.5, .6)], 9), 'chaos': (8, 3, [(.96, 1.8), (.74, 1), (.33, 1.4)], 5)}

# ---- 128px specials -----------------------------------------------------------
def special(el):
    n = 128; x, y = grid(n); R = np.hypot(x, y); A = np.arctan2(y, x); q = np.random.default_rng(zlib.crc32(el.encode())); N = noise(n, n, 32, q, 4)
    if el in ('fire', 'spirit'):       # tall flame tongue
        w = .55*np.clip((1.02+y)*.7, 0, 1)*np.clip(1.25-y*.4, 0, 1); v = np.clip(1.25-np.abs(x+.5*(N-.5)*(1-y))/np.maximum(.03, w), 0, 1)*np.clip(1.3+(N-.5)*2-(-y+1)*.35, 0, 1); v *= np.clip((1-y)*8, 0, 1); return grad(el, v**.8, np.clip(v*1.8, 0, 1))
    if el == 'water':                  # curling wave column
        v = np.clip(1.1-np.abs(x)/(.45+.18*np.sin(y*6)), 0, 1); s = .5+.5*np.sin(y*22+x*9+N*8); e = np.clip((1-np.abs(y))*5, 0, 1); return grad(el, .3+.65*s*v, np.clip(v*1.6, 0, 1)*(.45+.55*s)*e)
    if el == 'wind':                   # tornado funnel
        w = .18+.6*(1-y)/2; v = np.clip(1.08-np.abs(x)/w, 0, 1); s = np.exp(-(((y*7+x*1.8/w+N*.8) % 1)-.5)**2*22); e = np.clip((1-np.abs(y))*6, 0, 1); return grad(el, .3+.7*s, np.clip(v*2.5, 0, 1)*(.12+.88*s)*e)
    if el in ('earth', 'ice'):         # cluster of spikes
        def f(d, s):
            for cx, h, w, c in ((-.45, .9, .3, 130), (.5, 1.05, .28, 150), (-.12, 1.75, .36, 255), (.22, 1.35, .3, 190)):
                poly(d, [(cx-w/2, 1), (cx+(cx*.35), 1-h), (cx+w/2, 1)], s, c)
        m = draw(n, f); lit = draw(n, lambda d, s: [poly(d, [(cx, 1), (cx+(cx*.35), 1-h), (cx+w/2, 1)], s, 255) for cx, h, w in ((-.45, .9, .3), (.5, 1.05, .28), (-.12, 1.75, .36), (.22, 1.35, .3))]); return grad(el, m*.62+lit*.28+(N-.5)*.35*(el == 'earth')-.1*y, (m > .3)*(1. if el == 'earth' else .88))
    if el == 'lightning':              # vertical strike
        q = np.random.default_rng(5)
        def f(d, s):
            main = bolt(q, .05, -1, 0, 1, 6, .7); line(d, main, s, 2.6)
            for k in (14, 26, 40): a = main[k]; line(d, bolt(q, a[0], a[1], a[0]+(q.random()-.5)*1.3, min(1, a[1]+.55), 4, .4), s, 1.3)
        m = draw(n, f); g = blur(m, 5); return grad(el, .25+m*.8+g*.35, np.clip(m*1.2+g*1.5, 0, 1))
    if el == 'light':                  # radiant beam column
        v = np.exp(-(x/.22)**2)+.4*np.exp(-(x/.55)**2)+.25*np.exp(-((np.abs(x)-.42)/.03)**2); e = np.clip((1-np.abs(y))*6, 0, 1); return grad(el, .3+v*.65, np.clip(v, 0, 1)*e)
    if el == 'darkness':               # grasping tendrils
        def f(d, s):
            for k in range(7):
                cx = -.75+k*.25; h = .9+.7*q.random(); p = [(cx+.13*math.sin(t*.7+k*1.9)*(t/9), 1-h*t/12) for t in range(13)]
                for a, b, t in zip(p, p[1:], range(12)): line(d, [a, b], s, 9*(1-t/13)+1)
        m = draw(n, f); g = blur(m, 6); return grad(el, .12+.35*g+.55*np.clip(g-m, 0, 1), np.clip(m+g*.9, 0, 1))
    if el == 'space':                  # portal vortex
        s = .5+.5*np.sin(A*5+np.log(R+.05)*7); d_ = 1/(1+np.exp((R-.8)*30)); rim = np.exp(-((R-.82)/.05)**2); star = (q.random((n, n)) > .992)*1.; return grad(el, np.clip(s*.5*R+rim+star, 0, 1), np.clip(d_*(.85)+rim, 0, 1))
    if el == 'gravity':                # black hole + accretion
        core = 1/(1+np.exp((R-.3)*60)); ph = np.exp(-((R-.34)/.035)**2); ds = np.exp(-((np.hypot(x, y*3.4)-.68)/.17)**2)*(.6+.4*np.sin(A*7+N*6)); return grad(el, np.clip(ph+ds*.85, 0, 1)*(1-core), np.clip(core+ph+ds, 0, 1)*np.clip((1-R)*6, 0, 1))
    if el == 'time':                   # ornate clock
        def f(d, s):
            circ(d, 0, 0, .95, s, 2.4); circ(d, 0, 0, .78, s, 1); circ(d, 0, 0, .1, s)
            for k in range(60): c, z = math.cos(k*math.pi/30), math.sin(k*math.pi/30); L = .8 if k % 5 else .66; line(d, [(L*c, L*z), (.92*c, .92*z)], s, 1 if k % 5 else 2.6)
            poly(d, [(-.05, 0), (0, -.72), (.05, 0)], s); poly(d, [(0, -.06), (.48, .3), (-.04, .06)], s)
        m = draw(n, f); return grad(el, .4+.55*m, np.clip(m+blur(m, 3)*.7+.1*(R < .95), 0, 1))
    if el == 'healing':                # blooming flower
        k = 6; pet = np.abs(np.cos(A*k/2)); v = np.clip((pet*.55+.32-R)*6, 0, 1); inn = np.clip((np.abs(np.cos(A*k/2+math.pi/2))*.32+.16-R)*8, 0, 1); return grad(el, .35+.35*(1-R)+.4*inn, np.clip(v+np.exp(-(R/.5)**2)*.4, 0, 1))
    if el == 'summoning':              # gate arch
        def f(d, s):
            d.arc([s*.14, s*.08, s*.86, s*.8], 180, 360, fill=255, width=int(s*.05)); d.rectangle([s*.14, s*.43, s*.19, s], fill=255); d.rectangle([s*.81, s*.43, s*.86, s], fill=255)
            for k in range(5): circ(d, .62*math.cos(math.pi+k*math.pi/4), -.12+.62*math.sin(math.pi+k*math.pi/4), .06, s)
        m = draw(n, f); inside = (((x/.68)**2+((y+.12)/.7)**2 < 1) | ((np.abs(x) < .68) & (y > -.12)))*1.; s = .5+.5*np.sin(R*18-A*3+N*5); return grad(el, .2+m*.75+inside*s*.4, np.clip(m+blur(m, 3)*.6+inside*(.35+.35*s), 0, 1))
    if el == 'necromancy':             # rising skeletal hand
        def f(d, s):
            line(d, [(0, 1), (0, .25)], s, 9)
            for k, (a, L) in enumerate(((-.95, .55), (-.45, .95), (0, 1.1), (.42, .98), (.8, .75))):
                p = [(0, .2)]
                for j in range(3): b = a*(1+.12*j); p.append((p[-1][0]+math.sin(b)*L/2.6, p[-1][1]-math.cos(b)*L/2.6))
                line(d, p, s, 5)
                for u in p[1:]: circ(d, u[0], u[1], .065, s)
        m = draw(n, f); return grad(el, .75*m+.25, np.clip(m+blur(m, 5)*.8, 0, 1))
    if el == 'blood':                  # lance
        def f(d, s): poly(d, [(0, -1), (.13, -.35), (.07, 1), (-.07, 1), (-.13, -.35)], s); poly(d, [(-.13, -.35), (-.32, -.08), (-.08, -.12)], s); poly(d, [(.13, -.35), (.32, -.08), (.08, -.12)], s)
        m = draw(n, f); return grad(el, .35+.5*np.clip(x*4+.4, 0, 1)*m, np.clip(m+blur(m, 4)*.6, 0, 1))
    if el == 'chaos':                  # fractured eye/rift
        w = .55*np.clip(1-np.abs(y)**1.6, 0, 1); jag = (noise(n, n, 10, q, 2)-.5)*.3; v = np.clip((w-np.abs(x+jag))*9, 0, 1); hue = (np.sin(y*9+N*12)*.5+.5); rim = np.clip(v*(1-v)*4, 0, 1); return grad(el, np.clip(rim+hue*.75*v, 0, 1), np.clip(v+rim, 0, 1))

def ring64(el):
    x, y = grid(64); R = np.hypot(x, y); A = np.arctan2(y, x); k = {'fire': 9, 'water': 14, 'wind': 3, 'earth': 7, 'lightning': 22, 'ice': 12, 'chaos': 17}.get(el, 0)
    wob = .05*np.sin(A*k)*(k > 0); v = np.exp(-((R-.78-wob)/.07)**2)+.45*np.clip(R/.78, 0, 1)**5*(R < .78)
    if el == 'wind': v *= .35+.65*(((A/math.pi*1.5) % 1))
    if el == 'time': v *= (np.sin(A*30) > -.4)*.7+.3
    return grad(el, .3+v*.7, np.clip(v, 0, 1)*np.clip((1-R)*12, 0, 1))
def glow64(el): x, y = grid(64); R = np.hypot(x, y); v = np.clip(1-R, 0, 1)**2; return grad(el, .2+v*.8, v)
def star64(el):
    x, y = grid(64); R = np.hypot(x, y); A = np.arctan2(y, x); k = {'ice': 6, 'light': 8, 'lightning': 7, 'blood': 5, 'chaos': 9, 'earth': 6, 'fire': 9}.get(el, 4)
    sp = np.abs(np.cos(A*k/2))**8+.4*np.abs(np.cos(A*k/2+math.pi/2))**14; v = np.clip(sp*np.clip(1-R, 0, 1)**1.4*1.7+np.exp(-(R/.22)**2), 0, 1); return grad(el, .3+v*.75, v)
def streak64(el): x, y = grid(64); v = np.exp(-(x/(.05+.09*np.clip((y+1)/2, 0, 1)))**2)*np.clip((y+1)*.8, 0, 1)*np.clip((1-y)*4, 0, 1); return grad(el, .3+v*.7, v)

def build():
    T = RP+'/textures/particle/'
    for el in ELS:
        im = Image.new('RGBA', (256, 256)); r = np.random.default_rng(3)
        for row, fn in enumerate(FB[el]):
            for i in range(8): im.paste(fn(el, i, np.random.default_rng(3)), (i*32, row*32))
        for i, fn in enumerate((ring64, glow64, star64, streak64)): im.paste(fn(el), (i*64, 64))
        s, st, rg, p = CIRC[el]; im.paste(rune_circle(el, s, st, rg, p, seed=ELS.index(el)), (0, 128)); im.paste(special(el), (128, 128)); save(im, T+f'isk_{el}.png')
    # ---- neutral, tintable atlas (white) used by combat / UI / telegraph fx
    W = ['#8a8a8a', '#c0c0c0', '#e0e0e0', '#ffffff', '#ffffff']; im = Image.new('RGBA', (256, 256))
    def arc(th, tail=1.):   # crescent slash, 64px
        x, y = grid(64); R = np.hypot(x, y+.0); A = np.arctan2(y, x); u = np.clip((A+2.6)/5.2, 0, 1); w = th*np.sin(u*math.pi)**.8+1e-3
        v = np.exp(-(np.clip(R-(.82), 0, None)/.03)**2)*np.clip(1-(.82-R)/w, 0, 1)*(R < .95)*u**tail*(np.abs(A) < 2.6); return grad(W, v, np.clip(v*1.25, 0, 1))
    for i, a in enumerate((arc(.42, .7), arc(.62, .5), arc(.2, 1.))): im.paste(a, (i*64, 0))
    x, y = grid(64); im.paste(grad(W, np.ones((64, 64)), np.exp(-(y/.15)**2)*np.clip(1-np.abs(x), 0, 1)**.6), (192, 0))      # pierce streak
    R = np.hypot(x, y); A = np.arctan2(y, x)
    im.paste(grad(W, np.ones((64, 64)), np.clip((np.abs(R-.93) < .05)*1.+.28*(R < .9)*(.6+.4*(((x+y)*6 % 1) > .5)), 0, 1)), (0, 64))     # telegraph disc
    im.paste(grad(W, np.ones((64, 64)), np.clip(np.exp(-((R-.8)/.06)**2), 0, 1)), (64, 64))                                           # thin ring
    im.paste(grad(W, np.ones((64, 64)), np.clip((1-R), 0, 1)**2), (128, 64))                                                           # glow
    def guard(d, s): p = [(.8*math.cos(k*math.pi/3), .8*math.sin(k*math.pi/3)) for k in range(7)]; line(d, p, s, 3); [line(d, [(0, 0), q], s, 1.2) for q in p]; line(d, [(q[0]*.55, q[1]*.55) for q in p], s, 1.5)
    m = draw(64, guard); im.paste(grad(W, np.ones((64, 64)), np.clip(glowed(m, 2, .8)+.12*(R < .72), 0, 1)), (192, 64))                # hex guard
    small = []
    small.append(draw(32, lambda d, s: [poly(d, [(0, 0), (.95*math.cos(k*math.pi/4-.09), .95*math.sin(k*math.pi/4-.09)), (.95*math.cos(k*math.pi/4+.09), .95*math.sin(k*math.pi/4+.09))], s) for k in range(8)]))  # spark burst
    x, y = grid(32); R = np.hypot(x, y); small.append(np.clip(1-(np.abs(x)**.5+np.abs(y)**.5), 0, 1)*4); small.append(np.clip(1-R, 0, 1)**1.5); small.append(np.exp(-(y/.24)**2)*np.clip(1-np.abs(x), 0, 1))
    small.append(draw(32, lambda d, s: poly(d, [(0, -.9), (.75, .1), (.3, .1), (.3, .85), (-.3, .85), (-.3, .1), (-.75, .1)], s)))  # up arrow
    small.append(draw(32, lambda d, s: (d.rounded_rectangle([s*.42, s*.1, s*.58, s*.62], s*.05, fill=255), circ(d, 0, .55, .16, s))))  # exclamation
    small.append(draw(32, lambda d, s: (circ(d, 0, 0, .7, s, 9), line(d, [(-.5, -.5), (.5, .5)], s, 9))))  # cancel / silence
    small.append(np.clip(1-R-(noise(32, 32, 10, np.random.default_rng(4))-.5), 0, 1))  # smoke
    for i, v in enumerate(small): im.paste(grad(W, np.ones_like(v), np.clip(v, 0, 1)), (i*32, 128))
    x, y = grid(64); im.paste(grad(W, np.ones((64, 64)), np.clip(1-np.abs(x)*1.02, 0, 1)**.5*(((y*2.5+np.abs(x)*.9) % 1) < .5)*.8+.15), (0, 160))   # chevron lane telegraph
    im.paste(grad(W, np.ones((64, 64)), np.clip((np.abs(x) > .9)*1.+(np.abs(y) > .9)*1.+.25, 0, 1)), (64, 160))                       # box
    m = draw(64, lambda d, s: [poly(d, [(0, .95), (sg*.25, .2), (sg*.95, -.8), (sg*.6, -.1)], s) for sg in (1, -1)]); im.paste(grad(W, np.ones((64, 64)), glowed(m, 2, .5)), (128, 160))   # wing flare
    save(im, T+'isk_common.png')
    big = Image.new('RGBA', (512, 512))
    big.paste(rune_circle(None, 12, 5, [(.98, 1), (.93, .5), (.74, .7), (.5, .5), (.2, .6)], 6, 256, 11, ['#1b3f8a', '#3f7be0', '#7fc0ff', '#ffe9a8', '#ffffff']), (0, 0))     # hero summoning
    big.paste(rune_circle(None, 0, 1, [(.98, 1), (.92, .4), (.74, .6), (.6, .4)], 12, 256, 12, ['#5a1f5c', '#b84aa8', '#ff9ac8', '#ffe0c0', '#ffffff']), (256, 0))            # rebirth lotus
    big.paste(rune_circle(None, 5, 2, [(.98, 1.4), (.74, .8), (.4, .7)], 5, 256, 13, ['#2a0206', '#7a0a18', '#e0202c', '#ff7a5a', '#fff0d0']), (0, 256))                       # demon / boss
    big.paste(rune_circle(None, 9, 4, [(.98, .8), (.74, .6), (.62, .5), (.3, .7)], 9, 256, 14, ['#0d4a4a', '#1fa08c', '#7af0c8', '#f4ffd0', '#ffffff']), (256, 256))           # evolution
    save(big, T+'isk_sigils.png')
if __name__ == '__main__': build()

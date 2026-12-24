"""HUD glyph sheet, menu icons, race portraits, rank badges and pack icons. All drawn from code."""
import math, subprocess, os
from common import *
SC = os.environ.get('ISK_SCRATCH', '/tmp/claude-0/s/642931975772/scratchpad')
EL = dict(fire='#ff7a2a', water='#3aa8ff', wind='#9af0c0', earth='#c89858', lightning='#ffe85a', ice='#a0ecff', light='#fff2a8', darkness='#7a3ad0', space='#8a6aff', gravity='#b04aff', time='#e8c868', healing='#7aff9a', summoning='#5ae0d0', necromancy='#6affa0', blood='#e02a48', spirit='#8ae8ff', chaos='#ff4ad0', physical='#f4f0e4')
UQS = ['berserker', 'sword_saint', 'executioner', 'phantom', 'arcane_architect', 'elemental_sovereign', 'spell_eater', 'spatial_weaver', 'great_sage', 'merchant_king', 'world_walker', 'alchemist', 'predator', 'soul_archive', 'fate_manipulator', 'absolute_adaptation']
N = 256; pi = math.pi
P = lambda r, a, cx=128, cy=128: (cx+r*math.cos(a), cy+r*math.sin(a))
class D:
    """Tiny mask painter in a 256 box."""
    def __init__(s): s.i = Image.new('L', (N, N), 0); s.d = ImageDraw.Draw(s.i)
    def poly(s, p, f=255): s.d.polygon([tuple(q) for q in p], fill=f); return s
    def disc(s, x, y, r, f=255): s.d.ellipse((x-r, y-r, x+r, y+r), fill=f); return s
    def ring(s, x, y, r, w, f=255): s.d.ellipse((x-r, y-r, x+r, y+r), outline=f, width=w); return s
    def line(s, p, w, f=255): s.d.line([tuple(q) for q in p], fill=f, width=w, joint='curve'); [s.disc(*q, w/2-.5, f) for q in p]; return s
    def rect(s, x0, y0, x1, y1, f=255): s.d.rectangle((x0, y0, x1, y1), fill=f); return s
def bez(p, n=24):
    o = []
    for i in range(0, len(p)-1, 3):
        a, b, c, d = p[i:i+4]
        for k in range(n): t = k/n; u = 1-t; o.append((u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0], u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1]))
    return o
def flame(d, k=1, f=255): q = lambda x, y: (128+(x-128)*k, 200+(y-200)*k); return d.poly(bez([q(128, 36), q(150, 84), q(196, 104), q(190, 156), q(186, 204), q(150, 218), q(128, 218), q(104, 218), q(66, 200), q(66, 156), q(68, 128), q(88, 120), q(96, 96), q(104, 112), q(112, 112), q(112, 96), q(112, 72), q(124, 60), q(128, 36)]), f)
def drop(d, f=255): return d.poly(bez([(128, 38), (150, 90), (188, 118), (188, 158), (188, 196), (160, 218), (128, 218), (96, 218), (68, 196), (68, 158), (68, 118), (106, 90), (128, 38)]), f)
def skull(d): d.disc(128, 112, 66).rect(96, 150, 160, 200); d.disc(103, 116, 18, 0).disc(153, 116, 18, 0).poly([(128, 134), (118, 154), (138, 154)], 0); [d.rect(x, 178, x+5, 204, 0) for x in (109, 125, 142)]; return d
def star(d, n, r, r2, rot=-pi/2, cx=128, cy=128, f=255): return d.poly([P(r if i % 2 == 0 else r2, rot+i*pi/n, cx, cy) for i in range(2*n)], f)
def sword(d, a, w=15, L=92):
    c, s = math.cos(a), math.sin(a); q = lambda u, v: (128+c*u-s*v, 128+s*u+c*v)
    d.poly([q(-34, -w/2), q(L-16, -w/2), q(L, 0), q(L-16, w/2), q(-34, w/2)]); d.poly([q(-40, -30), q(-30, -30), q(-30, 30), q(-40, 30)]); d.line([q(-40, 0), q(-72, 0)], 13); d.disc(*q(-78, 0), 10); return d
def sym(k):
    d = D()
    if k == 'fire': flame(d); flame(d, .5, 90)
    elif k == 'water': drop(d); d.line(bez([(94, 160), (96, 184), (112, 194), (126, 196)]), 12, 90)
    elif k == 'wind':
        for y, x1, r in ((92, 160, 26), (130, 184, 24), (168, 140, 22)): d.line([(48, y), (x1, y)], 17); d.line([P(r, a, x1, y-r if y < 150 else y+r) for a in np.linspace(pi/2, -pi*.85, 24)] if y < 150 else [P(r, a, x1, y+r) for a in np.linspace(-pi/2, pi*.85, 24)], 17)
    elif k == 'earth': d.poly([(34, 206), (98, 72), (128, 124), (156, 92), (222, 206)]); d.poly([(98, 72), (80, 110), (98, 124), (112, 108), (117, 104)], 110); d.line([(136, 206), (150, 160), (140, 138)], 9, 60)
    elif k == 'lightning': d.poly([(150, 30), (70, 142), (120, 142), (100, 226), (190, 104), (136, 104)])
    elif k == 'ice':
        for i in range(6): a = i*pi/3-pi/2; d.line([(128, 128), P(92, a)], 14); [d.line([P(54, a), P(84, a+s*.42)], 11) for s in (-1, 1)]
        star(d, 6, 30, 26)
    elif k == 'light': d.disc(128, 128, 42); [d.poly([P(54, a-.13), P(98 if i % 2 == 0 else 78, a), P(54, a+.13)]) for i, a in enumerate(np.arange(12)*pi/6)]
    elif k == 'darkness': d.disc(120, 128, 86); d.disc(156, 108, 70, 0); star(d, 4, 28, 9, cx=172, cy=112)
    elif k == 'space': star(d, 4, 104, 34); star(d, 4, 60, 20, 0-pi/4); d.disc(128, 128, 20, 0); d.disc(128, 128, 9)
    elif k == 'gravity': d.disc(128, 128, 40); d.i.paste(255, (0, 0), Image.new('L', (N, N), 0)); m = Image.new('L', (N, N), 0); ImageDraw.Draw(m).ellipse((24, 92, 232, 164), outline=255, width=15); m = m.rotate(24, resample=Image.BICUBIC); d.i = Image.fromarray(np.maximum(np.asarray(d.i), np.asarray(m))); d.d = ImageDraw.Draw(d.i)
    elif k == 'time': d.rect(62, 38, 194, 56).rect(62, 200, 194, 218); d.poly([(76, 60), (180, 60), (134, 128), (180, 196), (76, 196), (122, 128)]); d.poly([(96, 74), (160, 74), (150, 92), (106, 92)], 60); d.poly([(128, 146), (112, 170), (144, 170)], 60)
    elif k == 'healing': d.d.rounded_rectangle((102, 44, 154, 212), 12, fill=255); d.d.rounded_rectangle((44, 102, 212, 154), 12, fill=255)
    elif k == 'summoning': d.ring(128, 128, 96, 11); d.line([P(88, -pi/2+i*4*pi/5) for i in range(6)], 9); d.disc(128, 128, 14)
    elif k == 'necromancy': skull(d)
    elif k == 'blood': drop(d); d.line([(58, 206), (202, 62)], 15, 0); d.line([(82, 222), (218, 86)], 10, 0)
    elif k == 'spirit': d.poly(bez([(128, 40), (184, 40), (196, 96), (196, 134), (196, 170), (204, 196), (214, 214), (190, 214), (176, 200), (166, 190), (156, 214), (138, 218), (128, 200), (116, 220), (98, 214), (90, 192), (78, 206), (60, 214), (42, 212), (56, 190), (60, 168), (60, 134), (60, 96), (72, 40), (128, 40)])); d.disc(104, 112, 14, 0).disc(152, 112, 14, 0)
    elif k == 'chaos': d.poly([P((104, 40, 74, 34)[i % 4]*(1+.12*math.sin(i*2.3)), -pi/2+i*pi/8+.09*math.sin(i*5)) for i in range(16)]); d.disc(128, 128, 20, 0); d.disc(134, 124, 9)
    elif k == 'physical': sword(d, -pi/4); sword(d, -3*pi/4)
    elif k == 'mana': d.poly([(128, 30), (186, 110), (128, 226), (70, 110)]); d.poly([(128, 52), (106, 110), (128, 196)], 120)
    elif k == 'stam': d.poly([(60, 60), (108, 60), (168, 128), (108, 196), (60, 196), (118, 128)]); d.poly([(130, 60), (170, 60), (226, 128), (170, 196), (130, 196), (184, 128)])
    elif k == 'heart': d.disc(92, 100, 46).disc(164, 100, 46); d.poly([(50, 116), (206, 116), (128, 214)])
    elif k == 'shield': d.poly(bez([(128, 34), (160, 58), (190, 62), (208, 62), (208, 150), (180, 196), (128, 222), (76, 196), (48, 150), (48, 62), (66, 62), (96, 58), (128, 34)])); d.poly([(128, 60), (128, 194), (72, 140), (72, 82)], 130)
    elif k == 'coin': d.disc(128, 128, 88); d.ring(128, 128, 72, 8, 90); d.poly([(84, 108), (106, 130), (128, 92), (150, 130), (172, 108), (164, 164), (92, 164)], 60)
    elif k == 'awake': star(d, 8, 104, 46); d.disc(128, 128, 26, 0); d.disc(128, 128, 14)
    elif k == 'skull': skull(d)
    elif k == 'quest': d.rect(110, 40, 146, 152); d.disc(128, 196, 21)
    elif k == 'talk': d.line([P(44, a, 128, 90) for a in np.linspace(-pi*.95, pi*.35, 24)], 30); d.line([(140, 132), (128, 150), (128, 160)], 28); d.disc(128, 202, 19)
    elif k == 'lock': d.ring(128, 104, 46, 20); d.d.rounded_rectangle((66, 108, 190, 212), 14, fill=255); d.disc(128, 150, 14, 0).rect(122, 150, 134, 184, 0)
    elif k == 'status': d.disc(128, 86, 44); d.poly(bez([(44, 216), (44, 160), (84, 138), (128, 138), (172, 138), (212, 160), (212, 216), (212, 216), (44, 216), (44, 216)]))
    elif k == 'race': d.poly(bez([(128, 40), (180, 60), (200, 130), (128, 220), (56, 130), (76, 60), (128, 40)])); d.poly([(64, 110), (20, 60), (74, 76)]); d.poly([(192, 110), (236, 60), (182, 76)]); d.disc(102, 122, 13, 0).disc(154, 122, 13, 0)
    elif k == 'origin': d.ring(128, 128, 94, 13); star(d, 3, 84, 24); star(d, 3, 84, 24, pi/2)
    elif k == 'skills': d.poly([(56, 44), (182, 44), (200, 62), (200, 212), (56, 212)]); [d.rect(82, y, 174, y+11, 0) for y in (84, 112, 140)]; star(d, 4, 34, 12, cx=184, cy=184, f=255); 
    elif k == 'magic': star(d, 6, 100, 58); d.disc(128, 128, 34, 0); star(d, 4, 28, 9)
    elif k == 'equip': d.poly([(78, 48), (108, 62), (148, 62), (178, 48), (222, 86), (194, 122), (182, 112), (182, 212), (74, 212), (74, 112), (62, 122), (34, 86)]); d.line([(128, 70), (128, 200)], 8, 90)
    elif k == 'quests': d.d.rounded_rectangle((56, 44, 200, 216), 12, fill=255); [d.disc(84, y, 9, 0).rect(104, y-6, 176, y+6, 0) for y in (86, 128, 170)]
    elif k == 'guild': d.poly([(52, 40), (204, 40), (204, 210), (128, 172), (52, 210)]); star(d, 5, 46, 19, cy=106, f=0)
    elif k == 'titles': star(d, 5, 74, 31, cy=100); d.poly([(88, 150), (60, 226), (92, 212), (112, 230), (124, 168)]); d.poly([(168, 150), (196, 226), (164, 212), (144, 230), (132, 168)])
    elif k == 'bestiary': [d.disc(x, y, r) for x, y, r in ((128, 156, 46), (66, 112, 22), (104, 72, 23), (152, 72, 23), (190, 112, 22))]; d.disc(92, 190, 22).disc(164, 190, 22)
    elif k == 'settings': [d.poly([P(66, a-.22), P(100, a-.15), P(100, a+.15), P(66, a+.22)]) for a in np.arange(8)*pi/4]; d.disc(128, 128, 72); d.disc(128, 128, 30, 0)
    elif k == 'map': d.poly([(34, 66), (94, 44), (162, 66), (222, 44), (222, 190), (162, 212), (94, 190), (34, 212)]); d.line([(94, 54), (94, 184)], 7, 90); d.line([(162, 74), (162, 204)], 7, 90); d.line([(56, 150), (100, 120), (140, 146), (190, 96)], 9, 0)
    elif k == 'party': d.disc(86, 98, 30).disc(170, 98, 30); d.disc(128, 84, 36); d.poly(bez([(26, 206), (26, 160), (50, 136), (86, 136), (130, 136), (140, 160), (140, 206), (140, 206), (26, 206), (26, 206)])); d.poly(bez([(116, 206), (116, 160), (134, 136), (170, 136), (206, 136), (230, 160), (230, 206), (230, 206), (116, 206), (116, 206)])); d.poly(bez([(68, 220), (68, 150), (100, 128), (128, 128), (156, 128), (188, 150), (188, 220), (188, 220), (68, 220), (68, 220)]))
    elif k == 'shop': d.poly([(46, 92), (210, 92), (196, 216), (60, 216)]); d.line([P(38, a, 128, 92) for a in np.linspace(-pi, 0, 16)], 15); star(d, 4, 38, 13, cy=152, f=0)
    elif k == 'forge': d.poly([(30, 96), (182, 96), (226, 116), (182, 136), (166, 138), (152, 170), (178, 206), (78, 206), (104, 170), (92, 138), (60, 128)]); d.line([(128, 78), (190, 28)], 14); d.poly([(96, 58), (118, 34), (152, 68), (130, 92)])
    elif k == 'back': d.poly([(40, 128), (124, 48), (124, 98), (212, 98), (212, 158), (124, 158), (124, 208)])
    elif k == 'help': return sym('talk')
    elif k == 'waystone': d.poly([(128, 26), (176, 84), (160, 212), (96, 212), (80, 84)]); d.disc(128, 108, 22, 0); d.disc(128, 108, 10); d.rect(70, 206, 186, 226)
    elif k == 'exam': sword(d, -pi/2, 18, 98)
    return d.i
def tint(m, c, glow=True, dim=False, size=64, out=(16, 12, 26)):
    c = np.array(hexc(c), float); a = np.asarray(m, float)/255; H = np.linspace(1.18, .74, N)[:, None, None]
    fill = np.clip((c*.92+20)*H*(.32+.68*np.clip(a*1.0, 0, 1)[..., None]), 0, 255); solid = Image.fromarray(((a > .1)*255).astype('uint8'))
    edge = np.asarray(solid.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5)), float)/255; hi = np.asarray(solid, float)/255-np.asarray(solid.transform((N, N), Image.AFFINE, (1, 0, 0, 0, 1, -8)), float)/255
    al = np.clip(np.asarray(solid.filter(ImageFilter.GaussianBlur(1)), float)/255, 0, 1); rgb = np.array(out, float)[None, None]*(1-al[..., None])+(fill+np.clip(hi, 0, 1)[..., None]*70)*al[..., None]
    if dim: g = rgb.mean(-1, keepdims=True); rgb = (g*.7+rgb*.3)*.55
    A = np.maximum(edge, al); o = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), A*255]).astype('uint8'), 'RGBA'); return o.resize((size, size), Image.LANCZOS)
def frame(img, c, size=96):
    """Menu icon: symbol on a dark enamel tile with a coloured bevel."""
    c = hexc(c); S = size*4; t = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(t); r = S//7
    d.rounded_rectangle((0, 0, S-1, S-1), r, fill=(12, 9, 20, 255)); d.rounded_rectangle((S*.03, S*.03, S*.97, S*.97), r*.9, fill=(*shade(c, .85), 255)); d.rounded_rectangle((S*.06, S*.06, S*.94, S*.94), r*.8, fill=(*shade(c, .4), 255))
    g = np.zeros((S, S, 4)); yy, xx = np.mgrid[0:S, 0:S]/S; q = np.clip(1-np.hypot(xx-.5, yy-.42)*1.5, 0, 1)[..., None]; g[..., :3] = np.array((20, 15, 34))+(np.array(shade(c, .5))-np.array((20, 15, 34)))*q; g[..., 3] = 255
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).rounded_rectangle((S*.085, S*.085, S*.915, S*.915), r*.7, fill=255); t.paste(Image.fromarray(g.clip(0, 255).astype('uint8'), 'RGBA'), (0, 0), m)
    k = int(S*.7); s = img.resize((k, k), Image.LANCZOS); t.alpha_composite(s, ((S-k)//2, (S-k)//2)); return t.resize((size, size), Image.LANCZOS)
GL = {}
def glyphs():
    sh = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); put = lambda n, im: sh.alpha_composite(im, ((n % 16)*32, (n//16)*32))
    for i, k in enumerate(EL): put(i, tint(sym(k), EL[k], size=28).crop((-2, -2, 30, 30))); put(0x50+i, tint(sym(k), EL[k], dim=True, size=28).crop((-2, -2, 30, 30)))
    for i, (k, c) in enumerate((('mana', '#4ab0ff'), ('stam', '#ffd24a'), ('heart', '#ff5a6a'), ('shield', '#8ad8ff'), ('coin', '#ffc83a'), ('awake', '#e08aff'), ('skull', '#e8e4d8'), ('quest', '#ffd84a'), ('talk', '#8ae0ff'), ('lock', '#9a94a8'), ('party', '#8af0a0'), ('guild', '#e8a04a'), ('exam', '#ff8a6a'))): put(0x12+i, tint(sym(k), c, size=28).crop((-2, -2, 30, 30)))
    for b, (c0, c1) in enumerate((('#2a7aff', '#8ae0ff'), ('#e89a1a', '#fff08a'), ('#c81a34', '#ff8a7a'), ('#8a2ae0', '#f0a8ff'), ('#2aa84a', '#b0ff9a'))):
        for f in range(5):
            im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle((0, 9, 31, 22), fill=(12, 8, 20, 255)); d.rectangle((0, 11, 31, 20), fill=(44, 36, 60, 255)); w = f*8
            for y in range(11, 21):
                if w: d.line((0, y, w-1, y), fill=(*mix(hexc(c1), hexc(c0), min(1, (y-11)/6)), 255))
            if w: d.line((0, 12, w-1, 12), fill=(255, 255, 255, 150))
            if 0 < f < 4: d.line((w-1, 11, w-1, 20), fill=(255, 255, 255, 230))
            put(0x30+b*5+f, im)
    for i, (x, r) in enumerate(((22, 1), (0, -1))):   # bar end caps
        im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(31, 9), (26, 12), (26, 19), (31, 22)] if r > 0 else [(0, 9), (5, 12), (5, 19), (0, 22)], fill=(200, 176, 120, 255)); put(0x4a+i, im)
    for i in range(8):   # compass arrows, clockwise from straight ahead
        im = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = [(64, 10), (108, 74), (80, 74), (80, 116), (48, 116), (48, 74), (20, 74)]; d.polygon(P, fill=(255, 224, 138, 255), outline=(40, 26, 10, 255)); d.line(P+[P[0]], fill=(40, 26, 10, 255), width=8); put(0x70+i, im.rotate(-45*i, resample=Image.BICUBIC).resize((32, 32), Image.LANCZOS))
    save(sh, RP+'/font/glyph_E1.png')
MENU = dict(status=('status', '#8ad0ff'), race=('race', '#e88ad0'), origin=('origin', '#ffd86a'), skills=('skills', '#7ae0b0'), magic=('magic', '#b08aff'), equipment=('equip', '#e8b06a'), quests=('quests', '#ffe08a'), guild=('guild', '#ff9a5a'), titles=('titles', '#ffd24a'), bestiary=('bestiary', '#a0e070'), settings=('settings', '#b8c0d0'), map=('map', '#6ad0e0'), party=('party', '#8af0a0'), shop=('shop', '#ffc83a'), forge=('forge', '#ff7a4a'), back=('back', '#a8a0b8'), waystone=('waystone', '#8a9aff'), exam=('exam', '#ff6a6a'), lock=('lock', '#8a8498'), quest=('quest', '#ffd84a'), talk=('talk', '#8ae0ff'), heart=('heart', '#ff5a6a'), coin=('coin', '#ffc83a'), awake=('awake', '#e08aff'), boss=('skull', '#ff5a4a'), shield=('shield', '#8ad8ff'))
RANKS = [('F', '#8a8490'), ('E', '#a08a6a'), ('D', '#c0885a'), ('C', '#a8b4c4'), ('B', '#d8b04a'), ('A', '#4ac0e8'), ('S', '#c06aff'), ('SS', '#ff5a7a'), ('SSS', '#ffe88a')]
LET = {'F': [[(0, 0), (0, 10)], [(0, 0), (6, 0)], [(0, 4.6), (5, 4.6)]], 'E': [[(0, 0), (0, 10)], [(0, 0), (6, 0)], [(0, 5), (5, 5)], [(0, 10), (6, 10)]], 'D': [[(0, 0), (0, 10), (3.4, 10), (6, 7.4), (6, 2.6), (3.4, 0), (0, 0)]], 'C': [[(6, 1.6), (4, 0), (2, 0), (0, 2.4), (0, 7.6), (2, 10), (4, 10), (6, 8.4)]], 'B': [[(0, 0), (0, 10), (4, 10), (6, 8.4), (6, 6.4), (4, 5), (0, 5)], [(4, 5), (5.6, 3.8), (5.6, 1.4), (4, 0), (0, 0)]], 'A': [[(0, 10), (3, 0), (6, 10)], [(1.2, 6.6), (4.8, 6.6)]], 'S': [[(6, 1.5), (4.3, 0), (1.7, 0), (0, 1.6), (0, 3.4), (1.7, 4.8), (4.3, 5.2), (6, 6.6), (6, 8.4), (4.3, 10), (1.7, 10), (0, 8.5)]]}
def badge(t, c):
    d = D(); star(d, 8, 112, 92); m = d.i; L = D(); k = 11 if len(t) == 1 else 7.6 if len(t) == 2 else 5.6; w = 6*k*len(t)+(len(t)-1)*k*2; x = 128-w/2
    for ch in t:
        for s in LET[ch]: L.line([(x+a*k, 128-5*k+b*k) for a, b in s], int(k*1.7))
        x += 8*k
    o = tint(m, c, size=256); l = tint(L.i, '#ffffff', size=256, out=(30, 18, 40)); o.alpha_composite(l); return o.resize((96, 96), Image.LANCZOS)
def skin(tone, hair, cloth, eye='#ffffff', iris='#5a8ac8', long=False):
    """Our own plain 64x64 base body for portraits (not a vanilla skin)."""
    s = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(s); t, h, c = hexc(tone), hexc(hair), hexc(cloth); f = lambda x, y, w, H, q: d.rectangle((x, y, x+w-1, y+H-1), fill=(*q, 255))
    f(0, 0, 32, 16, h); f(8, 8, 8, 8, t); f(16, 0, 8, 8, shade(t, .8)); f(8, 8, 8, 2, h); f(8, 10, 1, 2, h); f(15, 10, 1, 3, h); f(11, 10, 2, 1, shade(h, 1.15)); f(0, 14, 8, 2, t if not long else h); f(16, 14, 8, 2, t if not long else h)
    for x in (9, 13): f(x, 12, 2, 2, (250, 250, 250)); 
    f(10, 12, 1, 2, hexc(iris)); f(13, 12, 1, 2, hexc(iris)); f(11, 15, 2, 1, shade(t, .72))
    f(16, 16, 24, 16, c); f(20, 20, 8, 12, c); f(23, 20, 2, 9, shade(c, 1.35)); f(20, 28, 8, 2, shade(c, .5)); f(23, 28, 2, 2, (220, 180, 90)); f(22, 20, 4, 1, t)
    for ox, oy in ((40, 16), (32, 48)): f(ox, oy, 16, 16, shade(c, .86)); f(ox, oy+12, 16, 4, t); f(ox, oy+10, 16, 2, shade(c, .5)); f(ox+4, oy, 4, 4, shade(c, 1.1))
    for ox, oy in ((0, 16), (16, 48)): f(ox, oy, 16, 16, shade(c, .5)); f(ox, oy+11, 16, 5, (52, 38, 32))
    return s
TONE = dict(human=('#e8b890', '#6a4028', '#3a5a9a'), elf=('#f2d0ac', '#e8d48a', '#3a7a4a'), dark_elf=('#7a6488', '#e0dcea', '#2a2440'), dwarf=('#d8a078', '#a8502a', '#6a4a30'), beastkin=('#e0ac80', '#a86a34', '#7a3a2a'), demon=('#b8606a', '#2a1a2a', '#3a1a24'), vampire=('#e8dcdc', '#1a1420', '#5a1424'), oni=('#d86a54', '#241a20', '#2a3040'), dragonkin=('#d89a7a', '#8a2a20', '#4a2420'), slime=('#6ac0f0', '#4aa0e0', '#3a80c8'), angel=('#f6dcc4', '#f4e6b0', '#e8e4f0'), fallen_angel=('#d8c0c0', '#e8e8f0', '#2a2430'), spirit=('#a0e0f4', '#d0f8ff', '#5aa8d0'), skeleton=('#e4dcc8', '#d8d0ba', '#4a4450'), lich=('#a8b8a0', '#5a6a60', '#2a3a34'), fairy=('#f8d4d4', '#f0a0d8', '#7ad0a0'), werewolf=('#a88a78', '#5a4a44', '#4a4038'), automaton=('#b8b0a0', '#8a7a5a', '#6a6a70'))
def portraits():
    import json as J; out = SC+'/ui'; os.makedirs(out, exist_ok=True); spec = []; geo = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.base', 'texture_width': 64, 'texture_height': 64}, 'bones': []}]}; bones = geo['minecraft:geometry'][0]['bones']
    def box(u, v, w, h, d): return {'north': {'uv': [u+d, v+d], 'uv_size': [w, h]}, 'south': {'uv': [u+2*d+w, v+d], 'uv_size': [w, h]}, 'east': {'uv': [u, v+d], 'uv_size': [d, h]}, 'west': {'uv': [u+d+w, v+d], 'uv_size': [d, h]}, 'up': {'uv': [u+d, v], 'uv_size': [w, d]}, 'down': {'uv': [u+d+w, v], 'uv_size': [w, d]}}
    for n, p, o, s, u in (('body', [0, 24, 0], [-4, 12, -2], [8, 12, 4], (16, 16)), ('head', [0, 24, 0], [-4, 24, -4], [8, 8, 8], (0, 0)), ('rightArm', [-5, 22, 0], [-8, 12, -2], [4, 12, 4], (40, 16)), ('leftArm', [5, 22, 0], [4, 12, -2], [4, 12, 4], (32, 48)), ('rightLeg', [-1.9, 12, 0], [-3.9, 0, -2], [4, 12, 4], (0, 16)), ('leftLeg', [1.9, 12, 0], [-.1, 0, -2], [4, 12, 4], (16, 48))): bones.append({'name': n, 'pivot': p, 'cubes': [{'origin': o, 'size': s, 'uv': box(*u, *s)}]})
    wj(out+'/base.json', geo)
    for r, (a, b, c) in TONE.items():
        skin(a, b, c, long=r in ('elf', 'dark_elf', 'angel', 'fairy', 'vampire', 'fallen_angel', 'spirit')).save(f'{out}/s_{r}.png')
        for st in range(3): spec.append(dict(label=f'{r}_{st}', geo=out+'/base.json', tex=f'{out}/s_{r}.png', rx=6, ry=-24, layers=[dict(geo=f'{RP}/models/entity/isk_race_{r}_{st}.geo.json', tex=f'{RP}/textures/entity/isekai/race_{r}_{st}.png')]))
    J.dump(spec, open(out+'/spec.json', 'w')); os.makedirs(out+'/o', exist_ok=True)
    subprocess.run(['node', os.path.dirname(os.path.abspath(__file__))+'/render/icons.js', out+'/o', out+'/spec.json', '512'], check=True, env={**os.environ, 'THREE_BUNDLE': os.environ.get('THREE_BUNDLE', SC+'/tools/bundle.js')})
    COL = {l.split(':')[0].strip(): re.search(r'c: "(#\w+)"', l).group(1) for l in open(BP+'/scripts/data/races.js') if re.match(r'  \w+: \{ n: ', l) and 'home:' in l}
    for s in spec:
        im = Image.open(f"{out}/o/{s['label']}.png"); bb = im.getbbox(); H = bb[3]-bb[1]; k = int(H*.35); cx = (bb[0]+bb[2])//2; im = im.crop((max(0, cx-k), max(0, bb[1]-6), min(512, cx+k), bb[1]-6+2*k)); m = max(im.size); q = Image.new('RGBA', (m, m), (0, 0, 0, 0)); q.alpha_composite(im, ((m-im.width)//2, m-im.height)); r = s['label'].rsplit('_', 1)[0]; save(frame(q, COL[r], 128), f"{RP}/textures/ui/isekai/race_{s['label']}.png")
import re
def build():
    T = RP+'/textures/ui/isekai/'
    for k in EL: save(frame(tint(sym(k), EL[k], size=256), EL[k]), T+f'el_{k}.png')
    for k, (g, c) in MENU.items(): save(frame(tint(sym(g), c, size=256), c), T+f'm_{k}.png')
    U = Image.open(RP+'/textures/particle/isk_unique.png').convert('RGBA'); w = U.width//4
    for i, k in enumerate(UQS): g = U.crop((i % 4*w, i//4*w, i % 4*w+w, i//4*w+w)); a = np.asarray(g, float); cc = a[..., :3][a[..., 3] > 100].mean(0); save(frame(g.resize((256, 256), Image.LANCZOS), '#%02x%02x%02x' % tuple(int(x) for x in cc)), T+f'uq_{k}.png')
    for t, c in RANKS: save(badge(t, c), T+f'rank_{t}.png')
    glyphs(); portraits(); packicon(); return ['action.interact.isekai_talk=Talk']
def packicon():
    S = 1024; yy, xx = np.mgrid[0:S, 0:S]/S; g = np.zeros((S, S, 3)); q = np.clip(1-np.hypot(xx-.5, yy-.5)*1.35, 0, 1)[..., None]; g[:] = np.array((14, 8, 34)); g += np.array((80, 40, 150))*q**1.4+np.array((255, 190, 90))*q**5*.8
    im = Image.fromarray(g.clip(0, 255).astype('uint8')).convert('RGBA'); s = Image.open(RP+'/textures/particle/isk_sigils.png').convert('RGBA'); w = s.width//2; c = s.crop((0, 0, w, w)).resize((900, 900), Image.LANCZOS); im.alpha_composite(c, (62, 62)); rng = np.random.default_rng(4); d = ImageDraw.Draw(im)
    for _ in range(70): x, y, r = rng.random()*S, rng.random()*S, rng.random()*4+1; d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 236, 200, 200))
    m = D(); sword(m, -pi/2, 30, 118); b = tint(m.i, '#e8f0ff', size=1024); im.alpha_composite(b.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(b)
    for p in (BP, RP): save(im.resize((256, 256), Image.LANCZOS).convert('RGB'), p+'/pack_icon.png')
if __name__ == '__main__': build()

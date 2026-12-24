"""Geometry for held weapons (grip at 0,24,0, business end along -Z), icon props and wearable armor."""
from sculpt import *
import sculpt as SC
from gen_player import PM
from data_items import *
class WM(Model):
    def __init__(s, n): super().__init__(n); s.vis = (4, 3); s.hand = (0, 24, 0); s.bone('pole', (0, 24, 0)); s.bones['rightItem'] = s.bones['leftItem'] = s.bones['pole']
    def build(s): s.bones.pop('rightItem', 0); s.bones.pop('leftItem', 0); return super().build()
P0 = 'pole'
def blade(m, z0, ln, w, col, glow=None, edge=None, t=.8, curve=0, y=24, serr=False, taper=.55, fuller=True):
    """Segmented blade: each segment narrows and may sweep upward; bright cutting edges and a fuller."""
    n = max(3, int(ln/3.4)); s = ln/n; yy = y; bl = M(T_, col); ed = M(T_, edge or '#%02x%02x%02x' % shade(mix(hexc(col), (255, 255, 255), .45), 1)); a = 0
    for i in range(n):
        k = i/(n-1); ww = w*(1-k**2.2*(1-taper)); z = z0-(i+1)*s; R = dict(rot=[a, 0, 0], pivot=[0, yy, z+s])
        m.cube(P0, (-t/2, yy-ww*.36, z), (t, ww*.72, s+.15), bl, **R); m.cube(P0, (-t*.22, yy-ww/2, z), (t*.44, ww, s+.12), ed, **R)
        if fuller and i < n-1: m.cube(P0, (-t/2-.08, yy-ww*.1, z), (t+.16, ww*.2, s+.05), M(K_, glow, glow=True) if glow else M(T_, '#%02x%02x%02x' % shade(hexc(col), .66)), **R)
        if serr and i < n-1: m.cube(P0, (-t*.2, yy+(ww/2-.2), z+s*.25), (t*.4, ww*.22, s*.45), ed, rot=[a-22, 0, 0], pivot=[0, yy, z+s])
        d = rotm([a, 0, 0])@np.array([0, 0, -s]); yy += d[1]; z0 = z0; z_ = z0-(i+1)*s; a += curve
    ww = w*taper; R = dict(rot=[a, 0, 0], pivot=[0, yy, z0-ln]); m.cube(P0, (-t*.4, yy-ww*.32, z0-ln-ww*.5), (t*.8, ww*.64, ww*.55), bl, **R); m.cube(P0, (-t*.25, yy-ww*.16, z0-ln-ww*.9), (t*.5, ww*.32, ww*.5), ed, **R)
def grip(m, ln, mat, trim, gem=None, w=1.): m.cube(P0, (-w/2, 24-w*.55, -1.6), (w, w*1.1, ln), mat); [m.mid(P0, (0, 24, -1+i*1.5), (w+.16, w*1.1+.16, .4), M(L_, '#%02x%02x%02x' % shade(mat['color'], .7))) for i in range(int(ln/1.5))]; m.mid(P0, (0, 24, ln-1.2), (w*1.5, w*1.6, 1.2), trim); gem and m.mid(P0, (0, 24, ln-.4), (w*1.1, w*1.1, w*1.1), gem, rot=[45, 0, 0])
def guard(m, w, trim, gem, style):
    g = -2.2; m.mid(P0, (0, 24, g), (1.7, 2.6, 1.5), trim); gem and m.mid(P0, (0, 24, g), (2.2, 1.3, 1.3), gem, rot=[45, 0, 0])
    for s in (1, -1):
        if style == 0: m.mid(P0, (0, 24+s*(w*.5+.8), g), (1.1, w*.6+1.2, 1), trim); m.mid(P0, (0, 24+s*(w*.8+1.6), g), (1.3, 1.2, 1.5), trim)
        elif style == 1: horn(m, P0, (0, 24+s*1.1, g), (0 if s > 0 else 180, 0, 0), [(1.1, 1.4, 1.6), (1, 1.2, 1.6), (.8, .8, 1.4)], trim, curl=(-s*22*s, 0, 0), both=False)
        else: m.cube(P0, (0, 24+(.8 if s > 0 else -w*.5-4.2), g-3.2), (0, w*.5+3.4, 4.6), trim, cut=poly((1, 1), (.75, .1), (.2, 0), (.45, .4), (.1, .5), (.5, .8), (.6, 1)) if s > 0 else poly((1, 0), (.75, .9), (.2, 1), (.45, .6), (.1, .5), (.5, .2), (.6, 0)))
def shaft(m, a, b, mat, trim, w=1.1): m.cube(P0, (-w/2, 24-w/2, a), (w, w, b-a), mat); [m.mid(P0, (0, 24, z), (w+.5, w+.5, .9), trim) for z in (a+.6, 2.4, -2.4, b-.4)]
def orbz(m, z, r, col, trim, style):
    o = M(K_, col, glow=True); m.mid(P0, (0, 24, z), (r, r, r), o, rot=[45, 30, 0]); m.mid(P0, (0, 24, z), (r*.72, r*.72, r*.72), o, rot=[10, 65, 20])
    if style == 0: [horn(m, P0, (dx*1., 24+dy*1., z+r*.8), (-90+dy*-34, 0, dx*34), [(.9, .9, 1.7), (.7, .7, 1.6), (.4, .4, 1.4)], trim, curl=(dy*28, 0, -dx*28), both=False) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if style == 1: [m.mid(P0, (0, 24+math.cos(a)*r*1.35, z+math.sin(a)*r*1.35), (.8, .8, r*.95), trim, rot=[math.degrees(a), 0, 0]) for a in [k/8*6.283 for k in range(8) if k not in (6,)]]; m.mid(P0, (0, 24, z-r*1.7), (.7, .9, 2), trim)
    if style == 2: [m.cube(P0, (0, 24+(1 if s > 0 else -6), z-3.4), (0, 5, 7), trim, cut=poly((1, 1), (.6, .5), (.1, 0), (.3, .45), (0, .5), (.35, .75), (.2, .9)) if s > 0 else poly((1, 0), (.6, .5), (.1, 1), (.3, .55), (0, .5), (.35, .25), (.2, .1))) for s in (1, -1)]
def weapon(id):
    w = W[id]; ty = w['type']; art = w.get('art')
    if art: a = ART[id]; bl, tr, gl, gr = a[5], a[6], a[7], '#2a2030'; T = 5; st = 2
    else: t = TIERS[w['tier']]; bl, tr, gr, gl = t[4], t[5], t[6], t[7]; T = list(TIERS).index(w['tier']); st = (0, 0, 1, 1, 2, 2)[T]
    m = WM('w_'+id); trim = M(T_, tr); gem = M(K_, gl, glow=True) if gl else None; g = M(L_, gr); wood = M(W_, gr if T > 1 else '#6a4a30')
    if ty == 'sword': grip(m, 4.4, g, trim, gem); guard(m, 2.4, trim, gem, st); blade(m, -2.8, 13+T*.5, 2.3+T*.14, bl, gl, serr=T == 4, curve=0)
    elif ty == 'greatsword': grip(m, 7, g, trim, gem, 1.15); guard(m, 3.8, trim, gem, st); blade(m, -2.9, 18+T*.7, 4.+T*.25, bl, gl, t=1.2, serr=T in (4, 5), taper=.7)
    elif ty == 'dagger': grip(m, 3.2, g, trim, gem, .9); guard(m, 1.2, trim, None, min(st, 1)); blade(m, -2.7, 7+T*.4, 1.8+T*.08, bl, gl, t=.6, curve=3.4 if T > 1 else 0, serr=T >= 4)
    elif ty == 'spear':
        shaft(m, -13, 12, wood, trim, 1.); blade(m, -13.6, 5.2+T*.4, 2.5+T*.16, bl, gl, t=.8, taper=.4); m.mid(P0, (0, 24, -13.4), (1.8, 1.8, 1.6), trim); gem and m.mid(P0, (0, 24, -13.4), (2.2, 1.2, 1.2), gem, rot=[45, 0, 0])
        [horn(m, P0, (0, 24+s*.8, -13.4), (-56 if s > 0 else -124, 0, 0), [(.8, 1., 1.6), (.6, .7, 1.6+T*.2), (.4, .4, 1.2)], M(T_, bl), curl=(-s*16, 0, 0), both=False) for s in (1, -1)]; T < 2 and m.cube(P0, (0, 20.8, -13), (0, 3, 2.6), M(C_, '#b0362a'), cut=fringe(3, 2)); m.mid(P0, (0, 24, 12.6), (.8, .8, 1.8), trim)
    elif ty == 'bow':
        L = M(T_, bl) if T > 1 else wood; m.mid(P0, (0, 24, 0), (1.3, 3.6, 1.6), g); [m.mid(P0, (0, 24+s*1.9, 0), (1.6, .9, 1.9), trim) for s in (1, -1)]; gem and m.mid(P0, (0, 24, -.9), (1.1, 1.1, 1.1), gem, rot=[45, 0, 0])
        for s in (1, -1): p = horn(m, P0, (0, 24+s*2, 0), (14 if s > 0 else 166, 0, 0), [(1.1, 1.7, 3.2), (1., 1.5, 3), (.9, 1.2, 2.6), (.7, .9, 1.8)], L, curl=(-s*-15, 0, 0), both=False, tip=trim); st and m.cube(P0, (0, 24+(3 if s > 0 else -8.6), -4.6), (0, 5.6, 3.6), trim, cut=poly((1, 1), (.4, .7), (0, 0), (.8, .3), (1, .5)) if s > 0 else poly((1, 0), (.4, .3), (0, 1), (.8, .7), (1, .5)))
        m.cube(P0, (-.1, 24-9.2, 2.7), (.2, 18.4, .2), M('plain', gl or '#efe8d8', glow=bool(gl)))
    elif ty == 'staff': shaft(m, -13, 11, wood if T < 4 else M(B_, gr), trim, 1.1); orbz(m, -15.4, 2.7+T*.12, gl or '#7fe0ff', trim, st); m.mid(P0, (0, 24, 11.4), (1.2, 1.2, 1.6), trim)
    elif ty == 'scythe':
        shaft(m, -14, 12, wood if T < 4 else M(B_, gr), trim, 1.05); m.mid(P0, (0, 24, -13.6), (1.9, 2.4, 2.6), trim); gem and m.mid(P0, (0, 24, -13.6), (2.3, 1.3, 1.3), gem, rot=[45, 0, 0]); k = 1+T*.05
        horn(m, P0, (0, 23, -13.8), (190, 0, 0), [(.9, 3*k, 3.4*k), (.8, 2.8*k, 3.4*k), (.7, 2.3*k, 3.2*k), (.55, 1.6*k, 2.8*k), (.4, .8*k, 2.2*k)], M(T_, bl), curl=(17, 0, 0), both=False); horn(m, P0, (0, 23, -13.2), (190, 0, 0), [(1.05, .7, 3.4*k), (.95, .7, 3.4*k), (.85, .6, 3.2*k)], gem or M(T_, tr), curl=(17, 0, 0), both=False); horn(m, P0, (0, 25, -13.6), (-14, 0, 0), [(.9, 1.4, 1.6), (.6, .8, 1.4)], trim, both=False)
    elif ty == 'tome':
        cv = M(L_, bl if T else '#6a3a2a', frame=tr); pg = M('plain', '#f0e6cc'); e = gl or '#7fe0ff'; m.cube(P0, (-3.2, 21.6, -7.4), (.7, 6, 7.4), cv, rot=[0, 24, 0], pivot=[0, 24, 0]); m.cube(P0, (2.5, 21.6, -7.4), (.7, 6, 7.4), cv, rot=[0, -24, 0], pivot=[0, 24, 0]) if 0 else None
        m.bones[P0]; [m.cube(P0, (s*.2-(5.2 if s < 0 else 0), 24, -4), (5.2, .7, 7.4), cv, rot=[0, 0, s*-16], pivot=[0, 24, 0]) or m.cube(P0, (s*.2-(4.8 if s < 0 else 0), 24.7, -3.7), (4.8, .8, 6.8), mt(pg, px=[('up', 1, 2+3*q, ['kkkkkkk' if q % 2 else 'kkkkk'], {'k': '#8a7a5a'}) for q in range(4)]), rot=[0, 0, s*-16], pivot=[0, 24, 0]) for s in (1, -1)]
        m.cube(P0, (-.5, 23.4, -4.2), (1, .9, 7.8), trim); m.mid(P0, (0, 28.2, -.4), (2, 2, 2), M(K_, e, glow=True), rot=[45, 45, 0]); st and [m.mid(P0, (math.cos(a)*3, 28.2+math.sin(a*2)*.5, -.4+math.sin(a)*3), (.7, 1.3, .7), M(K_, e, glow=True), rot=[0, 45, 20]) for a in [q*1.571+.5 for q in range(4)]]
        for i, c in enumerate(list(m.bones[P0]['cubes'])):  pass
    return m
def prop(id):
    """Small sculpted object rendered into the inventory icon."""
    m = Model('i_'+id); m.bone('p', (0, 0, 0)); c = lambda pos, s, mat, rot=None: m.mid('p', pos, s, mat, rot=rot); G = lambda q: M(K_, q, glow=True); H = lambda *a, **k: horn(m, 'p', *a, both=False, **k)
    if id.endswith('_ingot'): q = dict(steel='#c6d4e6', mythril='#7ae0e8', orichalcum='#ffb04a')[id[:-6]]; t = M(T_, q); c((0, 0, 0), (12, 3, 6), t, [0, 28, 0]); c((0, 1.8, 0), (10, 1.6, 4.4), t, [0, 28, 0])
    elif id.endswith('_ore'): q = dict(mythril='#7ae0e8', orichalcum='#ffb04a')[id[:-4]]; c((0, 0, 0), (7, 6, 6), M('stone', '#6a7080'), [10, 30, 6]); [c(p, (2.6, 2.6, 2.6), M(K_, q, glow=k == 0), [30*k, 40, 20]) for k, p in enumerate(((2, 2.4, -2.4), (-2.4, .6, -3), (.4, -1.6, -3.4), (3.2, -.6, -1)))]
    elif id == 'goblin_ear': m.cube('p', (0, -5, -7), (0, 10, 14), M(S_, '#7da53f'), cut=poly((.95, .95), (.6, .5), (.05, .02), (.75, .1), (1, .5), rim='#5a7a2a')); m.cube('p', (.2, -3.4, -4), (0, 7, 9), M(S_, '#c98a6a'), cut=poly((.95, .95), (.6, .5), (.05, .02), (.75, .1), (1, .5)))
    elif id == 'slime_core': c((0, 0, 0), (8, 6.4, 6.4), M('slime', '#4fb4f0', alpha=255), [20, 40, 0]); c((0, 0, 0), (6.4, 8, 6.4), M('slime', '#4fb4f0', alpha=255), [20, 40, 0]); c((0, 0, 0), (6.4, 6.4, 8), M('slime', '#4fb4f0', alpha=255), [20, 40, 0]); c((-1, 1, -4), (3, 3, 1.6), G('#e8fbff'), [0, 40, 45])
    elif id in ('crude_hide', 'thick_hide'): m.cube('p', (0, -7, -7), (0, 14, 14), M(F_, '#a07a4c' if id[0] == 'c' else '#6a4a3a'), cut=poly((.2, .02), (.4, .12), (.62, .1), (.84, .0), (.98, .2), (.86, .42), (.9, .7), (1, .92), (.74, .98), (.5, .88), (.24, 1), (.02, .84), (.14, .6), (.1, .36), (0, .16), rim='#f0e0c0'))
    elif id == 'iron_scrap': c((0, 0, 0), (8, 1.4, 4), M(T_, '#8a94a0'), [10, 30, 20]); c((1, 2, -1), (5, 1.2, 3), M(T_, '#a8745a'), [0, -30, -24]); c((-2, -2, -2), (3, 3, 1), M(T_, '#707a86'), [20, 0, 40])
    elif id in ('beast_fang', 'orc_tusk', 'mimic_tooth', 'horn_shard', 'demon_horn'):
        q = dict(beast_fang=('#efe6cc', '#fff'), orc_tusk=('#e0cfa0', '#b89a60'), mimic_tooth=('#fff2d8', '#d83a5a'), horn_shard=('#f0dca8', '#ffe05a'), demon_horn=('#3a222c', '#ff4a3a'))[id]; H((0, -6, 0), (30, 0, 0), [(4, 4, 3), (3.4, 3.4, 3), (2.6, 2.6, 3), (1.6, 1.6, 2.6), (.8, .8, 2)], M(B_, q[0]), curl=(-18, 0, 0), tip=G(q[1]) if id in ('horn_shard', 'demon_horn') else None); c((0, -6.4, .4), (4.6, 1.6, 4.6), M(T_, '#a85a4a' if id in ('mimic_tooth', 'beast_fang') else '#6a4a3a'), [30, 0, 0])
    elif id in ('bone_dust',): c((0, -2, 0), (8, 5, 8), M(L_, '#8a6a4a'), [0, 30, 0]); c((0, 1, 0), (6.4, 2, 6.4), M('plain', '#f4ecd8'), [0, 30, 0]); c((0, 2.4, 0), (3.6, 1.4, 3.6), M('plain', '#fff8e8'), [0, 10, 0]); c((0, -3, -4.4), (9, 1.2, .6), M(C_, '#c84a3a'), [0, 30, 0])
    elif id == 'cursed_bone': c((0, 0, 0), (2.4, 9, 2.4), M(B_, '#cfc4a8')); [c((x, y, 0), (3, 3, 3), M(B_, '#cfc4a8')) for x in (-1.4, 1.4) for y in (-5.4, 5.4)]; [c((0, y, -1.3), (1, 1.6, .5), G('#8a5aff')) for y in (-2.4, 0, 2.4)]
    elif id in ('grave_moss', 'treant_bark'):
        if id[0] == 'g': c((0, -2, 0), (9, 3, 9), M('stone', '#5a6058'), [0, 30, 0]); [c((x, y, z), (3.4, 2.4, 3.4), M(F_, '#6a9a4a'), [0, 20*x, 0]) for x, y, z in ((-2, .4, -2), (2, .2, -1), (0, 1.2, 1.4), (-1, .4, 3))]; c((1.4, 2.6, -1), (1, 2.6, 1), G('#b8ff7a'))
        else: c((0, 0, 0), (6, 11, 3), M(W_, '#6a4a30'), [0, 24, 10]); c((0, 0, -1.8), (3.4, 8, .8), M(W_, '#c08a4a'), [0, 24, 10]); c((0, .6, -2.4), (1.4, 4, .6), G('#c8ff5a'), [0, 24, 10])
    elif id in ('ectoplasm', 'troll_blood', 'health_potion', 'mana_potion', 'greater_potion', 'stamina_draught', 'sovereign_jelly'):
        q = dict(ectoplasm='#8ad8ff', troll_blood='#4ac87a', health_potion='#ff3a4a', mana_potion='#3a8aff', greater_potion='#ffb52e', stamina_draught='#8aff5a', sovereign_jelly='#c06aff')[id]; big = id in ('greater_potion', 'sovereign_jelly')
        B_w = 8 if big else 7; c((0, -3, 0), (B_w, 5, B_w), M('plain', q, glow=True)); c((0, -5.7, 0), (B_w-.6, .8, B_w-.6), M('plain', '#dfeefa')); c((0, .2, 0), (B_w, 1.6, B_w), M('plain', '#e4f4ff')); c((-B_w*.28, -2.6, -B_w/2-.2), (1, 3, .4), M('plain', '#ffffff')); c((B_w*.2, -3.6, -B_w/2-.2), (.9, .9, .4), M('plain', '#ffffff')); c((0, 2.2, 0), (4, 2.6, 4), M('plain', '#d4e8f6')); c((0, 4.2, 0), (4.8, 1, 4.8), M(T_, '#dca63a') if big else M('plain', '#ffffff')); c((0, 5.8, 0), (3, 2.4, 3), M(W_, '#a87a4a'))
        if big: [c((s*4.2, -1.6, 0), (1, 4, 5), M(T_, '#dca63a')) for s in (-1, 1)]; c((0, -2, -4.4), (2.2, 2.2, .8), G('#fff2c0'), [0, 0, 45])
    elif id in ('spirit_essence', 'infernal_ember', 'soul_shard', 'mana_crystal', 'rune_fragment', 'void_shard', 'world_shard', 'recall_crystal', 'evolution_catalyst'):
        q, k = dict(spirit_essence=('#8affd0', 1), infernal_ember=('#ff6a1a', 1), soul_shard=('#a88aff', 0), mana_crystal=('#4ab0ff', 0), rune_fragment=('#5ac8ff', 2), void_shard=('#c05aff', 0), world_shard=('#fff0a0', 0), recall_crystal=('#6affc8', 3), evolution_catalyst=('#ff7ad0', 3))[id]
        if k == 0: [H((x, -5, z), (a, 0, b), [(w, w, l), (w*.86, w*.86, l*.7), (w*.4, w*.4, l*.4)], M(K_, q, glow=g_)) for x, z, a, b, w, l, g_ in ((0, 0, 0, 4, 3.6, 7, 1), (2.6, 0, 0, 26, 2.4, 4.6, 0), (-2.6, 0, 0, -24, 2.4, 5, 0), (0, -2, 24, 8, 2, 3.4, 1))]; c((0, -5.4, 0), (8, 2, 5), M('stone', '#4a4860'), [0, 20, 0])
        if k == 1: [H((0, -5, 0), (0, 0, b), [(w, w, 3), (w*.8, w*.8, 3), (w*.5, w*.5, 2.6), (w*.25, w*.25, 2)], M(K_, q, glow=True), curl=(0, 0, -b*.7)) for b, w in ((0, 5), (26, 3), (-26, 3))]; c((0, -2.6, -2.2), (2.4, 2.8, 1), G('#fff6c8'))
        if k == 2: c((0, 0, 0), (9, 10, 2.4), M('stone', '#7a8290'), [0, 22, 12]); m.mid('p', (0, 0, -1.4), (6, 7, .6), M('stone', '#7a8290', px=[('north', 'c', 2, ['..gg..', '.g..g.', 'g.gg.g', '..gg..', 'g.gg.g', '.g..g.', '..gg..'], {'g': (q, True)})]), rot=[0, 22, 12])
        if k == 3: c((0, 0, 0), (5, 9, 5), M(K_, q, glow=True), [0, 45, 0]); [c((0, y, 0), (6, 1.4, 6), M(T_, '#dca63a'), [0, 45, 0]) for y in (-4.6, 4.6)]; [H((0, y*4.8, 0), (0 if y > 0 else 180, 0, 0), [(4, 4, 1.4), (2, 2, 1.4)], M(T_, '#dca63a')) for y in (1, -1)]
    elif id in ('thunder_bristle', 'storm_feather', 'seraph_plume'):
        q = dict(thunder_bristle=('#4a3a5a', '#ffe04a'), storm_feather=('#a8d8ff', '#ffffff'), seraph_plume=('#1c1626', '#ff4a7a'))[id]
        if id[0] == 't': [H((x, -6, 0), (0, 0, x*8), [(1.4, 1.4, 4), (1.1, 1.1, 4), (.7, .7, 3)], M(B_, q[0]), curl=(0, 0, -x*3), tip=G(q[1])) for x in (-2.4, -.8, .8, 2.4)]; c((0, -4, 0), (7, 1.6, 2.4), M(L_, '#8a5a34'))
        else: m.cube('p', (0, -8, -4), (0, 16, 8), M('feather', q[0], grad=q[1]), cut=poly((.5, 0), (.86, .2), (1, .5), (.8, .8), (.56, .92), (.54, 1), (.46, 1), (.44, .92), (.16, .78), (0, .46), (.16, .18), rim=q[1], lines=[(.5, .02, .5, 1, 1.3, 1)]))
    elif id in ('reptile_scale', 'dragon_scale'): q = '#4a8a4a' if id[0] == 'r' else '#c8323a'; m.cube('p', (0, -7, -5.6), (0, 14, 11.2), M('scale', q), cut=poly((.5, 0), (.9, .16), (1, .5), (.8, .82), (.5, 1), (.2, .82), (0, .5), (.1, .16), rim='#ffb04a' if id[0] == 'd' else '#b8e08a', lines=[(.5, 0, .5, 1, 1.25, 1)])); id[0] == 'd' and c((-.4, 1, 0), (.8, 2.6, 2.6), G('#ff7a2a'), [45, 0, 0])
    elif id in ('petrified_eye', 'void_iris', 'lich_phylactery', 'colossus_core', 'golem_core', 'dragon_heart', 'fox_bead'):
        q = dict(petrified_eye=('#a8a08a', '#ffb52e'), void_iris=('#2c2444', '#c86aff'), lich_phylactery=('#c8b884', '#6affa0'), colossus_core=('#8a9a6a', '#ffd24a'), golem_core=('#6a7080', '#5ac8ff'), dragon_heart=('#8a1c28', '#ff8a2a'), fox_bead=('#fff4f4', '#8ad8ff'))[id]; sh = M('stone', q[0])
        if 'eye' in id or 'iris' in id: c((0, 0, 0), (9, 7, 7), sh); c((0, 0, 0), (7, 9, 7), sh); c((0, 0, -3.6), (6, 6, 1.4), M('plain', '#f4ead8')); c((0, 0, -4.5), (3.6, 3.6, .8), G(q[1]), [0, 0, 45]); c((0, 0, -5), (1, 3.6, .6), M('plain', '#1a0c1c'))
        else:
            c((0, 0, 0), (6, 6, 6), G(q[1]), [35, 45, 0]); t = M(T_, '#dca63a') if id != 'golem_core' else M(T_, '#8a94a4'); [c((math.cos(a)*5.4, math.sin(a)*5.4, 0), (1.6, 4.4, 2.4), t, [0, 0, -math.degrees(a)]) for a in [k*1.047 for k in range(6)]]
            if id == 'dragon_heart': [H((x, 3, 0), (0, 0, x*9), [(2.4, 2.4, 2.4), (1.8, 1.8, 2)], M(S_, '#a82a34')) for x in (-2.2, 2.2)]; c((0, 0, 1), (8, 7, 4), M(S_, '#a82a34'), [0, 0, 45])
            if id == 'lich_phylactery': [c((s*3.6, 5.4, 0), (1, 4, 1), M(B_, '#e6dcc2'), [0, 0, s*-20]) for s in (-1, 1)]
            if id == 'fox_bead': [H((0, 0, 1), (0, 0, a), [(1.6, 1, 3), (1.6, 1, 3), (1.2, .8, 2.4)], M(F_, '#fff4f4'), tip=M(F_, '#d84a5a')) for a in range(-80, 81, 40)]
    elif id == 'ancient_gear': g = M(T_, '#c89a48'); [c((math.cos(a)*4.4, math.sin(a)*4.4, 0), (3, 2.4, 2.6), g, [0, 0, -math.degrees(a)]) for a in [k*.7854 for k in range(8)]]; c((0, 0, 0), (7.4, 7.4, 1.8), g); c((0, 0, 0), (7, 7, 1.7), g, [0, 0, 45]); c((0, 0, -1), (2.4, 2.4, 1), G('#6ae0ff'), [0, 0, 45])
    elif id in ('champion_seal', 'kings_crest', 'demon_sigil'):
        q = dict(champion_seal=('#c06a3a', '#ffd86a'), kings_crest=('#f0bc3c', '#7ed957'), demon_sigil=('#3a1418', '#ff4a2a'))[id]; c((0, 0, 0), (9, 9, 1.6), M(T_, q[0])); c((0, 0, 0), (8.6, 8.6, 1.5), M(T_, q[0]), [0, 0, 45]); c((0, 0, -1), (3.4, 3.4, 1), G(q[1]), [0, 0, 45]); id == 'kings_crest' and [H((x, 5, 0), (0, 0, x*6), [(2, 1.4, 2), (1.2, 1, 1.8)], M(T_, q[0])) for x in (-3, 0, 3)]
        if id == 'demon_sigil': [H((x*4, 3, 0), (0, 0, x*50), [(1.8, 1.6, 2.4), (1.4, 1.2, 2.4), (.8, .7, 2)], M(B_, '#1c1016'), curl=(0, 0, -x*30), tip=G(q[1])) for x in (-1, 1)]
        if id == 'champion_seal': m.cube('p', (-3, -10, .4), (6, 6, 0), M(C_, '#b0362a'), cut=fringe(2, 3))
    elif id in ('stolen_ledger', 'status_book'): q = ('#6a3a2a', '#c8a060', '#e8dcc0') if id[0:2] == 'st' and id != 'status_book' else ('#2f3a8a', '#e8c050', '#8ae0ff'); c((0, 0, 0), (8.4, 11, 2.6), M('plain', '#f0e6cc')); [c((.2, 0, z), (9.4, 12, .8), M(L_, q[0], frame=q[1])) for z in (-1.6, 1.6)]; c((-4.6, 0, 0), (1, 12, 4), M(L_, q[0])); c((.6, .6, -2.2), (3.2, 3.2, .7), G(q[2]) if id == 'status_book' else M(T_, q[1]), [0, 0, 45])
    elif id in ('veil_writ', 'skill_scroll', 'escort_letter'):
        q = dict(veil_writ=('#f4f0ff', '#8a5ae0'), skill_scroll=('#f4e4b8', '#3a9aff'), escort_letter=('#f8f0dc', '#c83a3a'))[id]
        if id == 'escort_letter': c((0, 0, 0), (12, 8, .8), M('plain', q[0], frame='#c8b890')); c((0, 1.4, -.6), (5.6, 5.6, .4), M('plain', '#e8dcc0'), [0, 0, 45]); c((0, -.2, -1), (2.6, 2.6, .8), M(K_, q[1]), [0, 0, 45])
        else: c((0, 0, 0), (8, 9, .8), M('plain', q[0], px=[('north', 'c', 4+3*i, ['k'*(11-2*(i % 2))], {'k': (q[1], True)}) for i in range(4)])); [c((0, y, 0), (9.4, 2, 2), M(W_, '#8a5a34')) for y in (-5, 5)]; [c((x, y, 0), (1.2, 2.8, 2.8), M(T_, '#dca63a')) for x in (-5, 5) for y in (-5, 5)]
    elif id == 'antidote_salve': c((0, -1.6, 0), (9, 5, 9), M(W_, '#a87a4a')); c((0, 1.2, 0), (7.6, 1.6, 7.6), M('plain', '#c8ffb0')); c((0, 2.4, 0), (3.6, 1.6, 3.6), M(F_, '#5ab04a'), [0, 45, 0])
    elif id == 'reset_hourglass': [c((0, y, 0), (9, 1.6, 9), M(T_, '#dca63a')) for y in (-6, 6)]; [H((0, 0, 0), (a, 0, 0), [(1.6, 1.6, 1.4), (4, 4, 1.6), (6, 6, 2.4)], M('slime', '#e4f4ff', alpha=130)) for a in (0, 180)]; c((0, -3.8, 0), (4.4, 2.6, 4.4), G('#ffd86a')); [c((x, 0, z), (1, 11, 1), M(T_, '#dca63a')) for x in (-3.6, 3.6) for z in (-3.6, 3.6)]
    elif id == 'boss_effigy': c((0, -2.4, 0), (5, 6, 3.4), M('stone', '#4a3a4a')); c((0, 3, 0), (5.4, 5, 5), M('stone', '#4a3a4a', px=[('north', 2, 4, ['rr..rr'], {'r': ('#ff3a4a', True)})])); [H((x*2, 5, 0), (0, 0, x*30), [(1.6, 1.6, 2), (1, 1, 2)], BONE, curl=(0, 0, -x*20)) for x in (-1, 1)]; c((0, -5.6, 0), (7.4, 1.4, 5.6), M('stone', '#6a5a6a'))
    elif id.startswith('sigil_'): q = ['#5ac8ff', '#ff7a4a', '#8aff6a', '#d07aff'][int(id[-1])-1]; g = M(T_, '#e8d8a8'); c((0, 0, 0), (10, 10, 1.6), g, [0, 0, 45]); c((0, 0, -.6), (8, 8, 1.2), M(T_, '#2a3048'), [0, 0, 45]); n = int(id[-1]); [c(((k-(n-1)/2)*2.2, 0, -1.6), (1.1, 5, .8), G(q)) for k in range(n)]; [c((x*7, y*7, 0), (1.8, 1.8, 1.4), G(q), [0, 0, 45]) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    elif id in ACC:
        q = dict(copper_charm=('#c87a4a', '#8affa0', 1), captains_ring=('#dca63a', '#ff4a4a', 0), windstep_anklet=('#a8d8c8', '#8affc0', 0), band_of_embers=('#8a94a4', '#ff6a2a', 0), frostbound_ring=('#e4f4ff', '#6ac8ff', 0), stormglass_earring=('#dca63a', '#ffe04a', 1), vampiric_locket=('#6a2030', '#ff3a5a', 1), sages_monocle=('#ffb04a', '#8ae0ff', 2), guardian_idol=('#c89a48', '#8affa0', 3), soulbound_pendant=('#d8c8ff', '#b07aff', 1), crown_of_two_worlds=('#f0c04a', '#7afff0', 4))[id]; t = M(T_, q[0])
        R_ = lambda r, w, d, y=0, n=12, sk=(): [c((math.cos(a)*r, y+math.sin(a)*r, 0), (w, r*.62, d), t, [0, 0, -math.degrees(a)]) for a in [k/n*6.283 for k in range(n) if k not in sk]]
        if q[2] == 0: R_(5, 1.6, 2.6, -1.5); c((0, 4.6, 0), (4, 2.4, 3.6), t); c((0, 6.2, 0), (3, 3, 3), G(q[1]), [45, 0, 45])
        if q[2] == 1: R_(5, .9, .9, 3, 14, (10, 11)); c((0, -4, 0), (5, 5.6, 1.8), t, [0, 0, 45]); c((0, -4, -1), (3, 3, 1.2), G(q[1]), [0, 0, 45])
        if q[2] == 2: R_(4.6, 1.4, 1.6, 0, 14); c((0, 0, 0), (7.4, 7.4, .5), M('slime', q[1], alpha=120)); [c((5.4+i*.7, -4-i*1.7, 0), (.8, 1.9, .8), t, [0, 0, 20]) for i in range(3)]
        if q[2] == 3: c((0, -1, 0), (7, 8, 5), t); c((0, 5, 0), (5, 4, 4.4), t); c((0, -1, -2.8), (3, 3, 1), G(q[1]), [0, 0, 45]); [c((x*1.2, 5.2, -2.4), (1, 1, .6), G(q[1])) for x in (-1, 1)]; [c((x*4.2, -1, 0), (1.6, 6, 3), t) for x in (-1, 1)]
        if q[2] == 4: [c((math.cos(a)*6, -2, math.sin(a)*6), (3.4, 3, 1.2), t, [0, 90-math.degrees(a), 0]) for a in [k*.628 for k in range(10)]]; [H((math.cos(a)*6, -.4, math.sin(a)*6), (0, 0, 0), [(1.8, 1.8, 2.4), (1.2, 1.2, 2), (.6, .6, 1.4)], t, tip=G('#fff0a0' if k % 2 else q[1])) for k, a in enumerate([k*1.257+.314 for k in range(5)])]; c((0, -1.6, -6.6), (2.6, 2.6, 1), G(q[1]), [0, 0, 45])
    else: raise KeyError(id)
    return m
class AM(PM):
    """Armor piece on the vanilla rig; elbow/knee bones alias to the single limb bones."""
    AL = {f'{s}{b}': f'{s}{c}' for s in ('right', 'left') for b, c in (('Forearm', 'Arm'), ('Shin', 'Leg'), ('Foot', 'Leg'))}
    def __init__(s, n): super().__init__(n); s.vis = (3, 3); s.vo = (0, 1.5, 0); s.cy, s.W, s.ey, s.wr, s.lx, s.ky, s.foot = 15.4, (8, 4, 4), 17.5, 13, 1.95, 7, 2.6; s.C = (8, 8.6, 4); s.H = (8, 8, 8); s.ax = 6
    def cube(s, bone, *a, **k): return super().cube(s.AL.get(bone, bone), *a, **k)
    def bone(s, n, piv=(0, 0, 0), parent=None, rot=None): return super().bone(n, piv, parent, rot)
def armor(st, piece):
    S = ARMOR[st][4]; m = AM(f'a_{st}_{piece}'); a, b, t, c = M(T_ if st != 'ranger' and st != 'archon' else (C_ if st == 'archon' else L_), S['a'], **({'rivet': 1} if st == 'guild' else {})), M(L_ if st != 'abyss' else T_, S['b'], **({'frame': S['t']} if st == 'abyss' else {})), M(T_, S['t']), M(C_, S['c'], trim=S['t'], trimw=.5); g = M(K_, S.get('g', '#8affc0'), glow=True)
    if st == 'wyrm': a = M('scale', S['a'])
    if piece == 'helmet':
        if st == 'ranger': m.cc('head', (0, 27.6, .3), (9.2, 4.8, 9), c); m.cube('head', (-4.7, 23.4, 3.6), (9.4, 6, 1.4), c); m.both('head', (4, 23.4, -3), (.9, 5, 7), c); horn(m, 'head', (0, 31, 3), (-64, 0, 0), [(6, 4, 2.6), (4, 2.6, 2.4), (2, 1.6, 2)], c, curl=(-20, 0, 0), both=False); m.cube('head', (4.4, 29, -1.4), (0, 6, 3.4), M('feather', '#d84a3a'), cut=poly((.5, 0), (1, .3), (.6, 1), (.4, 1), (0, .3)), rot=[-24, 0, 12]); m.mid('head', (0, 30, -4.6), (1.6, 1.6, .7), t, rot=[0, 0, 45])
        if st == 'guild': m.cc('head', (0, 28.4, 0), (9.2, 4.2, 9.2), a); m.both('head', (3.9, 23.6, -1.6), (.9, 5, 6), a); m.cube('head', (-4.6, 23.6, 3.8), (9.2, 5, .9), a); m.cc('head', (0, 28, 0), (10.2, 1, 10.4), t); m.mid('head', (0, 27.6, -4.9), (1.1, 5, .8), t); plume(m, M(H_, S['b']), 1.); m.both('head', (4.7, 27, -1.4), (0, 5, 6), M('feather', '#f4f4ff'), cut=poly((0, .6), (.35, .3), (1, 0), (.8, .3), (1, .35), (.7, .6), (.8, .7), (.3, 1), (0, .9)), rot=[0, 16, 14])
        if st == 'archon': m.cc('head', (0, 30.6, 0), (13.6, .9, 13.6), M(C_, S['a'], frame=S['t'])); m.cc('head', (0, 31.4, 0), (9.4, 1.8, 9.4), M(C_, S['b'], trim=S['t'], trimw=.5)); horn(m, 'head', (0, 32.8, 0), (-8, 0, 0), [(8, 8, 2.6), (6, 6, 2.6), (4, 4, 2.6), (2.4, 2.4, 2.4), (1.2, 1.2, 2)], mt(a, px=[('sides', 'c', 2, ['.g.', 'ggg', '.g.'], {'g': S['t']})]), curl=(-15, 0, 6), both=False); m.mid('head', (0, 32.4, -5), (1.9, 1.9, .9), g, rot=[0, 0, 45])
        if st == 'wyrm': helm(m, a, t, S['g']); m.horn(M(B_, '#e8dcc0'), 3, 3, (2.4, 4.4, 2.4), 20, 31, 0, back=2); [m.both('head', (4.4, 26+i*1.6, -1+i), (0, 2.6, 4), M('scale', S['t']), cut=poly((0, .4), (1, 0), (.7, .5), (1, 1), (0, .8)), rot=[0, 26, 0]) for i in range(2)]
        if st == 'abyss': helm(m, b, t, S['g'], slit='slit'); m.crown(M(T_, S['b'], frame=S['t']), S['g'], 32.4, 5); m.halo(g, 36.6, 5.4, broken=True)
    if piece == 'chestplate':
        if st == 'ranger': chestplate(m, a, M(L_, S['b']), None, tass=False, gorget=c, ridge=False); m.cube('body', (-.8, 15, -3.6), (1.6, 10, .8), STRAP, rot=[0, 0, 42]); m.back(c, ln=15); m.arms(17, (4.6, 4, 4.6), c, inflate=.1); gauntlets(m, b, t, .6)
        if st == 'guild': chestplate(m, a, t, None, tass=False, gorget=a); m.cube('body', (-1.9, 17.4, -4.5), (3.8, 5, .5), M(C_, S['b'], frame=S['t'], px=[('north', 'c', 3, ['y.y.y', 'yyyyy', '.yyy.', '..y..'], {'y': '#ffd86a'})])); pauldrons(m, a, t, 2, 1.); gauntlets(m, a, t); m.back(M(C_, S['b'], trim=S['t']), ln=18)
        if st == 'archon': m.cc('body', (0, 12, 0), (8.8, 12.2, 5), M(C_, S['a'])); m.cc('body', (0, 21.4, 0), (10.4, 3, 6.4), M(C_, S['b'], trim=S['t'], trimw=.5)); m.cube('body', (-1.5, 12, -3), (3, 9.4, .7), M(C_, S['b'], frame=S['t'])); m.mid('body', (0, 21, -3.6), (1.9, 1.9, 1), g, rot=[0, 0, 45]); m.arms(13.4, (5, 9.4, 5), M(C_, S['a']), inflate=0); m.arms(12.6, (5.8, 3, 5.8), M(C_, S['a'], trim=S['t'], trimw=.6), inflate=0); m.back(M(C_, S['a'], trim=S['t'], px=[('south', x, y, ['.g.', 'ggg', '.g.'], {'g': S['t']}) for x, y in ((3, 3), (10, 6))]), ln=20); m.orbit(g, 3, 10, 21, (1.2, 2.2, 1.2))
        if st == 'wyrm': chestplate(m, a, t, g, tass=False, gorget=M(T_, S['b'])); pauldrons(m, a, t, 3, 1., spike=M(B_, '#e8dcc0')); gauntlets(m, M(T_, S['b']), t); m.cc('body', (0, 12.6, -.2), (8.6, 3, 5.2), M('scale', '#e0b070')); m.back(M(C_, S['c'], trim=S['t']), ln=19)
        if st == 'abyss': chestplate(m, b, t, g, tass=False, gorget=b); pauldrons(m, b, t, 3, 1.1, spike=g); gauntlets(m, b, t); [m.both('body', (1, 13.4+i*1.4, -3.2), (2.6, .5, .5), g, rot=[0, 0, -12]) for i in range(2)]; m.back(M(C_, S['c'], trim=S['t'], grad='#0a0612'), ln=21, w=10)
    if piece == 'leggings':
        m.cc('body', (0, 11.6, 0), (8.8, 1.8, 4.9), M(L_, S['b'])); m.mid('body', (0, 12.5, -2.7), (2.2, 2, .8), t if st != 'archon' else g); k = M(C_, S['c']) if st in ('ranger', 'guild', 'archon') else b; m.legs(4.6, (4, 7.6, 4), k, inflate=.32)
        if st in ('guild', 'wyrm', 'abyss'): [m.ct(n+'Leg', (sg*(m.lx+.3), 11.8, 0), (4.8, 4.4, 5.2), a if st != 'abyss' else b, rot=[0, 0, sg*7], pivot=[sg*2, 12, 0]) for sg, n in SG]; [m.ct(n+'Leg', (sg*(m.lx+.3), 7.8, 0), (5, .8, 5.4), t, rot=[0, 0, sg*7], pivot=[sg*2, 12, 0]) for sg, n in SG]
        if st in ('ranger', 'archon'): [m.cube(n+'Leg', (sg*(m.lx+.3)-2.6, 3 if st == 'archon' else 6, z), (5.2, 9 if st == 'archon' else 6, .5), c, rot=[r, 0, 0], pivot=[0, 12, 0]) for sg, n in SG for z, r in ((-2.8, -5), (2.4, 5))]; [m.cube(n+'Leg', (sg*(m.lx+2.4)-.25, 3 if st == 'archon' else 6, -2.6), (.5, 9 if st == 'archon' else 6, 5.2), c, rot=[0, 0, sg*-7 if 0 else -sg*7], pivot=[sg*4, 12, 0]) for sg, n in SG]
    if piece == 'boots':
        bb = M(L_, S['b']) if st in ('ranger', 'archon') else a if st != 'abyss' else b
        for sg, n in SG: x = sg*m.lx; m.cc(n+'Leg', (x, 0, -.1), (4.9, 5.4, 4.9), bb); m.cc(n+'Leg', (x, 0, -2.6), (4.2, 2, 1.8), bb); m.cc(n+'Leg', (x, 5, -.1), (5.5, 1.2, 5.5), t); m.mid(n+'Leg', (x, 6.4, -2.6), (3.2, 2.6, 1.3), t if st != 'ranger' else bb, rot=[-10, 0, 0]); st in ('wyrm',) and [horn(m, n+'Leg', (x+q, .8, -3.4), (100, 0, 0), [(.9, .9, 1.2), (.5, .5, .8)], M(B_, '#e8dcc0'), both=False) for q in (-1.2, 0, 1.2)]; st == 'abyss' and m.mid(n+'Leg', (x, 2.8, -2.8), (1.4, 1.4, .8), g, rot=[0, 0, 45]); st in ('archon', 'ranger') and m.cube(n+'Leg', (sg*(m.lx+2.6), 3, -1), (0, 4, 5), M('feather', '#fff4d8' if st == 'archon' else '#8ac86a'), cut=poly((0, .5), (.4, .1), (1, 0), (.8, .5), (.9, .8), (.3, 1)), rot=[0, sg*20, 0])
    return m

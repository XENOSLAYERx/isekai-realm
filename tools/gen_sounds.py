"""All sound effects and music, synthesised from code with numpy (no samples, so nothing to license) and encoded with ffmpeg."""
import os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
from common import *
from gen_ui import EL
SR = 32000; O = RP+'/sounds/isekai'; TAU = 2*np.pi
R = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d*SR))/SR
def lp(x, f):   # brick-soft low pass
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X/np.sqrt(1+(q/f)**6), len(x))
def hp(x, f): return x-lp(x, f)
def env(d, a=.005, k=5, h=0): t = t_(d); e = np.minimum(1, t/max(a, 1e-4))*np.exp(-k*np.maximum(0, t-a-h)/d); f = int(.01*SR); e[-f:] *= np.linspace(1, 0, f); return e
def path(d, *p):   # log interpolation through frequencies
    n = int(d*SR); return np.exp(np.interp(np.linspace(0, len(p)-1, n), range(len(p)), np.log(p)))
def osc(f, kind='sin', ph=0): a = np.cumsum(f)/SR*TAU+ph; return np.sin(a) if kind == 'sin' else sum(np.sin(a*k)/k for k in range(1, 9))*.6 if kind == 'saw' else sum(np.sin(a*k)/k for k in (1, 3, 5, 7))*.9
def noise(d): return R.standard_normal(int(d*SR))
def band(d, f, w):   # noise centred on a moving frequency
    n = lp(noise(d), w); n /= np.abs(n).max()+1e-9; return n*osc(f if hasattr(f, '__len__') else np.full(int(d*SR), float(f)))
def add(*xs):   # (signal, gain, delay seconds)
    L = max(len(x)+int(dl*SR) for x, g, dl in xs); o = np.zeros(L)
    for x, g, dl in xs: i = int(dl*SR); o[i:i+len(x)] += x*g
    return o
def verb(x, d=.8, mix=.3, tone=4000):
    n = int(d*SR); ir = lp(R.standard_normal(n), tone)*np.exp(-6*np.arange(n)/n); ir /= np.sqrt((ir**2).sum()); m = len(x)+n; w = np.fft.irfft(np.fft.rfft(x, m)*np.fft.rfft(ir, m), m); y = w*mix; y[:len(x)] += x*(1-mix*.4); return y
def bell(f, d, ratios=(1, 2.01, 2.76, 5.4, 8.9), k=5): return sum(osc(np.full(int(d*SR), f*r))*env(d, .003, k*(1+i*.7))/(1+i*.8) for i, r in enumerate(ratios))
def thump(f=120, d=.35, drop=.35): return osc(path(d, f, f*drop))*env(d, .002, 6)
def crackle(d, n, f=3000): x = np.zeros(int(d*SR)); [x.__setitem__(slice(i, i+60), x[i:i+60]+R.standard_normal(60)*np.exp(-np.arange(60)/12)*R.uniform(.3, 1)) for i in R.integers(0, len(x)-60, n)]; return hp(x, f*.3)
def whoosh(d, a, b, c, w=500): return band(d, path(d, a, b, c), w)*np.sin(np.linspace(0, np.pi, int(d*SR)))**1.4
def bubbles(d, n, lo=300, hi=1100): return add(*[(osc(path(.07, f, f*1.9))*env(.07, .004, 4), R.uniform(.3, 1), R.uniform(0, d-.08)) for f in R.uniform(lo, hi, n)])
def voice(f, d, v=(700, 1100, 2500)): s = osc(np.full(int(d*SR), float(f))*(1+.006*np.sin(TAU*5*t_(d))), 'saw'); S = np.fft.rfft(s); q = np.fft.rfftfreq(len(s), 1/SR); return np.fft.irfft(S*sum(np.exp(-((q-c)/(90+c*.06))**2) for c in v), len(s))*3
def arp(fs, d, gap, k=5, r=(1, 2, 3.01)): return add(*[(bell(f, d, r, k), .8, i*gap) for i, f in enumerate(fs)])
N = lambda s: 440*2**((s-69)/12)
CH = lambda r, *iv: [N(r+i) for i in iv]
def cast(e):
    if e == 'fire': return add((whoosh(.6, 200, 900, 300, 500), 1, 0), (crackle(.6, 60), .5, .05), (thump(140, .4), .5, .05))
    if e == 'water': return verb(add((bubbles(.5, 16), .8, 0), (whoosh(.6, 400, 1400, 600, 400), .7, 0)), .6, .25)
    if e == 'ice': return verb(add((arp([2093, 2637, 3136, 3951], .4, .045, 7, (1, 2.4, 4.1)), .5, 0), (hp(noise(.35), 5000)*env(.35, .1, 5), .25, 0)), .8, .35, 8000)
    if e == 'wind': return add((whoosh(.7, 500, 2200, 700, 700), 1, 0), (whoosh(.5, 900, 3200, 1200, 500), .5, .1))
    if e == 'earth': return add((lp(noise(.6), 260)*env(.6, .05, 4), 3, 0), (crackle(.6, 40, 900), .5, .05), (thump(85, .5), .9, .05))
    if e == 'lightning': return add((osc(path(.35, 90, 2400, 180), 'saw')*env(.35, .01, 3)*(R.random(int(.35*SR)) > .25), .5, 0), (crackle(.45, 120), .9, 0), (hp(noise(.12), 2500)*env(.12), .8, .02))
    if e == 'light': return verb(arp(CH(76, 0, 4, 7, 12, 16), .6, .04, 5), 1, .35, 7000)
    if e == 'darkness': return verb(add((osc(path(.8, 150, 62), 'saw')*env(.8, .2, 4), .5, 0), (osc(path(.8, 157, 65), 'saw')*env(.8, .2, 4), .5, 0), (whoosh(.8, 300, 140, 90, 200), .9, 0)), 1, .4, 1600)
    if e == 'healing': return verb(arp(CH(72, 0, 7, 12, 16, 19, 24), .6, .06, 5, (1, 2)), 1, .4, 6000)
    if e == 'space': return verb(add((osc(path(.6, 220, 1760, 440))*osc(path(.6, 37, 211))*env(.6, .12, 4), .8, 0), (whoosh(.6, 1200, 300, 2600, 300), .5, 0)), 1, .4)
    if e == 'time': return verb(add(*[(hp(noise(.02), 3000)*env(.02, .001, 6), .8, i*.11) for i in range(5)], (bell(660, .7)[::-1], .5, 0)), .9, .35)
    if e == 'gravity': return verb(add((osc(path(.8, 220, 34))*env(.8, .05, 3), 1.2, 0), (whoosh(.7, 500, 160, 60, 160), .8, 0)), .8, .3, 1200)
    if e == 'summoning': return verb(add((voice(N(57), .8)*env(.8, .2, 3), .6, 0), (arp(CH(69, 0, 7, 12), .4, .09, 6), .6, .1), (thump(80, .4), .6, .35)), 1, .4)
    if e == 'necromancy': return verb(add((voice(N(45), .8, (500, 900, 2300))*env(.8, .2, 3), .7, 0), (voice(N(51), .8, (500, 900, 2300))*env(.8, .25, 3), .5, 0), *[(hp(noise(.03), 900)*env(.03, .001, 5), .7, x) for x in (.1, .17, .29, .33, .46)]), 1, .4, 2200)
    if e == 'chaos': return verb(add((osc(path(.2, 200, 900), 'saw')*env(.2), .5, 0), (osc(path(.2, 1300, 150), 'sq')*env(.2), .4, .12), (osc(path(.3, 90, 700), 'saw')*env(.3), .5, .24), (crackle(.5, 50), .5, 0)), .8, .35)
    if e == 'blood': return verb(add((thump(75, .25), 1.1, 0), (thump(65, .3), .9, .17), (whoosh(.5, 180, 700, 240, 180), .8, .05)), .6, .25, 1500)
    if e == 'spirit': return verb(add((voice(N(69), .8)*env(.8, .15, 3), .6, 0), (voice(N(76), .8)*env(.8, .2, 3), .5, 0), (whoosh(.7, 800, 1700, 900, 200), .3, 0)), 1.1, .45, 5000)
    if e == 'physical': return whoosh(.3, 500, 1700, 400, 600)
    return verb(add((osc(path(.4, 330, 990))*env(.4, .05, 4), .6, 0), (bell(990, .5), .5, .12), (whoosh(.5, 700, 2100, 900, 300), .4, 0)), .7, .35)   # arcane
def hit(e):
    if e == 'fire': return add((lp(noise(.6), 900)*env(.6, .004, 6), 2.2, 0), (thump(120, .5), 1, 0), (crackle(.6, 70), .5, .04))
    if e == 'water': return add((lp(noise(.45), 1800)*env(.45, .004, 6), 1.4, 0), (bubbles(.4, 12, 250, 800), .7, .04), (thump(150, .25), .5, 0))
    if e == 'ice': return verb(add((hp(noise(.12), 4000)*env(.12), 1, 0), (arp([3300, 2700, 4100, 2200, 3700], .25, .025, 8, (1, 2.7, 4.6)), .6, 0), (thump(200, .15), .6, 0)), .6, .25, 9000)
    if e == 'wind': return add((whoosh(.35, 2600, 1100, 500, 700), 1.1, 0), (thump(170, .15), .4, 0))
    if e == 'earth': return add((lp(noise(.6), 420)*env(.6, .003, 6), 3.4, 0), (thump(75, .6), 1.4, 0), (crackle(.6, 50, 700), .6, .05))
    if e == 'lightning': return verb(add((hp(noise(.09), 1200)*env(.09, .001, 5), 1.5, 0), (osc(path(.3, 1500, 70), 'saw')*env(.3, .002, 6), .6, 0), (crackle(.5, 90), .8, .03), (lp(noise(.7), 200)*env(.7, .02, 5), 2.2, .02)), .7, .25)
    if e == 'light': return verb(add((bell(1320, .5), .8, 0), (hp(noise(.1), 4000)*env(.1), .5, 0), (thump(180, .2), .5, 0)), .9, .35, 8000)
    if e == 'darkness': return verb(add((thump(95, .6, .3), 1.3, 0), (osc(path(.5, 420, 60), 'saw')*env(.5, .004, 6), .5, 0), (lp(noise(.4), 500)*env(.4), 1.1, 0)), .9, .35, 1500)
    if e == 'healing': return verb(arp(CH(79, 0, 5, 9), .5, .05, 5, (1, 2)), .9, .4, 6000)
    if e == 'space': return verb(add((osc(path(.4, 2400, 90))*env(.4, .003, 5), .9, 0), (thump(110, .4), .8, .06), (hp(noise(.2), 2500)*env(.2), .4, 0)), .9, .35)
    if e == 'time': return verb(add((bell(440, .7), .8, 0), (hp(noise(.02), 2500)*env(.02), 1, 0), (hp(noise(.02), 2500)*env(.02), .7, .09)), .8, .35)
    if e == 'gravity': return add((thump(62, .9, .4), 1.8, 0), (lp(noise(.7), 170)*env(.7, .01, 5), 3, 0))
    if e == 'summoning': return verb(add((bell(660, .5), .6, 0), (thump(130, .3), .8, 0), (voice(N(69), .4)*env(.4, .02, 5), .4, 0)), .8, .35)
    if e == 'necromancy': return verb(add((thump(100, .45), 1, 0), (voice(N(48), .5, (500, 900, 2300))*env(.5, .01, 5), .7, 0), *[(hp(noise(.03), 1000)*env(.03, .001, 5), .8, x) for x in (0, .05, .13, .18)]), .8, .35, 2200)
    if e == 'chaos': return verb(add((osc(path(.3, 1900, 60), 'sq')*env(.3, .002, 5), .5, 0), (osc(path(.35, 70, 1200), 'saw')*env(.35, .002, 5), .4, .03), (lp(noise(.4), 900)*env(.4), 1.4, 0), (thump(90, .4), .9, 0)), .7, .3)
    if e == 'blood': return add((lp(noise(.25), 800)*env(.25, .003, 7), 1.9, 0), (thump(110, .3), 1, 0), (whoosh(.25, 900, 500, 260, 260), .5, 0))
    if e == 'spirit': return verb(add((voice(N(81), .5, (900, 1600, 2700))*env(.5, .01, 5), .7, 0), (thump(150, .25), .5, 0), (whoosh(.4, 1900, 900, 600, 240), .4, 0)), 1, .45)
    if e == 'physical': return add((hp(noise(.07), 1500)*env(.07, .001, 5), .8, 0), (thump(170, .16), 1.1, 0), (lp(noise(.12), 900)*env(.12, .002, 6), 1, 0))
    return verb(add((bell(740, .4), .7, 0), (thump(160, .25), .8, 0), (hp(noise(.12), 2500)*env(.12), .5, 0)), .7, .3)
def slash(p=1, h=0): d = .28+h*.14; return add((whoosh(d, 900*p, 3400*p, 1100*p, 1100), 1, 0), (bell(2600*p, d, (1, 1.51, 2.3), 8), .16, .04), *([(thump(130, .25), .7, .1)] if h else []))
def clang(f=880, d=.6): return verb(add((bell(f, d, (1, 1.48, 2.13, 3.31, 4.7, 6.2), 6), .8, 0), (hp(noise(.05), 3000)*env(.05, .001, 5), .9, 0)), .5, .22, 8000)
def fan(notes, gap=.11, d=.9, k=4): return verb(add(*[(bell(N(n), d, (1, 2, 3, 4.02), k), .6, i*gap) for i, n in enumerate(notes)], *[(osc(np.full(int(d*SR), N(n-12)), 'saw')*env(d, .03, k), .12, i*gap) for i, n in enumerate(notes)]), 1.2, .3, 6000)
def sfx():
    S = {f'cast_{e}': cast(e) for e in EL}; S.update({f'hit_{e}': hit(e) for e in EL})
    S.setdefault('hit_spirit', hit('spirit')); S.setdefault('cast_spirit', cast('spirit')); S.setdefault('hit_physical', hit('physical')); S.setdefault('cast_physical', cast('physical'))
    S.update(dash=whoosh(.32, 600, 2400, 800, 800), blink=verb(add((osc(path(.22, 1800, 260))*env(.22, .003, 5), .7, 0), (hp(noise(.12), 3000)*env(.12), .5, 0)), .5, .3), slash=slash(), slash_heavy=slash(.72, 1), slash_low=slash(.6), leap=add((whoosh(.4, 300, 1500, 600, 500), 1, 0), (thump(130, .2), .6, 0)), vanish=verb(whoosh(.5, 2600, 1200, 400, 400), .8, .4),
        buff=verb(arp(CH(67, 0, 4, 7), .4, .05, 6), .7, .3), shield=verb(add((bell(520, .7, (1, 1.5, 2.02, 3)), .8, 0), (whoosh(.4, 300, 900, 700, 250), .4, 0)), .8, .35), summon=verb(add((voice(N(57), .9)*env(.9, .25, 3), .6, 0), (voice(N(64), .9)*env(.9, .3, 3), .5, 0), (thump(70, .6), .9, .3)), 1.1, .4), timestop=verb(add((osc(path(1, 900, 40))*env(1, .01, 3), .9, 0), *[(hp(noise(.02), 2500)*env(.02), .9, .08*i*(1+i*.22)) for i in range(7)]), 1.2, .35), mark=verb(bell(587, 1.1, (1, 2, 2.4, 3.6), 5), 1.1, .35), ready=bell(1568, .25, (1, 2), 6), tick=hp(noise(.02), 2200)*env(.02, .001, 6),
        ui_deny=add((osc(np.full(int(.1*SR), 196.), 'sq')*env(.1), .5, 0), (osc(np.full(int(.14*SR), 147.), 'sq')*env(.14), .5, .09)), ui_click=add((bell(1200, .07, (1, 2.7), 6), .7, 0), (hp(noise(.01), 2500)*env(.01, .001), .4, 0)), ui_talk=add((osc(path(.06, 420, 520))*env(.06, .005, 4), .7, 0), (osc(path(.06, 480, 400))*env(.06, .005, 4), .6, .07)),
        skill_up=fan([72, 76, 79], .07, .5), skill_get=fan([67, 72, 76, 79, 84], .08, .8), evolve_start=verb(add((osc(path(1.6, 60, 480), 'saw')*np.linspace(0, 1, int(1.6*SR))**2, .4, 0), (whoosh(1.7, 200, 900, 3200, 500), .8, 0)), .8, .3), evolve=verb(add((fan([60, 67, 72, 76, 79, 84], .06, 1.6, 3), .9, 0), (thump(55, 1, .5), 1.4, 0), (hp(noise(1), 3000)*env(1, .01, 5), .3, 0)), 1.6, .35), revive=fan([60, 64, 67, 72, 79], .12, 1.2, 3), dice=add(*[(hp(noise(.025), 1200)*env(.025, .001, 5), R.uniform(.5, 1), x) for x in (0, .07, .12, .2, .24, .33, .36)]), devour=add((osc(path(.6, 90, 44), 'saw')*env(.6, .06, 4)*(1+.7*osc(np.full(int(.6*SR), 23.))), .7, 0), (bubbles(.5, 8, 100, 260), .6, .1)),
        transform=verb(add((osc(path(1.3, 45, 300), 'saw')*env(1.3, .9, 3), .5, 0), (thump(50, 1, .5), 1.8, .85), (lp(noise(1), 700)*env(1, .005, 5), 1.8, .85), (fan([48, 55, 60, 63, 67], .03, 1.4, 3), .6, .85)), 1.4, .3), transform_hit=verb(add((thump(58, .8), 1.7, 0), (lp(noise(.7), 800)*env(.7), 1.8, 0)), .9, .3), transform_end=verb(whoosh(.8, 1500, 500, 150, 300), .8, .35),
        parry=clang(1180, .7), perfect=add((clang(1568, .8), .9, 0), (fan([84, 91], .05, .6), .4, .03)), guard=clang(520, .35), guardbreak=add((clang(330, .6), .9, 0), (crackle(.4, 60, 1200), .9, 0), (thump(90, .4), 1, 0)), hit_heavy=add((hit('physical'), 1, 0), (thump(72, .4), 1.4, 0), (lp(noise(.3), 500)*env(.3), 1.5, 0)),
        windup=add((osc(path(.4, 180, 420), 'saw')*env(.4, .25, 3), .4, 0), (whoosh(.4, 300, 800, 1100, 250), .7, 0)), boss_windup=verb(add((osc(path(1.1, 48, 95), 'saw')*env(1.1, .5, 3)*(1+.5*osc(np.full(int(1.1*SR), 17.))), .8, 0), (lp(noise(1), 260)*env(1, .4, 3), 1.8, 0)), 1, .3, 1800), boss_phase=verb(add((osc(path(1.6, 110, 38), 'saw')*env(1.6, .05, 3)*(1+.6*osc(np.full(int(1.6*SR), 21.))), .9, 0), (thump(48, 1.2), 1.7, 0), (voice(N(45), 1.4)*env(1.4, .2, 3), .7, 0)), 1.4, .35), boss_down=verb(add((lp(noise(1.6), 420)*env(1.6, .01, 5), 2.4, 0), (thump(46, 1.4), 1.7, 0), (fan([55, 62, 67, 71, 74], .1, 1.6, 3), .7, .5)), 1.6, .35), beam=add((osc(path(.9, 180, 210), 'saw')*env(.9, .06, 2)*(1+.4*osc(np.full(int(.9*SR), 33.))), .5, 0), (hp(noise(.9), 1800)*env(.9, .05, 2), .28, 0), (osc(path(.9, 880, 930))*env(.9, .05, 2), .25, 0)),
        levelup=fan([67, 71, 74, 79, 83, 86], .075, 1.1, 3.4), title=fan([62, 69, 74, 78], .13, 1.3, 3), loot=fan([79, 84], .06, .4, 6), loot_epic=fan([72, 76, 79, 84, 88], .06, .9, 4), loot_legend=fan([60, 67, 72, 76, 79, 84, 91], .08, 1.7, 3), potion=add((bubbles(.4, 9, 300, 700), .9, 0), (bell(1320, .35, (1, 2), 6), .4, .3)), equip=add((clang(700, .25), .5, 0), (hp(noise(.08), 1500)*env(.08), .6, .03)), upgrade=add((clang(620, .4), .8, 0), (clang(740, .4), .8, .22), (fan([79, 83, 86], .05, .8), .7, .46)), upgrade_fail=add((clang(420, .3), .8, 0), (crackle(.3, 40, 1200), .8, .1), (osc(path(.4, 220, 110), 'sq')*env(.4), .35, .15)))
    return S
def growl(d, a, b, c, v=(500, 1100, 2400), rough=30, amt=.7):   # a throat: glide + roughness + formants
    x = osc(path(d, a, b, c)*(1+.03*lp(noise(d), 40)*8), 'saw')*(1+amt*np.sign(osc(np.full(int(d*SR), float(rough))))*.6); x += hp(noise(d), 600)*.12; X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X*sum(np.exp(-((q-f)/(120+f*.12))**2) for f in v), len(x))*3
def voices():
    V = {}
    def s(k, idle, hurt, death): V[f'v_{k}_idle'], V[f'v_{k}_hurt'], V[f'v_{k}_death'] = idle, hurt, death
    s('gob', add((growl(.16, 260, 340, 250, (800, 1700, 3000))*env(.16, .02, 3), .9, 0), (growl(.2, 300, 380, 220, (700, 1500, 2900))*env(.2, .02, 3), .9, .2)), growl(.22, 480, 620, 300, (900, 1900, 3100))*env(.22, .008, 4), growl(.6, 520, 380, 130, (900, 1600, 2900))*env(.6, .01, 3))
    s('orc', growl(.7, 80, 105, 70, (420, 900, 2200), 24)*env(.7, .1, 3), growl(.3, 130, 160, 90, (550, 1100, 2300), 26)*env(.3, .01, 4), growl(1, 140, 100, 45, (480, 950, 2200), 20)*env(1, .02, 3))
    rat = lambda n, d: add(*[(bell(f, .07, (1, 2.6), 7)+hp(noise(.03), 900)[0:0].sum(), .6, x) for f, x in zip(R.uniform(500, 1200, n), np.sort(R.uniform(0, d, n)))])
    s('bone', rat(5, .4), add((rat(6, .14), 1, 0), (thump(260, .1), .6, 0)), rat(16, .7))
    s('dead', growl(.9, 95, 120, 80, (450, 850, 2100), 14, .5)*env(.9, .25, 3), growl(.35, 150, 190, 110, (550, 1000, 2100), 18)*env(.35, .01, 4), growl(1.1, 160, 110, 50, (450, 850, 2000), 12)*env(1.1, .03, 3))
    s('ghost', verb(voice(N(66), .9, (500, 900, 2600))*env(.9, .3, 3), 1.1, .5), verb(add((voice(N(78), .4)*env(.4, .02, 4), .8, 0), (whoosh(.4, 1600, 700, 400, 200), .6, 0)), .9, .5), verb(add((osc(path(1.2, 900, 160))*env(1.2, .05, 3), .4, 0), (voice(N(70), 1.1)*env(1.1, .05, 3), .7, 0)), 1.3, .5))
    s('beast', growl(.6, 90, 120, 85, (500, 1300, 2500), 38)*env(.6, .12, 3), growl(.22, 420, 640, 330, (900, 1800, 2900), 50, .3)*env(.22, .008, 4), growl(.8, 460, 300, 110, (800, 1500, 2700), 34, .4)*env(.8, .02, 3))
    s('small', growl(.09, 900, 1200, 1000, (1500, 2600, 4000), 60, .2)*env(.09, .01, 4), growl(.14, 1300, 1700, 1100, (1700, 2800, 4200), 60, .2)*env(.14, .005, 4), growl(.35, 1500, 1200, 500, (1500, 2600, 4000), 50, .3)*env(.35, .01, 4))
    s('drake', verb(growl(1.1, 60, 95, 50, (350, 800, 2000), 22)*env(1.1, .2, 3), .8, .25), growl(.45, 170, 230, 110, (600, 1300, 2600), 30)*env(.45, .01, 4), verb(add((growl(1.7, 260, 170, 48, (500, 1100, 2400), 24)*env(1.7, .05, 3), 1, 0), (lp(noise(1.2), 300)*env(1.2, .05, 4), 1, .2)), 1, .3))
    s('slime', bubbles(.3, 4, 160, 340), add((bubbles(.18, 3, 200, 420), .9, 0), (lp(noise(.12), 900)*env(.12), 1, 0)), add((bubbles(.5, 12, 130, 420), .9, 0), (lp(noise(.4), 800)*env(.4, .01, 5), 1.4, 0)))
    s('stone', add((lp(noise(.7), 240)*env(.7, .2, 3), 2.4, 0), (crackle(.6, 14, 800), .5, 0)), add((thump(210, .12), .9, 0), (crackle(.25, 30, 1000), .8, 0)), add((lp(noise(1), 380)*env(1, .01, 4), 2.6, 0), (crackle(1, 90, 800), .8, 0), (thump(70, .6), 1.1, .1)))
    s('man', growl(.18, 130, 145, 118, (550, 1050, 2400), 70, .15)*env(.18, .03, 3), growl(.2, 190, 230, 150, (700, 1200, 2500), 70, .2)*env(.2, .008, 4), growl(.6, 210, 170, 95, (650, 1100, 2400), 60, .2)*env(.6, .02, 3))
    return V
ARCH = {'goblin': ('gob', 1), 'orc': ('orc', 1), 'dragon': ('drake', 1), 'slime': ('slime', 1), 'construct': ('stone', 1), 'plant': ('stone', .8), 'demon': ('orc', .85), 'undead': ('dead', 1), 'humanoid': ('man', 1), 'spirit': ('ghost', 1), 'celestial': ('ghost', 1.2), 'aberration': ('ghost', .7), 'winged': ('small', .6), 'beast': ('beast', 1)}
OVER = {'skeleton_soldier': ('bone', 1), 'skeleton_knight': ('bone', .8), 'summon_skeleton': ('bone', 1.05), 'elder_lich': ('ghost', .7), 'wraith': ('ghost', .9), 'horned_rabbit': ('small', 1), 'imp': ('gob', 1.35), 'harpy': ('small', .7), 'basilisk': ('drake', 1.3), 'summon_wolf': ('beast', 1.05), 'arcane_turret': ('stone', 1.5), 'spirit_fox': ('beast', 1.25), 'treant': ('stone', .7), 'thunder_boar': ('beast', .75)}
def bind():
    import re; src = open(BP+'/scripts/data/gen_mobs.js').read(); E = {}
    for f in sorted(os.listdir(RP+'/entity')):
        k = f.split('.')[0]
        if k == 'player': continue
        if k.startswith('npc_'): a, p = 'man', 1.25 if k in ('npc_villager_f', 'npc_priestess', 'npc_oracle', 'npc_elf_elder', 'npc_angel_keeper') else 1
        else: m = re.search(r'"?%s"?:.*?"?fam"?:\s*\[(.*?)\]' % k, src, re.S); fam = re.findall(r'"(\w+)"', m[1]) if m else ['beast']; a, p = OVER.get(k) or next(ARCH[x] for x in fam if x in ARCH); p *= .72 if 'boss' in fam else .88 if 'elite' in fam else 1
        ev = {'hurt': {'sound': f'isk.v_{a}_hurt', 'volume': .8}, 'death': {'sound': f'isk.v_{a}_death', 'volume': .9}}
        if not k.startswith('npc_') and k != 'mimic': ev['ambient'] = {'sound': f'isk.v_{a}_idle', 'volume': .5}
        E['isekai:'+k] = {'volume': 1.0, 'pitch': [round(p*.92, 3), round(p*1.08, 3)], 'events': ev}
    wj(RP+'/sounds.json', {'entity_sounds': {'entities': E}})
def pad(f, d, det=.004): return sum(osc(np.full(int(d*SR), f*(1+x)), 'saw', R.uniform(0, 6)) for x in (-det, 0, det))/3
def song(prog, bpm, bars, mel, bass=1, drum=0, bright=1800, lead='bell', seed=1):
    """Loops cleanly: tails that run past the end are folded back to the beginning."""
    r = np.random.default_rng(seed); b = 60/bpm; bar = b*4; L = int(bars*bar*SR); o = np.zeros(L+SR*6)
    def put(x, g, at): i = int(at*SR); o[i:i+len(x)] += x*g
    for k in range(bars):
        ch = prog[k % len(prog)]; d = bar*1.25; e = np.minimum(1, t_(d)/(bar*.25))*np.minimum(1, (d-t_(d))/(bar*.3))
        for n in ch: put(lp(pad(N(n), d), bright)*e, .13, k*bar)
        if bass: [put(lp(osc(np.full(int(b*1.8*SR), N(ch[0]-12)), 'saw'), 260)*env(b*1.8, .02, 3), .34*bass, k*bar+x*b) for x in ((0, 2) if bass < 1.2 else (0, 1, 2, 3))]
        for x in range(8):
            if r.random() < mel: n = r.choice([c+12*j for c in ch for j in (1, 2)]); d = b*3; put(bell(N(n), d, (1, 2, 3.01) if lead == 'bell' else (1, 2, 3, 4, 5), 5) if lead != 'voice' else voice(N(n-12), d)*env(d, .15, 3), .12 if lead != 'voice' else .16, k*bar+x*b/2)
        if drum:
            for x in range(4): put(thump(72, .35), .5*drum, k*bar+x*b); put(hp(noise(.05), 5000)*env(.05), .1*drum, k*bar+(x+.5)*b)
            for x in (1, 3): put(lp(noise(.18), 2400)*env(.18, .002, 6), .32*drum, k*bar+x*b)
            if k % 4 == 3: [put(thump(110-i*12, .25), .5*drum, k*bar+b*(3+i*.25)) for i in range(4)]
    o = verb(o, 1.6, .28, 4500); n = o[:L].copy(); T = o[L:]
    while len(T): m = min(len(T), L); n[:m] += T[:m]; T = T[m:]
    return n
M = lambda r: [r, r+3, r+7, r+10]; J = lambda r: [r, r+4, r+7, r+11]
MUS = dict(town=lambda: song([J(53), J(48), M(50), J(46)], 84, 12, .42, .8, 0, 2200, 'bell', 3), wilds=lambda: song([M(50), J(46), J(53), J(48)], 66, 8, .26, .4, 0, 1500, 'bell', 5), dungeon=lambda: song([M(45), M(45), J(41), M(43)], 60, 8, .14, .7, 0, 700, 'voice', 8), boss=lambda: song([M(45), J(41), M(38), [40, 44, 47, 50]], 142, 20, .55, 1.4, 1, 2400, 'harp', 11), threshold=lambda: song([J(48), J(53), M(57-12), J(43)], 52, 6, .32, .2, 0, 2600, 'voice', 13), dark=lambda: song([M(40), J(36), M(43), [35, 39, 42, 45]], 70, 8, .24, .9, .35, 900, 'voice', 17))
def write(name, x, q=3, peak=.86):
    x = x-x.mean(); x = np.tanh(x/np.abs(x).max()*1.5); x = (x/np.abs(x).max()*peak*32767).astype('<i2'); os.makedirs(O, exist_ok=True); r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', str(q), f'{O}/{name}.ogg'], input=x.tobytes()); assert r.returncode == 0, name
FOG = dict(threshold=('#1a1430', 24, 90), spirit=('#6ac8c0', 30, 110), dusk=('#2a2038', 40, 130), d_goblin_den=('#1c2410', 14, 56), d_slime_hollow=('#1c3a30', 14, 56), d_crypt=('#12201a', 10, 48), d_arcane_vault=('#2a2214', 18, 64), d_infernal_pit=('#3a120a', 12, 56), d_cinder_maw=('#40180a', 16, 64), d_void_scar=('#1a0a2c', 12, 56))
def fogs():
    for k, (c, a, b) in FOG.items(): wj(f'{RP}/fogs/{k}.json', {'format_version': '1.16.100', 'minecraft:fog_settings': {'description': {'identifier': f'isekai:{k}'}, 'distance': {'air': {'fog_start': a, 'fog_end': b, 'fog_color': c, 'render_distance_type': 'fixed'}}}})
def build():
    fogs()
    S = sfx(); S.update(voices()); T = {'music_'+k: f() for k, f in MUS.items()}
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i: write(*i), S.items())); list(ex.map(lambda i: write(i[0], i[1], 1, .6), T.items()))
    D = {f'isk.{k}': {'category': 'ui' if k.startswith('ui_') else 'hostile' if k.startswith('v_') else 'player', 'max_distance': 40.0, 'min_distance': 5.0, 'sounds': [{'name': f'sounds/isekai/{k}', 'volume': 1.0, 'load_on_low_memory': len(v) < SR*1.2}]} for k, v in S.items()}
    D.update({f'isk.{k}': {'category': 'music', 'sounds': [{'name': f'sounds/isekai/{k}', 'stream': True, 'volume': .45, 'is3D': False}]} for k in T}); wj(RP+'/sounds/sound_definitions.json', {'format_version': '1.20.20', 'sound_definitions': D})
    bind(); print('sounds', len(S), 'music', len(T), 'KB', sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O))//1024)
if __name__ == '__main__': build()

"""Particle definitions. Script-supplied molang inputs (always set by scripts/fx/fx.js):
 variable.q quality 0.15..1 | variable.s size/radius (blocks) | variable.t duration (s)
 variable.d.x/.y/.z direction | variable.a angle (deg) | variable.c.r/.g/.b tint"""
from common import *
from vfx_textures import *
A, L = 'variable.particle_age', 'variable.particle_lifetime'
R1, R2, R3, R4 = (f'variable.particle_random_{i}' for i in range(1, 5))
U = f'({A}/{L})'
FADE = f'1-{U}'; POP = f'math.sin({U}*180)'; HOLD = f'math.clamp(math.min({U}*6,(1-{U})*4),0,1)'
UV = {**{f'A{i}': (i*32, 0, 32, 32) for i in range(8)}, **{f'B{i}': (i*32, 32, 32, 32) for i in range(8)},
      'ring': (0, 64, 64, 64), 'glow': (64, 64, 64, 64), 'star': (128, 64, 64, 64), 'streak': (192, 64, 64, 64), 'rune': (0, 128, 128, 128), 'spec': (128, 128, 128, 128),
      # common atlas
      'arc': (0, 0, 64, 64), 'arcfat': (64, 0, 64, 64), 'arcthin': (128, 0, 64, 64), 'pierce': (192, 0, 64, 64), 'disc': (0, 64, 64, 64), 'cring': (64, 64, 64, 64), 'cglow': (128, 64, 64, 64), 'hex': (192, 64, 64, 64),
      'spark': (0, 128, 32, 32), 'twinkle': (32, 128, 32, 32), 'dot': (64, 128, 32, 32), 'needle': (96, 128, 32, 32), 'up': (128, 128, 32, 32), 'bang': (160, 128, 32, 32), 'cancel': (192, 128, 32, 32), 'smoke': (224, 128, 32, 32),
      'lane': (0, 160, 64, 64), 'box': (64, 160, 64, 64), 'flare': (128, 160, 64, 64)}
names = []
def P(name, tex, uv, n=1, life='0.6', size='0.3', shape='point', r='0', dirn='outwards', speed='0', acc=None, drag=0, color=None, alpha=FADE, face='lookat_xyz', spin=None, rate=None, mat='add', cap=60,
      para=None, off=(0, 0, 0), fps=None, stretch=False, once=None, surface=False, lit=False, collide=None, custom=None, tw=256, tick=None, cdir=None, light=None):
    c = {}
    if rate is None:
        c['minecraft:emitter_rate_instant'] = {'num_particles': f'math.max(1,math.round(({n})*variable.q))' if n != 1 else 1}
        c['minecraft:emitter_lifetime_once'] = {'active_time': once or 0.05}
    else:
        c['minecraft:emitter_rate_steady'] = {'spawn_rate': f'math.max(1,({rate})*variable.q)', 'max_particles': cap}
        c['minecraft:emitter_lifetime_once'] = {'active_time': once or 'variable.t'}
    off = list(off)
    if shape == 'custom': c['minecraft:emitter_shape_custom'] = {'offset': custom or off, 'direction': dirn if not isinstance(dirn, str) else [0, 1, 0]}
    elif shape == 'point': c['minecraft:emitter_shape_point'] = {'offset': off, 'direction': [0, 1, 0] if isinstance(dirn, str) else dirn}
    elif shape == 'disc': c['minecraft:emitter_shape_disc'] = {'offset': off, 'radius': r, 'plane_normal': [0, 1, 0], 'surface_only': surface, 'direction': dirn}
    elif shape == 'sphere': c['minecraft:emitter_shape_sphere'] = {'offset': off, 'radius': r, 'surface_only': surface, 'direction': dirn}
    elif shape == 'box': c['minecraft:emitter_shape_box'] = {'offset': off, 'half_dimensions': r, 'surface_only': surface, 'direction': dirn}
    c['minecraft:particle_lifetime_expression'] = {'max_lifetime': life}
    c['minecraft:particle_initial_speed'] = speed
    if spin: c['minecraft:particle_initial_spin'] = {'rotation': spin[0], 'rotation_rate': spin[1]}
    if para: c['minecraft:particle_motion_parametric'] = para
    elif acc or drag: c['minecraft:particle_motion_dynamic'] = {'linear_acceleration': acc or [0, 0, 0], 'linear_drag_coefficient': drag}
    if collide: c['minecraft:particle_motion_collision'] = collide
    sz = size if isinstance(size, (list, tuple)) else (size, size)
    if face == 'lookat_direction': sz = (sz[1], f'({sz[0]})*2.2')   # specs are written width x length
    bb = {'size': list(sz), 'facing_camera_mode': face}
    if face.startswith('direction') or face == 'lookat_direction':
        bb['direction'] = {'mode': 'custom', 'custom_direction': cdir} if cdir else {'mode': 'derive_from_velocity', 'min_speed_threshold': 0.01}
    if uv in ('A', 'B'):
        y = 0 if uv == 'A' else 32
        if stretch or fps: bb['uv'] = {'texture_width': tw, 'texture_height': tw, 'flipbook': {'base_UV': [0, y], 'size_UV': [32, 32], 'step_UV': [32, 0], 'frames_per_second': fps or 12, 'max_frame': 8, 'stretch_to_lifetime': bool(stretch), 'loop': not stretch}}
        else: bb['uv'] = {'texture_width': tw, 'texture_height': tw, 'uv': [f'math.floor({R4}*7.99)*32', y], 'uv_size': [32, 32]}
    else:
        x, y, w, h = UV[uv] if isinstance(uv, str) else uv; bb['uv'] = {'texture_width': tw, 'texture_height': tw, 'uv': [x, y], 'uv_size': [w, h]}
    c['minecraft:particle_appearance_billboard'] = bb
    rgb = color or [1, 1, 1]; c['minecraft:particle_appearance_tinting'] = {'color': [*rgb, alpha]}
    if lit: c['minecraft:particle_appearance_lighting'] = {}
    T = tex if tex.startswith('isk_') else f'isk_{tex}'
    wj(f'{RP}/particles/{name}.particle.json', {'format_version': '1.10.0', 'particle_effect': {'description': {'identifier': f'isekai:{name}', 'basic_render_parameters': {'material': f'particles_{mat}', 'texture': f'textures/particle/{T}'}}, 'components': c}})
    names.append(name)
S = 'variable.s'
def rnd(a, b): return f'math.random({a},{b})'
def polar(rad, ang, y): return {'relative_position': [f'({rad})*math.cos({ang})', y, f'({rad})*math.sin({ang})']}
FLOOR = {'collision_drag': 4, 'coefficient_of_restitution': 0.25, 'collision_radius': 0.05, 'expire_on_contact': False}
GROW = f'(1-math.pow(1-math.min(1,{U}*2.2),3))'

def elements():
    # ---------- casting circles: per-element open/rotate behaviour ----------
    rot = {'fire': (0, 90), 'water': (0, 35), 'wind': (0, 240), 'earth': (45, 0), 'lightning': (0, -300), 'ice': (30, 18), 'light': (0, 30), 'darkness': (180, -45), 'space': (0, -80), 'gravity': (0, 160), 'time': (0, -30), 'healing': (0, 25), 'summoning': (0, 60), 'necromancy': (180, -25), 'blood': (180, 70), 'spirit': (0, 50), 'chaos': (0, 500)}
    for el in ELS:
        mode = {'earth': f'{S}*math.min(1,{U}*8)', 'lightning': f'{S}*(1+0.08*math.random(-1,1))', 'gravity': f'{S}*(1.35-0.35*math.min(1,{U}*3))', 'chaos': f'{S}*(1+0.2*math.sin({A}*900))', 'time': f'{S}*math.min(1,math.floor({U}*24)/6)', 'space': f'{S}*{GROW}*(1+0.05*math.sin({A}*500))'}.get(el, f'{S}*{GROW}')
        P(f'{el}_circle', el, 'rune', life='variable.t', size=mode, face='emitter_transform_xz', spin=rot[el], alpha=HOLD, off=(0, .06, 0), mat='blend' if el in ('darkness', 'gravity') else 'add')
    # ---------- fire: turbulent rise, sparks fall ----------
    P('fire_charge', 'fire', 'B', rate=26, life=rnd(.35, .7), size=f'0.11*({FADE})+0.02', shape='disc', r=f'{S}*0.9', surface=True, dirn='inwards', speed=f'{S}*1.1', acc=[0, 4.5, 0], drag=1)
    P('fire_trail', 'fire', 'A', n=5, life=rnd(.25, .5), size=f'({S}*0.35)*(1-0.6*{U})', stretch=True, shape='sphere', r=f'{S}*0.18', speed='0.5', acc=[0, 2.5, 0], drag=2)
    P('fire_burst', 'fire', 'A', n=22, life=rnd(.35, .75), size=f'{S}*0.32*(0.5+{R1})*(1-0.4*{U})', stretch=True, shape='sphere', r=f'{S}*0.2', speed=f'{S}*{rnd(2.2, 4)}', acc=[f'math.sin({A}*720+{R2}*360)*4', 3.2, f'math.cos({A}*720+{R2}*360)*4'], drag=3.6)
    P('fire_ring', 'fire', 'A', n=30, life=rnd(.4, .6), size=[f'{S}*0.13*(1.2-{U})', f'{S}*0.2*(1.2-{U})'], stretch=True, shape='disc', r='0.3', surface=True, speed=f'{S}*3.4', drag=2.6, acc=[0, 1.2, 0], off=(0, .3, 0))
    P('fire_field', 'fire', 'A', rate=f'10+7*{S}', cap=70, life=rnd(.5, .9), size=[f'0.22*(1.1-{U})', f'0.34*(1.1-{U})'], stretch=True, shape='disc', r=S, dirn=[0, 1, 0], speed='1.1', off=(0, .15, 0))
    P('fire_sig', 'fire', 'spec', n=3, life=rnd(.45, .7), size=[f'{S}*(0.45+0.25*{R1})', f'{S}*(1.1+0.5*{R2})*{GROW}'], para={'relative_position': [f'({R1}-0.5)*{S}*0.7', f'{S}*(0.9+0.5*{R2})*{GROW}', f'({R3}-0.5)*{S}*0.7']}, face='lookat_y', alpha=f'math.min(1,2.2*({FADE}))')
    # ---------- water: ballistic droplets, crown splash ----------
    P('water_charge', 'water', 'B', rate=16, life=rnd(.5, .9), size=f'0.05+0.1*{U}', shape='disc', r=f'{S}*0.8', dirn=[0, 1, 0], speed=rnd(.6, 1.4), drag=.6)
    P('water_trail', 'water', 'A', n=4, life=rnd(.3, .5), size=f'{S}*0.16*(1.2-{U})', shape='sphere', r=f'{S}*0.2', speed='0.8', acc=[0, -5, 0])
    P('water_burst', 'water', 'A', n=22, life=rnd(.45, .8), size=[f'{S}*0.09', f'{S}*0.15'], shape='sphere', r=f'{S}*0.2', speed=f'{S}*{rnd(1.6, 3.2)}', acc=[0, -9, 0], collide=FLOOR)
    P('water_ring', 'water', 'ring', n=3, life=f'0.35+0.2*{R1}', size=f'{S}*(0.25+0.95*math.pow({U},0.5))*(0.75+0.25*{R1})', face='emitter_transform_xz', off=(0, .12, 0), alpha=f'({FADE})*0.9')
    P('water_field', 'water', 'A', rate=f'12+8*{S}', cap=70, life='0.55', size=['0.05', '0.16'], custom=[f'math.sqrt({R1})*{S}*math.cos({R2}*360)', '4.2', f'math.sqrt({R1})*{S}*math.sin({R2}*360)'], shape='custom', dirn=[0, -1, 0], speed='8', acc=[0, -2, 0])
    P('water_sig', 'water', 'spec', n=2, life='0.8', size=[f'{S}*0.75*(0.7+0.3*{POP})', f'{S}*1.35*{GROW}'], para={'relative_position': [0, f'{S}*1.3*{GROW}', 0]}, face='lookat_y', alpha=f'{POP}*0.85')
    # ---------- wind: orbiting arcs, helix ----------
    P('wind_charge', 'wind', 'A', rate=14, life='0.6', size=f'{S}*0.35*(1.1-{U})', fps=20, para=polar(f'{S}*(1-{U}*0.7)', f'{R1}*360+{A}*640', f'0.2+{U}*1.4'), alpha=POP)
    P('wind_trail', 'wind', 'A', n=2, life='0.35', size=f'{S}*(0.25+0.35*{U})', fps=24, shape='sphere', r='0.05', speed='0.3', alpha=f'0.8*({FADE})')
    P('wind_burst', 'wind', 'B', n=16, life=rnd(.3, .5), size=[f'{S}*0.03', f'{S}*0.34*({FADE})'], shape='sphere', r=f'{S}*0.3', speed=f'{S}*{rnd(3, 5)}', drag=4, face='lookat_direction')
    P('wind_ring', 'wind', 'ring', n=3, life='0.5', size=f'{S}*(0.2+{U}*(0.8+0.3*{R1}))', face='emitter_transform_xz', spin=(f'{R1}*360', 540), para={'relative_position': [0, f'0.15+{R1}*0.9', 0]}, alpha=FADE)
    P('wind_field', 'wind', 'A', rate=f'5+4*{S}', cap=40, life='0.9', size=f'0.25+0.12*{S}', fps=18, para=polar(f'{S}*(0.25+0.75*{R2})', f'{R1}*360+{A}*400', f'0.2+{R3}*2+{U}'), alpha=f'0.7*{POP}')
    P('wind_sig', 'wind', 'spec', n=2, life='0.9', size=[f'{S}*0.75*(0.9+0.1*math.sin({A}*1400))', f'{S}*1.3*{GROW}'], para={'relative_position': [f'0.18*math.sin({A}*900)', f'{S}*1.25*{GROW}', f'0.18*math.cos({A}*900)']}, face='lookat_y', alpha=f'0.85*{HOLD}')
    # ---------- earth: gravity, rock debris ----------
    P('earth_charge', 'earth', 'A', rate=12, life=rnd(.6, .9), size=rnd(.05, .13), shape='disc', r=S, dirn=[0, 1, 0], speed=rnd(1.2, 2.4), spin=(rnd(0, 360), rnd(-200, 200)), mat='alpha', alpha=1, lit=True)
    P('earth_trail', 'earth', 'B', n=3, life=rnd(.35, .6), size=f'{S}*0.28', stretch=True, shape='sphere', r=f'{S}*0.15', speed='0.4', acc=[0, -1.5, 0], mat='blend', alpha=f'0.8*({FADE})')
    P('earth_burst', 'earth', 'A', n=18, life=rnd(.6, 1.), size=f'{S}*{rnd(.05, .15)}', shape='sphere', r=f'{S}*0.25', speed=f'{S}*{rnd(1.6, 3)}', acc=[0, -11, 0], spin=(rnd(0, 360), rnd(-500, 500)), collide=FLOOR, mat='alpha', alpha=1, lit=True)
    P('earth_ring', 'earth', 'B', n=24, life=rnd(.45, .75), size=f'{S}*0.16*(0.7+{U})', stretch=True, shape='disc', r='0.4', surface=True, speed=f'{S}*3', drag=3.2, off=(0, .15, 0), mat='blend', alpha=f'0.85*({FADE})')
    P('earth_field', 'earth', 'A', rate=f'6+4*{S}', cap=40, life=rnd(.5, .8), size=rnd(.05, .12), shape='disc', r=S, dirn=[0, 1, 0], speed=rnd(1.5, 3), acc=[0, -9, 0], spin=(rnd(0, 360), 300), mat='alpha', alpha=1, lit=True)
    P('earth_sig', 'earth', 'spec', life='1.1', size=[f'{S}*0.75', f'{S}*0.75'], para={'relative_position': [0, f'{S}*0.75*(math.min(1,{U}*9)*(1+0.1*math.sin(math.min(1,{U}*6)*180))-math.max(0,{U}-0.8)*5)', 0]}, face='lookat_y', mat='alpha', alpha=1, lit=True)
    # ---------- lightning: frame-random arcs, instantaneous ----------
    P('lightning_charge', 'lightning', 'A', rate=16, life='0.12', size=f'0.18+0.25*{R1}', fps=30, shape='sphere', r=f'{S}*0.7', off=(0, .9, 0), alpha=1)
    P('lightning_trail', 'lightning', 'A', n=3, life='0.16', size=f'{S}*(0.3+0.3*{R1})', fps=30, shape='sphere', r=f'{S}*0.12', alpha=1, spin=(rnd(0, 360), 0))
    P('lightning_burst', 'lightning', 'B', n=20, life=rnd(.12, .3), size=['0.035', f'{S}*0.28*({FADE})'], shape='sphere', r='0.1', speed=f'{S}*{rnd(5, 9)}', drag=5, face='lookat_direction')
    P('lightning_ring', 'lightning', 'A', n=18, life=rnd(.2, .4), size=f'{S}*0.22', fps=24, shape='disc', r='0.4', surface=True, speed=f'{S}*4.5', drag=3, off=(0, .25, 0), spin=(rnd(0, 360), 0))
    P('lightning_field', 'lightning', 'A', rate=f'6+5*{S}', cap=40, life='0.14', size=f'0.3+0.35*{R2}', fps=30, shape='disc', r=S, off=(0, .25, 0), alpha=1, spin=(rnd(0, 360), 0))
    P('lightning_sig', 'lightning', 'spec', n=2, life=f'0.16+0.14*{R1}', size=[f'{S}*0.9', f'{S}*2.2'], para={'relative_position': [0, f'{S}*2.15', 0]}, face='lookat_y', alpha=f'math.mod({A}*30,2)<1?1:0.35')
    # ---------- ice: slow crystals, shatter ----------
    P('ice_charge', 'ice', 'B', rate=14, life=rnd(.5, .9), size=f'0.12*(1-0.5*{U})', shape='disc', r=S, surface=True, dirn='inwards', speed=f'{S}*0.9', off=(0, .5, 0), spin=(rnd(0, 360), 90))
    P('ice_trail', 'ice', 'B', n=3, life=rnd(.5, .9), size=f'{S}*0.14*({FADE})', shape='sphere', r=f'{S}*0.2', speed='0.2', acc=[0, -.8, 0], spin=(rnd(0, 360), 120))
    P('ice_burst', 'ice', 'A', n=18, life=rnd(.45, .75), size=[f'{S}*0.09', f'{S}*0.2'], fps=14, shape='sphere', r=f'{S}*0.2', speed=f'{S}*{rnd(2.5, 4.2)}', drag=3, acc=[0, -6, 0], spin=(rnd(0, 360), rnd(-300, 300)), alpha=f'math.min(1,3*({FADE}))')
    P('ice_ring', 'ice', 'ring', n=2, life=f'0.45+0.25*{R1}', size=f'{S}*(0.15+{GROW})*(1-0.2*{R1})', face='emitter_transform_xz', off=(0, .08, 0), spin=(f'{R1}*60', 0), alpha=f'math.min(1,2*({FADE}))')
    P('ice_field', 'ice', 'B', rate=f'10+7*{S}', cap=70, life='1.3', size=f'0.07+0.06*{R3}', custom=[f'math.sqrt({R1})*{S}*math.cos({R2}*360)', '3.4', f'math.sqrt({R1})*{S}*math.sin({R2}*360)'], shape='custom', dirn=[f'math.random(-0.25,0.25)', -1, .1], speed='2.4', spin=(rnd(0, 360), 140), alpha=HOLD)
    P('ice_sig', 'ice', 'spec', life='1.2', size=[f'{S}*0.7*(0.9+0.1*{GROW})', f'{S}*0.85*math.min(1,{U}*12)'], para={'relative_position': [0, f'{S}*0.85*math.min(1,{U}*12)', 0]}, face='lookat_y', mat='blend', alpha=f'math.min(1,4*({FADE}))')
    # ---------- light: ordered, radiant, upward ----------
    P('light_charge', 'light', 'A', rate=16, life='0.8', size=f'0.16*{POP}', para=polar(f'{S}*(1-{U})', f'math.floor({R1}*8)*45+{A}*120', f'0.2+1.6*{U}'), alpha=1)
    P('light_trail', 'light', 'A', n=3, life=rnd(.3, .55), size=f'{S}*0.2*({FADE})', shape='sphere', r=f'{S}*0.12', speed='0.15', fps=12)
    P('light_burst', 'light', 'star', n=3, life=f'0.35+0.2*{R1}', size=f'{S}*(0.4+0.9*{GROW})*(0.7+0.5*{R1})', spin=(f'{R1}*90', 60))
    P('light_ring', 'light', 'ring', n=2, life=f'0.5+0.3*{R1}', size=f'{S}*(0.1+1.0*{GROW}*(0.7+0.3*{R1}))', para={'relative_position': [0, f'0.1+{U}*0.9*{R1}', 0]}, face='emitter_transform_xz', alpha=FADE)
    P('light_field', 'light', 'B', rate=f'6+4*{S}', cap=45, life='1.5', size='0.13', fps=8, custom=[f'math.sqrt({R1})*{S}*math.cos({R2}*360)', '3', f'math.sqrt({R1})*{S}*math.sin({R2}*360)'], shape='custom', dirn=[0, -1, 0], speed='1.3', acc=[f'math.sin({A}*300+{R1}*360)*1.5', 0, 0], alpha=HOLD)
    P('light_sig', 'light', 'spec', n=2, life='0.75', size=[f'{S}*(0.35+0.25*{R1})*math.max(0.02,1-math.pow({U},3))', f'{S}*2.6'], para={'relative_position': [0, f'{S}*2.6', 0]}, face='lookat_y', alpha=f'math.min(1,2*({FADE}))')
    # ---------- darkness: implosion, creeping ----------
    P('darkness_charge', 'darkness', 'A', rate=18, life='0.7', size=f'0.28*({FADE})+0.05', stretch=True, para=polar(f'{S}*1.2*({FADE})', f'{R1}*360-{A}*260', f'0.1+{R2}*1.6'), mat='blend', alpha=f'math.min(1,{U}*4)')
    P('darkness_trail', 'darkness', 'A', n=4, life=rnd(.4, .7), size=f'{S}*0.32*({FADE})', stretch=True, shape='sphere', r=f'{S}*0.15', speed='0.3', mat='blend', alpha=.9)
    P('darkness_burst', 'darkness', 'A', n=20, life=rnd(.45, .8), size=f'{S}*0.34*(1.1-{U})', stretch=True, shape='sphere', r=f'{S}*0.15', speed=f'{S}*{rnd(1.5, 3.2)}', drag=3.5, acc=[0, 1, 0], mat='blend', alpha=.95)
    P('darkness_ring', 'darkness', 'A', n=26, life='0.65', size=f'{S}*0.2*(1.2-{U})', stretch=True, para=polar(f'{S}*{GROW}', f'{R1}*360-{U}*90', f'0.2+0.3*{R2}'), mat='blend', alpha=f'math.min(1,2*({FADE}))')
    P('darkness_field', 'darkness', 'B', rate=f'3+2.4*{S}', cap=26, life='1.4', size=[f'0.28', '0.2'], stretch=True, shape='disc', r=S, dirn=[0, 1, 0], speed='0.25', off=(0, .35, 0), alpha=POP)
    P('darkness_sig', 'darkness', 'spec', n=2, life='1', size=[f'{S}*0.95', f'{S}*0.8*{GROW}'], para={'relative_position': [f'0.1*math.sin({A}*300)', f'{S}*0.75*{GROW}', f'({R2}-0.5)*{S}*0.6']}, face='lookat_y', mat='blend', alpha=f'math.min(1,3*({FADE}))')
    # ---------- space: stepped teleporting stars ----------
    P('space_charge', 'space', 'A', rate=16, life='0.6', size=f'0.18*{POP}', para=polar(f'{S}*(0.5+0.5*math.floor({R2}*3)/2)', f'math.floor({R1}*12)*30+math.floor({U}*4)*30', f'{R3}*2'), alpha=1)
    P('space_trail', 'space', 'B', n=2, life='0.45', size=f'{S}*0.26*({FADE})', fps=12, shape='sphere', r=f'{S}*0.1', alpha=1)
    P('space_burst', 'space', 'A', n=20, life=rnd(.4, .7), size=f'{S}*0.14*({FADE})', fps=16, shape='sphere', r=f'{S}*0.8', surface=True, dirn='inwards', speed=f'{S}*1.6', acc=[0, 0, 0], drag=-2)
    P('space_ring', 'space', 'ring', n=2, life='0.45', size=f'{S}*({R1}<0.5?1-0.85*{U}:0.15+0.85*{U})', face='emitter_transform_xz', off=(0, .6, 0), alpha=POP)
    P('space_field', 'space', 'B', rate=f'4+3*{S}', cap=36, life='0.9', size=f'0.2*{POP}', fps=8, shape='sphere', r=S, off=(0, 1.2, 0), alpha=1)
    P('space_sig', 'space', 'spec', life='variable.t', size=f'{S}*0.95*math.min({GROW},math.min(1,(1-{U})*6))', spin=(0, -160), off=(0, 1.1, 0), mat='blend', alpha=1)
    # ---------- gravity: accelerating infall ----------
    P('gravity_charge', 'gravity', 'B', rate=22, life='0.5', size=['0.03', f'0.3*{U}+0.05'], shape='sphere', r=f'{S}*1.3', surface=True, dirn='inwards', speed='0.6', drag=-5, off=(0, 1, 0), face='lookat_direction', alpha=f'math.min(1,{U}*3)')
    P('gravity_trail', 'gravity', 'A', n=2, life='0.4', size=f'{S}*0.36*({FADE})', fps=16, shape='sphere', r='0.05', mat='blend', alpha=1)
    P('gravity_burst', 'gravity', 'B', n=22, life='0.45', size=['0.035', f'{S}*0.3*{U}+0.05'], shape='sphere', r=f'{S}*1.1', surface=True, dirn='inwards', speed=f'{S}*0.9', drag=-3.6, face='lookat_direction', alpha=f'math.min(1,{U}*3)')
    P('gravity_ring', 'gravity', 'ring', n=4, life=f'0.35+0.35*{R1}', size=f'{S}*1.1*({FADE})', face='emitter_transform_xz', off=(0, .1, 0), alpha=f'math.min(1,{U}*3)')
    P('gravity_field', 'gravity', 'B', rate=f'10+6*{S}', cap=60, life='0.45', size=['0.035', '0.32'], custom=[f'math.sqrt({R1})*{S}*math.cos({R2}*360)', '3', f'math.sqrt({R1})*{S}*math.sin({R2}*360)'], shape='custom', dirn=[0, -1, 0], speed='2', acc=[0, -26, 0], face='lookat_direction', alpha=f'0.8*{HOLD}')
    P('gravity_sig', 'gravity', 'spec', life='variable.t', size=f'{S}*0.8*math.min({GROW},math.pow(math.min(1,(1-{U})*5),0.5))*(1+0.03*math.sin({A}*2000))', off=(0, 1.3, 0), mat='blend', alpha=1)
    # ---------- time: clockwork steps + reversal ----------
    P('time_charge', 'time', 'A', rate=9, life='0.9', size=f'0.2*{HOLD}', fps=10, para=polar(S, f'math.floor({R1}*12)*30+math.floor({A}*8)*15', f'0.3+{R2}*1.4'), alpha=1)
    P('time_trail', 'time', 'B', n=2, life='0.6', size=f'{S}*0.18*({FADE})', fps=14, shape='sphere', r=f'{S}*0.12', alpha=1, mat='blend')
    P('time_burst', 'time', 'B', n=12, life='0.9', size=f'{S}*0.15*{HOLD}', fps=16, para=polar(f'{S}*(0.2+0.9*math.sin({U}*180))', f'{R1}*360', f'0.4+({R2}-0.4)*{S}*math.sin({U}*180)'), mat='blend', alpha=1)
    P('time_ring', 'time', 'ring', n=2, life='0.8', size=f'{S}*math.floor(math.min(1,{U}*1.6)*8)/8', face='emitter_transform_xz', off=(0, .15, 0), spin=(0, f'{R1}<0.5?90:-90'), alpha=HOLD)
    P('time_field', 'time', 'A', rate=f'3+2*{S}', cap=26, life='1.2', size=f'0.22*{HOLD}', fps=10, shape='disc', r=S, dirn=[0, 1, 0], speed='0.5', off=(0, .3, 0), alpha=.9)
    P('time_sig', 'time', 'spec', life='variable.t', size=f'{S}*0.9*{GROW}', face='emitter_transform_xz', off=(0, .1, 0), spin=(0, f'-40'), alpha=HOLD)
    # ---------- healing: soft, buoyant ----------
    P('healing_charge', 'healing', 'A', rate=12, life='1', size=f'0.13*{HOLD}', fps=9, para=polar(f'{S}*(1-0.4*{U})', f'{R1}*360+{A}*110', f'{U}*1.9'), alpha=1)
    P('healing_trail', 'healing', 'A', n=2, life='0.6', size=f'{S}*0.14', fps=10, shape='sphere', r=f'{S}*0.15', speed='0.3', acc=[0, .6, 0], alpha=FADE)
    P('healing_burst', 'healing', 'B', n=10, life=rnd(.8, 1.2), size=f'0.14*{HOLD}', shape='sphere', r=f'{S}*0.4', dirn=[0, 1, 0], speed=rnd(.8, 1.7), acc=[f'math.sin({A}*400+{R1}*360)*2', 0, 0], alpha=1)
    P('healing_ring', 'healing', 'ring', n=2, life=f'0.7+0.3*{R1}', size=f'{S}*{GROW}*(0.7+0.3*{R1})', face='emitter_transform_xz', para={'relative_position': [0, f'0.1+{U}*1.1', 0]}, alpha=f'0.9*{POP}')
    P('healing_field', 'healing', 'A', rate=f'6+4*{S}', cap=50, life='1.5', size=f'0.12*{HOLD}', fps=9, shape='disc', r=S, dirn=[0, 1, 0], speed='0.9', acc=[f'math.sin({A}*260+{R1}*360)*0.9', 0, f'math.cos({A}*260+{R1}*360)*0.9'], alpha=1)
    P('healing_sig', 'healing', 'spec', n=2, life='1.1', size=f'{S}*0.8*{GROW}*(0.7+0.4*{R1})', face='emitter_transform_xz', off=(0, .12, 0), spin=(f'{R1}*60', 35), alpha=f'math.min(1,2.2*({FADE}))')
    # ---------- summoning: rising ordered sigils ----------
    P('summoning_charge', 'summoning', 'A', rate=10, life='0.9', size=f'0.2*{HOLD}', fps=10, para=polar(S, f'math.floor({R1}*6)*60+{A}*60', f'{U}*2.4'), alpha=1)
    P('summoning_trail', 'summoning', 'B', n=3, life='0.5', size=f'{S}*0.2*({FADE})', shape='sphere', r=f'{S}*0.12', alpha=1)
    P('summoning_burst', 'summoning', 'A', n=12, life='0.6', size=f'{S}*0.18*({FADE})', fps=14, shape='sphere', r=f'{S}*0.3', speed=f'{S}*2', drag=2.4, alpha=1)
    P('summoning_ring', 'summoning', 'ring', n=3, life=f'0.6+0.3*{R1}', size=f'{S}*0.95', face='emitter_transform_xz', para={'relative_position': [0, f'{U}*2.6*(0.4+{R1})', 0]}, alpha=FADE)
    P('summoning_field', 'summoning', 'B', rate=f'8+5*{S}', cap=50, life='0.9', size=f'0.14*{POP}', shape='disc', r=S, dirn=[0, 1, 0], speed='1.8', alpha=1)
    P('summoning_sig', 'summoning', 'spec', life='variable.t', size=[f'{S}*0.8', f'{S}*0.95*{GROW}'], para={'relative_position': [0, f'{S}*0.92*{GROW}', 0]}, face='lookat_y', alpha=HOLD)
    # ---------- necromancy: skulls seep upward ----------
    P('necromancy_charge', 'necromancy', 'A', rate=8, life='1', size=f'0.2*{HOLD}', fps=6, para=polar(f'{S}*0.8', f'{R1}*360+{A}*70', f'-0.2+{U}*1.8'), alpha=.9)
    P('necromancy_trail', 'necromancy', 'B', n=2, life='0.6', size=f'{S}*0.15', fps=12, shape='sphere', r=f'{S}*0.1', acc=[0, -3, 0], speed='0.6', mat='blend', alpha=FADE)
    P('necromancy_burst', 'necromancy', 'A', n=9, life=rnd(.6, 1), size=f'{S}*0.2*(1+0.4*{U})', fps=8, shape='sphere', r=f'{S}*0.3', speed=f'{S}*1.1', drag=2, acc=[0, 2.4, 0], alpha=FADE)
    P('necromancy_ring', 'necromancy', 'B', n=18, life='0.7', size=f'{S}*0.11', fps=14, shape='disc', r='0.3', surface=True, speed=f'{S}*2.8', drag=2.8, off=(0, .25, 0), mat='blend', alpha=f'math.min(1,3*({FADE}))')
    P('necromancy_field', 'necromancy', 'A', rate=f'3+2*{S}', cap=26, life='1.5', size=f'0.18+0.08*{U}', fps=6, shape='disc', r=S, dirn=[0, 1, 0], speed='0.7', alpha=f'0.8*{POP}')
    P('necromancy_sig', 'necromancy', 'spec', n=3, life='1.1', size=[f'{S}*0.36', f'{S}*0.42'], para={'relative_position': [f'{S}*0.75*math.cos({R2}*360)', f'{S}*0.42*(math.min(1,{U}*5)*2-1-math.max(0,{U}-0.75)*6)', f'{S}*0.75*math.sin({R2}*360)']}, face='lookat_y', alpha=1)
    # ---------- blood: threads & drips ----------
    P('blood_charge', 'blood', 'B', rate=16, life='0.6', size=['0.03', '0.2'], shape='sphere', r=f'{S}*1.1', surface=True, dirn='inwards', speed=f'{S}*1.7', off=(0, 1, 0), face='lookat_direction', alpha=POP)
    P('blood_trail', 'blood', 'A', n=3, life=rnd(.3, .5), size=f'{S}*0.13', shape='sphere', r=f'{S}*0.1', acc=[0, -8, 0], speed='0.5', mat='blend', alpha=1)
    P('blood_burst', 'blood', 'A', n=16, life=rnd(.4, .7), size=f'{S}*{rnd(.06, .15)}', shape='sphere', r=f'{S}*0.15', speed=f'{S}*{rnd(2, 3.6)}', acc=[0, -10, 0], collide=FLOOR, mat='blend', alpha=f'math.min(1,3*({FADE}))')
    P('blood_ring', 'blood', 'ring', n=2, life=f'0.4+0.2*{R1}', size=f'{S}*(0.2+0.85*{GROW})', face='emitter_transform_xz', off=(0, .1, 0), spin=(f'{R1}*360', 40), mat='blend', alpha=FADE)
    P('blood_field', 'blood', 'B', rate=f'8+5*{S}', cap=50, life='0.7', size=['0.035', '0.24'], shape='disc', r=S, dirn=[0, 1, 0], speed='2.2', face='lookat_direction', alpha=POP)
    P('blood_sig', 'blood', 'spec', n=5, life='0.8', size=[f'{S}*0.32', f'{S}*0.6'], para={'relative_position': [f'{S}*0.7*{R3}*math.cos({R2}*360)', f'{S}*0.55*(math.min(1,{U}*7+{R1}*0.3)*2-1)', f'{S}*0.7*{R3}*math.sin({R2}*360)']}, face='lookat_y', mat='blend', alpha=f'math.min(1,4*({FADE}))')
    # ---------- spirit: sinusoidal foxfire ----------
    P('spirit_charge', 'spirit', 'A', rate=10, life='1', size=f'0.2*{HOLD}', fps=12, para=polar(f'{S}*(0.8+0.25*math.sin({A}*500))', f'{R1}*360+{A}*150', f'0.2+{U}*1.6'), alpha=.95)
    P('spirit_trail', 'spirit', 'A', n=2, life='0.6', size=f'{S}*0.28*({FADE})', stretch=True, shape='sphere', r=f'{S}*0.08', speed='0.2', acc=[f'math.sin({A}*900)*3', 1, 0], alpha=1)
    P('spirit_burst', 'spirit', 'A', n=12, life='0.8', size=f'{S}*0.2*(1.1-{U})', fps=12, para=polar(f'{S}*{GROW}', f'math.floor({R1}*9)*40+{U}*110', f'0.5+0.4*math.sin({A}*500+{R1}*720)'), alpha=f'math.min(1,2*({FADE}))')
    P('spirit_ring', 'spirit', 'ring', n=2, life='0.9', size=f'{S}*(0.5+0.5*math.sin({U}*270))', face='emitter_transform_xz', off=(0, .15, 0), alpha=FADE)
    P('spirit_field', 'spirit', 'A', rate=f'4+3*{S}', cap=34, life='1.6', size=f'0.19*{HOLD}', fps=10, para=polar(f'{S}*math.sqrt({R2})', f'{R1}*360+{A}*50', f'0.4+{R3}*1.2+0.3*math.sin({A}*220+{R1}*360)'), alpha=.9)
    P('spirit_sig', 'spirit', 'spec', n=5, life='0.9', size=[f'{S}*0.3', f'{S}*0.55*{GROW}'], para=polar(f'{S}*0.75', f'math.floor({R1}*5)*72+{A}*140', f'{S}*0.5*{GROW}'), face='lookat_y', alpha=f'math.min(1,2*({FADE}))')
    # ---------- chaos: hue-cycling glitches ----------
    HUE = [f'0.55+0.45*math.sin({A}*900+{R1}*360)', f'0.55+0.45*math.sin({A}*900+{R1}*360+120)', f'0.55+0.45*math.sin({A}*900+{R1}*360+240)']
    P('chaos_charge', 'chaos', 'A', rate=18, life='0.35', size=f'0.1+0.3*{R2}', fps=20, shape='sphere', r=S, off=(0, 1, 0), color=HUE, alpha=1)
    P('chaos_trail', 'chaos', 'A', n=3, life='0.3', size=f'{S}*(0.15+0.3*{R2})', fps=24, shape='sphere', r=f'{S}*0.25', color=HUE, alpha=1)
    P('chaos_burst', 'chaos', 'A', n=20, life=rnd(.3, .7), size=f'{S}*(0.08+0.25*{R2})', fps=20, para={'relative_position': [f'({R1}-0.5)*{S}*2.2*math.ceil({U}*4)/4', f'({R2}-0.5)*{S}*2*math.ceil({U}*4)/4', f'({R3}-0.5)*{S}*2.2*math.ceil({U}*4)/4']}, color=HUE, alpha=f'math.min(1,3*({FADE}))')
    P('chaos_ring', 'chaos', 'ring', n=3, life=f'0.35+0.35*{R1}', size=f'{S}*math.pow({U},0.4+{R2})', face='emitter_transform_xz', off=(0, .2, 0), spin=(f'{R1}*360', f'({R2}-0.5)*1200'), color=HUE, alpha=FADE)
    P('chaos_field', 'chaos', 'B', rate=f'7+5*{S}', cap=50, life='0.5', size=f'0.24*{POP}', fps=16, shape='sphere', r=S, off=(0, 1, 0), color=HUE, alpha=1)
    P('chaos_sig', 'chaos', 'spec', life='variable.t', size=[f'{S}*0.8*{POP}*(1+0.15*math.sin({A}*3000))', f'{S}*1.2*{HOLD}'], off=(0, 1.2, 0), face='lookat_y', mat='blend', alpha=1)

C = ['variable.c.r', 'variable.c.g', 'variable.c.b']
def common():
    K = 'isk_common'
    # weapon techniques: slash planes (yaw spin on ground plane / custom normal for vertical + diagonal)
    P('slash_h', K, 'arc', life='0.22', size=f'{S}*(0.8+0.3*{U})', face='emitter_transform_xz', spin=(f'variable.a-70+140*0', 520), color=C, alpha=f'1-math.pow({U},4)')
    P('slash_v', K, 'arc', life='0.24', size=f'{S}*(0.8+0.3*{U})', face='direction_z', cdir=['variable.d.x', 'variable.d.y', 'variable.d.z'], spin=('variable.a', 460), color=C, alpha=f'1-math.pow({U},4)')
    P('slash_heavy', K, 'arcfat', life='0.34', size=f'{S}*(0.75+0.45*{GROW})', face='direction_z', cdir=['variable.d.x', 'variable.d.y', 'variable.d.z'], spin=('variable.a', 380), color=C, alpha=f'1-math.pow({U},3)')
    P('slash_spin', K, 'arcfat', n=3, life='0.4', size=f'{S}*(0.7+0.4*{GROW})', face='emitter_transform_xz', spin=(f'variable.a+{R1}*360', 900), color=C, alpha=f'1-math.pow({U},4)')
    P('slash_thin', K, 'arcthin', n=2, life=f'0.14+0.1*{R1}', size=f'{S}*(0.7+0.4*{R2})', face='direction_z', cdir=['variable.d.x', 'variable.d.y', 'variable.d.z'], spin=(f'variable.a+{R1}*180', 600), color=C, alpha=FADE)
    P('pierce', K, 'pierce', n=3, life='0.2', size=[f'0.16*{S}*({FADE})', f'{S}*(0.6+0.6*{U})'], face='lookat_direction', cdir=['variable.d.x', 'variable.d.y', 'variable.d.z'], para={'relative_position': [f'variable.d.x*{S}*{U}*1.2+({R1}-0.5)*0.25', f'variable.d.y*{S}*{U}*1.2+({R2}-0.5)*0.25', f'variable.d.z*{S}*{U}*1.2+({R3}-0.5)*0.25']}, color=C)
    P('hit_spark', K, 'needle', n=7, life=rnd(.12, .25), size=['0.05', f'0.26*{S}*({FADE})'], shape='sphere', r='0.1', speed=f'{S}*{rnd(3, 6)}', drag=5, face='lookat_direction', color=C)
    P('hit_flash', K, 'spark', life='0.14', size=f'{S}*(0.35+0.5*{U})', spin=(rnd(0, 360), 0), color=C)
    P('crit', K, 'twinkle', n=5, life=rnd(.25, .4), size=f'{S}*0.3*({FADE})', shape='sphere', r='0.2', speed='3', drag=4, color=[1, .85, .3])
    P('guard', K, 'hex', life='0.3', size=f'{S}*(0.75+0.08*{POP})', color=C, alpha=f'0.75*({FADE})')
    P('parry', K, 'spark', n=2, life=f'0.2+0.15*{R1}', size=f'{S}*(0.5+1.1*{GROW})', spin=(rnd(0, 360), 120), color=[1, .95, .7])
    P('parry_ring', K, 'cring', life='0.3', size=f'{S}*(0.2+1.3*{GROW})', color=[1, .9, .55])
    P('dash', K, 'needle', n=10, life=rnd(.18, .32), size=['0.045', f'0.6*({FADE})'], shape='sphere', r='0.6', dirn=['-variable.d.x', '-variable.d.y', '-variable.d.z'], speed='4', drag=2, face='lookat_direction', off=(0, .9, 0), color=C, alpha=f'0.8*({FADE})')
    P('dust', K, 'smoke', n=8, life=rnd(.35, .6), size=f'{S}*0.22*(0.6+{U})', shape='disc', r='0.3', surface=True, speed=f'{S}*1.6', drag=3, acc=[0, .4, 0], off=(0, .1, 0), mat='blend', color=[.8, .76, .68], alpha=f'0.55*({FADE})')
    P('charge_glow', K, 'cglow', life='variable.t', size=f'{S}*(0.15+0.85*{U})', color=C, alpha=f'0.8*{HOLD}')
    P('spawn_pillar', K, 'needle', n=16, life=rnd(.5, .9), size=['0.05', f'0.7*{POP}'], shape='disc', r=S, dirn=[0, 1, 0], speed=rnd(2.5, 5), face='lookat_direction', color=C)
    # telegraphs (never culled by quality)
    P('tele_disc', K, 'disc', life='variable.t', size=S, face='emitter_transform_xz', off=(0, .07, 0), color=C, alpha=f'0.55+0.2*math.sin({A}*700)')
    P('tele_fill', K, 'cglow', life='variable.t', size=f'{S}*1.2*{U}', face='emitter_transform_xz', off=(0, .09, 0), color=C, alpha=.8)
    P('tele_lane', K, 'lane', life='variable.t', size=['variable.w', S], face='emitter_transform_xz', off=(0, .08, 0), spin=('variable.a', 0), color=C, alpha=f'0.45+0.35*{U}')
    P('tele_bang', K, 'bang', life='0.6', size=f'0.32*(1+0.4*(1-{GROW}))', para={'relative_position': [0, f'0.3*{GROW}', 0]}, color=[1, .25, .15], alpha=HOLD)
    P('silence_mark', K, 'cancel', life='0.8', size='0.22', color=C, alpha=HOLD)
    P('buff_up', K, 'up', n=6, life=rnd(.6, 1), size=f'0.13*{HOLD}', shape='disc', r='0.7', dirn=[0, 1, 0], speed='1.5', color=C, alpha=1)
    P('absorb', K, 'dot', n=14, life='0.6', size=f'0.13*({FADE})+0.03', para={'relative_position': [f'variable.d.x*{U}+({R1}-0.5)*1.2*math.sin({U}*180)', f'variable.d.y*{U}+({R2}-0.2)*1.2*math.sin({U}*180)', f'variable.d.z*{U}+({R3}-0.5)*1.2*math.sin({U}*180)']}, color=C, alpha=1)
    P('link', K, 'needle', n=12, life=f'0.15+0.15*{R1}', size=['0.05', '0.35'], para={'relative_position': [f'variable.d.x*{R1}', f'variable.d.y*{R1}', f'variable.d.z*{R1}']}, face='lookat_direction', cdir=['variable.d.x', 'variable.d.y', 'variable.d.z'], color=C)
    P('afterimage', K, 'flare', life='0.5', size=[f'0.5', f'0.95'], off=(0, 1, 0), color=C, alpha=f'0.6*({FADE})')
    # auras used by transformations (looped by script at a throttled cadence)
    P('aura_flame', K, 'smoke', n=8, life=rnd(.5, .9), size=f'0.3*({FADE})+0.05', shape='disc', r='0.55', dirn=[0, 1, 0], speed=rnd(1.2, 2.4), color=C, alpha=f'0.8*({FADE})')
    P('aura_needles', K, 'needle', n=6, life=rnd(.35, .6), size=['0.035', '0.45'], shape='disc', r='0.7', surface=True, dirn=[0, 1, 0], speed='2.6', face='lookat_direction', color=C, alpha=POP)
    P('aura_orbit', K, 'twinkle', n=5, life='1', size=f'0.15*{HOLD}', para=polar('0.9', f'{R1}*360+{A}*240', f'0.2+1.7*{R2}'), color=C, alpha=1)
    P('aura_ring', K, 'cring', life='0.8', size=f'0.9*(1.1-0.3*{U})', para={'relative_position': [0, f'0.1+1.8*{U}', 0]}, face='emitter_transform_xz', color=C, alpha=POP)
    P('aura_drip', K, 'dot', n=5, life=rnd(.5, .8), size=f'0.07', shape='sphere', r='0.6', off=(0, 1.1, 0), speed='0.2', acc=[0, -5, 0], mat='blend', color=C, alpha=1)
    P('mote_ambient', K, 'dot', n=6, life=rnd(2, 3.5), size=f'0.05*{HOLD}+0.01', shape='box', r=[6, 2.5, 6], off=(0, 2, 0), dirn=[f'math.random(-1,1)', .5, f'math.random(-1,1)'], speed='0.25', color=C, alpha=HOLD)
    # ceremony circles
    G = 'isk_sigils'
    for nm, u, sp in (('hero', (0, 0), 14), ('rebirth', (256, 0), -10), ('boss', (0, 256), 22), ('evolve', (256, 256), 40)):
        P(f'sigil_{nm}', G, (*u, 256, 256), life='variable.t', size=f'{S}*{GROW}', face='emitter_transform_xz', off=(0, .06, 0), spin=(0, sp), alpha=HOLD, tw=512)
        P(f'sigil_{nm}_stand', G, (*u, 256, 256), life='variable.t', size=f'{S}*{GROW}', spin=(0, -sp*2), alpha=HOLD, tw=512)
        P(f'sigil_{nm}_rise', G, (*u, 256, 256), n=3, life='1.6', size=f'{S}*(0.4+0.5*{R1})', face='emitter_transform_xz', para={'relative_position': [0, f'3.2*{U}*(0.4+{R1})', 0]}, spin=(0, sp*3), alpha=FADE, tw=512)
    P('levelup', K, 'up', n=14, life=rnd(.7, 1.2), size=f'0.16*{HOLD}', para=polar('0.9', f'{R1}*360+{A}*180', f'{U}*2.6*(0.6+{R2})'), color=[1, .88, .4], alpha=1)
    P('confetti', K, 'twinkle', n=26, life=rnd(.8, 1.5), size='0.09', shape='sphere', r='0.3', dirn=[f'math.random(-1,1)', 1.6, f'math.random(-1,1)'], speed=rnd(2, 4), acc=[0, -5, 0], drag=.8, color=[f'0.5+0.5*math.sin({R1}*360)', f'0.5+0.5*math.sin({R1}*360+120)', f'0.5+0.5*math.sin({R1}*360+240)'], alpha=FADE)

UNIQ = ['berserker', 'sword_saint', 'executioner', 'phantom', 'arcane_architect', 'elemental_sovereign', 'spell_eater', 'spatial_weaver', 'great_sage', 'merchant_king', 'world_walker', 'alchemist', 'predator', 'soul_archive', 'fate_manipulator', 'absolute_adaptation']
UPAL = {'berserker': ['#3a0505', '#a01212', '#ff3b1f', '#ffb060', '#fff0d0'], 'sword_saint': ['#20304a', '#5f86b8', '#b8dcff', '#eef8ff', '#ffffff'], 'executioner': ['#1a0a14', '#55142e', '#a02848', '#e0607a', '#ffd8e0'], 'phantom': ['#101428', '#3a3f78', '#7a80c8', '#b8c0f0', '#f0f0ff'],
 'arcane_architect': ['#102a5a', '#2858b8', '#50a0ff', '#a8e0ff', '#ffffff'], 'elemental_sovereign': ['#7a2a10', '#d8601c', '#ffc040', '#80f0c0', '#f0ffff'], 'spell_eater': ['#180830', '#4a1c90', '#9040e8', '#e080ff', '#fff0ff'], 'spatial_weaver': ['#0a0838', '#3020a0', '#6a58f0', '#b0a0ff', '#ffffff'],
 'great_sage': ['#0a3040', '#1880a0', '#38d8e8', '#a8f8f0', '#ffffff'], 'merchant_king': ['#4a2c04', '#a86c0c', '#f0b028', '#ffe080', '#fffbe0'], 'world_walker': ['#0c3a20', '#2a8848', '#68d080', '#c8f0a8', '#ffffff'], 'alchemist': ['#2a1040', '#7030a0', '#c060d0', '#60f0b0', '#f8fff0'],
 'predator': ['#041c28', '#0c5468', '#18a8b8', '#70f0e8', '#ffffff'], 'soul_archive': ['#1c1440', '#5040a0', '#80a0f0', '#c0f0ff', '#ffffff'], 'fate_manipulator': ['#401030', '#a02870', '#f058a0', '#ffd070', '#fffff0'], 'absolute_adaptation': ['#202028', '#58606c', '#a0b0b8', '#e8d890', '#ffffff']}
def umotif(k):
    C_ = math.cos; Z = math.sin; q = np.random.default_rng(1)
    def f(d, s):
        ln = lambda p, w: line(d, p, s, w); pg = lambda p, c=255: poly(d, p, s, c); ci = lambda x, y, r, w=None, c=255: circ(d, x, y, r, s, w, c)
        if k == 'berserker': pg([(-.7, -.8), (-.35, -.35), (0, -.55), (.35, -.35), (.7, -.8), (.6, 0), (.3, .55), (0, .85), (-.3, .55), (-.6, 0)]); pg([(-.45, -.1), (-.1, .08), (-.4, .15)], 0); pg([(.45, -.1), (.1, .08), (.4, .15)], 0); [pg([(x, .35), (x+.1, .35), (x+.05, .55)], 0) for x in (-.25, -.05, .15)]
        elif k == 'sword_saint': pg([(0, -.95), (.12, -.7), (.09, .35), (-.09, .35), (-.12, -.7)]); ln([(-.38, .38), (.38, .38)], 5); ln([(0, .4), (0, .85)], 5); [pg([(sg*(.3+j*.18), -.5+j*.35), (sg*(.42+j*.18), -.38+j*.35), (sg*(.28+j*.18), -.28+j*.35)]) for sg in (1, -1) for j in range(3)]
        elif k == 'executioner': ln([(-.55, .9), (-.55, -.85)], 5); pg([(-.55, -.8), (.1, -.92), (.75, -.35), (.45, -.45), (-.1, -.5), (-.55, -.42)]); ln([(.1, .2), (.1, .85)], 2); ci(.1, .1, .16, 3)
        elif k == 'phantom': [(ci(x, -.45, .22, c=c), pg([(x-.32, .8), (x-.26, -.12), (x+.26, -.12), (x+.32, .8)], c)) for x, c in ((-.5, 90), (-.1, 160), (.35, 255))]
        elif k == 'arcane_architect': [ln([(-.7+.1*j, .7-.45*j), (.7-.1*j, .7-.45*j)], 3) for j in range(4)]; ln([(-.7, .7), (0, -.95), (.7, .7)], 4); ln([(-.35, -.05), (.35, .7)], 2); ln([(.35, -.05), (-.35, .7)], 2); ci(0, .1, .22, 3)
        elif k == 'elemental_sovereign': pg([(-.75, .55), (-.75, -.35), (-.35, .1), (0, -.7), (.35, .1), (.75, -.35), (.75, .55)]); [ci(x, .33, .11, c=0) for x in (-.45, 0, .45)]; ci(-.75, -.45, .1); ci(0, -.82, .1); ci(.75, -.45, .1); d.rectangle([s*.12, s*.82, s*.88, s*.9], fill=255)
        elif k == 'spell_eater': ci(0, 0, .85); pg([(.95, -.55), (-.05, 0), (.95, .55)], 0); [pg([(.2+j*.2, -.12-j*.11), (.3+j*.2, -.18-j*.11), (.3+j*.2, .02-j*.08)]) for j in range(3)]; [pg([(.2+j*.2, .12+j*.11), (.3+j*.2, .18+j*.11), (.3+j*.2, -.02+j*.08)]) for j in range(3)]; ci(-.15, -.45, .11, c=0)
        elif k == 'spatial_weaver': [ln([(.85*C_(a), .85*Z(a)), (.85*C_(a+2.2), .85*Z(a+2.2))], 2) for a in np.linspace(0, 2*math.pi, 10)[:-1]]; ci(0, 0, .85, 3); ci(0, 0, .2)
        elif k == 'great_sage': pg([(-.9, 0), (-.45, -.42), (0, -.55), (.45, -.42), (.9, 0), (.45, .42), (0, .55), (-.45, .42)]); ci(0, 0, .4, c=0); ci(0, 0, .28); ci(.1, -.1, .08, c=0); [ln([(.62*C_(a), .62*Z(a)-.05), (.92*C_(a), .92*Z(a)-.05)], 3) for a in (-2.3, -1.9, -1.57, -1.2, -.85)]
        elif k == 'merchant_king': ci(0, .15, .68); ci(0, .15, .54, 3, 0); ln([(0, -.18), (0, .48)], 7) if 0 else None; pg([(-.2, .45), (-.2, -.05), (0, .15), (.2, -.05), (.2, .45), (.1, .45), (.1, .2), (0, .32), (-.1, .2), (-.1, .45)], 0); pg([(-.4, -.55), (-.4, -.95), (-.18, -.75), (0, -1), (.18, -.75), (.4, -.95), (.4, -.55)])
        elif k == 'world_walker': ci(0, 0, .86, 4); pg([(0, -.72), (.15, 0), (0, .72), (-.15, 0)]); pg([(-.72, 0), (0, -.13), (.72, 0), (0, .13)], 170); ci(0, 0, .1, c=0)
        elif k == 'alchemist': pg([(-.15, -.85), (.15, -.85), (.15, -.25), (.62, .6), (.5, .85), (-.5, .85), (-.62, .6), (-.15, -.25)]); pg([(-.28, .15), (.28, .15), (.48, .62), (-.48, .62)], 90); ci(-.1, .35, .09); ci(.14, .5, .07); ln([(-.25, -.88), (.25, -.88)], 5)
        elif k == 'predator': pg([(-.95, -.3), (0, -.85), (.95, -.3), (.8, .02), (.55, -.12), (.4, .12), (.2, -.12), (0, .15), (-.2, -.12), (-.4, .12), (-.55, -.12), (-.8, .02)]); pg([(-.8, .3), (-.55, .42), (-.4, .2), (-.2, .45), (0, .22), (.2, .45), (.4, .2), (.55, .42), (.8, .3), (0, .95)]); ci(-.35, -.42, .09, c=0); ci(.35, -.42, .09, c=0)
        elif k == 'soul_archive': pg([(-.85, -.55), (-.05, -.4), (-.05, .75), (-.85, .6)]); pg([(.85, -.55), (.05, -.4), (.05, .75), (.85, .6)]); [ln([(sg*.7, -.25+j*.25), (sg*.2, -.17+j*.25)], 2, ) if 0 else line(d, [(sg*.7, -.25+j*.25), (sg*.2, -.17+j*.25)], s, 2.5, 60) for sg in (1, -1) for j in range(3)]; pg([(0, -.98), (.16, -.72), (0, -.5), (-.16, -.72)])
        elif k == 'fate_manipulator': pg([(-.55, -.75), (.25, -.9), (.55, .7), (-.25, .85)]); pg([(0, -.45), (.22, -.02), (0, .42), (-.22, -.02)], 40); ci(.62, .55, .3); [ci(.62+x, .55+y, .055, c=0) for x, y in ((-.12, -.12), (.12, .12), (0, 0))]
        else: ci(0, 0, .6, 9); [ln([(0, 0), (.85*C_(j*math.pi/4), .85*Z(j*math.pi/4))], 4) for j in range(8)]; [ci(.88*C_(j*math.pi/4), .88*Z(j*math.pi/4), .1) for j in range(8)]; ci(0, 0, .17)
    m = draw(64, f); x, y = grid(64); return m, grad(UPAL[k], np.clip(.42+.4*m-.22*y+.1*x, 0, 1), np.clip(m+blur(m, 3)*.55, 0, 1))
def uniques():
    im = Image.new('RGBA', (256, 256))
    for i, k in enumerate(UNIQ): im.paste(umotif(k)[1], (i % 4*64, i//4*64))
    save(im, RP+'/textures/particle/isk_unique.png')
    MO = {'berserker': dict(size=f'{S}*(1.4-0.7*{GROW})*(1+0.06*math.sin({A}*2500))'), 'sword_saint': dict(size=[f'{S}*0.7', f'{S}*0.7'], para={'relative_position': [0, f'1.8*(1-{GROW})', 0]}), 'executioner': dict(size=f'{S}*0.8', spin=('70-110*math.min(1,'+U+'*3)', 0)), 'phantom': dict(n=3, size=f'{S}*0.7', para={'relative_position': [f'({R1}-0.5)*2.4*math.sin({U}*180)', 0, f'({R2}-0.5)*2.4*math.sin({U}*180)']}),
          'arcane_architect': dict(size=[f'{S}*0.8', f'{S}*0.8*math.floor({GROW}*6)/6']), 'elemental_sovereign': dict(size=f'{S}*0.75*{GROW}', para={'relative_position': [0, f'0.6*{GROW}', 0]}), 'spell_eater': dict(size=f'{S}*0.8*(0.9+0.15*math.abs(math.sin({A}*700)))'), 'spatial_weaver': dict(size=f'{S}*0.85*{GROW}', spin=(0, 220)),
          'great_sage': dict(size=[f'{S}*0.9', f'{S}*0.9*math.min(1,{U}*8)*(math.abs({U}-0.5)<0.04?0.1:1)']), 'merchant_king': dict(size=[f'{S}*0.6*math.cos({A}*400)', f'{S}*0.6'], para={'relative_position': [0, f'math.abs(math.sin({U}*360))*0.7', 0]}), 'world_walker': dict(size=f'{S}*0.8*{GROW}', spin=(f'720*(1-{GROW})', 0)), 'alchemist': dict(size=f'{S}*0.7', spin=(f'18*math.sin({A}*500)', 0)),
          'predator': dict(size=[f'{S}*(0.5+0.7*{GROW})', f'{S}*(0.5+0.7*{GROW})*(1-0.45*math.abs(math.sin({U}*540)))']), 'soul_archive': dict(size=[f'{S}*0.8*{GROW}', f'{S}*0.8'], para={'relative_position': [0, f'0.15*math.sin({A}*200)', 0]}), 'fate_manipulator': dict(size=[f'{S}*0.7*math.cos(720*(1-{GROW}))', f'{S}*0.7']), 'absolute_adaptation': dict(size=f'{S}*0.8*{GROW}', spin=(f'math.floor({U}*5)*45', 0))}
    for i, k in enumerate(UNIQ):
        P(f'uq_{k}', 'isk_unique', (i % 4*64, i//4*64, 64, 64), life='variable.t', alpha=HOLD, mat='blend' if k in ('executioner', 'phantom') else 'add', **MO[k])
def build():
    import glob
    [os.remove(f) for f in glob.glob(RP+'/particles/*.json')]
    elements(); common(); uniques(); print('particles', len(names)); return names
if __name__ == '__main__': build()

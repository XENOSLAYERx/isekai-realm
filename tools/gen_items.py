"""Weapon / armor / material art, item + attachable + recipe JSON, script item data."""
import sys, subprocess, tempfile, hashlib
from concurrent.futures import ProcessPoolExecutor
from common import *
from data_items import *
import item_models as IM
from sculpt import rotm
SC_ = os.environ.get('ISK_SCRATCH', '/tmp/claude-0/s/642931975772/scratchpad')
def euler(R):   # inverse of rotm: R = Rz(-rz) Ry(ry) Rx(-rx)
    ry = math.asin(max(-1, min(1, -R[2, 0]))); rx = -math.atan2(R[2, 1], R[2, 2]); rz = -math.atan2(R[1, 0], R[0, 0]); return [round(math.degrees(v), 2) for v in (rx, ry, rz)]
import math
# Vanilla's trident pose defines where a held attachable's grip lands; weapons here have grip at the pivot and point along -Z.
def pose(kind):
    A = rotm([90, 0, 0])@rotm([0, 0, 90]) if (rotm([90, 0, 0])@np.array([0, 0, -1]))[1] > 0 else rotm([-90, 0, 0])@rotm([0, 0, 90]); fp = rotm([152, -9, 25])@A
    up = dict(sword=22, greatsword=34, dagger=10, spear=12, bow=0, staff=62, scythe=48, tome=0)[kind]; r3 = [up if (rotm([up, 0, 0])@np.array([0, 0, -1]))[1] >= 0 else -up, 0, 0]; p3 = [.36, -1.87, -.08]; p1 = [-3.78, 5.73, 2.87]
    if kind == 'tome': fp = rotm([20, 160, 0]); p1 = [-4, 7, -1]; p3 = [.4, -2.6, -1.2]
    if kind == 'bow': fp = rotm([152, -9, 25])@rotm([0, 0, 0]); r3 = [0, 0, 0]
    return dict(third=dict(position=p3, rotation=r3), first=dict(position=p1, rotation=euler(fp)))
def art(j):
    k, id = j
    if k == 'w': m = IM.weapon(id); m.bones['pole']['binding'] = 'q.item_slot_to_bone_name(c.item_slot)'; m.write(tex='w_'+id)
    elif k == 'a':
        s, p = id; m = IM.armor(s, p); m.write(); g, t = m.build()   # the icon copy splits the legs so greaves read as a pair
        for b in g['bones']:
            if b['name'].endswith('Leg'): q = -1 if b['name'][0] == 'r' else 1; b['rotation'] = [0, 0, 9*q] if p != 'boots' else [0, -14*q, 12*q]
        wj(f'{SC_}/icons/{s}_{p}.json', {'minecraft:geometry': [g]})
    else:
        m = IM.prop(id); g, t = m.build(); wj(f'{SC_}/icons/{id}.json', {'minecraft:geometry': [g]}); save(t, f'{SC_}/icons/{id}_t.png')
    return m.ncubes()
def icon(src, dst, rar=None, size=64):
    im = Image.open(src).convert('RGBA'); a = np.asarray(im).astype(float); n = im.width//size; a = a.reshape(size, n, size, n, 4); w = (a[..., 3:4] > 8); c = (a[..., :3]*w).sum((1, 3))/np.maximum(w.sum((1, 3)), 1); al = w.mean((1, 3))[..., 0] > .42; o = np.zeros((size, size, 4), np.uint8)
    q = np.pad(al, 1); ed = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~al; mean = c[al].mean(0) if al.any() else np.zeros(3); o[..., :3][al] = np.clip((c[al]-128)*1.08+134, 0, 255); o[..., 3][al] = 255; o[ed] = [*(mean*.22+np.array([6, 6, 14])), 255]; save(Image.fromarray(o, 'RGBA'), dst)
def itemj(id, comps, cat='equipment', group=None):
    d = {'identifier': f'isekai:{id}', 'menu_category': {'category': cat, **({'group': group} if group else {})}}; wj(f'{BP}/items/{id}.json', {'format_version': '1.26.30', 'minecraft:item': {'description': d, 'components': {'minecraft:icon': f'isekai.{id}', 'minecraft:display_name': {'value': f'item.isekai:{id}.name'}, **comps}}})
R_ = lambda n: n if n.startswith('minecraft:') else 'isekai:'+n
def recipe(id, res, n, pat, key): wj(f'{BP}/recipes/{id}.json', {'format_version': '1.20.10', 'minecraft:recipe_shaped': {'description': {'identifier': f'isekai:{id}'}, 'tags': ['crafting_table'], 'pattern': pat, 'key': {k: {'item': R_(v)} for k, v in key.items()}, 'unlock': [{'item': R_(v)} for v in list(key.values())[:1]], 'result': {'item': R_(res), 'count': n}}})
def build():
    os.makedirs(SC_+'/icons', exist_ok=True); jobs = [('w', k) for k in W]+[('a', (s, p)) for s in ARMOR for p in APIECE]+[('i', k) for k in [*ACC, *USE, *MAT]]
    with ProcessPoolExecutor(4) as ex: cubes = list(ex.map(art, jobs, chunksize=4))
    tx = lambda n: f'{RP}/textures/entity/isekai/{n}.png'; ge = lambda n: f'{RP}/models/entity/isk_{n}.geo.json'
    V = dict(sword=(0, 78, 0), tome=(-40, 24, 0)); spec = []
    for k, w in W.items(): spec.append(dict(label=k, geo=ge('w_'+k), tex=tx('w_'+k), rx=(38 if w['type'] == 'tome' else 0), ry=(82 if w['type'] != 'tome' else 28), rz=(-45 if w['type'] not in ('tome', 'bow') else -45 if w['type'] == 'bow' else 0)))
    for s in ARMOR:
        for p in APIECE: spec.append(dict(label=f'{s}_{p}', geo=f'{SC_}/icons/{s}_{p}.json', tex=tx(f'a_{s}_{p}'), rx=14, ry=-26))
    for k in [*ACC, *USE, *MAT]: spec.append(dict(label=k, geo=f'{SC_}/icons/{k}.json', tex=f'{SC_}/icons/{k}_t.png', rx=18, ry=-34 if k not in ('goblin_ear', 'crude_hide', 'thick_hide', 'storm_feather', 'seraph_plume', 'reptile_scale', 'dragon_scale') else 62, rz=-28 if 'feather' in k or 'plume' in k or k in ('cursed_bone', 'skill_scroll') else 0))
    json.dump(spec, open(SC_+'/icons/spec.json', 'w')); os.makedirs(SC_+'/icons/out', exist_ok=True)
    subprocess.run(['node', os.path.dirname(os.path.abspath(__file__))+'/render/icons.js', SC_+'/icons/out', SC_+'/icons/spec.json', '256'], check=True, env={**os.environ, 'THREE_BUNDLE': os.environ.get('THREE_BUNDLE', SC_+'/tools/bundle.js')})
    for s in spec: icon(f"{SC_}/icons/out/{s['label']}.png", f"{RP}/textures/items/isekai/{s['label']}.png")
    wj(f'{RP}/textures/item_texture.json', {'resource_pack_name': 'isekai', 'texture_name': 'atlas.items', 'texture_data': {f"isekai.{s['label']}": {'textures': f"textures/items/isekai/{s['label']}"} for s in spec}})
    L = []; an = {}
    for t in WTYPES: p = pose(t); an[f'animation.isekai.wield.{t}_third'] = {'loop': True, 'bones': {'pole': p['third']}}; an[f'animation.isekai.wield.{t}_first'] = {'loop': True, 'bones': {'pole': p['first']}}
    wj(f'{RP}/animations/isk_wield.animation.json', {'format_version': '1.10.0', 'animations': an})
    wj(f'{RP}/render_controllers/isk_items.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': {'controller.render.isekai.weapon': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default']}}})
    def attach(id, geo, extra): wj(f'{RP}/attachables/{id}.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': {'identifier': f'isekai:{id}', 'materials': {'default': 'entity_emissive_alpha'}, 'textures': {'default': f'textures/entity/isekai/{geo}'}, 'geometry': {'default': f'geometry.isekai.{geo}'}, 'render_controllers': ['controller.render.isekai.weapon'], **extra}}})
    for id, w in W.items():
        ty = w['type']; attach(id, 'w_'+id, {'animations': {'first': f'animation.isekai.wield.{ty}_first', 'third': f'animation.isekai.wield.{ty}_third'}, 'scripts': {'animate': [{'first': 'c.is_first_person'}, {'third': '!c.is_first_person'}]}})
        ench = dict(bow='bow').get(ty, 'sword'); speed = dict(dagger=.3, sword=.4, greatsword=.7, scythe=.6, spear=.45, bow=.4, staff=.45, tome=.45)[ty]
        itemj(id, {'minecraft:max_stack_size': 1, 'minecraft:hand_equipped': True, 'minecraft:damage': max(1, int(round(w['dmg']))), 'minecraft:durability': {'max_durability': w['dur']}, 'minecraft:enchantable': {'slot': 'sword' if ty != 'bow' else 'bow', 'value': 12}, 'minecraft:rarity': VRAR[w['rar']], 'minecraft:tags': {'tags': ['isekai:weapon', 'isekai:'+ty, 'minecraft:is_sword']}, 'minecraft:swing_duration': {'value': speed}, 'minecraft:can_destroy_in_creative': False, 'minecraft:cooldown': {'category': 'isk_tech', 'duration': .5}, 'minecraft:repairable': {'repair_items': [{'items': [R_(w['mat'] or 'orichalcum_ingot')], 'repair_amount': 'query.max_durability * 0.25'}]}})
        if w['tier'] != 'artifact':
            m = w['mat']; key = dict(m=m, s='minecraft:stick' if w['tier'] in ('iron', 'steel') else 'treant_bark' if w['tier'] in ('mythril', 'sunsteel') else 'orichalcum_ingot', t='minecraft:string', c='mana_crystal', b='minecraft:book'); pat = PAT[ty]; recipe(id, id, 1, pat, {k: v for k, v in key.items() if k in ''.join(pat)})
        elif w['mat']: recipe(id, id, 1, ['mrm', 'sws', 'msm'], dict(r=w['mat'], w={v['type']: k for k, v in W.items() if v['tier'] == ('mythril' if w['lvl'] < 35 else 'sunsteel' if w['lvl'] < 55 else 'dragon')}[ty], m='orichalcum_ingot' if w['lvl'] > 30 else 'mythril_ingot', s='soul_shard'))
        L.append(f'item.isekai:{id}.name=§{RCODE[w["rar"]]}{w["name"]}§r')
    for id, a in A.items():
        attach(id, f'a_{id}', {}); itemj(id, {'minecraft:max_stack_size': 1, 'minecraft:wearable': {'slot': a['slot'], 'protection': a['prot']}, 'minecraft:durability': {'max_durability': a['dur']}, 'minecraft:enchantable': {'slot': {'helmet': 'armor_head', 'chestplate': 'armor_torso', 'leggings': 'armor_legs', 'boots': 'armor_feet'}[a['piece']], 'value': 14}, 'minecraft:rarity': VRAR[a['rar']], 'minecraft:tags': {'tags': ['isekai:armor', 'isekai:set_'+a['set']]}, 'minecraft:repairable': {'repair_items': [{'items': [R_(a['mat'])], 'repair_amount': 'query.max_durability * 0.25'}]}}); recipe(id, id, 1, APAT[a['piece']], dict(m=a['mat'])); L.append(f'item.isekai:{id}.name=§{RCODE[a["rar"]]}{a["name"]}§r')
    for id, c in ACC.items(): itemj(id, {'minecraft:max_stack_size': 1, 'minecraft:rarity': VRAR[c[1]], 'minecraft:tags': {'tags': ['isekai:accessory']}}); L.append(f'item.isekai:{id}.name=§{RCODE[c[1]]}{c[0]}§r')
    for id, u in USE.items():
        drink = 'potion' in id or 'draught' in id; itemj(id, {'minecraft:max_stack_size': u[3], 'minecraft:rarity': VRAR[u[1]], **({'minecraft:use_animation': 'drink', 'minecraft:use_modifiers': {'use_duration': 1.2, 'movement_modifier': .6}, 'minecraft:food': {'can_always_eat': True, 'nutrition': 0, 'saturation_modifier': 0}} if drink else {})}, 'items'); L.append(f'item.isekai:{id}.name=§{RCODE[u[1]]}{u[0] if u[0] else id}§r')
    for id, m in MAT.items(): itemj(id, {'minecraft:max_stack_size': 64 if m[1] < 4 else 16, 'minecraft:rarity': VRAR[RAR[min(m[1], 7)]], 'minecraft:tags': {'tags': ['isekai:material']}}, 'items'); L.append(f'item.isekai:{id}.name=§{RCODE[RAR[m[1]]]}{m[0]}§r')
    for r, n, p, k in SHAPED: recipe(r, r, n, p, k)
    for a, b in SMELT: wj(f'{BP}/recipes/{b}_smelt.json', {'format_version': '1.20.10', 'minecraft:recipe_furnace': {'description': {'identifier': f'isekai:{b}_smelt'}, 'tags': ['furnace', 'blast_furnace'], 'input': R_(a), 'output': R_(b), 'unlock': [{'item': R_(a)}]}})
    J = dict(WEAPONS=W, ARMOR=A, ARMOR_SETS={k: dict(name=v[0], rar=v[1], two=v[7], four=v[8]) for k, v in ARMOR.items()}, ACC={k: dict(name=v[0], rar=v[1], st=v[2], fx=v[3], lore=v[4]) for k, v in ACC.items()}, USE={k: dict(name=v[0], rar=v[1], desc=v[2]) for k, v in USE.items()}, MATS={k: dict(name=v[0], rar=RAR[v[1]], val=v[2]) for k, v in MAT.items()}, RAR=RAR, RCODE=RCODE)
    wt(f'{BP}/scripts/data/gen_items.js', '// generated by tools/gen_items.py - do not edit\n'+''.join(f'export const {k}={json.dumps(v, ensure_ascii=False, separators=(",", ":"))};\n' for k, v in J.items()))
    print('items', len(ALL), 'cubes max/mean', max(cubes), round(sum(cubes)/len(cubes))); return L
if __name__ == '__main__': build()

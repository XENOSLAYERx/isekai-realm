"""BP entities, RP client entities, render/animation controllers, loot tables, spawn rules and script mob data from data_mobs.py."""
import json
from common import *
from models import MODELS, NPCS as NF, VARIANTS
from data_mobs import B, NPCS
import data_items as DI
F = lambda t, v=True, s='self', o='==': dict(test=t, subject=s, operator=o, value=v)
def item_id(n): return n if ':' in n else (f'isekai:{n}' if n in DI.ALL else f'minecraft:{n}')
def tgt(prio, *fam, dist=24, see=True, extra=None):
    return {'priority': prio, 'must_see': see, 'must_see_forget_duration': 6.0, 'reselect_targets': True, 'within_radius': float(dist), 'entity_types': [{'filters': {'all_of': [{'any_of': [F('is_family', f, 'other') for f in fam]}]+(extra or [])}, 'max_dist': dist}]}
def base(hp, box, spd, fam, kb=0., fireproof=False, immune_fall=False):
    c = {'minecraft:type_family': {'family': fam}, 'minecraft:health': {'value': hp, 'max': hp}, 'minecraft:collision_box': {'width': box[0], 'height': box[1]}, 'minecraft:movement': {'value': spd}, 'minecraft:physics': {}, 'minecraft:pushable': {'is_pushable': kb < 1, 'is_pushable_by_piston': True}, 'minecraft:conditional_bandwidth_optimization': {}, 'minecraft:nameable': {}, 'minecraft:is_hidden_when_invisible': {}, 'minecraft:breathable': {'total_supply': 15, 'suffocate_time': 0}, 'minecraft:follow_range': {'value': 32, 'max': 40}}
    if kb: c['minecraft:knockback_resistance'] = {'value': kb}
    if fireproof: c['minecraft:fire_immune'] = {}
    else: c['minecraft:hurt_on_condition'] = {'damage_conditions': [{'filters': F('in_lava'), 'cause': 'lava', 'damage_per_tick': 4}]}
    tr = [{'cause': x, 'deals_damage': 'no'} for x in (['fall'] if immune_fall else [])+(['suffocation', 'fall', 'drowning'] if kb >= 1 and not immune_fall else ['suffocation', 'drowning'] if kb >= 1 else [])]
    if tr: c['minecraft:damage_sensor'] = {'triggers': tr}
    return c
def nav(c, b):
    n = b['nav']; boss = bool(b.get('boss'))
    if n in ('walk', 'hop'):
        c['minecraft:jump.static'] = {}; c['minecraft:movement.basic'] = {}; c['minecraft:can_climb'] = {}; c['minecraft:navigation.walk'] = {'can_path_over_water': True, 'avoid_water': True, 'avoid_damage_blocks': True, 'can_open_doors': 'humanoid' in b['fam']}
        c['minecraft:behavior.float'] = {'priority': 0}; c['minecraft:behavior.random_stroll'] = {'priority': 7, 'speed_multiplier': .8}
        if boss: c['minecraft:variable_max_auto_step'] = {'base_value': 1.5, 'jump_prevented_value': 1.5}
    elif n == 'fly':
        c['minecraft:movement.fly'] = {}; c['minecraft:navigation.fly'] = {'can_path_over_water': True, 'can_path_from_air': True}; c['minecraft:can_fly'] = {}; c['minecraft:flying_speed'] = {'value': round(b['spd']*.5, 3)}; c['minecraft:jump.static'] = {}; c['minecraft:behavior.float'] = {'priority': 0}
        c['minecraft:behavior.random_fly'] = {'priority': 7, 'xz_dist': 10, 'y_dist': 3, 'y_offset': 0, 'speed_multiplier': 1., 'can_land_on_trees': False, 'avoid_damage_blocks': True}
    elif n == 'hover':
        c['minecraft:movement.hover'] = {}; c['minecraft:navigation.hover'] = {'can_path_over_water': True, 'can_sink': False, 'can_pass_doors': False, 'can_path_from_air': True, 'avoid_water': True, 'avoid_damage_blocks': True, 'avoid_sun': False}; c['minecraft:flying_speed'] = {'value': round(b['spd']*.45, 3)}; c['minecraft:can_fly'] = {}; c['minecraft:physics'] = {'has_gravity': False}
        c['minecraft:behavior.random_hover'] = {'priority': 7, 'xz_dist': 8, 'y_dist': 4, 'y_offset': -1, 'interval': 1, 'hover_height': [1, 3]}
    elif n == 'still': c['minecraft:movement.basic'] = {}; c['minecraft:physics'] = {}
def entity(id, comps, groups=None, events=None, props=None, summon=True):
    d = {'identifier': f'isekai:{id}', 'is_summonable': summon, 'is_spawnable': True, 'spawn_category': 'creature' if id.startswith('npc') else 'monster'}
    if props: d['properties'] = props
    e = {'description': d, 'components': comps}
    if groups: e['component_groups'] = groups
    if events: e['events'] = events
    wj(f'{BP}/entities/{id}.json', {'format_version': '1.26.0', 'minecraft:entity': e})
def mob_entity(b):
    id = b['id']; boss = b.get('boss'); ally = b.get('ally'); hop = b['nav'] == 'hop'
    fam = ['isekai', id, 'mob']+b['fam']+([] if ally else ['monster', 'isekai_foe'])
    c = base(b['hp'], b['box'], b['spd'], fam, b['kb'], b.get('fireproof', False) or bool(boss), b['nav'] in ('fly', 'hover', 'hop')); nav(c, b); g, ev = {}, {}
    c['minecraft:attack'] = {'damage': b['dmg']}; c['minecraft:experience_reward'] = {'on_death': f"query.last_hit_by_player ? {max(1, int(b['L']*.5*b['xp']))+3} : 0"} if not ally else {'on_death': '0'}
    c['minecraft:behavior.look_at_player'] = {'priority': 8, 'look_distance': 10, 'probability': .04}; c['minecraft:behavior.random_look_around'] = {'priority': 9}
    if ally:
        c['minecraft:tameable'] = {'probability': 0., 'tame_items': []}; c['minecraft:is_tamed'] = {}
        c['minecraft:behavior.nearest_attackable_target'] = tgt(3, 'monster', dist=16); c['minecraft:behavior.owner_hurt_by_target'] = {'priority': 1}; c['minecraft:behavior.owner_hurt_target'] = {'priority': 2}
        c['minecraft:damage_sensor'] = {'triggers': [{'on_damage': {'filters': F('is_family', 'player', 'other')}, 'deals_damage': 'no'}, {'cause': 'fall', 'deals_damage': 'no'}]}
        c['minecraft:instant_despawn'] = None; del c['minecraft:instant_despawn']
        if b['nav'] != 'still': c['minecraft:behavior.follow_owner'] = {'priority': 5, 'speed_multiplier': 1.2, 'start_distance': 8, 'stop_distance': 3, 'can_teleport': True}; c['minecraft:behavior.melee_box_attack'] = {'priority': 4, 'speed_multiplier': 1.2, 'track_target': True}
    else:
        c['minecraft:behavior.hurt_by_target'] = {'priority': 1, 'alert_same_type': id in ('goblin_scout', 'dire_wolf', 'bandit')}
        c['minecraft:behavior.nearest_attackable_target'] = tgt(2, 'player', 'ally', 'isk_guard', dist=40 if boss else 20, see=not boss)
        if id == 'horned_rabbit': c['minecraft:behavior.nearest_attackable_target'] = tgt(2, 'player', dist=7)
        if hop: c['minecraft:behavior.leap_at_target'] = {'priority': 3, 'yd': .42, 'must_be_on_ground': True}
        if b['melee']: c['minecraft:behavior.melee_box_attack'] = {'priority': 4, 'speed_multiplier': 1.15, 'track_target': True, 'horizontal_reach': round(.6+b['box'][0]*.35, 2)}
        else: c['minecraft:behavior.move_around_target'] = {'priority': 4, 'destination_position_range': {'range_min': b.get('keep', 6)*.6, 'range_max': b.get('keep', 6)*1.2}, 'destination_pos_spread_degrees': 110, 'height_difference_limit': 8}
        c['minecraft:loot'] = {'table': f'loot_tables/isekai/{id}.json'}
        if b.get('burns'): c['minecraft:burns_in_daylight'] = {}
        if boss: c['minecraft:persistent'] = {}; c['minecraft:boss'] = {'hud_range': 55, 'name': b['name'], 'should_darken_sky': False}
        else: c['minecraft:despawn'] = {'despawn_from_distance': {'min_distance': 32, 'max_distance': 72}, 'min_range_inactivity_timer': 30, 'min_range_random_chance': 800}
        g['isekai:keep'] = {'minecraft:persistent': {}}; ev['isekai:keep'] = {'add': {'component_groups': ['isekai:keep']}}; g['isekai:gone'] = {'minecraft:instant_despawn': {}}
    g['isekai:gone'] = {'minecraft:instant_despawn': {'remove_child_entities': False}}; ev['isekai:despawn'] = {'add': {'component_groups': ['isekai:gone']}}
    if b.get('variants'):
        n = len(b['variants'])
        for i in range(n): g[f'isekai:v{i}'] = {'minecraft:variant': {'value': i}}; ev[f'isekai:set_v{i}'] = {'remove': {'component_groups': [f'isekai:v{j}' for j in range(n) if j != i]}, 'add': {'component_groups': [f'isekai:v{i}']}}
        ev['minecraft:entity_spawned'] = {'randomize': [{'weight': [60, 15, 15, 10][i], 'add': {'component_groups': [f'isekai:v{i}']}} for i in range(n)]}
    entity(id, c, g, ev)
    if not ally:
        wj(f'{BP}/loot_tables/isekai/{id}.json', {'pools': [{'rolls': 1, 'conditions': [{'condition': 'random_chance_with_looting', 'chance': ch, 'looting_multiplier': .08}], 'entries': [{'type': 'item', 'name': item_id(n), 'weight': 1, 'functions': [{'function': 'set_count', 'count': {'min': max(1, q//2), 'max': q}}]}]} for n, q, ch in b['loot']]})
    s = b['spawn']
    if s:
        tags = list(s['tags']); cond = {'minecraft:weight': {'default': s['w']}, 'minecraft:herd': {'min_size': s['herd'][0], 'max_size': s['herd'][1]}, 'minecraft:density_limit': {'surface': 3 if s['w'] < 10 else 6, 'underground': 4}, 'minecraft:difficulty_filter': {'min': 'easy', 'max': 'hard'}, 'minecraft:biome_filter': {'any_of': [{'test': 'has_biome_tag', 'operator': '==', 'value': t} for t in tags]}}
        cond['minecraft:brightness_filter'] = {'min': 0, 'max': 7 if s['night'] else 15, 'adjust_for_weather': True}
        if s['surf']: cond['minecraft:spawns_on_surface'] = {}
        if s['under']: cond['minecraft:spawns_underground'] = {}
        if s['y']: cond['minecraft:height_filter'] = {'min': s['y'][0], 'max': s['y'][1]}
        wj(f'{BP}/spawn_rules/{id}.json', {'format_version': '1.8.0', 'minecraft:spawn_rules': {'description': {'identifier': f'isekai:{id}', 'population_control': 'monster'}, 'conditions': [cond]}})
def npc_entity(id, title, box):
    guard = id == 'npc_guard'; fighter = id in ('npc_guard', 'npc_adventurer', 'npc_swordmaster')
    c = base(60 if not fighter else 120, box, .25, ['isekai', 'isekai_npc', id, 'mob']+(['isk_guard'] if fighter else []), .4); c.pop('minecraft:hurt_on_condition')
    nav(c, dict(nav='walk', fam=['humanoid'])); c['minecraft:persistent'] = {}; c['minecraft:behavior.random_stroll'] = {'priority': 7, 'speed_multiplier': .55, 'xz_dist': 5, 'y_dist': 2, 'interval': 160}
    c['minecraft:home'] = {'restriction_radius': 7 if not guard else 12, 'restriction_type': 'random_movement'}; c['minecraft:behavior.move_towards_home_restriction'] = {'priority': 5, 'speed_multiplier': .7}
    c['minecraft:behavior.look_at_player'] = {'priority': 6, 'look_distance': 8, 'probability': .2}; c['minecraft:behavior.random_look_around'] = {'priority': 8}
    c['minecraft:damage_sensor'] = {'triggers': [{'on_damage': {'filters': F('is_family', 'player', 'other')}, 'deals_damage': 'no'}, {'cause': 'all', 'deals_damage': 'yes', 'damage_multiplier': .25 if fighter else 0.}]}
    c['minecraft:interact'] = {'interactions': [{'on_interact': {'filters': {'all_of': [F('is_family', 'player', 'other')]}}, 'interact_text': 'action.interact.isekai_talk', 'swing': False}]}
    if fighter: c['minecraft:attack'] = {'damage': 9}; c['minecraft:behavior.nearest_attackable_target'] = tgt(2, 'monster', dist=14); c['minecraft:behavior.melee_box_attack'] = {'priority': 3, 'speed_multiplier': 1.2, 'track_target': True}
    c['minecraft:nameable'] = {'always_show': True, 'allow_name_tag_renaming': False}
    g = {'isekai:gone': {'minecraft:instant_despawn': {'remove_child_entities': False}}, 'isekai:follow': {'minecraft:tameable': {'probability': 0., 'tame_items': []}, 'minecraft:is_tamed': {}, 'minecraft:behavior.follow_owner': {'priority': 1, 'speed_multiplier': 1.15, 'start_distance': 5, 'stop_distance': 2.5, 'can_teleport': False}, 'minecraft:home': {'restriction_radius': 9999, 'restriction_type': 'none'}}}
    ev = {'isekai:despawn': {'add': {'component_groups': ['isekai:gone']}}, 'isekai:follow': {'add': {'component_groups': ['isekai:follow']}}, 'isekai:unfollow': {'remove': {'component_groups': ['isekai:follow']}}}
    entity(id, c, g, ev)
def client(id, rig, scale, mat, variants=1, egg=('#5a4a3a', '#d8b070'), boss=False):
    names = [id]+[f.__name__ for f in VARIANTS.get(id, [])]; an = {'walk': f'animation.isekai.{rig}.walk', 'idle': f'animation.isekai.{rig}.idle', 'attack': f'animation.isekai.{rig}.attack', 'look': 'animation.common.look_at_target'}
    anim = ['idle', {'walk': 'query.modified_move_speed > 0.02'}, 'attack']+(['look'] if rig in ('biped', 'flyer', 'quad', 'dragon') else [])
    if rig == 'flyer': an['fly'] = 'animation.isekai.flyer.fly'; anim[1] = {'walk': 'query.is_on_ground && query.modified_move_speed > 0.02'}; anim.append({'fly': '!query.is_on_ground'})
    d = {'identifier': f'isekai:{id}', 'materials': {'default': 'entity_emissive_alpha' if mat != 'blend' else 'entity_alphablend'}, 'textures': {(f'v{i}' if i else 'default'): f'textures/entity/isekai/{n}' for i, n in enumerate(names)}, 'geometry': {(f'v{i}' if i else 'default'): f'geometry.isekai.{n}' for i, n in enumerate(names)}, 'animations': an, 'scripts': {'scale': str(scale), 'animate': anim}, 'render_controllers': ['controller.render.isekai.mob' if len(names) == 1 else f'controller.render.isekai.{id}'], 'spawn_egg': {'base_color': egg[0], 'overlay_color': egg[1]}}
    wj(f'{RP}/entity/{id}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': d}}); return names
ELC = dict(fire='#ff6a2a', water='#3a9aff', wind='#8affc0', earth='#a87a4a', lightning='#ffe04a', ice='#9ae8ff', light='#fff2a0', darkness='#6a3aa8', space='#c86aff', gravity='#7a5aff', healing='#7affa0', necromancy='#6affa0', blood='#d8203a', spirit='#8ad8ff', chaos='#ff4ad0')
def tint(tex):
    a = np.asarray(Image.open(f'{RP}/textures/entity/isekai/{tex}.png').convert('RGBA')).reshape(-1, 4); a = a[a[:, 3] > 0][:, :3]; m = a.mean(0); h = a[a.sum(1) >= np.quantile(a.sum(1), .85)].mean(0); return tuple('#%02x%02x%02x' % tuple(int(v) for v in q) for q in (m, h))
def build():
    rc = {'controller.render.isekai.mob': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default']}}
    for id, b in B.items():
        m = MODELS[id]; mob_entity(b); ns = client(id, m['rig'], m['scale'], m['mat'], egg=tint(id))
        if len(ns) > 1:
            k = ['default']+[f'v{i}' for i in range(1, len(ns))]; rc[f'controller.render.isekai.{id}'] = {'arrays': {'geometries': {'Array.g': [f'Geometry.{x}' for x in k]}, 'textures': {'Array.t': [f'Texture.{x}' for x in k]}}, 'geometry': 'Array.g[query.variant]', 'materials': [{'*': 'Material.default'}], 'textures': ['Array.t[query.variant]']}
    for id, (t, box) in NPCS.items(): npc_entity(id, t, box); client(id, 'biped', 1., 'emissive', egg=tint(id))
    wj(f'{RP}/render_controllers/isk_mobs.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': rc})
    J = {id: {**{k: b[k] for k in ('name', 'L', 'lv', 'hp', 'dmg', 'fam', 'el', 'weak', 'res', 'xp', 'gold', 'lore', 'acts', 'melee', 'box')}, 'rig': MODELS[id]['rig'], 'loot': [[item_id(n), q, c] for n, q, c in b['loot']], **{k: b[k] for k in ('boss', 'ally', 'variants', 'regen', 'keep') if b.get(k)}} for id, b in B.items()}
    wt(f'{BP}/scripts/data/gen_mobs.js', '// generated by tools/gen_entities.py - do not edit\nexport const MOBS = '+json.dumps(J, ensure_ascii=False, separators=(',', ':'))+';\n')
    L = [f'entity.isekai:{i}.name={b["name"]}\nitem.spawn_egg.entity.isekai:{i}.name=Spawn {b["name"]}' for i, b in B.items()]+[f'entity.isekai:{i}.name={t}\nitem.spawn_egg.entity.isekai:{i}.name=Spawn {t}' for i, (t, _) in NPCS.items()]
    print('entities', len(B)+len(NPCS)); return L+['action.interact.isekai_talk=Talk']
if __name__ == '__main__': build()

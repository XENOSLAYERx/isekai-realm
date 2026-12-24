"""Cross-reference check: every id used by scripts or data must exist as an asset, and every asset reference must resolve."""
import glob, json, os, re, sys
from common import *
bad = []; J = lambda f: json.load(open(f)); src = {f: open(f).read() for f in glob.glob(BP+'/scripts/**/*.js', recursive=True)}; A = '\n'.join(src.values())
need = lambda ok, *m: ok or bad.append(' '.join(map(str, m)))
P = set(); PT = {}
for f in glob.glob(RP+'/particles/**/*.json', recursive=True): d = J(f)['particle_effect']['description']; need(d['identifier'] not in P, 'duplicate particle', d['identifier']); P.add(d['identifier']); need(os.path.exists(f"{RP}/{d['basic_render_parameters']['texture']}.png") or d['basic_render_parameters']['texture'].startswith('textures/particle/particles'), 'particle texture', f)
S = J(RP+'/sounds/sound_definitions.json')['sound_definitions']
for k, v in S.items():
    for x in v['sounds']: need(os.path.exists(f"{RP}/{x['name']}.ogg"), 'sound file', k)
for k, e in J(RP+'/sounds.json')['entity_sounds']['entities'].items():
    for v in e['events'].values(): need(v['sound'] in S, 'entity sound', k, v['sound'])
for n in set(re.findall(r'\b(?:snd|ui)\([^;{}"]*"([a-z_]+)"', A)): need(f'isk.{n}' in S or n.endswith('_'), 'script sound', n)
for n in set(re.findall(r'(?:^|\W)(?:fx\.)?p\((?:[A-Za-z_.]+), "([a-z_0-9]+)"', A)): need(any(q in P for q in (f'isekai:{n}', f'isk:{n}')) or n.endswith('_'), 'script particle', n)
AN, CT, GEO, RC = set(), set(), set(), set()
for f in glob.glob(RP+'/animations/**/*.json', recursive=True): AN |= set(J(f)['animations'])
for f in glob.glob(RP+'/animation_controllers/**/*.json', recursive=True): CT |= set(J(f)['animation_controllers'])
for f in glob.glob(RP+'/models/**/*.json', recursive=True):
    d = J(f); GEO |= {g['description']['identifier'] for g in d.get('minecraft:geometry', [])} | {k.split(':')[0] for k in d if k.startswith('geometry.')}
for f in glob.glob(RP+'/render_controllers/**/*.json', recursive=True): RC |= set(J(f)['render_controllers'])
van = lambda k: 'isekai' not in k and 'isk' not in k
for f in glob.glob(RP+'/entity/*.json')+glob.glob(RP+'/attachables/*.json'):
    d = J(f); d = (d.get('minecraft:client_entity') or d.get('minecraft:attachable'))['description']; n = d['identifier']
    for t in d.get('textures', {}).values(): need(os.path.exists(f'{RP}/{t}.png') or os.path.exists(f'{RP}/{t}.tga') or van(t), 'texture', n, t)
    for g in d.get('geometry', {}).values(): need(g in GEO or van(g), 'geometry', n, g)
    for a in d.get('animations', {}).values(): need(a in AN or a in CT or van(a), 'animation', n, a)
    for r in d.get('render_controllers', []): r = r if isinstance(r, str) else list(r)[0]; need(r in RC or van(r), 'render controller', n, r)
    for q in d.get('particle_effects', {}).values(): need(q in P, 'client particle', n, q)
    for q in d.get('sound_effects', {}).values(): need(q in S, 'client sound', n, q)
ITX = J(RP+'/textures/item_texture.json')['texture_data']; TTX = J(RP+'/textures/terrain_texture.json')['texture_data']; IT = set(); BL = set(); ENT = set()
for T in (ITX, TTX):
    for k, v in T.items():
        for t in (v['textures'] if isinstance(v['textures'], list) else [v['textures']]): t = t if isinstance(t, str) else t['path']; need(os.path.exists(f'{RP}/{t}.png'), 'atlas texture', k, t)
L = dict(x.split('=', 1) for x in open(RP+'/texts/en_US.lang').read().splitlines() if '=' in x)
for f in glob.glob(BP+'/items/**/*.json', recursive=True):
    d = J(f)['minecraft:item']; i = d['description']['identifier']; IT.add(i); c = d['components']; ic = c.get('minecraft:icon'); ic = ic if isinstance(ic, str) else (ic or {}).get('textures', {}).get('default'); need(ic is None or ic in ITX, 'icon', i, ic); dn = c.get('minecraft:display_name', {}).get('value'); need(dn and (dn in L or not dn.startswith('item.')), 'item name', i, dn)
for f in glob.glob(BP+'/blocks/**/*.json', recursive=True): d = J(f)['minecraft:block']; i = d['description']['identifier']; BL.add(i); need(f"tile.{i}.name" in L, 'block name', i)
for f in glob.glob(BP+'/entities/**/*.json', recursive=True): i = J(f)['minecraft:entity']['description']['identifier']; ENT.add(i); need(i.startswith('minecraft:') or f'entity.{i}.name' in L, 'entity name', i); need(i.startswith('minecraft:') or os.path.exists(f"{RP}/entity/{i.split(':')[1]}.entity.json") or 'proj' in i, 'client entity', i)
ST = {'isekai:'+os.path.basename(f)[:-12] for f in glob.glob(BP+'/structures/**/*.mcstructure', recursive=True)}
EV = set(re.findall(r'"(isekai:[a-z_0-9]+)"', ''.join(open(f).read() for f in glob.glob(BP+'/entities/**/*.json', recursive=True)+glob.glob(BP+'/blocks/**/*.json', recursive=True))))
for i in set(re.findall(r'"isekai:([a-z_0-9]+)"', A)): need(f'isekai:{i}' in IT | BL | ENT | P | ST | EV or i.endswith('_') or i in ('spirit_domain', 'threshold', 'npc', 'set_v', 'sigil'), 'script id', i)
for f in glob.glob(BP+'/recipes/**/*.json', recursive=True):
    for i in re.findall(r'isekai:[a-z_0-9]+', json.dumps({k: v for k, v in list(J(f).values())[1].items() if k != 'description'})): need(i in IT | BL, 'recipe item', os.path.basename(f), i)
for i in set(re.findall(r'\bi: "(m_[a-z]+|el_[a-z]+)"', A)): need(os.path.exists(f'{RP}/textures/ui/isekai/{i}.png'), 'ui icon', i)
FG = {J(f)['minecraft:fog_settings']['description']['identifier'] for f in glob.glob(RP+'/fogs/*.json')}
need('action.interact.isekai_talk' in L, 'lang', 'interact')
print(f'particles {len(P)} sounds {len(S)} animations {len(AN)} geometry {len(GEO)} items {len(IT)} blocks {len(BL)} entities {len(ENT)} fogs {len(FG)} strings {len(L)}'); print('\n'.join(sorted(bad)[:60]) or 'all references resolve'); sys.exit(1 if bad else 0)

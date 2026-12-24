"""Other realms, dungeons, gates and small landmarks."""
from arch import *
from sites_a import house, stall, fountain, banner, furnish, FL, ROAD
SITES = {}
def site(f): SITES[f.__name__] = f; return f
def isle(s, cx, y, cz, r, depth, top, body, seed=0):
    """Floating island: flat top, ragged cone below."""
    q = random.Random(seed)
    for x in range(int(cx-r-1), int(cx+r+2)):
        for z in range(int(cz-r-1), int(cz+r+2)):
            a = math.atan2(z-cz, x-cx); rr = r*(1+.1*math.sin(a*3+seed)+.06*math.sin(a*7+seed*2)); d = math.hypot(x-cx, z-cz)/rr
            if d > 1: continue
            h = depth*(1-d**1.5)*(.8+.35*q.random())+1; s.box(x, max(0, y-h), z, x, y-1, z, body); s.set(x, y-1, z, 'dirt'); s.set(x, y, z, s.pk(top))
@site
def aetherreach():
    s = Site('aetherreach', 128, 62, 128, 26, 71); y = 26; C = 64; r = s.r; Q = ['quartz_bricks', 'aether_brick', 'aether_brick']; bd = ['calcite', 'diorite', 'stone', 'calcite']; gt = ['grass_block', 'grass_block', 'moss_block']
    isle(s, C, y, C, 32, 24, gt, bd, 1); L = [(20, 40, 12, 'npc_blacksmith'), (108, 44, 13, 'npc_merchant'), (28, 100, 13, 'npc_villager_f'), (100, 102, 12, 'npc_archmage'), (64, 14, 11, None)]
    for i, (x, z, q, n) in enumerate(L):
        isle(s, x, y, z, q, 12, gt, bd, i+2); dx, dz = C-x, C-z; D = math.hypot(dx, dz)          # bridge
        for k in range(int(D*2)): t = k/(D*2); u = (t*D-q+2)/(D-28-q); a, b, h = x+dx*t, z+dz*t, y+3*math.sin(u*math.pi) if 0 < u < 1 else y; [s.set(a+o*dz/D, h, b-o*dx/D, 'quartz_bricks') for o in (-1.4, -.7, 0, .7, 1.4)]; (k//2) % 3 == 0 and 0 < u < 1 and [s.set(a+o*dz/D, h+1, b-o*dx/D, ('end_rod', {'facing_direction': 1})) for o in (-1.6, 1.6)]
        if n: s.cyl(x, z, 5, y+1, y+6, 'aether_brick'); s.cyl(x, z, 4, y+1, y+6, AIR); s.cone(x, z, 6.4, y+7, 9, 'light_blue_stained_glass' if i % 2 else 'cut_copper', 'gold_block'); s.cyl(x, z, 3.6, y+7, y+8, AIR); [s.box(x+dx/D*o+e, y+1, z+dz/D*o, x+dx/D*o+e, y+3, z+dz/D*o, AIR) for o in (4, 4.6, 5.2) for e in (0, 1)]; s.npc(n, x, y+1, z, 0); s.hang(x, y+9, z, 3)
        else: s.boss('fallen_seraph', x, y+2, z, 11); s.cyl(x, z, 7, y, y, 'quartz_bricks'); [s.box(round(x+7*math.cos(k*.785)), y+1, round(z+7*math.sin(k*.785)), round(x+7*math.cos(k*.785)), y+3+(k*3) % 7, round(z+7*math.sin(k*.785)), 'quartz_pillar') for k in range(8)]
    # temple of the open sky
    s.cyl(C, 54, 15, y, y, 'aether_brick'); s.cyl(C, 54, 14, y+1, y+1, 'quartz_bricks'); s.cyl(C, 54, 13, y+2, y+2, Q)
    for k in range(14): an = k*2*math.pi/14; x, z = round(C+12*math.cos(an)), round(54+12*math.sin(an)); s.box(x, y+3, z, x, y+13, z, 'quartz_pillar'); s.set(x, y+3, z, 'chiseled_quartz_block')
    s.cyl(C, 54, 13.4, y+14, y+14, 'quartz_bricks', hollow=3); s.cyl(C, 54, 13, y+15, y+15, 'gold_block', hollow=1); s.ball(C, y+15, 54, 11, 9, 11, ['aether_brick', 'light_blue_stained_glass', 'aether_brick'], hollow=1.3); s.cyl(C, 54, 9.4, y+3, y+14, AIR); s.box(C, y+24, 54, C, y+28, 54, ('end_rod', {'facing_direction': 1})); s.cyl(C, 54, 3, y+3, y+3, 'gold_block'); s.set(C, y+4, 51, 'rune_lamp'); s.npc('npc_angel_keeper', C, y+4, 54, 0); s.hang(C, y+22, 54, 5); [s.box(C-3, y+2-i, 67+i, C+3, y+2-i, 67+i, s.st('quartz', N)) for i in range(2)]; s.box(C-3, y+3, 60, C+3, y+3, 66, AIR); s.set(C-6, y+3, 54, 'quest_board'); s.npc('npc_adventurer', C-6, y+3, 57, 0)
    s.path([(C, 69), (C, 94)], ['quartz_bricks', 'calcite', 'polished_diorite'], 2, y); s.way(C+6, y+1, 82, 'quartz_bricks'); s.arrive(C, y+1, 80, 180); [s.npc('npc_guard', C+q, y+1, 74, 0) for q in (-4, 4)]; s.mark('down', C, y+1, 92); s.cyl(C, 92, 2, y, y, 'rune_floor'); fountain(s, C-14, 80, y, 4, 'quartz_bricks', 'quartz')
    for _ in range(20): x, z = r.randint(36, 92), r.randint(66, 94); s.get(x, y, z)[0] in ('grass_block', 'moss_block') and abs(x-C) > 6 and all(s.get(x+a, y+1, z+b)[0] in (None, AIR) for a in (-2, 0, 2) for b in (-2, 0, 2)) and s.tree(x, y+1, z, 'birch_log', 'cherry_leaves', 5, 3)
    s.scatter(['short_grass', 'white_tulip', 'oxeye_daisy', 'azure_bluet', 'mana_cluster'], 700, y+1, ('grass_block', 'moss_block')); s.meta = dict(safe=52, sky=1); return s
@site
def oldenreach():
    M, g = 12, 12; s = Site('oldenreach', 112, 50, 112, g, 81); s.land(['sand', 'sandstone', 'coarse_dirt', 'smooth_sandstone'], 'sandstone', M, 37); y = g; C = 56; r = s.r; SB = ['cut_sandstone', 'smooth_sandstone', 'sandstone', 'chiseled_sandstone']; ox = ['weathered_cut_copper', 'exposed_cut_copper', 'oxidized_cut_copper']
    for i in range(5): s.box(26+i*5, y+1+i*4, 14+i*5, 86-i*5, y+4+i*4, 58-i*3, SB); s.box(26+i*5, y+4+i*4, 14+i*5, 86-i*5, y+4+i*4, 58-i*3, ox[i % 3]); [s.box(C-3, y+4+i*4-k, 58-i*3+1+k, C+3, y+4+i*4-k, 58-i*3+1+k, s.st('sandstone', N)) for k in range(4)] if i else [s.box(C-3, y+4-k, 59+k, C+3, y+4-k, 59+k, s.st('sandstone', N)) for k in range(4)]
    for i in range(1, 5):                      # continuous stair up the front
        for k in range(8): q = 58-i*3+4-k; s.box(C-2, y+1, q, C+2, y+min(i*4+k//1-3, i*4+4), q, SB) if False else None
    top = y+20; s.box(48, top+1, 35, 64, top+9, 45, SB); s.box(49, top+1, 36, 63, top+8, 45, AIR); s.box(47, top+9, 34, 65, top+10, 46, 'cut_copper'); s.cyl(C, 40, 2.5, top+11, top+13, 'oxidized_copper'); s.set(C, top+14, 40, 'rune_lamp'); s.set(C, top+1, 37, 'rune_lamp'); s.box(C-3, top, 37, C+3, top, 44, 'rune_floor')
    # archive inside the ziggurat
    s.box(34, y, 22, 78, y+10, 54, SB); s.box(35, y+1, 23, 77, y+9, 53, AIR); s.box(35, y, 23, 77, y, 53, ['cut_sandstone', 'smooth_sandstone']); s.box(C-3, y+1, 54, C+3, y+6, 63, AIR); s.box(C-4, y+7, 54, C+4, y+7, 60, 'cut_copper'); s.box(C-3, y, 54, C+3, y, 64, 'smooth_sandstone')
    for x in range(40, 76, 8):
        for z in (28, 48): s.box(x, y+1, z, x+1, y+9, z+1, 'weathered_cut_copper'); s.set(x, y+5, z+2 if z < 40 else z-1, ('copper_lantern', {'hanging': False}) if 'minecraft:copper_lantern' in PROP else 'rune_lamp')
    s.cyl(C, 38, 6, y, y, 'rune_floor'); s.cyl(C, 38, 4, y, y, 'cut_copper'); s.npc('npc_curator', C, y+1, 36, 0); [s.box(x, y+1, 24, x+1, y+6, 24, 'bookshelf') for x in range(38, 76, 4)]; s.set(48, y+1, 30, 'quest_board'); s.npc('npc_adventurer', 50, y+1, 32, 0); s.npc('npc_merchant', 70, y+1, 38, 90); s.npc('npc_blacksmith', 42, y+1, 40, 270); s.chest(74, y+1, 26, S, 3); [s.hang(x, y+9, 38, 3) for x in (46, 66)]
    # avenue of broken colossi and columns
    s.box(C-3, y, 64, C+3, y, 100, ['cut_sandstone', 'smooth_sandstone', 'sand'])
    for i, z in enumerate((70, 78, 86, 94)):
        for q in (-9, 9): h = r.randint(3, 10); s.box(C+q-1, y+1, z-1, C+q+1, y+1, z+1, 'chiseled_sandstone'); s.box(C+q, y+2, z, C+q, y+2+h, z, 'cut_sandstone'); s.box(C+q-1, y+1, z, C+q+1, y+2, z, 'smooth_sandstone'); h > 7 and s.box(C+q-1, y+3+h, z-1, C+q+1, y+3+h, z+1, 'weathered_cut_copper')
    for x in (30, 82): s.box(x-3, y+1, 74, x+3, y+8, 80, 'cut_sandstone'); s.box(x-2, y+9, 75, x+2, y+13, 79, 'smooth_sandstone'); s.set(x-1, y+11, 80, 'rune_lamp'); s.set(x+1, y+11, 80, 'rune_lamp'); s.box(x-5, y+1, 75, x-4, y+7, 79, 'weathered_cut_copper'); s.box(x+4, y+1, 75, x+5, y+3, 79, 'weathered_cut_copper')
    s.way(C+6, y+1, 74, 'cut_sandstone'); s.arrive(C, y+1, 82, 180); [s.mob('sentinel', C+q, y+1, 66) for q in ()]; [s.npc('npc_guard', C+q, y+1, 67, 0) for q in (-5, 5)]; s.scatter(['deadbush', 'cactus' if False else 'deadbush', 'mana_cluster'], 120, y+1, ('sand', 'coarse_dirt')); s.meta = dict(safe=44); return s
@site
def umbraholt():
    s = Site('umbraholt', 112, 44, 112, 40, 91); C = 56; f = 9; r = s.r; rk = ['deepslate', 'deepslate', 'tuff', 'cobbled_deepslate', 'smooth_basalt']; Y = f
    s.ball(C, 20, C, 53, 21, 53, rk); s.ball(C, 19, C, 50, 18, 50, AIR); s.box(0, 0, 0, 111, 0, 111, None)
    for x in range(112):
        for z in range(112):
            d = math.hypot(x-C, z-C)
            if d < 49: s.box(x, 3, z, x, Y-1, z, 'deepslate'); s.set(x, Y, z, r.choice(['moss_block', 'mycelium', 'deepslate', 'sculk' if d > 30 else 'moss_block', 'tuff', 'mycelium']))
            if d < 46 and r.random() < .03: h = r.randint(1, 5); top = next((q for q in range(Y+5, 42) if s.solid(x, q, z)), 0); top and [s.set(x, top-1-i, z, ('pointed_dripstone', {'dripstone_thickness': 'tip' if i == h-1 else 'middle', 'hanging': True})) for i in range(h)]; top and r.random() < .3 and s.set(x, top, z, 'shroomlight')
    # river and giant mushrooms
    for i in range(98): x = 7+i; z = C+9*math.sin(i*.1)+12; s.cyl(x, z, 2.6, Y, Y, ('water', {'liquid_depth': 0})); s.cyl(x, z, 2.6, Y-1, Y-1, 'prismarine'); i % 14 == 5 and s.set(x, Y-1, z, 'sea_lantern')
    for i in range(15):
        an = i*2.4; q = 20+i*1.7; x, z = round(C+q*math.cos(an)), round(C+q*math.sin(an)); h = r.randint(8, 17); cap = ['red_mushroom_block', 'purple_wool', 'warped_wart_block'][i % 3]
        if s.get(x, Y, z)[0] == 'water' or abs(x-C) < 6: continue
        s.box(x, Y+1, z, x, Y+h, z, 'mushroom_stem'); w = 4+i % 3; s.ball(x, Y+h, z, w, 2.6, w, cap); s.box(x-w, Y+h-3, z-w, x+w, Y+h-1, z+w, None) if False else [s.set(x+a, Y+h-1-k, z+b, AIR) for a in range(-w+1, w) for b in range(-w+1, w) for k in range(3) if (a or b)]; s.set(x+1, Y+h-1, z, 'shroomlight'); s.box(x, Y+1, z, x, Y+h, z, 'mushroom_stem')
    # spire of the matriarch
    s.cyl(C, 30, 9, Y, Y, 'polished_deepslate'); s.tower(C, 30, 7, Y, 13, ['deepslate_tiles', 'polished_deepslate'], 'purpur_block', 'purple_stained_glass', 10, 'magenta_stained_glass_pane', 'rune_lamp'); s.box(C-1, Y+1, 36, C+1, Y+4, 38, AIR); s.cyl(C, 30, 6, Y, Y, 'purpur_block'); s.npc('npc_dark_elf', C, Y+1, 28, 0); s.set(C-4, Y+1, 28, 'quest_board'); s.chest(C+4, Y+1, 27, S, 3); s.hang(C, Y+12, 30, 3, 'soul_lantern')
    for x, z, d, n in ((30, 34, E, 'npc_merchant'), (74, 34, W, 'npc_blacksmith'), (26, 52, E, 'npc_archmage'), (78, 52, W, 'npc_villager_f'), (34, 82, N, None), (70, 82, N, 'npc_swordmaster')): s.box(x-1, Y+1, z-1, x+9, Y+9, z+9, AIR); house(s, x, z, 8, 8, Y, d, 4, 'polished_deepslate', 'deepslate_tiles', 'warped_stem', 'purpur' if False else 'warped', 'warped_planks', 'purple_stained_glass_pane', chimney=False, npc=n)
    s.path([(C, 40), (C, 96)], ['deepslate_tiles', 'polished_deepslate', 'gravel'], 2, Y); s.box(C-3, Y+1, 60, C+3, Y+1, 74, AIR); s.box(C-2, Y, 58, C+2, Y, 76, 'deepslate_tiles'); [s.box(C+q, Y+1, 58, C+q, Y+1, 76, 'deepslate_tile_wall') for q in (-3, 3)]
    for z in (46, 56, 80, 90): [s.lamp(C+q, Y+1, z, 'deepslate_tile_wall', 3, ('soul_lantern', {'hanging': False})) for q in (-4, 4)]
    s.way(C+6, Y+1, 86, 'polished_deepslate'); s.arrive(C, Y+1, 88, 180); s.mark('down', C, Y+1, 96); s.cyl(C, 96, 2, Y, Y, 'rune_floor'); [s.npc('npc_guard', C+q, Y+1, 44, 0) for q in (-3, 3)]; s.scatter(['brown_mushroom', 'red_mushroom', 'glow_lichen' if False else 'warped_fungus', 'mana_cluster', 'moss_carpet', 'warped_roots'], 520, Y+1, ('moss_block', 'mycelium')); s.meta = dict(safe=48, deep=1); s.g = Y; return s
@site
def morrowmere():
    M, g = 12, 12; s = Site('morrowmere', 104, 46, 104, g, 101); s.land(['soul_soil', 'coarse_dirt', 'pale_moss_block', 'gravel', 'dead_tube_coral_block'], 'dirt', M, 33); y = g; C = 52; r = s.r; WB = ['mossy_stone_bricks', 'cracked_stone_bricks', 'stone_bricks', 'tuff_bricks']
    # manor of the steward (north)
    x0, z0, x1, z1 = 38, 18, 66, 34; s.box(x0, y, z0, x1, y+11, z1, WB); s.box(x0+1, y+1, z0+1, x1-1, y+10, z1-1, AIR); s.box(x0+1, y, z0+1, x1-1, y, z1-1, 'pale_oak_planks'); s.gable(x0, z0, x1, z1, y+12, 'deepslate_tile', 'tuff_bricks', 'x', 1, 'tuff_bricks'); [s.box(x, y+3, z, x, y+8, z, 'light_blue_stained_glass_pane') for x in range(x0+3, x1-1, 4) for z in (z0, z1) if abs(x-C) > 3]; s.box(C-1, y+1, z1, C+1, y+5, z1, AIR); [s.tower(x, z1, 3.4, y, 17, WB, 'deepslate_tiles', 'deepslate_tiles', 9, 'light_blue_stained_glass_pane', ('soul_lantern', {'hanging': False})) for x in (x0, x1)]
    s.box(C, y, z0+3, C, y, z1, 'purple_wool'); s.box(C-3, y+1, z0+7, C+3, y+1, z0+7, s.slab('pale_oak', True)); [s.set(C+q, y+2, z0+7, ('candle', {'candles': 3, 'lit': True})) for q in (-2, 0, 2)]; s.npc('npc_undead_steward', C, y+1, z0+5, 0); [s.hang(x, y+10, z0+8, 4, 'soul_lantern') for x in (44, 60)]; s.set(41, y+1, z0+2, 'quest_board'); s.chest(63, y+1, z0+2, S, 3); s.npc('npc_merchant', 62, y+1, z0+8, 90); s.npc('npc_archmage', 42, y+1, z0+9, 270)
    # graves in rows
    for x in range(20, 86, 5):
        for z in list(range(44, 56, 5))+list(range(64, 84, 5)):
            if abs(x-C) < 7: continue
            s.box(x, y, z, x, y, z+2, 'podzol'); s.set(x, y+1, z, r.choice(['stone_brick_wall', 'mossy_cobblestone_wall', 'chiseled_stone_bricks'])); r.random() < .3 and s.set(x, y+2, z, ('skeleton_skull', {'facing_direction': 1})); r.random() < .25 and s.set(x, y+1, z+1, ('candle', {'candles': 1, 'lit': True})); r.random() < .2 and s.set(x, y+1, z+2, 'wither_rose')
    s.path([(C, 96), (C, 35)], ['gravel', 'tuff_bricks', 'cobbled_deepslate', 'mossy_cobblestone'], 2, y); s.path([(18, 59), (86, 59)], ['gravel', 'coarse_dirt', 'mossy_cobblestone'], 1.4, y); s.cyl(C, 59, 6, y, y, WB)
    s.box(C, y+1, 59, C, y+2, 59, 'polished_deepslate'); s.box(C-1, y+3, 59, C+1, y+7, 59, 'smooth_basalt'); s.box(C-3, y+6, 59, C+3, y+6, 59, 'smooth_basalt'); s.set(C, y+8, 59, 'bone_block' if False else ('bone_block', {'pillar_axis': 'y', 'deprecated': 0}))   # weeping statue
    for x, z, d, n in ((20, 24, E, 'npc_villager_f'), (76, 24, W, 'npc_blacksmith'), (16, 84, N, None), (76, 84, N, 'npc_noble')): house(s, x, z, 9, 8, y, d, 4, 'mossy_cobblestone', 'tuff_bricks', 'pale_oak_log', 'deepslate_tile', 'pale_oak_planks', 'light_blue_stained_glass_pane', chimney=False, npc=n)
    for x, z in ((34, 40), (70, 40), (44, 88), (62, 88), (28, 60), (80, 62), (14, 50), (90, 50)): s.tree(x, y+1, z, 'pale_oak_log', 'pale_oak_leaves', 7, 3, r.uniform(-1, 1))
    for z in (42, 52, 66, 76, 86): [s.lamp(C+q, y+1, z, 'cobbled_deepslate_wall', 3, ('soul_lantern', {'hanging': False})) for q in (-4, 4)]
    s.box(12, y+1, 92, 91, y+3, 92, 'iron_bars'); s.box(C-4, y+1, 92, C+4, y+3, 92, AIR); [s.box(C+q, y, 91, C+q, y+6, 93, WB) for q in (-5, 5)]; s.box(C-6, y+7, 91, C+6, y+7, 93, 'deepslate_tiles'); s.set(C, y+6, 92, ('soul_lantern', {'hanging': True})); s.way(C+6, y+1, 70, 'tuff_bricks'); s.arrive(C, y+1, 74, 180); [s.npc('npc_guard', C+q, y+1, 88, 0) for q in (-3, 3)]; s.npc('npc_adventurer', 44, y+1, z0+3, 0); s.scatter(['deadbush', 'pale_moss_carpet' if False else 'deadbush', 'mana_cluster', 'brown_mushroom'], 200, y+1, ('soul_soil', 'coarse_dirt', 'pale_moss_block')); s.meta = dict(safe=42); return s
def torii(s, cx, y, z, w=5, h=8, col='red_concrete', cap='black_concrete'):
    for q in (-w, w): s.box(cx+q, y, z, cx+q, y+h, z, col); s.box(cx+q-1, y, z-1, cx+q+1, y, z+1, cap)
    s.box(cx-w-1, y+h-2, z, cx+w+1, y+h-2, z, col); s.box(cx-w-2, y+h, z, cx+w+2, y+h, z, col); s.box(cx-w-3, y+h+1, z, cx+w+3, y+h+1, z, cap); [s.set(cx+q*(w+4), y+h+2, z, cap) for q in (-1, 1)]; s.set(cx, y+h-1, z, 'gold_block')
@site
def eidra():
    s = Site('eidra', 128, 60, 128, 24, 111); y = 24; C = 64; r = s.r; gt = ['moss_block', 'grass_block', 'moss_block']; bd = ['amethyst_block', 'calcite', 'smooth_basalt', 'purpur_block', 'end_stone']
    isle(s, C, y, 70, 34, 22, gt, bd, 3); isle(s, C, y+8, 20, 17, 16, gt, bd, 4); isle(s, 20, y+3, 34, 12, 12, gt, bd, 5); isle(s, 108, y+4, 40, 12, 12, gt, bd, 6); isle(s, 18, y-2, 92, 11, 11, gt, bd, 7); isle(s, 110, y-1, 96, 11, 11, gt, bd, 8)
    for (ax, ay, az), (bx, by, bz) in (((38, y, 52), (28, y+3, 42)), ((92, y, 54), (100, y+4, 48)), ((34, y, 82), (27, y-2, 88)), ((94, y, 84), (101, y-1, 90))): 
        n = 40; [s.set(ax+(bx-ax)*i/n+o, ay+(by-ay)*i/n+2*math.sin(i/n*math.pi), az+(bz-az)*i/n, 'crimson_planks') for i in range(n+1) for o in (-1, 0, 1)]
    for z in (98, 88, 78, 52): torii(s, C, y+1, z)
    for i in range(8): s.box(C-3, y+1, 45-i, C+3, y+i, 45-i, 'polished_diorite') if i else None; s.box(C-2, y+1+i, 45-i, C+2, y+1+i, 45-i, s.st('quartz', N)); [s.set(C+q, y+1+i, 45-i, 'quartz_bricks') for q in (-3, 3)]
    s.box(C-3, y+8, 31, C+3, y+8, 37, 'polished_diorite'); s.box(C-3, y+1, 33, C+3, y+7, 37, 'calcite'); s.box(C-3, y+9, 33, C+3, y+13, 38, AIR)
    s.path([(C, 102), (C, 40)], ['calcite', 'polished_diorite', 'moss_block'], 2, y)
    # shrine of Inaria on the upper isle
    s.cyl(C, 20, 12, y+8, y+8, 'polished_blackstone'); s.cyl(C, 20, 11, y+8, y+8, 'purpur_block'); s.boss('spirit_fox', C, y+10, 20, 14); [s.lamp(round(C+11*math.cos(k*1.047+.5)), y+9, round(20+11*math.sin(k*1.047+.5)), 'crimson_fence', 2, 'shroomlight') for k in range(6)]; torii(s, C, y+9, 32, 4, 7)
    # spirit shrine house
    x0, z0, x1, z1 = 52, 60, 76, 70; s.box(x0-1, y+1, z0-1, x1+1, y+1, z1+1, 'polished_diorite'); s.box(x0, y+2, z0, x1, y+6, z1, 'white_concrete'); s.box(x0+1, y+2, z0+1, x1-1, y+6, z1-1, AIR); [s.box(x, y+2, z, x, y+6, z, 'red_concrete') for x in range(x0, x1+1, 6) for z in (z0, z1)]; [s.box(x, y+2, z, x, y+6, z, 'red_concrete') for x in (x0, x1) for z in (z0, (z0+z1)//2, z1)]; s.hip(x0, z0, x1, z1, y+7, 'deepslate_tile', 2, 'gold_block', True); s.box(C-2, y+2, z0, C+2, y+5, z1, AIR); s.box(x0+1, y+1, z0+1, x1-1, y+1, z1-1, 'cherry_planks'); s.npc('npc_oracle', C-6, y+2, 65, 270); s.npc('npc_priestess', C+6, y+2, 65, 90); [s.hang(x, y+6, 65, 1) for x in (56, 64, 72)]; s.set(54, y+2, 62, 'quest_board'); s.chest(74, y+2, 62, S, 3); [s.box(C-2, y+1, z, C+2, y+1, z, s.st('quartz', d)) for z, d in ((z0-2, S), (z1+2, N))]
    for x, z, q in ((44, 88, 6), (86, 76, 5)): s.cyl(x, z, q, y, y, ('water', {'liquid_depth': 0})); s.cyl(x, z, q, y-1, y-1, 'amethyst_block'); s.set(x, y-1, z, 'sea_lantern'); [s.set(x+r.randint(-3, 3), y+1, z+r.randint(-3, 3), 'waterlily') for _ in range(5)]
    for _ in range(60):
        x, z = r.randint(8, 120), r.randint(8, 112); ys = [q for q in (y+8, y+4, y+3, y, y-1, y-2) if s.get(x, q, z)[0] in ('moss_block', 'grass_block') and s.get(x, q+1, z)[0] in (None, AIR)]
        if ys and abs(x-C) > 8 and all(s.get(x+a, ys[0]+1, z+b)[0] in (None, AIR) and s.get(x+a, ys[0], z+b)[0] in ('moss_block', 'grass_block') for a in (-3, 0, 3) for b in (-3, 0, 3)): s.tree(x, ys[0]+1, z, 'cherry_log', 'cherry_leaves', r.randint(5, 8), 4, r.uniform(-2, 2))
    for q in (y+8, y+4, y+3, y, y-1, y-2): s.scatter(['pink_petals' if False else 'allium', 'mana_cluster', 'short_grass', 'azalea', 'fern'], 260, q+1, ('moss_block', 'grass_block'))
    for x, h, z, n in ((20, y+3, 34, 2), (108, y+4, 40, 2), (18, y-2, 92, 2), (110, y-1, 96, 2)): s.mob('tidal_spirit', x, h+1, z, n) if x in (18, 108) else s.mob('wisp', x, h+1, z, 3)
    s.way(C+8, y+1, 82, 'calcite'); s.arrive(C, y+1, 94, 180); s.mark('down', C, y+1, 102); s.cyl(C, 102, 2, y, y, 'rune_floor'); s.npc('npc_merchant', C-8, y+1, 82, 270); s.meta = dict(safe=0); return s
@site
def threshold():
    s = Site('threshold', 96, 50, 96, 20, 121); y = 20; C = 48; r = s.r; VB = ['void_brick', 'void_brick', 'polished_blackstone_bricks']; isle(s, C, y, 52, 20, 16, ['rune_floor', 'void_brick', 'void_brick'], ['void_brick', 'crying_obsidian', 'obsidian', 'void_brick'], 2); s.cyl(C, 52, 14, y, y, VB); s.cyl(C, 52, 8, y, y, 'rune_floor'); s.cyl(C, 52, 6, y, y, 'void_brick'); s.cyl(C, 52, 2, y, y, 'aether_brick')
    for k in range(12): an = k*math.pi/6; h = 6+(k*5) % 8; x, z = C+17*math.cos(an), 52+17*math.sin(an); s.box(round(x), y+1, round(z), round(x), y+h, round(z), 'aether_brick' if k % 2 else 'void_brick'); s.set(round(x), y+h+1, round(z), 'rune_lamp')
    # the gate of rebirth
    for i in range(64): an = i/64*2*math.pi; [s.set(C+q*math.cos(an), y+11+q*math.sin(an), 32, m) for q, m in ((9, 'aether_brick'), (8.4, 'gold_block' if i % 8 == 0 else 'aether_brick'))]
    s.cyl(C, 32, 6, y, y, VB); s.box(C-3, y+1, 32, C+3, y+2, 32, 'aether_brick'); isle(s, C, y, 30, 9, 9, VB, ['void_brick', 'obsidian'], 5); s.box(C-3, y, 36, C+3, y, 42, 'aether_brick')
    for _ in range(40): x, z, h = r.randint(4, 92), r.randint(4, 92), r.randint(2, 46); (math.hypot(x-C, z-52) > 25 or h > 38) and s.ball(x, h, z, r.uniform(.8, 2.4), r.uniform(.8, 2), r.uniform(.8, 2.4), r.choice(['void_brick', 'crying_obsidian', 'amethyst_block', 'aether_brick'])); 
    s.arrive(C, y+1, 56, 180); s.mark('guide', C, y+1, 48, yaw=0); s.mark('gate', C, y+3, 33); s.meta = dict(safe=0); return s
# ---- dungeons: everything below g is buried; a small building above g leads down ----------------------------------------
class Dungeon:
    """Room-and-corridor layout with solid walls."""
    def __init__(d, name, X, Y, Z, g, seed, wall, floor, lamp='rune_lamp'):
        d.s = Site(name, X, Y, Z, g, seed); d.w, d.f, d.l = wall, floor, lamp; d.open = []
    def room(d, x0, y, z0, x1, z1, h=6, floor=None, wall=None):
        s = d.s; s.box(x0-2, y-2, z0-2, x1+2, y+h+2, z1+2, wall or d.w); d.open.append((x0, y, z0, x1, h, z1, floor or d.f)); return d
    def corridor(d, a, b, y, w=1, h=3):
        s = d.s; (ax, az), (bx, bz) = a, b; pts = [(ax, az, bx, az), (bx, az, bx, bz)]
        for x0, z0, x1, z1 in pts: x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1)); s.box(x0-w-1, y-1, z0-w-1, x1+w+1, y+h+1, z1+w+1, d.w); d.open.append((x0-w, y, z0-w, x1+w, h, z1+w, d.f))
    def carve(d):
        s = d.s
        for x0, y, z0, x1, h, z1, f in d.open: s.box(x0, y+1, z0, x1, y+h, z1, AIR)
        for x0, y, z0, x1, h, z1, f in d.open: s.box(x0, y, z0, x1, y, z1, f)
    def stairs(d, x, z, top, bot, kind='stone_brick', core='stone_bricks', walls=True, light='sea_lantern'):
        """Square spiral, two wide, landings in the corners: 3 down per side. top-bot must be 15, 24 or 27 so the foot faces north clear of the flight above."""
        s = d.s; assert (top-bot) in (15, 24, 27), top-bot; I = lambda a: (s.set(x+a[0], a[1], z+a[2], a[3]))
        if walls: s.box(x-4, bot-1, z-4, x+4, top-1, z+4, d.w)
        for a in range(-3, 4):
            for b in range(-3, 4): (abs(a) > 1 or abs(b) > 1) and s.box(x+a, bot+1, z+b, x+a, top+(0 if walls else 3), z+b, AIR)
        s.box(x-1, bot, z-1, x+1, top, z+1, core); s.box(x-3, bot, z-3, x+3, bot, z+3, core); y = top; side = 0
        # corners in walking order: SE -> NE -> NW -> SW; flights: north, west, south, east
        COR = [(2, 2), (2, -3), (-3, -3), (-3, 2)]
        def land(i, y): cx, cz = COR[i % 4]; s.box(x+cx, y, z+cz, x+cx+1, y, z+cz+1, core)
        s.box(x-3, top, z+2, x+3, top, z+3, core); s.box(x-3, top, z-1, x-2, top, z+1, core); s.box(x-3, top, z-3, x-2, top, z-2, core)
        while y > bot:
            i = side % 4
            for k in range(3):
                yy = y-k; o = 1-k if i < 2 else k-1
                for w in (2, 3): q = w if i in (0, 3) else -w; a, b = (q, o) if i in (0, 2) else (o, q); s.set(x+a, yy, z+b, s.st(kind, (S, E, N, W)[i])); s.set(x+a, yy-1, z+b, core) if yy-1 >= bot else None
            s.set(x+(1, 0, -1, 0)[i], y, z+(0, -1, 0, 1)[i], light); y -= 3; side += 1; land(side, y)
def re_stair(d, x, z, top, bot, kind='stone_brick', core='stone_bricks', light='sea_lantern'): d.stairs(x, z, top, bot, kind, core, False, light)
@site
def goblin_den():
    d = Dungeon('goblin_den', 80, 31, 80, 21, 131, ['stone', 'cobblestone', 'dirt', 'andesite'], ['coarse_dirt', 'gravel', 'packed_mud', 'cobblestone'], ('lantern', {'hanging': False})); s = d.s; r = s.r; y = 6
    s.ball(40, 9.5, 40, 38, 11, 38, d.w); d.stairs(40, 68, 21, y, 'stone_brick', 'cobblestone'); d.room(34, y, 48, 46, 60, 6); d.corridor((40, 60), (40, 66), y); d.corridor((34, 54), (22, 54), y); d.corridor((46, 54), (58, 54), y); d.room(12, y, 46, 24, 58, 6); d.room(56, y, 46, 68, 58, 6); d.corridor((40, 48), (40, 38), y, 2, 5); d.carve(); s.ball(40, y+3, 24, 17, 9, 14, AIR); [s.set(x, y, z, r.choice(d.f)) for x in range(24, 57) for z in range(10, 39) if s.get(x, y+1, z)[0] == AIR]; [s.box(x, 1, z, x, y-1, z, 'stone') for x in range(24, 57) for z in range(10, 39)]
    s.box(33, y+1, 11, 47, y+1, 15, 'spruce_planks'); s.box(38, y+2, 11, 42, y+5, 12, ('dark_oak_log', {'pillar_axis': 'y'})); s.box(39, y+2, 12, 41, y+4, 13, 'red_wool'); [s.set(x, y+6, 12, ('skeleton_skull', {'facing_direction': 1})) for x in (38, 42)]; s.boss('goblin_king', 40, y+2, 24, 15); [s.box(x, y+1, z, x, y+3, z, 'spruce_fence') or s.set(x, y+4, z, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})) for x, z in ((27, 20), (53, 20), (30, 32), (50, 32))]
    s.mob('goblin_scout', 40, y+1, 55, 3); s.mob('goblin_archer', 37, y+1, 51, 1); s.mob('goblin_spear', 18, y+1, 52, 3); s.mob('goblin_shaman', 16, y+1, 48, 1); s.mob('hobgoblin', 62, y+1, 52, 2); s.mob('goblin_archer', 66, y+1, 50, 2); s.mob('goblin_champion', 40, y+1, 40, 1); s.chest(13, y+1, 47, E, 1); s.chest(67, y+1, 47, W, 1); s.chest(36, y+2, 12, S, 2)
    for x, z in ((14, 56), (60, 57), (36, 58), (44, 50)): s.set(x, y+1, z, ('barrel', {'facing_direction': 1, 'open_bit': False})); s.set(x, y+2, z, ('lantern', {'hanging': False}))
    for x, z in ((15, 50), (65, 56)): s.box(x, y+1, z, x+1, y+1, z, 'red_carpet' if False else ('hay_block', {'pillar_axis': 'x', 'deprecated': 0}))
    s.set(37, y+1, 48, 'web'); mound(s, 40, 68, 21, ['stone', 'cobblestone', 'mossy_cobblestone'], 'spruce_log'); re_stair(d, 40, 68, 21, y, 'stone_brick', 'cobblestone', 'glowstone'); return done(s, 40, 74, 1)
def mound(s, cx, cz, g, bs, log, r=7):
    """Rock mouth over a stair shaft, open to the south."""
    s.ball(cx, g, cz, r, 6.4, r, bs); s.box(cx-r, 0 if False else g-3, cz-r, cx-r, g-3, cz-r, None); s.box(cx-3, g+1, cz-3, cx+3, g+3, cz+r+1, AIR); [s.box(cx+q, g+1, cz+r-2, cx+q, g+3, cz+r-2, (log, {'pillar_axis': 'y'})) for q in (-3, 3)]; s.box(cx-3, g+4, cz+r-2, cx+3, g+4, cz+r-2, (log, {'pillar_axis': 'x'})); [s.set(cx+q, g+3, cz+r-1, ('lantern', {'hanging': True})) for q in (-2, 2)]; [s.set(cx+q, g+4, cz+r-1, (log, {'pillar_axis': 'x'})) for q in (-2, 2)]
    s.box(cx-3, g, cz+4, cx+3, g, cz+r+1, 'gravel'); 
def done(s, ax, az, tier, top=('grass_block', 'grass_block', 'coarse_dirt', 'gravel'), R=15):
    """Blend the entrance into the terrain: level pad, filled slope below, cleared slope above. Only touches unset cells."""
    cz = az-6; g = s.g; void = s.a < 0; r = random.Random(3)
    for x in range(s.X):
        for z in range(s.Z):
            d = math.hypot(x-ax, z-cz)+r.random()*.7
            if d > R: continue
            k = max(0, int(d-9)); h = g-k
            for y in range(max(0, h-7), h+1):
                if void[x, y, z]: s.a[x, y, z] = s.pid(r.choice(top) if y == h else 'dirt')
            for y in range(g+1+int(k*1.6), s.Y):
                if void[x, y, z]: s.a[x, y, z] = s.pid(AIR)
    s.arrive(ax, g+1, az, 180); s.meta = dict(dungeon=1, tier=tier, ent=[max(0, ax-14), max(0, cz-14), min(s.X-1, ax+14), min(s.Z-1, cz+14)]); return s
@site
def crypt():
    WL = ['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'tuff_bricks', 'stone_bricks']; d = Dungeon('crypt', 80, 47, 96, 29, 141, WL, ['polished_andesite', 'stone_bricks', 'tuff_bricks'], ('soul_lantern', {'hanging': False})); s = d.s; y = 5
    d.stairs(40, 84, 29, y); d.room(30, y, 62, 50, 74, 6); d.corridor((40, 74), (40, 82), y); d.corridor((30, 68), (18, 68), y); d.corridor((50, 68), (62, 68), y); d.room(6, y, 58, 18, 78, 5); d.room(62, y, 58, 74, 78, 5); d.corridor((40, 62), (40, 48), y, 2, 4); d.corridor((12, 58), (12, 40), y); d.corridor((68, 58), (68, 40), y); d.room(6, y, 26, 16, 42, 5); d.room(64, y, 26, 74, 42, 5); d.room(22, y, 6, 58, 48, 14, ['polished_deepslate', 'deepslate_tiles']); d.carve()
    for z in range(12, 46, 8): [s.box(40+q-1, y+1, z-1, 40+q+1, y+14, z+1, 'polished_deepslate') or s.set(40+q+(2 if q < 0 else -2), y+6, z, ('soul_lantern', {'hanging': False})) or s.set(40+q+(2 if q < 0 else -2), y+5, z, 'deepslate_tile_wall') for q in (-13, 13)]; s.hang(40, y+14, z, 5, 'soul_lantern')
    s.box(33, y+1, 7, 47, y+2, 11, 'polished_blackstone_bricks'); s.box(33, y+1, 12, 47, y+1, 12, s.st('polished_blackstone_brick', N)); s.box(33, y+2, 11, 47, y+2, 11, s.st('polished_blackstone_brick', N)); s.box(38, y+3, 7, 42, y+9, 7, 'purple_wool'); s.box(39, y+3, 8, 41, y+5, 8, ('bone_block', {'pillar_axis': 'y', 'deprecated': 0})); s.boss('elder_lich', 40, y+2, 26, 17)
    for x in (8, 12, 16, 64, 68, 72):
        for z in range(60, 78, 5): s.box(x, y+1, z, x, y+1, z+2, s.slab('stone_brick')); s.set(x, y+1, z-1, 'chiseled_stone_bricks')
    for x, z in ((8, 28), (72, 28)): [s.box(x-2+i, y+1, z-1, x-2+i, y+3, z-1, 'bookshelf') for i in range(5)]
    s.mob('skeleton_soldier', 40, y+1, 68, 3); s.mob('ghoul', 14, y+1, 68, 3); s.mob('skeleton_soldier', 66, y+1, 66, 3); s.mob('wraith', 11, y+1, 34, 2); s.mob('skeleton_knight', 69, y+1, 34, 2); s.mob('skeleton_knight', 40, y+1, 52, 1); s.mob('mimic', 7, y+1, 40, 1); s.chest(15, y+1, 27, S, 2); s.chest(73, y+1, 41, N, 2); s.chest(46, y+3, 8, S, 3)
    g = 29; s.box(31, g, 75, 49, g, 93, 'tuff_bricks'); s.walls(32, g+1, 76, 48, g+7, 92, WL); s.gable(32, 76, 48, 92, g+8, 'deepslate_tile', 'tuff_bricks', 'z', 1, 'tuff_bricks'); s.box(33, g+1, 77, 47, g+7, 91, AIR); re_stair(d, 40, 84, g, y); s.box(38, g+1, 92, 42, g+5, 92, AIR); [s.box(x, g+1, z, x, g+6, z, 'light_blue_stained_glass_pane') for x in (32, 48) for z in (80, 84, 88)]; [s.set(x, g+1, z, ('candle', {'candles': 3, 'lit': True})) for x in (34, 46) for z in (78, 90)]; return done(s, 40, 93, 3)
@site
def arcane_vault():
    d = Dungeon('arcane_vault', 88, 45, 88, 29, 151, ['chiseled_sandstone', 'cut_sandstone', 'smooth_sandstone', 'cut_sandstone', 'cut_sandstone', 'smooth_sandstone'], ['smooth_sandstone', 'cut_sandstone'], 'rune_lamp'); s = d.s; y = 5
    d.stairs(44, 76, 29, y, 'sandstone', 'cut_sandstone'); d.corridor((44, 74), (44, 62), y); d.room(34, y, 50, 54, 62, 7); d.corridor((34, 56), (20, 56), y); d.corridor((54, 56), (68, 56), y); d.room(8, y, 48, 20, 64, 7); d.room(68, y, 48, 80, 64, 7); d.corridor((14, 48), (14, 26), y); d.corridor((74, 48), (74, 26), y); d.room(8, y, 14, 20, 26, 7); d.room(68, y, 14, 80, 26, 7); d.corridor((44, 50), (44, 40), y, 3, 6); d.room(26, y, 6, 62, 40, 16, ['cut_sandstone', 'smooth_sandstone', 'rune_floor']); d.carve()
    for x in range(30, 60, 9): [s.box(x, y+1, z, x+1, y+16, z+1, 'weathered_cut_copper') or s.set(x, y+6, z+(2 if z < 20 else -1), 'rune_lamp') for z in (9, 36)]
    s.cyl(44, 22, 10, y, y, 'rune_floor', hollow=2); s.cyl(44, 22, 4, y, y, 'cut_copper'); s.boss('ancient_colossus', 44, y+2, 22, 17); s.box(40, y+1, 6, 48, y+9, 6, 'oxidized_cut_copper'); s.box(43, y+2, 6, 45, y+7, 6, 'rune_lamp')
    for x in (10, 18, 70, 78): [s.box(x, y+1, z, x, y+4, z, 'bookshelf') for z in (16, 20, 24)]
    s.mob('sentinel', 44, y+1, 56, 2); s.mob('rune_golem', 14, y+1, 56, 1); s.mob('gazer', 74, y+1, 56, 2); s.mob('sentinel', 14, y+1, 20, 2); s.mob('rune_golem', 74, y+1, 20, 1); s.chest(12, y+1, 15, S, 3); s.chest(76, y+1, 15, S, 3); s.chest(31, y+1, 7, S, 3); s.mob('mimic', 53, y+1, 8, 1); s.scatter(['mana_cluster'], 40, y+1, ('smooth_sandstone', 'cut_sandstone', 'rune_floor'))
    g = 29; [s.box(34+i, g+1+i*2, 66+i, 54-i, g+2+i*2, 86-i, ['cut_sandstone', 'smooth_sandstone', 'chiseled_sandstone']) for i in range(6)]; s.box(33, g, 65, 55, g, 87, 'cut_sandstone'); s.box(40, g+1, 72, 48, g+5, 80, AIR); s.box(42, g+1, 80, 46, g+4, 87, AIR); re_stair(d, 44, 76, g, y, 'sandstone', 'cut_sandstone'); [s.box(x, g+1, 86, x, g+7, 86, 'weathered_cut_copper') for x in (40, 48)]; [s.set(x, g+8, 86, 'rune_lamp') for x in (40, 48)]; return done(s, 44, 87, 3, ('sandstone', 'gravel', 'coarse_dirt', 'cut_sandstone'))
@site
def slime_hollow():
    d = Dungeon('slime_hollow', 72, 31, 80, 21, 161, ['moss_block', 'mud', 'clay', 'stone'], ['moss_block', 'mud', 'clay'], 'shroomlight'); s = d.s; y = 6; r = s.r
    s.ball(36, 9.5, 40, 35, 11, 38, d.w); d.stairs(36, 68, 21, y, 'mossy_cobblestone', 'mossy_cobblestone'); d.corridor((36, 66), (36, 56), y); d.carve()
    for cx, cz, q, h in ((36, 50, 10, 6), (18, 48, 10, 6), (54, 48, 10, 6), (36, 24, 18, 9)): s.ball(cx, y+3, cz, q, h, q, AIR)
    for x in range(72):
        for z in range(80):
            if s.get(x, y+1, z)[0] == AIR and s.get(x, y, z)[0] != 'mossy_cobblestone': s.box(x, y-2, z, x, y, z, 'mud'); s.set(x, y, z, r.choice(['moss_block', 'mud', 'slime' if r.random() < .3 else 'moss_block', 'clay']))
    for cx, cz, q in ((20, 47, 3), (54, 50, 3), (26, 20, 4), (47, 30, 3)): s.cyl(cx, cz, q, y, y, ('water', {'liquid_depth': 0})); s.set(cx, y-1, cz, 'verdant_froglight'); s.cyl(cx, cz, q, y-1, y-1, 'clay'); s.set(cx, y-1, cz, 'verdant_froglight')
    s.boss('slime_sovereign', 36, y+2, 24, 15); [s.box(x, y+1, z, x, y+h, z, 'mushroom_stem') or s.cyl(x, z, 2, y+h+1, y+h+1, 'shroomlight' if i % 2 else 'red_mushroom_block') for i, (x, z, h) in enumerate(((24, 30, 4), (48, 17, 5), (44, 34, 3), (27, 13, 4), (15, 50, 3), (58, 44, 3)))]
    s.mob('slime', 36, y+1, 50, 4); s.mob('slime', 18, y+1, 46, 3); s.mob('slime', 54, y+1, 46, 3); s.mob('basilisk', 36, y+1, 40, 1); s.chest(13, y+1, 48, E, 2); s.chest(59, y+1, 48, W, 2); s.chest(36, y+1, 8, S, 2); s.scatter(['moss_carpet', 'fern', 'azalea', 'mana_cluster', 'red_mushroom'], 200, y+1, ('moss_block',)); mound(s, 36, 68, 21, ['moss_block', 'mossy_cobblestone', 'mud'], 'mangrove_log'); re_stair(d, 36, 68, 21, y, 'mossy_cobblestone', 'mossy_cobblestone', 'verdant_froglight'); return done(s, 36, 74, 2)
@site
def infernal_pit():
    d = Dungeon('infernal_pit', 88, 47, 96, 29, 171, ['polished_blackstone_bricks', 'blackstone', 'nether_brick', 'cracked_polished_blackstone_bricks'], ['polished_blackstone', 'nether_brick', 'magma'], 'shroomlight'); s = d.s; y = 5
    d.stairs(44, 84, 29, y, 'polished_blackstone_brick', 'polished_blackstone_bricks'); d.corridor((44, 82), (44, 74), y); d.room(32, y, 60, 56, 74, 8); d.corridor((32, 67), (18, 67), y); d.corridor((56, 67), (70, 67), y); d.room(6, y, 56, 18, 78, 7); d.room(70, y, 56, 82, 78, 7); d.corridor((44, 60), (44, 50), y, 2, 5); d.room(20, y, 6, 68, 50, 20, ['polished_blackstone', 'polished_blackstone', 'nether_brick']); d.carve()
    s.box(21, y, 7, 27, y, 49, ('lava', {'liquid_depth': 0})); s.box(61, y, 7, 67, y, 49, ('lava', {'liquid_depth': 0})); s.box(20, y-1, 6, 68, y-1, 50, 'blackstone')
    for z in range(12, 50, 9): [s.box(44+q-1, y+1, z-1, 44+q+1, y+20, z+1, 'polished_basalt') or s.set(44+q+(2 if q < 0 else -2), y+7, z, 'shroomlight') for q in (-14, 14)]; s.hang(44, y+20, z, 8)
    s.box(37, y+1, 7, 51, y+3, 11, 'polished_blackstone_bricks'); [s.box(37, y+3-i, 12+i, 51, y+3-i, 12+i, s.st('polished_blackstone_brick', N)) for i in range(3)]; s.box(42, y+4, 7, 46, y+13, 7, 'red_nether_brick'); s.box(43, y+4, 8, 45, y+5, 8, 'gilded_blackstone'); [s.line((44+q*4, y+13, 7), (44+q*8, y+18, 7), ('bone_block', {'pillar_axis': 'y', 'deprecated': 0}), .8) for q in (-1, 1)]; s.boss('demon_lord', 44, y+2, 30, 19)
    s.mob('imp', 44, y+3, 67, 4); s.mob('hell_knight', 12, y+1, 66, 2); s.mob('imp', 76, y+3, 66, 3); s.mob('hell_knight', 76, y+1, 72, 1); s.mob('hell_knight', 44, y+1, 55, 1); s.chest(7, y+1, 57, E, 3); s.chest(81, y+1, 57, W, 3); s.chest(39, y+4, 8, S, 4)
    g = 29; [s.line((44+13*math.cos(a), g-1, 84+11*math.sin(a)), (44+7*math.cos(a), g+13, 84+6*math.sin(a)), ['blackstone', 'basalt', 'obsidian'], 1.1) for a in [k*.628 for k in range(10)] if not (1. < a < 2.1)]; s.cyl(44, 84, 9, g, g, ['blackstone', 'polished_blackstone', 'gilded_blackstone']); re_stair(d, 44, 84, g, y, 'polished_blackstone_brick', 'polished_blackstone_bricks', 'shroomlight'); [s.set(44+a, g+1, 84+b, ('soul_campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})) for a, b in ((-7, 0), (7, 0), (0, -7))]; return done(s, 44, 93, 4, ('blackstone', 'soul_soil', 'gravel', 'basalt'))
@site
def cinder_maw():
    d = Dungeon('cinder_maw', 96, 56, 96, 32, 181, ['basalt', 'smooth_basalt', 'blackstone', 'tuff'], ['basalt', 'magma', 'blackstone'], 'shroomlight'); s = d.s; y = 5; r = s.r
    s.ball(48, 13, 43, 46, 17.6, 42, d.w); d.stairs(48, 86, 32, y, 'polished_blackstone', 'blackstone'); d.corridor((48, 84), (48, 74), y, 2, 5); d.carve(); s.ball(48, y+3, 40, 35, 17, 32, AIR); [s.box(x, y-3, z, x, y, z, r.choice(d.w)) for x in range(96) for z in range(96) if s.get(x, y+1, z)[0] == AIR]
    for cx, cz, q in ((22, 34, 6), (74, 34, 6), (30, 58, 4), (66, 58, 4)): s.cyl(cx, cz, q, y, y, ('lava', {'liquid_depth': 0})); s.cyl(cx, cz, q+1, y-1, y-1, 'blackstone')
    for _ in range(300): a, b = r.gauss(0, 5), r.gauss(0, 4); s.set(48+a, y+1+max(0, int(3-math.hypot(a, b)*.6)*r.random()), 20+b, r.choice(['gold_block', 'raw_gold_block', 'gold_block', 'raw_iron_block'])); 
    s.boss('crimson_dragon', 48, y+2, 42, 24); [s.line((x, y, z), (x+(48-x)*.15, y+9, z+(40-z)*.15), ('bone_block', {'pillar_axis': 'y', 'deprecated': 0}), .9) for x, z in ((32, 24), (32, 32), (64, 24), (64, 32))]; s.mob('earth_drake', 48, y+1, 70, 1); s.mob('wyvern', 40, y+4, 60, 1); s.chest(48, y+1, 13, S, 4); s.chest(42, y+1, 14, S, 4)
    mound(s, 48, 86, 32, ['basalt', 'blackstone', 'magma', 'smooth_basalt'], 'crimson_stem'); re_stair(d, 48, 86, 32, y, 'polished_blackstone', 'blackstone', 'shroomlight'); return done(s, 48, 93, 4, ('basalt', 'gravel', 'blackstone', 'tuff'))
@site
def void_scar():
    d = Dungeon('void_scar', 88, 50, 88, 29, 191, ['void_brick', 'deepslate', 'sculk', 'obsidian'], ['void_brick', 'sculk', 'void_brick'], 'rune_lamp'); s = d.s; y = 5
    d.stairs(44, 78, 29, y, 'deepslate_tile', 'void_brick'); d.corridor((44, 76), (44, 66), y, 2, 5); d.room(32, y, 54, 56, 66, 8); d.corridor((44, 54), (44, 46), y, 3, 6); d.room(18, y, 6, 70, 46, 18, ['void_brick', 'crying_obsidian', 'void_brick', 'sculk']); d.carve(); s.cyl(44, 26, 18, y, y, 'rune_floor', hollow=1); s.cyl(44, 26, 9, y, y, 'rune_floor', hollow=1); s.boss('void_eye', 44, y+2, 26, 20)
    for k in range(10): an = k*.628; s.line((44+19*math.cos(an), y, 26+17*math.sin(an)), (44+15*math.cos(an+.3), y+13, 26+13*math.sin(an+.3)), ['void_brick', 'obsidian', 'crying_obsidian'], 1); s.set(44+15*math.cos(an+.3), y+15, 26+13*math.sin(an+.3), 'rune_lamp')
    s.mob('gazer', 44, y+3, 60, 3); s.mob('wraith', 36, y+1, 58, 2); s.chest(20, y+1, 8, S, 4); s.chest(68, y+1, 8, S, 4); s.chest(33, y+1, 55, S, 3); g = 29; s.cyl(44, 78, 9, g, g, ['void_brick', 'obsidian', 'sculk']); re_stair(d, 44, 78, g, y, 'deepslate_tile', 'void_brick'); [s.line((44+q*8, g, 78), (44+q*3, g+14, 78), ['obsidian', 'crying_obsidian', 'void_brick'], 1.3) for q in (-1, 1)]; [s.ball(44+a, g+b, 78+c, 1.3, 1.1, 1.3, 'crying_obsidian') for a, b, c in ((-6, 15, 3), (5, 17, -4), (0, 16, 5), (8, 11, 2))]; return done(s, 44, 86, 4, ('void_brick', 'obsidian', 'sculk', 'coarse_dirt'))
@site
def bandit_camp():
    M, g = 7, 6; s = Site('bandit_camp', 56, 22, 56, g, 201); s.land(['coarse_dirt', 'grass_block', 'grass_path', 'podzol'], 'dirt', M, 15); y = g; C = 28; r = s.r
    for i in range(90): an = i*2*math.pi/90; x, z = C+19.5*math.cos(an), C+19.5*math.sin(an); (abs(x-C) > 3 or z < C) and s.box(round(x), y+1, round(z), round(x), y+3+i % 2, round(z), ('spruce_log', {'pillar_axis': 'y'}))
    for x, z, c in ((17, 22, 'red_wool'), (17, 34, 'brown_wool'), (39, 34, 'gray_wool')): [s.box(x-3+i, y+1+i, z-3, x-3+i, y+1+i, z+3, c) or s.box(x+3-i, y+1+i, z-3, x+3-i, y+1+i, z+3, c) for i in range(4)]; s.set(x, y+1, z, ('hay_block', {'pillar_axis': 'x', 'deprecated': 0}))
    for x in (36, 42): [s.box(x, y+1, z, x, y+8, z, ('spruce_log', {'pillar_axis': 'y'})) for z in (15, 21)]
    s.box(35, y+8, 14, 43, y+8, 22, 'spruce_planks'); s.walls(35, y+9, 14, 43, y+9, 22, 'spruce_fence'); [s.set(37, y+1+i, 21, ('ladder', {'facing_direction': 3})) or s.set(37, y+1+i, 20, 'spruce_planks') for i in range(8)]; s.set(37, y+8, 21, AIR); s.set(39, y+9, 18, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'}))
    s.cyl(C, C, 1.4, y+1, y+1, 'cobblestone'); s.set(C, y+1, C, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})); s.mob('bandit', C+3, y+1, C, 3); s.mob('bandit', 20, y+1, 28, 2); s.mob('bandit_captain', C, y+1, 18, 1); s.chest(C-2, y+1, 13, S, 1); s.chest(39, y+1, 17, S, 2); s.box(C+1, y+1, 13, C+2, y+2, 13, ('barrel', {'facing_direction': 1, 'open_bit': False})); s.arrive(C, y+1, 46, 180); s.meta = dict(tier=1, camp=1); return s
@site
def goblin_camp():
    M, g = 6, 6; s = Site('goblin_camp', 48, 20, 48, g, 211); s.land(['coarse_dirt', 'grass_block', 'podzol', 'packed_mud'], 'dirt', M, 13); y = g; C = 24
    for x, z in ((14, 16), (33, 15), (14, 33)): s.cyl(x, z, 4, y+1, y+2, 'packed_mud'); s.cyl(x, z, 3, y+1, y+2, AIR); s.cone(x, z, 5, y+3, 5, ('hay_block', {'pillar_axis': 'y', 'deprecated': 0}), ('skeleton_skull', {'facing_direction': 1})); [s.box(round(x+(C-x)/12*q), y+1, round(z+(C-z)/12*q), round(x+(C-x)/12*q), y+2, round(z+(C-z)/12*q), AIR) or s.box(round(x+(C-x)/12*q)+1, y+1, round(z+(C-z)/12*q), round(x+(C-x)/12*q)+1, y+2, round(z+(C-z)/12*q), AIR) for q in (3, 3.6, 4, 4.6, 5)]
    s.set(C, y+1, C, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})); [s.box(C+a, y+1, C+b, C+a, y+3, C+b, 'spruce_fence') or s.set(C+a, y+4, C+b, ('skeleton_skull', {'facing_direction': 1})) for a, b in ((-6, 6), (6, 6), (8, -2), (-9, 0))]; s.mob('goblin_scout', C+3, y+1, C+2, 3); s.mob('goblin_archer', 32, y+1, 20, 1); s.mob('goblin_spear', 17, y+1, 29, 2); s.mob('goblin_shaman', C, y+1, 16, 1); s.chest(33, y+1, 14, S, 1); s.arrive(C, y+1, 39, 180); s.meta = dict(tier=1, camp=1); return s
@site
def wayshrine():
    M, g = 5, 6; s = Site('wayshrine', 30, 20, 30, g, 221); s.land(['grass_block', 'grass_block', 'mossy_cobblestone'], 'dirt', M, 13); y = g; C = 15; s.cyl(C, C, 7, y, y, ['stone_bricks', 'mossy_stone_bricks', 'polished_andesite']); s.cyl(C, C, 4, y, y, 'chiseled_stone_bricks', hollow=1)
    for k in range(6): an = k*1.047; h = (6, 4, 6, 2, 6, 5)[k]; x, z = round(C+6*math.cos(an)), round(C+6*math.sin(an)); s.box(x, y+1, z, x, y+h, z, 'stone_brick_wall'); h == 6 and s.set(x, y+7, z, ('lantern', {'hanging': False}))
    s.way(C, y+1, C, 'chiseled_stone_bricks'); s.scatter(FL, 90, y+1); s.arrive(C, y+1, C+4, 180); s.meta = dict(small=1); return s
@site
def ruined_tower():
    M, g = 6, 6; s = Site('ruined_tower', 34, 34, 34, g, 231); s.land(['grass_block', 'coarse_dirt', 'mossy_cobblestone', 'grass_block'], 'dirt', M, 27); y = g; C = 17; W_ = ['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone']; s.cyl(C, C, 6, y, y+19, W_); s.cyl(C, C, 4.9, y+1, y+19, AIR)
    for x in range(34):
        for z in range(34):
            if math.hypot(x-C, z-C) <= 6.4: s.box(x, y+12+int(4*math.sin(x*.7)+3*math.cos(z*.9)), z, x, y+20, z, AIR)
    s.box(C-1, y+1, C+5, C+1, y+3, C+7, AIR); s.cyl(C, C, 4.9, y+10, y+10, 'spruce_planks'); s.box(C, y+1, C-6, C, y+12, C-6, 'cobblestone'); [s.set(C, y+1+i, C-5, ('ladder', {'facing_direction': 3})) for i in range(10)]; [s.set(C, y+11+k, C-5, AIR) for k in range(3)]; s.chest(C-2, y+11, C+2, S, 2); s.mob('skeleton_soldier', C, y+1, C, 2); s.mob('dire_wolf', C+8, y+1, C+8, 2); s.arrive(C, y+1, C+10, 180); s.scatter(FL, 60, y+1); s.meta = dict(tier=2, small=1); return s
def gate(name, seed, st, core, lit, top, h=9):
    M, g = 5, 6; s = Site(name, 34, 28, 34, g, seed); s.land(top, 'dirt', M, 21); y = g; C = 17; s.cyl(C, C, 9, y, y, st); s.cyl(C, C, 5, y, y, 'rune_floor'); s.cyl(C, C, 3.4, y, y, core); s.cyl(C, C, 1.5, y, y, 'rune_floor'); return s, y, C
@site
def skywell():
    s, y, C = gate('skywell', 241, ['quartz_bricks', 'calcite', 'polished_diorite'], 'aether_brick', 'rune_lamp', ['grass_block', 'grass_block', 'calcite']); [s.box(round(C+8*math.cos(k*.785)), y+1, round(C+8*math.sin(k*.785)), round(C+8*math.cos(k*.785)), y+7+k % 3*3, round(C+8*math.sin(k*.785)), 'quartz_pillar') or s.set(round(C+8*math.cos(k*.785)), y+8+k % 3*3, round(C+8*math.sin(k*.785)), 'rune_lamp') for k in range(8)]; s.mark('gate', C, y+1, C, to='aetherreach'); s.arrive(C, y+1, C+7, 180); s.scatter(FL, 70, y+1); s.meta = dict(small=1); return s
@site
def deepgate():
    s, y, C = gate('deepgate', 251, ['deepslate_tiles', 'cobbled_deepslate', 'polished_deepslate'], 'void_brick', 'rune_lamp', ['podzol', 'coarse_dirt', 'grass_block', 'gravel']); [s.line((C+q*8, y, C-4), (C+q*5, y+10, C-3), ['deepslate_tiles', 'polished_deepslate'], 1.2) for q in (-1, 1)]; s.box(C-5, y+10, C-4, C+5, y+11, C-2, 'deepslate_tiles'); s.set(C, y+9, C-3, ('soul_lantern', {'hanging': True})); [s.box(round(C+8*math.cos(a)), y+1, round(C+8*math.sin(a)), round(C+8*math.cos(a)), y+3, round(C+8*math.sin(a)), 'deepslate_tile_wall') or s.set(round(C+8*math.cos(a)), y+4, round(C+8*math.sin(a)), ('soul_lantern', {'hanging': False})) for a in (.4, 1.2, 1.94, 2.74)]; s.mark('gate', C, y+1, C, to='umbraholt'); s.arrive(C, y+1, C+7, 180); s.meta = dict(small=1); return s
@site
def spirit_gate():
    s, y, C = gate('spirit_gate', 261, ['calcite', 'moss_block', 'polished_diorite'], 'amethyst_block', 'rune_lamp', ['moss_block', 'grass_block', 'grass_block']); torii(s, C, y+1, C-5, 5, 9); torii(s, C, y+1, C+8, 4, 7); [s.lamp(C+q, y+1, C+z, 'crimson_fence', 2, 'shroomlight') for q in (-6, 6) for z in (0, 5)]; s.tree(6, y+1, 10, 'cherry_log', 'cherry_leaves', 6, 4); s.tree(28, y+1, 22, 'cherry_log', 'cherry_leaves', 6, 4); s.mark('gate', C, y+1, C, to='eidra'); s.arrive(C, y+1, C+10, 180); s.scatter(['allium', 'mana_cluster', 'short_grass'], 60, y+1, ('moss_block', 'grass_block')); s.meta = dict(small=1); return s

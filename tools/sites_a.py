"""Settlements: human capital, elven, dwarven, beastkin, demon, dragon."""
from arch import *
SITES = {}
def site(f): SITES[f.__name__] = f; return f
FL = ['poppy', 'cornflower', 'dandelion', 'oxeye_daisy', 'short_grass', 'short_grass', 'short_grass', 'allium']
def furnish(s, x0, y, z0, x1, z1, kind='home', wood='oak'):
    r = s.r; s.set(x0, y, z0, 'bookshelf'); s.set(x0, y+1, z0, 'bookshelf')
    if kind == 'home': s.set(x1, y, z1, ('bed', {'direction': 2, 'head_piece_bit': False, 'occupied_bit': False})); s.set(x1, y, z1-1, ('bed', {'direction': 2, 'head_piece_bit': True, 'occupied_bit': False})); s.set(x1, y, z0, 'crafting_table'); s.set(x0, y, z1, ('barrel', {'facing_direction': 1, 'open_bit': False}))
    if kind == 'shop': s.box(x0+1, y, (z0+z1)//2, x1-1, y, (z0+z1)//2, s.slab(wood, True)); s.set(x1, y, z0, ('barrel', {'facing_direction': 1, 'open_bit': False})); s.set(x1, y+1, z0, ('barrel', {'facing_direction': 1, 'open_bit': False}))
def house(s, x0, z0, w, d, y, door=S, h=4, base='stone_bricks', wall='white_terracotta', frame='dark_oak_log', roof='dark_oak', plank='spruce_planks', glass='glass_pane', ax=None, kind='home', floors=1, chimney=True, npc=None):
    """Timber-framed house. x0,z0 = outer corner; door side = compass."""
    x1, z1 = x0+w-1, z0+d-1; H = h*floors; s.box(x0, y, z0, x1, y, z1, base); s.walls(x0, y+1, z0, x1, y+1, z1, base); s.box(x0+1, y+1, z0+1, x1-1, y+H+1, z1-1, AIR); s.box(x0+1, y, z0+1, x1-1, y, z1-1, plank)
    s.walls(x0, y+2, z0, x1, y+H, z1, wall)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): s.box(x, y+1, z, x, y+H, z, s.log(frame))
    for f in range(floors):
        yy = y+h*(f+1); s.box(x0, yy, z0, x1, yy, z0, s.log(frame, 'x')); s.box(x0, yy, z1, x1, yy, z1, s.log(frame, 'x')); s.box(x0, yy, z0, x0, yy, z1, s.log(frame, 'z')); s.box(x1, yy, z0, x1, yy, z1, s.log(frame, 'z'))
        if f < floors-1: s.box(x0+1, yy, z0+1, x1-1, yy, z1-1, plank); [s.set(x0+1, y+1+i, z0+2, ('ladder', {'facing_direction': 5})) for i in range(h)]
        for x in range(x0+2, x1-1, 3):
            for z in (z0, z1): s.box(x, y+f*h+2, z, x, y+f*h+3-(h < 4), z, glass)
        for z in range(z0+2, z1-1, 3):
            for x in (x0, x1): s.box(x, y+f*h+2, z, x, y+f*h+3-(h < 4), z, glass)
    ax = ax or ('x' if w >= d else 'z'); top = s.gable(x0, z0, x1, z1, y+H+1, roof, plank, ax, 1, wall)
    cx, cz = (x0+x1)//2, (z0+z1)//2; dx, dz = DV[door]; px, pz = (cx, z1 if dz > 0 else z0) if dz else (x1 if dx > 0 else x0, cz)
    s.box(px, y+1, pz, px, y+2, pz, AIR); s.door(px, y+1, pz, door, {'spruce': 'spruce_door', 'dark_oak': 'dark_oak_door', 'birch': 'birch_door', 'cherry': 'cherry_door', 'oak': 'wooden_door', 'pale_oak': 'pale_oak_door', 'crimson': 'crimson_door', 'warped': 'warped_door', 'acacia': 'acacia_door'}.get(roof, 'spruce_door')); s.set(px+dx, y, pz+dz, base); s.set(px+dx, y+1, pz+dz, AIR); s.set(px+dx, y+2, pz+dz, AIR)
    for q in (-1, 1): s.set(px+dx+(q if dz else 0), y+3, pz+dz+(q if dx else 0), ('lantern', {'hanging': True}) if s.solid(px+dx+(q if dz else 0), y+4, pz+dz+(q if dx else 0)) else AIR)
    furnish(s, x0+1, y+1, z0+1, x1-1, z1-1, kind, roof if roof in ('oak', 'spruce', 'dark_oak', 'birch') else 'oak'); s.hang(cx, y+H, cz, 1)
    if chimney: s.box(x1-1, y+H, z0+1, x1-1, top+1, z0+1, 'brick_block'); s.set(x1-1, top+2, z0+1, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'}))
    if npc: s.npc(npc, cx, y+1, cz+(1 if dz <= 0 else 0), 0)
    return px+dx*2, pz+dz*2
def stall(s, x, z, y, col, goods, wood='oak', npc=None):
    s.box(x, y+1, z, x+4, y+1, z, s.slab(wood, True)); [s.set(x+i, y+2, z, g) for i, g in zip((0, 2, 4), goods)]
    for a, b in ((x, z+3), (x+4, z+3), (x, z), (x+4, z)): s.box(a, y+1 if b != z else y+2, b, a, y+3, b, wood+'_fence')
    for i in range(5): s.box(x+i, y+4, z-1, x+i, y+4, z+3, col if i % 2 == 0 else 'white_wool')
    s.set(x+1, y+1, z+3, ('barrel', {'facing_direction': 1, 'open_bit': False})); npc and s.npc(npc, x+2, y+1, z+2, 180)
def fountain(s, cx, cz, y, r=5, stone='stone_bricks', sl='stone_brick', core='quartz_pillar', light='sea_lantern', liq=('water', {'liquid_depth': 0})):
    s.cyl(cx, cz, r, y, y+1, stone); s.cyl(cx, cz, r-1, y+1, y+1, liq); s.box(cx, y, cz, cx, y+4, cz, core); s.cyl(cx, cz, 1.4, y+3, y+3, s.slab(sl, True)); s.set(cx, y+5, cz, light)
def banner(s, x, y, z, col, n=5, em=None):
    for i in range(n): s.set(x, y-i, z, col)
    em and s.set(x, y-n//2, z, em)
def pave(s, bs, x0, z0, x1, z1, y): s.box(x0, y, z0, x1, y, z1, bs)
STONE = ['stone_bricks']*6+['cracked_stone_bricks', 'mossy_stone_bricks', 'andesite']; ROAD = ['grass_path', 'grass_path', 'gravel', 'cobblestone', 'coarse_dirt']; COB = ['cobblestone', 'stone_bricks', 'andesite', 'polished_andesite', 'gravel']

@site
def aldermoor():
    M, g = 14, 12; s = Site('aldermoor', 160, 62, 160, g, 11); s.land(['grass_block'], 'dirt', M, 49); y = g; C = 80
    # curtain wall and towers
    a, b = 20, 139
    for p0, p1 in (((a, a), (b, a)), ((a, b), (b, b)), ((a, a), (a, b)), ((b, a), (b, b))):
        x0, z0 = p0; x1, z1 = p1; ex, ez = (0, 1) if x0 != x1 else (1, 0)
        s.box(x0-ex, y-2, z0-ez, x1+ex, y+8, z1+ez, STONE)
        for i in range(0, 120): x, z = x0+(i if ez else 0), z0+(i if ex else 0); [s.set(x+q*ex, y+9, z+q*ez, 'stone_bricks' if (i//2) % 2 else s.slab('stone_brick')) for q in (-1, 1)]; i % 12 == 6 and [s.box(x+q*ex*2, y-1, z+q*ez*2, x+q*ex*2, y+6, z+q*ez*2, 'polished_andesite') for q in (-1, 1)]
    for x, z in ((a, a), (b, a), (a, b), (b, b), (C, a), (a, C), (b, C)): s.tower(x, z, 5, y-2, 17, STONE, 'polished_andesite', 'blue_terracotta' if (x+z) % 2 else 'dark_oak_planks', 11, 'glass_pane', 'gold_block'); 
    # south gate
    for q in (-9, 9): s.tower(C+q, b, 5, y-2, 19, STONE, 'polished_andesite', 'blue_terracotta', 11, 'glass_pane', 'gold_block')
    s.box(C-4, y+1, b-2, C+4, y+11, b+2, STONE); s.box(C-2, y+1, b-2, C+2, y+5, b+2, AIR); s.box(C-1, y+6, b-2, C+1, y+6, b+2, AIR); s.box(C-3, y+12, b-2, C+3, y+12, b+2, 'polished_andesite'); s.box(C-2, y+6, b, C+2, y+6, b, 'iron_bars')
    for q in (-3, 3): banner(s, C+q, y+10, b+3, 'blue_wool', 5, 'yellow_wool')
    # roads
    s.path([(C, b+14), (C, 48)], ROAD, 3, y); s.path([(26, C), (134, C)], ROAD, 2.6, y); s.path([(40, 56), (C, 56), (120, 56)], ROAD, 1.6, y); s.path([(42, 108), (118, 108)], ROAD, 1.8, y); s.path([(42, 56), (42, 108)], ROAD, 1.4, y); s.path([(118, 56), (118, 108)], ROAD, 1.4, y)
    s.cyl(C, C, 16, y, y, COB); s.cyl(C, C, 9, y, y, 'polished_andesite'); fountain(s, C, C, y, 6); s.way(C, y+1, C+11, 'chiseled_stone_bricks'); s.arrive(C, y+1, C+14, 0)
    for i in range(8): an = i*math.pi/4+.39; s.lamp(round(C+14*math.cos(an)), y+1, round(C+14*math.sin(an)))
    # castle (north)
    z0, z1, x0, x1 = 24, 46, 56, 104; s.box(x0, y-1, z0, x1, y+1, z1, STONE); s.walls(x0, y+2, z0, x1, y+15, z1, STONE); s.box(x0+1, y+2, z0+1, x1-1, y+15, z1-1, AIR); s.box(x0+1, y+1, z0+1, x1-1, y+1, z1-1, ['polished_andesite', 'polished_andesite', 'polished_diorite'])
    for i in range(x0, x1+1): [s.set(i, y+16, z, 'stone_bricks') for z in (z0, z1) if i//2 % 2]
    for i in range(z0, z1+1): [s.set(x, y+16, i, 'stone_bricks') for x in (x0, x1) if i//2 % 2]
    s.box(x0+1, y+15, z0+1, x1-1, y+15, z1-1, 'stone_bricks')
    for x, z in ((x0, z1), (x1, z1), (x0, z0), (x1, z0)): s.tower(x, z, 5, y-1, 25, STONE, 'polished_andesite', 'blue_terracotta', 13, 'glass_pane', 'gold_block')
    s.tower(C, z0+4, 8, y+15, 13, STONE, 'polished_andesite', 'blue_terracotta', 15, 'glass_pane', 'gold_block')
    s.box(C-3, y+2, z1, C+3, y+8, z1, AIR); s.box(C-4, y+2, z1+1, C-4, y+9, z1+1, 'quartz_pillar'); s.box(C+4, y+2, z1+1, C+4, y+9, z1+1, 'quartz_pillar'); s.box(C-5, y+10, z1, C+5, y+11, z1+1, 'polished_andesite'); [s.box(C-3, y+1-i, z1+1+i, C+3, y+1-i, z1+1+i, s.st('stone_brick', N)) for i in range(2)]
    for q in (-2, 2, -9, 9, -15, 15):
        banner(s, C+q, y+(9 if abs(q) > 3 else 15), z1+1 if abs(q) > 5 else z1+1, 'blue_wool', 5 if abs(q) > 3 else 3, 'yellow_wool')
    for x in range(x0+6, x1-4, 6): [s.box(x, y+5, z, x, y+9, z, 'light_blue_stained_glass_pane') for z in (z0, z1) if abs(x-C) > 5]
    s.box(C-1, y+1, z0+4, C+1, y+1, z1, 'red_wool')            # throne hall
    for q in (-6, 6):
        for z in range(z0+4, z1-1, 5): s.box(C+q, y+2, z, C+q, y+14, z, 'quartz_pillar'); s.set(C+q, y+2, z, 'chiseled_quartz_block'); s.hang(C+q-(1 if q > 0 else -1), y+14, z, 5)
    s.box(C-4, y+2, z0+1, C+4, y+2, z0+4, 'polished_andesite'); s.box(C-1, y+3, z0+2, C+1, y+6, z0+2, 'gold_block'); s.set(C, y+3, z0+3, s.st('quartz', N)); s.npc('npc_king', C, y+3, z0+4, 0); s.npc('npc_guard', C-3, y+3, z0+4, 0); s.npc('npc_guard', C+3, y+3, z0+4, 0); s.npc('npc_noble', C-3, y+2, z0+9, 270); s.npc('npc_priestess', C+4, y+2, z0+8, 90)
    # summoning chamber: west wing
    sx, sz = 64, 35; s.box(73, y+2, z0+1, 73, y+14, z1-1, 'stone_bricks'); s.box(73, y+2, 34, 73, y+5, 36, AIR); s.cyl(sx, sz, 8, y+1, y+1, 'deepslate_tiles'); s.cyl(sx, sz, 6.5, y+1, y+1, 'rune_floor'); s.cyl(sx, sz, 4.5, y+1, y+1, 'polished_deepslate'); s.cyl(sx, sz, 2, y+1, y+1, 'rune_floor'); [s.box(round(sx+7.6*math.cos(i*1.0472)), y+2, round(sz+7.6*math.sin(i*1.0472)), round(sx+7.6*math.cos(i*1.0472)), y+5, round(sz+7.6*math.sin(i*1.0472)), 'polished_deepslate') for i in range(6)]; [s.set(round(sx+7.6*math.cos(i*1.0472)), y+6, round(sz+7.6*math.sin(i*1.0472)), 'rune_lamp') for i in range(6)]; s.mark('summon', sx, y+2, sz, yaw=270)
    # library: east wing
    s.box(87, y+2, z0+1, 87, y+14, z1-1, 'stone_bricks'); s.box(87, y+2, 34, 87, y+5, 36, AIR); [s.box(90, y+2, z, 101, y+5, z, 'bookshelf') or s.box(95, y+2, z, 96, y+5, z, AIR) for z in range(27, 45, 4)]; s.npc('npc_archmage', 95, y+2, 37, 90); s.set(93, y+2, 37, 'enchanting_table'); [s.hang(x, y+14, 35, 6) for x in (91, 96, 100)]
    # guild hall (east of the plaza)
    gx, gz = 100, 62; house(s, gx, gz, 19, 15, y, W, 5, 'polished_andesite', 'stone_bricks', 'spruce_log', 'spruce', 'oak_planks', floors=2, kind='none', chimney=False); s.box(gx+1, y+5, gz+1, gx+17, y+5, gz+13, AIR); s.box(gx+11, y+5, gz+1, gx+17, y+5, gz+13, 'oak_planks')
    s.box(gx+13, y+1, gz+4, gx+13, y+1, gz+10, s.slab('spruce', True)); s.npc('npc_guildmaster', gx+15, y+1, gz+7, 90); s.set(gx+9, y+2, gz+1, 'quest_board'); s.set(gx+7, y+2, gz+1, 'quest_board'); s.box(gx+7, y+1, gz+1, gx+9, y+1, gz+1, 'spruce_planks'); [s.set(gx+4, y+1, gz+z, 'oak_fence') or s.set(gx+4, y+2, gz+z, ('brown_carpet')) for z in (4, 10)]; s.npc('npc_adventurer', gx+5, y+1, gz+11, 200); s.npc('npc_adventurer', gx+3, y+1, gz+4, 300); [s.hang(gx+x, y+10, gz+7, 3) for x in (4, 9)]; banner(s, gx-1, y+8, gz+3, 'red_wool', 4, 'yellow_wool'); banner(s, gx-1, y+8, gz+11, 'red_wool', 4, 'yellow_wool'); s.set(gx-1, y+1, gz+4, 'quest_board')
    # smithy
    bx, bz = 100, 84; house(s, bx, bz, 13, 11, y, N, 4, 'cobblestone', 'stone_bricks', 'spruce_log', 'spruce', 'cobblestone', kind='none'); s.box(bx+1, y+1, bz+9, bx+4, y+1, bz+9, ('blast_furnace', {'minecraft:cardinal_direction': 'north'})); s.set(bx+7, y+1, bz+6, ('anvil', {'minecraft:cardinal_direction': 'north'})); s.set(bx+9, y+1, bz+8, 'smithing_table'); s.set(bx+10, y+1, bz+8, ('grindstone', {'direction': 0, 'attachment': 'standing'})); s.box(bx+2, y, bz+6, bx+3, y, bz+7, ('lava', {'liquid_depth': 0})); s.npc('npc_blacksmith', bx+6, y+1, bz+4, 180)
    # temple
    tx, tz = 40, 62; s.box(tx, y, tz, tx+18, y+1, tz+12, 'polished_diorite'); s.walls(tx, y+2, tz, tx+18, y+9, tz+12, ['quartz_bricks']); s.box(tx+1, y+2, tz+1, tx+17, y+9, tz+11, AIR); s.gable(tx, tz, tx+18, tz+12, y+10, 'dark_prismarine', 'quartz_bricks', 'x', 1, 'quartz_bricks'); s.box(tx+18, y+2, tz+5, tx+18, y+5, tz+7, AIR); [s.box(tx+x, y+4, z, tx+x, y+7, z, 'yellow_stained_glass_pane') for x in (3, 6, 9, 12, 15) for z in (tz, tz+12)]; [s.box(tx+x, y+2, tz+z, tx+x, y+9, tz+z, 'quartz_pillar') for x in (5, 10, 15) for z in (2, 10)]; s.box(tx+2, y+2, tz+5, tx+2, y+2, tz+7, 'chiseled_quartz_block'); s.set(tx+2, y+3, tz+6, 'sea_lantern'); [s.set(tx+2, y+3, tz+z, ('candle', {'candles': 2, 'lit': True})) for z in (5, 7)]; s.npc('npc_priestess', tx+4, y+2, tz+6, 270); [s.hang(tx+x, y+9, tz+6, 2) for x in (7, 12)]; s.box(tx+19, y+1, tz+5, tx+19, y+1, tz+7, s.st('quartz', W)); s.box(tx+4, y+1, tz+6, tx+17, y+1, tz+6, 'yellow_wool')
    # market
    for i, (c, gd) in enumerate((('red_wool', [('hay_block', {'pillar_axis': 'y', 'deprecated': 0}), 'melon_block', 'pumpkin']), ('green_wool', ['amethyst_block', 'gold_block', 'lapis_block']), ('blue_wool', ['bookshelf', 'candle', 'flower_pot']))): stall(s, 60+i*7, 98, y, c, gd, npc='npc_merchant' if i == 1 else 'npc_villager_f' if i == 0 else None)
    # training yard with swordmaster
    pave(s, ['sand', 'gravel', 'sand'], 26, 88, 44, 102, y); s.walls(25, y+1, 87, 45, y+1, 103, 'spruce_fence'); s.box(45, y+1, 94, 45, y+1, 96, AIR); [s.box(x, y+1, 91, x, y+2, 91, ('hay_block', {'pillar_axis': 'y', 'deprecated': 0})) or s.set(x, y+3, 91, 'carved_pumpkin') for x in (30, 35, 40)]; s.npc('npc_swordmaster', 36, y+1, 97, 200)
    # homes
    for x, z, w, d, dr, wl, rf, fl, n in ((46, 112, 9, 8, N, 'white_terracotta', 'dark_oak', 1, 'npc_villager_m'), (60, 113, 10, 9, N, 'smooth_sandstone', 'spruce', 2, None), (88, 113, 11, 9, N, 'white_terracotta', 'brick', 2, 'npc_villager_f'), (104, 112, 9, 9, N, 'light_gray_terracotta', 'dark_oak', 1, None), (28, 62, 9, 9, E, 'smooth_sandstone', 'brick', 1, None), (28, 112, 10, 10, N, 'white_terracotta', 'spruce', 2, None), (122, 62, 10, 11, W, 'white_terracotta', 'dark_oak', 2, None), (122, 86, 9, 10, W, 'smooth_sandstone', 'brick', 1, 'npc_villager_f'), (30, 42, 11, 9, S, 'light_gray_terracotta', 'spruce', 1, None), (112, 42, 12, 9, S, 'white_terracotta', 'dark_oak', 2, 'npc_noble')): house(s, x, z, w, d, y, dr, 4, roof=rf, wall=wl, floors=fl, npc=n)
    # farm
    for x in range(48, 60): s.box(x, y, 126, x, y, 134, ('farmland', {'moisturized_amount': 7}) if x % 5 else ('water', {'liquid_depth': 0})); x % 5 and s.box(x, y+1, 126, x, y+1, 134, ('wheat', {'growth': 7}))
    s.walls(47, y+1, 125, 60, y+1, 135, 'oak_fence'); s.box(60, y+1, 130, 60, y+1, 130, AIR); s.npc('npc_villager_m', 62, y+1, 130, 90)
    for x, z in ((36, 80), (54, 90), (90, 100), (110, 104), (66, 124), (98, 126), (126, 104), (34, 126), (52, 50), (110, 34), (32, 32)): s.tree(x, y+1, z, *s.r.choice([('oak_log', 'oak_leaves'), ('birch_log', 'birch_leaves'), ('cherry_log', 'cherry_leaves')]), h=s.r.randint(5, 6))
    for x, z in ((75, 58), (85, 58), (75, 104), (85, 104), (75, 122), (85, 122), (60, 84), (52, 76), (110, 82), (92, 76)): s.lamp(x, y+1, z)
    s.scatter(FL, 700, y+1); [s.npc('npc_guard', C+q, y+1, b-5, 180) for q in (-4, 4)]; s.npc('npc_oracle', 47, y+1, 78, 270); s.meta = dict(safe=62); return s

@site
def lirathiel():
    M, g = 12, 12; s = Site('lirathiel', 112, 60, 112, g, 21); s.land(['grass_block', 'grass_block', 'moss_block'], 'dirt', M, 47); y = g; C = 56; r = s.r
    bark, leaf = 'pale_oak_log', ('cherry_leaves', {'persistent_bit': True, 'update_bit': False}); gl = ('oak_leaves', {'persistent_bit': True, 'update_bit': False})
    # world-tree
    for i in range(34): q = 7.5-3.8*min(1, i/20)+(2.6 if i < 2 else 0); s.cyl(C+1.5*math.sin(i*.16), C+1.2*math.cos(i*.13), q, y-2+i, y-2+i, ('birch_wood' if False else 'pale_oak_wood', {'pillar_axis': 'y'}), hollow=0)
    s.cyl(C, C, 4.6, y+1, y+6, AIR); s.cyl(C, C, 5, y, y, 'moss_block'); s.box(C-1, y+1, C+3, C+1, y+4, C+10, AIR); s.set(C, y+1, C-3, 'rune_lamp'); s.npc('npc_elf_elder', C, y+1, C-1, 0); s.hang(C-2, y+6, C, 1); s.hang(C+2, y+6, C, 1)
    for k in range(7): an = k*.9; L = 13+k % 3*4; p = (C, y+20+k*1.4, C); q = (C+L*math.cos(an), y+25+k*1.8, C+L*math.sin(an)); s.line(p, q, ('pale_oak_wood', {'pillar_axis': 'y'}), 1.2); s.ball(q[0], q[1]+1, q[2], 9.5, 5, 9.5, [gl, gl, gl, leaf], .6, True, 2.4); [s.hang(round(q[0]+dx), round(q[1]-4), round(q[2]+dz), 2) for dx, dz in ((3, 0), (-3, 2))]
    s.ball(C, y+39, C, 12, 6.5, 12, [gl, gl, leaf], .6, True, 2.6)
    for k in range(9): an = k*.698; s.line((C+6*math.cos(an), y+1, C+6*math.sin(an)), (C+13*math.cos(an+.3), y-1, C+13*math.sin(an+.3)), ('pale_oak_wood', {'pillar_axis': 'y'}), 1.1)
    # ring platform and spiral stairs
    s.cyl(C, C, 12, y+13, y+13, 'birch_planks', hollow=6); s.cyl(C, C, 12.5, y+14, y+14, 'birch_fence', hollow=.8); [s.set(round(C+12*math.cos(k*.785)), y+15, round(C+12*math.sin(k*.785)), ('lantern', {'hanging': False})) for k in range(8)]
    for i in range(40): an = i*.17+1.2; [s.set(round(C+rr*math.cos(an)), y+1+i//3, round(C+rr*math.sin(an)), s.slab('birch', i % 3 == 2)) or s.box(round(C+rr*math.cos(an)), y+2+i//3, round(C+rr*math.sin(an)), round(C+rr*math.cos(an)), y+4+i//3, round(C+rr*math.sin(an)), AIR) for rr in (9, 10, 11)]
    # leaf-roofed round houses
    for i, (x, z, n) in enumerate(((26, 34, 'npc_merchant'), (22, 62, 'npc_villager_f'), (38, 88, None), (74, 90, 'npc_archmage'), (90, 66, None), (86, 34, 'npc_swordmaster'))):
        s.cyl(x, z, 5.4, y, y, 'moss_block' if i % 2 else 'polished_diorite'); s.cyl(x, z, 5, y+1, y+5, ['quartz_bricks'] if i % 2 else ['birch_planks']); s.cyl(x, z, 4, y+1, y+5, AIR); [s.box(round(x+5*math.cos(k*.785)), y+1, round(z+5*math.sin(k*.785)), round(x+5*math.cos(k*.785)), y+5, round(z+5*math.sin(k*.785)), ('birch_log', {'pillar_axis': 'y'})) for k in range(8)]; s.cone(x, z, 7, y+6, 8, 'dark_prismarine' if i % 2 else ('azalea_leaves', {'persistent_bit': True, 'update_bit': False}), 'gold_block'); s.cyl(x, z, 4, y+6, y+7, AIR)
        dx, dz = (C-x), (C-z); L = math.hypot(dx, dz); [s.box(round(x+dx/L*q), y+1, round(z+dz/L*q), round(x+dx/L*q), y+3, round(z+dz/L*q), AIR) for q in (4, 4.6, 5, 5.6, 6)]; s.path([(x+dx/L*6, z+dz/L*6), (C+(x-C)*.24, C+(z-C)*.24)], ['grass_path', 'moss_block', 'calcite'], 1.2, y); s.hang(x, y+8, z, 3); s.set(x-3, y+1, z, 'bookshelf'); s.set(x+3, y+1, z-1, 'crafting_table'); n and s.npc(n, x, y+1, z, 0)
    # pools
    for x, z, q in ((40, 30, 5), (76, 78, 6)): s.cyl(x, z, q, y, y, ('water', {'liquid_depth': 0})); s.cyl(x, z, q, y-1, y-1, 'prismarine_bricks'); s.set(x, y-1, z, 'sea_lantern'); [s.set(x+r.randint(-3, 3), y+1, z+r.randint(-3, 3), 'waterlily') for _ in range(4)]
    s.path([(C, 104), (C, 66)], ['grass_path', 'calcite', 'moss_block'], 1.8, y); s.way(C+5, y+1, 78, 'moss_block'); s.arrive(C, y+1, 84, 180)
    for z in (100, 90): [s.box(C+q, y+1, z, C+q, y+7, z, ('birch_log', {'pillar_axis': 'y'})) for q in (-4, 4)]; s.line((C-4, y+7, z), (C, y+9, z), gl, 1); s.line((C, y+9, z), (C+4, y+7, z), gl, 1); s.hang(C, y+8, z, 2)
    s.npc('npc_guard', C-3, y+1, 92, 180); s.set(C-6, y+1, 78, 'quest_board'); s.npc('npc_adventurer', C-6, y+1, 80, 0)
    for _ in range(60):
        x, z = r.randint(14, 98), r.randint(14, 98)
        if math.hypot(x-C, z-C) > 20 and s.get(x, y, z)[0] in ('grass_block', 'moss_block') and all(s.get(x+a, y+1, z+b)[0] in (None, AIR) for a in (-2, 0, 2) for b in (-2, 0, 2)) and all(s.get(x+a, y, z+b)[0] in ('grass_block', 'moss_block') for a in (-2, 0, 2) for b in (-2, 0, 2)) and r.random() < .5: s.tree(x, y+1, z, *r.choice([('birch_log', 'birch_leaves'), ('cherry_log', 'cherry_leaves')]), h=6)
    s.scatter(['allium', 'lily_of_the_valley', 'blue_orchid', 'short_grass', 'fern', 'pink_petals' if False else 'azalea', 'mana_cluster'], 420, y+1, ('grass_block', 'moss_block')); s.meta = dict(safe=46); return s

@site
def grundhal():
    M, g = 10, 12; s = Site('grundhal', 112, 58, 96, g, 31); s.land(['stone', 'andesite', 'cobblestone', 'gravel'], 'stone', M, 45); y = g; C = 56; r = s.r
    rk = ['stone', 'stone', 'stone', 'andesite', 'tuff', 'cobbled_deepslate']
    # mountain mass
    for x in range(12, 100):
        for z in range(10, 62):
            h = 40*math.exp(-(((x-C)/30)**2+((z-26)/20)**2))*1.35+3*math.sin(x*.5)*math.cos(z*.43)+r.random()*2; h = min(41, h); h > 2 and s.box(x, y, z, x, y+h, z, 'snow' if False else rk[r.randrange(6)]); h > 34 and s.set(x, y+int(h)+1, z, 'snow')
    # facade
    fz = 58; D = ['deepslate_bricks']*5+['cracked_deepslate_bricks', 'polished_deepslate']; s.box(C-22, y, fz-6, C+22, y+24, fz, D); s.box(C-22, y+1, fz+1, C+22, y+32, fz+14, AIR)
    for q in (-20, -13, -6, 6, 13, 20): s.box(C+q-1, y, fz, C+q+1, y+22, fz+2, 'polished_deepslate'); s.box(C+q-2, y, fz, C+q+2, y+1, fz+3, 'chiseled_deepslate'); s.box(C+q-2, y+21, fz, C+q+2, y+22, fz+3, 'chiseled_deepslate'); s.box(C+q, y+4, fz+2, C+q, y+18, fz+2, 'cut_copper')
    s.box(C-24, y+23, fz-6, C+24, y+25, fz+3, 'deepslate_tiles'); [s.box(C-24+i*2, y+26+i, fz-6, C+24-i*2, y+26+i, fz+2, 'deepslate_tiles') for i in range(9)]; s.cyl(C, 0, 0, y, y, AIR)
    [s.set(C+a, y+29+b, fz+3, m) for a, b, m in ((0, 0, 'gold_block'), (1, 0, 'gold_block'), (-1, 0, 'gold_block'), (0, 1, 'gold_block'), (0, 2, 'gold_block'), (2, 2, 'gold_block'), (-2, 2, 'gold_block'), (0, 3, 'rune_lamp'), (0, -1, 'gold_block'), (1, 2, 'gold_block'), (-1, 2, 'gold_block'))]
    s.box(C-4, y+1, fz-6, C+4, y+12, fz+2, AIR); s.box(C-3, y+13, fz-6, C+3, y+13, fz+2, AIR); [s.box(C+q, y+1, fz+1, C+q, y+12, fz+1, 'gold_block') for q in (-5, 5)]; s.box(C-5, y+13, fz+1, C+5, y+14, fz+1, 'gold_block')
    # great hall
    s.box(C-17, y, 18, C+17, y+19, fz-7, D); s.box(C-16, y+1, 19, C+16, y+18, fz-1, AIR); s.box(C-22, y+1, fz-5, C-5, y+22, fz-1, D); s.box(C+5, y+1, fz-5, C+22, y+22, fz-1, D); s.box(C-16, y, 19, C+16, y, fz-7, ['polished_deepslate', 'deepslate_tiles']); s.box(C-2, y, 19, C+2, y, fz+14, 'polished_blackstone_bricks'); s.box(C, y, 19, C, y, fz, 'cut_copper')
    for z in range(23, fz-6, 7):
        for q in (-9, 9): s.box(C+q-1, y+1, z-1, C+q+1, y+18, z+1, 'polished_deepslate'); s.box(C+q-1, y+4, z-1, C+q+1, y+4, z+1, 'gold_block'); s.box(C+q-1, y+15, z-1, C+q+1, y+15, z+1, 'gold_block'); s.set(C+q+(2 if q < 0 else -2), y+9, z, ('lantern', {'hanging': False})); s.set(C+q+(2 if q < 0 else -2), y+8, z, s.slab('polished_deepslate', True) if 'minecraft:polished_deepslate_slab' in PROP else 'polished_deepslate')
        s.hang(C, y+18, z, 7)
    # forge pit
    s.box(C-15, y, 20, C-10, y, 40, ('lava', {'liquid_depth': 0})); s.box(C-16, y+1, 19, C-16, y+8, 41, 'polished_blackstone_bricks'); s.box(C-15, y+1, 41, C-10, y+1, 41, 'polished_blackstone_brick_wall'); [s.set(C-12, y+1, z, 'magma') for z in (24, 32)]; [s.set(C-8, y+1, z, ('anvil', {'minecraft:cardinal_direction': 'north'})) for z in (27, 34)]; s.npc('npc_blacksmith', C-6, y+1, 30, 270); s.box(C-15, y+1, 19, C-10, y+5, 19, ('blast_furnace', {'minecraft:cardinal_direction': 'south'}))
    # throne and vault
    s.box(C-4, y+1, 19, C+4, y+2, 22, 'polished_blackstone_bricks'); s.box(C-1, y+3, 19, C+1, y+7, 19, 'gold_block'); s.set(C, y+3, 20, s.st('polished_blackstone_brick', N)); s.npc('npc_guildmaster', C, y+3, 21, 0); s.box(C-4, y+1, 23, C+4, y+1, 23, s.st('polished_blackstone_brick', N)); s.box(C-4, y+2, 22, C+4, y+2, 22, s.st('polished_blackstone_brick', N)); [s.box(C+12+i, y+1, 20+j, C+12+i, y+1+(i*j) % 2, 20+j, 'gold_block' if (i+j) % 3 else 'raw_gold_block') for i in range(4) for j in range(3)]; s.chest(C+11, y+1, 24, W, 3); s.set(C+14, y+1, 30, 'quest_board'); s.npc('npc_adventurer', C+12, y+1, 31, 90); s.npc('npc_merchant', C+12, y+1, 40, 90); s.box(C+11, y+1, 38, C+11, y+1, 42, s.slab('dark_oak', True))
    # outer terrace and houses
    s.box(C-26, y, fz+3, C+26, y, 84, ['stone_bricks', 'andesite', 'cobblestone', 'polished_andesite']); s.box(C-2, y, fz, C+2, y, 92, 'polished_blackstone_bricks')
    for x, d in ((24, E), (80, W)): house(s, x, 66, 10, 10, y, d, 4, 'cobbled_deepslate', 'stone_bricks', 'spruce_log', 'deepslate_tile', 'spruce_planks', npc='npc_villager_m' if x == 24 else None)
    for x in (C-8, C+8): [s.box(x-1, y, z-1, x+1, y+3, z+1, 'polished_deepslate') or s.set(x, y+4, z, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})) for z in (68, 80)]
    s.way(C+13, y+1, 72, 'polished_deepslate'); s.arrive(C, y+1, 80, 180); [s.npc('npc_guard', C+q, y+1, fz+4, 0) for q in (-7, 7)]
    for _ in range(26): x, z = r.randint(14, 97), r.randint(12, 56); ys = [q for q in range(y, y+44) if s.solid(x, q, z)]; ys and s.get(x, ys[-1], z)[0] in ('stone', 'andesite', 'tuff') and s.tree(x, ys[-1]+1, z, 'spruce_log', 'spruce_leaves', 4, 2)
    s.meta = dict(safe=44); return s

@site
def rhauka():
    M, g = 12, 12; s = Site('rhauka', 104, 40, 104, g, 41); s.land(['grass_block', 'grass_block', 'coarse_dirt', 'podzol'], 'dirt', M, 27); y = g; C = 52; r = s.r
    for i in range(150):       # palisade
        an = i*2*math.pi/150; x, z = C+37*math.cos(an), C+37*math.sin(an)
        if abs(x-C) < 4 and z > C: continue
        s.box(round(x), y, round(z), round(x), y+4+i % 3, round(z), ('spruce_log', {'pillar_axis': 'y'})); s.set(x, y+5+i % 3, z, ('pointed_dripstone', {'dripstone_thickness': 'tip', 'hanging': False}))
    s.cyl(C, C, 11, y, y, ['coarse_dirt', 'grass_path', 'gravel']); s.path([(C, 100), (C, 63)], ROAD, 2, y); s.path([(C, 41), (C, 26)], ROAD, 2, y); s.path([(20, C), (84, C)], ROAD, 1.6, y)
    s.cyl(C, C, 3, y, y+1, 'cobblestone'); s.cyl(C, C, 2, y+1, y+1, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})); [s.set(round(C+6*math.cos(k)), y+1, round(C+6*math.sin(k)), ('spruce_log', {'pillar_axis': 'x'})) for k in (0, .8, 1.6, 2.4, 3.2, 4, 4.8, 5.6)]
    # great hall of the chief
    x0, z0, x1, z1 = 38, 17, 66, 29; s.box(x0, y, z0, x1, y+1, z1, 'cobblestone'); s.box(x0, y+2, z0, x1, y+5, z1, 'spruce_planks'); s.box(x0+1, y+2, z0+1, x1-1, y+6, z1-1, AIR); s.box(x0+1, y+1, z0+1, x1-1, y+1, z1-1, 'spruce_planks'); s.gable(x0, z0, x1, z1, y+6, 'dark_oak', 'spruce_planks', 'x', 2, 'spruce_planks')
    for x in range(x0, x1+1, 7): [s.box(x, y+1, z, x, y+6, z, ('dark_oak_log', {'pillar_axis': 'y'})) for z in (z0-1, z1+1)]
    s.box(C-2, y+2, z1, C+2, y+4, z1, AIR); s.box(C-2, y+1, z1+1, C+2, y+1, z1+1, s.st('cobblestone' if False else 'stone_brick', N)); s.box(C-3, y+2, z0+1, C+3, y+2, z0+2, 'dark_oak_planks'); s.set(C, y+3, z0+2, ('bone_block', {'pillar_axis': 'y', 'deprecated': 0})); s.npc('npc_beast_chief', C, y+2, z0+4, 0); [s.hang(x, y+11, z0+6, 4) for x in (44, 52, 60)]; [s.box(x, y+1, z0+3, x, y+1, z1-2, 'red_wool') for x in (C,)]; s.set(41, y+2, z0+2, 'quest_board'); s.chest(63, y+2, z0+2, S, 2); [s.set(x, y+9, z1+3, ('skeleton_skull', {'facing_direction': 1})) for x in ()]
    # huts
    for i, (x, z, n) in enumerate(((22, 38, 'npc_merchant'), (22, 64, 'npc_villager_m'), (82, 38, 'npc_blacksmith'), (82, 64, None), (36, 82, None), (68, 82, 'npc_villager_f'))):
        s.cyl(x, z, 6, y, y, 'packed_mud'); s.cyl(x, z, 5.4, y+1, y+4, ['mud_bricks', 'packed_mud']); s.cyl(x, z, 4.4, y+1, y+4, AIR); s.cone(x, z, 7.4, y+5, 8, ('hay_block', {'pillar_axis': 'y', 'deprecated': 0}), ('spruce_log', {'pillar_axis': 'y'})); s.cyl(x, z, 4.4, y+5, y+6, AIR); dx, dz = C-x, C-z; L = math.hypot(dx, dz); [s.box(x+dx/L*q+e, y+1, z+dz/L*q, x+dx/L*q+e, y+3, z+dz/L*q, AIR) for q in (4, 4.8, 5.4, 6, 6.8) for e in (0, 1)]; s.path([(x+dx/L*6, z+dz/L*6), (C-dx/L*12, C-dz/L*12)], ROAD, 1, y); s.hang(x, y+8, z, 2); n and s.npc(n, x, y+1, z, 0); s.set(x-dx/L*3, y+1, z-dz/L*3, 'crafting_table' if i % 2 else ('barrel', {'facing_direction': 1, 'open_bit': False}))
    # totems
    for x, z in ((C-6, 66), (C+6, 66), (C-9, 34), (C+9, 34)):
        for j, m in enumerate((('dark_oak_log', {'pillar_axis': 'y'}), 'orange_terracotta', 'red_terracotta', ('dark_oak_log', {'pillar_axis': 'y'}), 'yellow_terracotta', 'carved_pumpkin')): s.set(x, y+1+j, z, m)
        s.set(x-1, y+5, z, s.st('acacia', E)); s.set(x+1, y+5, z, s.st('acacia', W)); s.set(x, y+7, z, ('lantern', {'hanging': False}))
    # fighting ring
    s.cyl(74, 52, 7, y, y, 'red_sand'); s.cyl(74, 52, 8, y+1, y+1, 'spruce_fence', hollow=1); s.box(66, y+1, 51, 67, y+1, 53, AIR); s.npc('npc_swordmaster', 72, y+1, 52, 90); s.npc('npc_adventurer', 77, y+1, 53, 90)
    s.way(C+9, y+1, 74, 'packed_mud'); s.arrive(C, y+1, 78, 180); [s.npc('npc_guard', C+q, y+1, 85, 0) for q in (-3, 3)]
    for q in (-5, 5): s.box(C+q, y+1, 89, C+q, y+9, 89, ('dark_oak_log', {'pillar_axis': 'y'})); s.set(C+q, y+10, 89, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'}))
    s.box(C-7, y+8, 89, C+7, y+8, 89, ('dark_oak_log', {'pillar_axis': 'x'})); banner(s, C, y+7, 89, 'red_wool', 3, 'orange_wool')
    for _ in range(30): x, z = r.randint(8, 95), r.randint(8, 95); q = math.hypot(x-C, z-C); (q > 40 or 13 < q < 33) and s.get(x, y, z)[0] == 'grass_block' and all(s.get(x+a, y+1, z+b)[0] in (None, AIR) for a in (-3, 0, 3) for b in (-3, 0, 3)) and s.tree(x, y+1, z, 'spruce_log', 'spruce_leaves', 7, 3)
    s.scatter(['short_grass', 'fern', 'short_grass', 'red_tulip'], 260, y+1); s.meta = dict(safe=42); return s

@site
def velzareth():
    M, g = 12, 12; s = Site('velzareth', 112, 64, 112, g, 51); s.land(['blackstone', 'blackstone', 'basalt', 'crimson_nylium', 'soul_soil'], 'blackstone', M, 51, core='blackstone'); y = g; C = 56; r = s.r
    BB = ['polished_blackstone_bricks']*5+['cracked_polished_blackstone_bricks', 'blackstone']; RN = 'red_nether_brick'; gl = 'red_stained_glass_pane'
    # moat of lava with bridge
    s.cyl(C, C-6, 34, y, y, ('lava', {'liquid_depth': 0}), hollow=4); s.cyl(C, C-6, 34, y-1, y-1, 'blackstone', hollow=5); s.box(C-3, y, 78, C+3, y, 92, 'polished_blackstone_bricks'); [s.box(C+q, y+1, 78, C+q, y+1, 92, 'polished_blackstone_brick_wall') for q in (-3, 3)]; s.path([(C, 104), (C, 91)], ['polished_blackstone', 'gilded_blackstone', 'blackstone'], 2.6, y); s.cyl(C, C-6, 29, y, y, ['polished_blackstone', 'blackstone', 'polished_blackstone', 'nether_brick'])
    # citadel
    x0, z0, x1, z1 = 38, 20, 74, 46; s.box(x0, y, z0, x1, y+16, z1, BB); s.box(x0+1, y+1, z0+1, x1-1, y+15, z1-1, AIR); s.box(x0+1, y, z0+1, x1-1, y, z1-1, ['polished_blackstone', 'polished_blackstone', RN if 0 else 'red_nether_brick']); s.box(x0+1, y+16, z0+1, x1-1, y+16, z1-1, 'polished_blackstone_bricks')
    for x, z, h in ((x0, z0, 26), (x1, z0, 26), (x0, z1, 22), (x1, z1, 22)): s.tower(x, z, 4, y, h, BB, 'red_nether_brick', 'nether_brick', 13, gl, ('end_rod', {'facing_direction': 1}))
    s.tower(C, z0+5, 6, y+16, 16, BB, 'red_nether_brick', 'nether_brick', 14, gl, ('end_rod', {'facing_direction': 1}))
    for x in range(x0+5, x1-3, 5): [s.box(x, y+4, z, x, y+11, z, gl) for z in (z0, z1) if abs(x-C) > 4]; s.box(x+2, y+1, z1+1, x+2, y+13, z1+1, 'polished_basalt') if abs(x+2-C) > 4 else None
    for z in range(z0+5, z1-3, 5): [s.box(x, y+4, z, x, y+11, z, gl) for x in (x0, x1)]
    s.box(C-2, y+1, z1, C+2, y+7, z1, AIR); s.box(C-1, y+8, z1, C+1, y+8, z1, AIR); [s.box(C+q, y+1, z1+1, C+q, y+12, z1+1, 'red_nether_brick') for q in (-4, 4)]; s.box(C-5, y+12, z1+1, C+5, y+13, z1+1, 'gilded_blackstone'); [s.line((C+q*5, y+14, z1+1), (C+q*2, y+20, z1+1), 'red_nether_brick') for q in (-1, 1)]
    s.box(C-1, y, z0+6, C+1, y, z1, 'crimson_planks'); s.box(C-5, y+1, z0+1, C+5, y+2, z0+5, 'polished_blackstone'); s.box(C-5, y+1, z0+6, C+5, y+1, z0+6, s.st('polished_blackstone', N)); s.box(C-5, y+2, z0+5, C+5, y+2, z0+5, s.st('polished_blackstone', N)); s.box(C-1, y+3, z0+2, C+1, y+8, z0+2, 'red_nether_brick'); s.set(C, y+3, z0+3, s.st('red_nether_brick', N)); s.npc('npc_demon_noble', C, y+3, z0+4, 0)
    for z in range(z0+6, z1-1, 6):
        for q in (-9, 9): s.box(C+q, y+1, z, C+q, y+15, z, 'polished_basalt'); s.set(C+q+(1 if q < 0 else -1), y+7, z, ('soul_lantern', {'hanging': False})); s.set(C+q+(1 if q < 0 else -1), y+6, z, s.slab('polished_blackstone', True))
        s.hang(C, y+15, z, 5, 'soul_lantern')
    s.set(C-13, y+1, z0+8, 'quest_board'); s.npc('npc_adventurer', C-12, y+1, z0+10, 0); s.chest(C+14, y+1, z0+3, S, 3)
    # townhouses
    for x, z, d, n in ((26, 50, E, 'npc_merchant'), (78, 50, W, 'npc_blacksmith'), (32, 64, E, None), (72, 64, W, 'npc_noble')): house(s, x, z, 9, 9, y, d, 5, 'polished_blackstone', 'nether_brick', 'crimson_stem', 'red_nether_brick', 'crimson_planks', gl, npc=n, ax='z')
    # obsidian spikes, thorn trees
    for _ in range(26):
        x, z = r.randint(10, 101), r.randint(10, 101); q = math.hypot(x-C, z-(C-6))
        if q > 37 and abs(x-C) > 6: h = r.randint(4, 11); s.line((x, y, z), (x+r.uniform(-3, 3), y+h, z+r.uniform(-3, 3)), ['blackstone', 'basalt', 'obsidian'], 1.1 if h > 7 else .7)
    for x, z in ((46, 58), (66, 58), (47, 70), (65, 70)): s.tree(x, y+1, z, 'crimson_stem', 'nether_wart_block', 6, 3)
    fountain(s, C, 60, y, 4, 'polished_blackstone_bricks', 'polished_blackstone_brick', 'red_nether_brick', 'shroomlight', ('lava', {'liquid_depth': 0})); s.way(C+7, y+1, 68, 'polished_blackstone'); s.arrive(C, y+1, 72, 180); [s.npc('npc_guard', C+q, y+1, 76, 0) for q in (-5, 5)]
    for q in (-5, 5): [s.box(C+q, y+1, z, C+q, y+5, z, 'polished_blackstone_brick_wall') or s.set(C+q, y+6, z, ('soul_lantern', {'hanging': False})) for z in (52, 93)]
    s.scatter(['crimson_roots', 'crimson_fungus', 'crimson_roots', 'mana_cluster'], 200, y+1, ('crimson_nylium', 'soul_soil')); s.meta = dict(safe=44); return s

@site
def drakhaven():
    M, g = 12, 12; s = Site('drakhaven', 112, 62, 112, g, 61); s.land(['stone', 'tuff', 'basalt', 'gravel', 'coarse_dirt'], 'stone', M, 49); y = g; C = 56; r = s.r; rk = ['tuff', 'stone', 'basalt', 'smooth_basalt', 'cobbled_deepslate', 'tuff']; cz = 44
    for x in range(14, 98):
        for z in range(12, 78):
            d = math.hypot(x-C, (z-cz)*1.08); h = 45*math.exp(-(d/21)**2)+4*math.exp(-(d/30)**2)+2.2*math.sin(x*.6+z*.3)*math.cos(z*.5); h = min(h, 40)
            if d < 7: h = min(h, 33)
            h > 2 and s.box(x, y, z, x, y+int(h+r.random()), z, rk[r.randrange(6)])
    s.cyl(C, cz, 6, y+31, y+33, ('lava', {'liquid_depth': 0})); s.cyl(C, cz, 5, y+34, y+44, AIR)      # crater
    for an, h0 in ((.5, 33), (2.2, 32), (3.9, 33)):                                                                 # lava runs
        for i in range(30): q = 6+i*.8; x, z = C+q*math.cos(an+.02*i), cz+q*math.sin(an+.02*i); ys = [v for v in range(y, y+46) if s.solid(round(x), v, round(z))]; ys and s.set(x, ys[-1], z, 'magma' if i % 4 else 'shroomlight')
    # hall carved through the mountain
    s.box(C-12, y+1, 75, C+12, y+22, 90, AIR)
    s.box(C-10, y, 32, C+10, y+12, 74, ['deepslate_bricks', 'tuff_bricks']); s.box(C-9, y+1, 33, C+9, y+11, 74, AIR); s.box(C-9, y, 33, C+9, y, 74, ['polished_tuff', 'tuff_bricks']); s.box(C-11, y, 72, C+11, y+16, 74, 'tuff_bricks'); s.box(C-5, y+1, 72, C+5, y+10, 75, AIR); s.box(C-4, y+11, 72, C+4, y+11, 75, AIR); [s.box(C+q-1, y, 74, C+q+1, y+14, 76, 'chiseled_tuff_bricks') for q in (-8, 8)]
    for q in (-1, 1): [s.line((C+q*(9-i), y+15+i, 75), (C+q*(12+i*.4), y+17+i*1.4, 76), ('bone_block', {'pillar_axis': 'y', 'deprecated': 0}), 1.2-i*.2) for i in range(5)]
    [s.set(C+q, y+13, 75, ('shroomlight')) for q in (-4, 4)]; s.box(C-3, y, 33, C+3, y, 80, 'red_nether_brick')
    for z in range(37, 72, 7): [s.box(C+q, y+1, z, C+q, y+11, z, 'polished_basalt') or s.set(C+q, y+1, z, 'gilded_blackstone') or s.set(C+q+(1 if q < 0 else -1), y+7, z, ('lantern', {'hanging': False})) or s.set(C+q+(1 if q < 0 else -1), y+6, z, s.slab('tuff_brick', True)) for q in (-6, 6)]
    s.box(C-6, y+1, 33, C+6, y+1, 36, 'polished_tuff'); [s.set(C+a, y+2+b, 34, 'gold_block' if (a+b) % 2 else 'raw_gold_block') for a in range(-5, 6) for b in range(3) if abs(a)+b*2 < 6 and abs(a) > 1]; s.set(C, y+2, 34, 'dragon_egg'); s.npc('npc_dragon_warden', C, y+2, 36, 0); s.set(C-8, y+2, 40, 'quest_board'); s.box(C-9, y+1, 40, C-7, y+1, 40, 'polished_tuff'); s.npc('npc_adventurer', C-6, y+1, 45, 0); s.chest(C+8, y+1, 34, W, 3); s.npc('npc_blacksmith', C+7, y+1, 52, 90); s.set(C+8, y+1, 50, ('anvil', {'minecraft:cardinal_direction': 'north'})); s.set(C+8, y+1, 54, ('blast_furnace', {'minecraft:cardinal_direction': 'west'})); s.npc('npc_merchant', C-7, y+1, 60, 270)
    # terrace dwellings and nests
    s.cyl(C, 88, 16, y, y, ['tuff_bricks', 'polished_tuff', 'gravel', 'tuff']); s.path([(C, 104), (C, 76)], 'polished_tuff', 2.4, y)
    for x, z, d, n in ((24, 80, E, 'npc_villager_m'), (78, 80, W, None)): house(s, x, z, 11, 10, y, d, 4, 'tuff_bricks', 'polished_tuff', 'crimson_stem', 'red_nether_brick', 'crimson_planks', 'orange_stained_glass_pane', npc=n)
    for x, z in ((28, 66), (86, 66), (40, 98), (72, 98)): s.cyl(x, z, 4, y+1, y+1, ('hay_block', {'pillar_axis': 'y', 'deprecated': 0}), hollow=1); s.cyl(x, z, 3, y+1, y+1, AIR); s.cyl(x, z, 3, y, y, 'magma'); s.set(x, y+1, z, 'bone_block' if False else ('bone_block', {'pillar_axis': 'x', 'deprecated': 0}))
    for q in (-9, 9): s.box(C+q-1, y, 84, C+q+1, y+3, 86, 'chiseled_tuff_bricks'); s.set(C+q, y+4, 85, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'}))
    s.way(C+7, y+1, 91, 'polished_tuff'); s.arrive(C, y+1, 92, 180); [s.npc('npc_guard', C+q, y+1, 78, 0) for q in (-7, 7)]; s.meta = dict(safe=44); return s

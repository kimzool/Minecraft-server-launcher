# -*- coding: utf-8 -*-
"""에게아 체육관 7: 델포스 · 에스퍼 · 관장 카산드라 · 별자리 순간이동 (cbv:aegea_gym, z 1200 줄)
방마다 보라 유리벽으로 나뉜 별 방 9칸(3x3). 같은 색 별판끼리 이어져서, 별판을 밟으면 짝 별판으로 순간이동해요.
2·3번 방에는 수정 구슬(버튼)이 있어서 누르면 별판 두 개의 색(짝)이 서로 바뀌어요. 동쪽 가운데 방 출구로 나가면 관원에게 갈 수 있어요."""
import sys, json, os
sys.path.insert(0, '/tmp/eg')
import gymlib
from gymlib import *
import tele as TL
OUT = '/tmp/eg/out/cbv_aegea_gym'
G = 64; Z = 1200
g = Gym('g7', G)
_raw = json.load(open('/tmp/eg/g7/rooms.json'))
def _pad(t): return (tuple(t[0]), t[1])
ROOMS = {int(k): dict(fixed=[tuple(_pad(t) for t in p) for p in v['fixed']], groups=[tuple(_pad(t) for t in q) for q in v['groups']], levers=[tuple(l) for l in v['levers']]) for k, v in _raw.items()}
SOL = {k: TL.solve(P) for k, P in ROOMS.items()}
for k, P in ROOMS.items():
    assert SOL[k], k
    if P['groups']: assert TL.solve(P, False) is None
g.sec('exit', -3, -1, -1, 1, 4)
g.sec('lobby', 1, 13, -6, 6, 6)
ZX = [15, 35, 55]
for i, xb in enumerate(ZX): g.sec(f'z{i+1}', xb, xb + 18, -9, 9, 7)
g.sec('field', 75, 111, -15, 15, 10)
def wall(x, y, z):
    if y == G + 4: return 'purpur_block'
    return pick(x, y, z, [('calcite', 5), ('smooth_quartz', 3), ('quartz_bricks', 2)], 17)
g.shell(wall, base='polished_diorite', band='purpur_block', pillar='purpur_pillar[axis=y]', roofglass='glass', roofframe='purpur_block', floor='smooth_quartz')
DOORB = 'amethyst_block'
GLASS = 'purple_stained_glass'
BTN = 'polished_blackstone_button[face=wall,facing=south,powered=false]'
COLORS = ['red', 'orange', 'yellow', 'lime', 'cyan', 'blue', 'magenta', 'pink', 'brown', 'black', 'green', 'light_blue']
g.door(0, -1, 1, 3); g.door(14, -1, 1, 3)
DOORS = [34, 54, 74]
for xw in DOORS: g.door(xw, -1, 1, 3, DOORB)
for xw in (0, 14) + tuple(DOORS):
    for z in (-1, 0, 1): g.S(xw, G, z, 'polished_diorite')
# ---- 나가기
for x in range(-3, 0):
    for z in (-1, 0, 1): g.S(x, G, z, 'red_terracotta' if z else 'red_wool')
g.wsign(-3, G + 2, 0, 'east', ['나가기', '', '별의 관측탑으로', '돌아가요'])
# ---- 로비: 흰 마당 + 자수정 장식
for x in range(1, 14):
    for z in range(-6, 7): g.S(x, G, z, 'polished_diorite' if z in (-1, 0, 1) else pick(x, 0, z, [('smooth_quartz', 3), ('calcite', 2)], 3))
for x in (1, 13):
    for z in (-6, 6):
        g.S(x, G + 1, z, 'purpur_pillar[axis=y]'); g.S(x, G + 2, z, 'amethyst_block'); g.S(x, G + 3, z, 'amethyst_cluster[facing=up,waterlogged=false]')
g.S(6, G + 1, -6, 'chiseled_quartz_block'); g.S(8, G + 1, -6, 'chiseled_quartz_block')
g.S(6, G + 2, -6, 'amethyst_cluster[facing=up,waterlogged=false]'); g.S(8, G + 2, -6, 'amethyst_cluster[facing=up,waterlogged=false]')
g.wsign(7, G + 3, -6, 'south', ['포켓몬 회복', '', '도전 전에', '쉬어 가세요'], 'crimson')
g.wsign(13, G + 2, -2, 'west', ['델포스 체육관', '관장 카산드라', '', '에스퍼 타입'], 'crimson')
g.wsign(13, G + 2, 2, 'west', ['문을 지나면', '별 방이', '셋 이어져요', ''], 'crimson')
g.wsign(13, G + 3, 4, 'west', ['같은 색 별판끼리', '이어져 있어요', '밟으면 짝 별판으로', '순간이동해요'], 'crimson')
g.wsign(13, G + 3, -4, 'west', ['수정 구슬 버튼을', '누르면 별판', '두 개의 색이', '서로 바뀌어요'], 'crimson')
# ---- 별 방
TR = {1: ('e_g7_melissa', '점성술 견습생 멜리사'), 2: ('e_g7_orpheus', '신전 악사 오르페우스'), 3: ('e_g7_nestor', '노예언자 네스토르')}
TEX = {'e_g7_melissa': 'psychic_laura_0260', 'e_g7_orpheus': 'psychic_preston_011b', 'e_g7_nestor': 'psychic_johan_0118', 'e_g7_cassandra': 'psychic_rachael_0416'}
LANE = (-1, 0, 1)
def IX(xb, c): return xb + 1 + 5 * c, xb + 4 + 5 * c        # 섬 c 의 x 범위
def IZ(r): return -8 + 6 * r, -4 + 6 * r                    # 섬 r 의 z 범위
def SLOT(xb, isl, s):
    c, r = isl; x0, x1 = IX(xb, c); z0, z1 = IZ(r)
    return (x0 if s in (0, 2) else x1), (z0 if s in (0, 1) else z1)
PADS = {}; PCOL = {}; GRP = {}; BTNS = {}; LEVC = {}
for k, xb in enumerate(ZX, 1):
    P = ROOMS[k]; pads = []; col = {}
    ci = 0
    for a, b in P['fixed']:
        col[a] = col[b] = COLORS[ci]; ci += 1; pads += [a, b]
    grp = []
    for (a, b, c, d) in P['groups']:
        col[a] = col[b] = COLORS[ci]; ci += 1; col[c] = col[d] = COLORS[ci]; ci += 1; pads += [a, b, c, d]; grp.append((a, b, c, d))
    PADS[k] = {p: i + 1 for i, p in enumerate(pads)}; PCOL[k] = col; GRP[k] = grp
    # 바닥: 섬은 흰 돌, 벽은 보라 유리 (천장까지)
    for x in range(xb, xb + 16):
        for z in range(-9, 10):
            wx = (x - xb) % 5 == 0; wz = (z + 9) % 6 == 0
            if wx or wz:
                opening = (x == xb or x == xb + 15) and z in LANE
                g.S(x, G, z, 'purpur_block' if not opening else 'polished_diorite')
                if not opening:
                    for y in range(G + 1, G + 8): g.S(x, y, z, GLASS)
            else:
                g.S(x, G, z, pick(x, 0, z, [('smooth_quartz', 3), ('calcite', 2)], 11 + k))
    # 별판
    for p, i in PADS[k].items():
        x, z = SLOT(xb, *p); g.S(x, G, z, f'{col[p]}_concrete')
    # 출구 다리, 관원 마당
    for z in LANE: g.S(xb + 16, G, z, 'polished_diorite')
    for z in range(-9, 10):
        if z not in LANE: g.S(xb + 16, G, z, pick(xb + 16, 0, z, [('smooth_quartz', 3), ('calcite', 1)], 5))
    for x in (xb + 17, xb + 18):
        for z in range(-9, 10): g.S(x, G, z, pick(x, 0, z, [('smooth_quartz', 3), ('calcite', 1)], 5))
    # 수정 구슬: 섬 가운데 받침 + 남쪽 버튼 + 자수정 꽃
    BTNS[k] = []
    for i, isl in enumerate(P['levers']):
        c, r = isl; x0, _ = IX(xb, c); z0, _ = IZ(r); x, z = x0 + 1, z0 + 2
        g.S(x, G + 1, z, 'purpur_pillar[axis=y]'); g.S(x, G + 2, z, 'amethyst_block'); g.S(x, G + 3, z, 'amethyst_cluster[facing=up,waterlogged=false]')
        g.S(x, G + 2, z + 1, BTN); BTNS[k].append((x, z + 1))
    # 출구 방 표시: 출구 앞 자수정 기둥 둘
    for z in (-2, 2):
        g.S(xb + 16, G + 1, z, 'purpur_pillar[axis=y]'); g.S(xb + 16, G + 2, z, 'amethyst_block')
    g.wsign(xb + 18, G + 3, 3, 'west', [f'별 방 {k}', '', f'관원 {TR[k][1].split()[-1]}를', '이기면 열려요'], 'crimson')
    g.S(xb + 17, G, 5, 'chiseled_quartz_block')
g.wsign(73, G + 3, -7, 'west', ['관장실 앞', '', '회복하고', '들어가요'], 'crimson')
# ---- 관장실: 별의 관측실 (밤하늘 바닥 + 별자리 무늬, 기둥 회랑)
import math, random
FX0, FX1 = 75, 111
for x in range(FX0, FX1 + 1):
    for z in range(-15, 16): g.S(x, G, z, pick(x, 0, z, [('smooth_quartz', 4), ('calcite', 1)], 4))
rs = random.Random(7)
STARS = [(rs.randint(82, 106), rs.randint(-9, 9)) for _ in range(26)]
for x in range(80, 109):
    for z in range(-10, 11):
        d = (((x - 94) / 14) ** 2 + (z / 10) ** 2) ** 0.5
        if d <= 1.0: g.S(x, G, z, 'blue_concrete' if d > 0.55 else 'black_concrete')
        if 0.93 <= d <= 1.07: g.S(x, G, z, 'purpur_block')
for x, z in STARS:
    if (((x - 94) / 14) ** 2 + (z / 10) ** 2) ** 0.5 < 0.9: g.S(x, G, z, 'sea_lantern')
g.S(94, G, 0, 'amethyst_block')
for x in range(FX0, 81):
    for z in LANE: g.S(x, G, z, 'polished_diorite')
for s in (-1, 1):
    for x in range(78, 111, 4):
        for y in range(G + 1, G + 7): g.S(x, y, s * 14, 'purpur_pillar[axis=y]')
        g.S(x, G + 7, s * 14, 'chiseled_quartz_block')
    for x in range(78, 111):
        g.S(x, G, s * 12, 'polished_diorite')
        if x % 2 == 0: g.S(x, G + 1, s * 12, 'smooth_quartz_slab[type=bottom,waterlogged=false]')
# 관장 뒤 단: 자수정 + 등 둘
for z in range(-4, 5):
    g.S(110, G + 1, z, 'smooth_quartz'); g.S(111, G + 1, z, 'smooth_quartz'); g.S(111, G + 2, z, 'purpur_block')
for z in (-3, 3):
    g.S(110, G + 2, z, 'chiseled_quartz_block'); g.S(110, G + 3, z, 'lantern[hanging=false,waterlogged=false]')
for z in (-1, 0, 1): g.S(111, G + 3, z, 'amethyst_block')
g.S(111, G + 4, 0, 'amethyst_cluster[facing=up,waterlogged=false]')
for x, z in ((78, -9), (110, -9), (78, 9), (110, 9)):
    for y in range(G + 1, G + 9): g.S(x, y, z, 'purpur_pillar[axis=y]')
    g.S(x, G + 9, z, 'chiseled_quartz_block'); g.S(x, G + 10, z, 'end_rod[facing=up]')
# ---- 빛 (보라 유리도 빛이 지나가요)
_old = gymlib._tr
gymlib._tr = lambda b: _old(b) or nm(b).endswith('stained_glass') or nm(b) in ('amethyst_cluster', 'end_rod')
g.lights(3, ys=(4,))
for (x, z), h in g.inside.items():
    if h >= 10 and x % 3 == 0 and z % 3 == 0 and g.get(x, G + 7, z) == 'air': g.S(x, G + 7, z, LIGHT)
CHK = []
for (x, z), h in g.inside.items():
    b = g.get(x, G + 1, z); n = nm(b)
    if n == 'air': CHK.append((x, G + 1, z))
    elif n.endswith(('_stairs', '_slab')): CHK.append((x, G + 2, z))
LEFT = relight(g, CHK, hy=4)
NPC_CELLS = [(xb + 17, G + 1, 5) for xb in ZX] + [(105, G + 1, 0), (7, G + 1, -6), (72, G + 1, -9)]
for c in NPC_CELLS: g.S(*c, 'air')
# ---- z 1200 줄로 옮기기
g.E = {(x, y, z + Z): b for (x, y, z), b in g.E.items()}
g.BE = {(x, y, z + Z): b for (x, y, z), b in g.BE.items()}
g.inside = {(x, z + Z): h for (x, z), h in g.inside.items()}
BTNS = {k: [(x, z + Z) for x, z in v] for k, v in BTNS.items()}
PXZ = {k: {p: (SLOT(ZX[k - 1], *p)[0], SLOT(ZX[k - 1], *p)[1] + Z) for p in PADS[k]} for k in PADS}
CHK = [(x, y, z + Z) for x, y, z in CHK]
if __name__ == '__main__':
    tl = g.templates(f'{OUT}/data/{NS}/structure', 'eg7_', 48)
    json.dump({'tiles': tl, 'bbox': g.bbox(), 'btn': BTNS, 'chk': CHK}, open('/tmp/eg/g7_meta.json', 'w'))
    print('relight left', LEFT, 'tiles', len(tl), 'bbox', g.bbox(), 'blocks', len(g.E), 'chk', len(CHK), 'pads', {k: len(v) for k, v in PADS.items()}, 'sol', {k: len(v) for k, v in SOL.items()})

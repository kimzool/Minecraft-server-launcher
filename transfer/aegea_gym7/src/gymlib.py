# -*- coding: utf-8 -*-
"""알비아 체육관 공통 도구: 구획(방) 짓기, 구조물(.nbt) 쓰기, 대기열·입장·나가기 함수, 관장·관원(rctmod), 배지"""
import sys, os, json, gzip, math, hashlib
sys.path.insert(0, '/tmp/eg')
import nbtlib
DIM = 'cbv:aegea_gym'; NS = 'cbv_aegea'
def h01(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16) / 0xffffffff
def pick(x, y, z, opts, salt=0):
    r = h01(x, y, z, salt); t = sum(w for _, w in opts); a = 0
    for b, w in opts:
        a += w / t
        if r <= a: return b
    return opts[-1][0]
def nm(b): return b.split('[')[0]
def props(b):
    if '[' not in b: return {}
    return dict(kv.split('=') for kv in b[:-1].split('[')[1].split(','))
LIGHT = 'light[level=15,waterlogged=false]'
def T(text, color='white', bold=False): return json.dumps({"text": text, "color": color, "bold": bold, "italic": False}, ensure_ascii=False)
def sign_be(lines, color='black'):
    msg = [json.dumps({'text': t}, ensure_ascii=False) for t in (list(lines) + ['', '', '', ''])[:4]]
    side = lambda m: ('c', {'messages': ('list', ('str', m)), 'color': ('str', color), 'has_glowing_text': ('b', 0)})
    return {'front_text': side(msg), 'back_text': side(msg), 'is_waxed': ('b', 1)}

class Gym:
    def __init__(s, key, G=64):
        s.key = key; s.G = G; s.E = {}; s.BE = {}; s.inside = {}; s.secs = []; s.free = []
    def S(s, x, y, z, b): s.E[(x, y, z)] = b
    def get(s, x, y, z): return s.E.get((x, y, z), 'air')
    def fill(s, x0, y0, z0, x1, y1, z1, b):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1): s.E[(x, y, z)] = b
    def sec(s, name, x0, x1, z0, z1, h):
        s.secs.append((name, x0, x1, z0, z1, h))
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): s.inside[(x, z)] = h
    def shell(s, wall, base='stone_bricks', band='honeycomb_block', pillar='stripped_oak_log[axis=y]', roofglass='glass', roofframe='oak_planks', floor='moss_block'):
        G = s.G; s.wallh = {}
        for (x, z), h in s.inside.items():
            s.S(x, G - 1, z, 'dirt'); s.S(x, G - 2, z, 'stone'); s.S(x, G, z, floor)
            for y in range(G + 1, G + h + 1): s.S(x, y, z, 'air')
            s.S(x, G + h + 1, z, roofframe if (x % 4 == 0 or z % 4 == 0) else roofglass)
        for (x, z), h in s.inside.items():
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    k = (x + dx, z + dz)
                    if k in s.inside: continue
                    s.wallh[k] = max(s.wallh.get(k, 0), h)
        for (x, z), h in s.wallh.items():
            s.S(x, G - 1, z, 'stone'); s.S(x, G, z, base)
            corner = sum(((x + a, z + c) in s.wallh) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))) != 2 or not (((x + 1, z) in s.wallh and (x - 1, z) in s.wallh) or ((x, z + 1) in s.wallh and (x, z - 1) in s.wallh))
            pil = corner or (x % 6 == 0 and (x, z + 1) not in s.wallh) or (z % 6 == 0 and (x + 1, z) not in s.wallh)
            for y in range(G + 1, G + h + 1):
                s.S(x, y, z, pillar if pil else (wall(x, y, z) if callable(wall) else wall))
            s.S(x, G + h + 1, z, band)
    def door(s, x, z0, z1, h=3, b='air'):
        for z in range(z0, z1 + 1):
            for y in range(s.G + 1, s.G + 1 + h): s.S(x, y, z, b)
    def lights(s, step=3, ys=(3,), skip=lambda x, z: False):
        G = s.G
        for (x, z), h in s.inside.items():
            if x % step or z % step or skip(x, z): continue
            for dy in ys:
                if dy <= h and s.get(x, G + dy, z) == 'air': s.S(x, G + dy, z, LIGHT)
    def sign(s, x, y, z, rot, lines, wood='oak'):
        s.S(x, y, z, f'{wood}_sign[rotation={rot},waterlogged=false]'); s.BE[(x, y, z)] = dict(sign_be(lines), id=('str', 'minecraft:sign'))
    def wsign(s, x, y, z, facing, lines, wood='oak'):
        s.S(x, y, z, f'{wood}_wall_sign[facing={facing},waterlogged=false]'); s.BE[(x, y, z)] = dict(sign_be(lines), id=('str', 'minecraft:sign'))
    def bbox(s):
        xs = [k[0] for k in s.E]; ys = [k[1] for k in s.E]; zs = [k[2] for k in s.E]
        return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)
    # ---------- 구조물 파일
    def templates(s, outdir, tag, TS=48):
        x0, y0, z0, x1, y1, z1 = s.bbox(); out = []
        for tx in range(x0, x1 + 1, TS):
            for tz in range(z0, z1 + 1, TS):
                bx1, bz1 = min(tx + TS - 1, x1), min(tz + TS - 1, z1)
                pal = {}; blocks = []
                for x in range(tx, bx1 + 1):
                    for z in range(tz, bz1 + 1):
                        for y in range(y0, y1 + 1):
                            b = s.E.get((x, y, z))
                            if b is None: continue
                            n = nm(b); n = n if ':' in n else 'minecraft:' + n
                            key = (n, tuple(sorted(props(b).items())))
                            if key not in pal: pal[key] = len(pal)
                            ent = {'pos': ('list', ('i', [x - tx, y - y0, z - tz])), 'state': ('i', pal[key])}
                            if (x, y, z) in s.BE: ent['nbt'] = ('c', s.BE[(x, y, z)])
                            blocks.append(('c', ent))
                if not blocks: continue
                pl = []
                for (n, pr), i in sorted(pal.items(), key=lambda kv: kv[1]):
                    c = {'Name': ('str', n)}
                    if pr: c['Properties'] = ('c', {k: ('str', v) for k, v in pr})
                    pl.append(c)
                root = {'DataVersion': ('i', 3955), 'size': ('list', ('i', [bx1 - tx + 1, y1 - y0 + 1, bz1 - tz + 1])),
                        'entities': ('list', ('c', [])), 'palette': ('list', ('c', pl)), 'blocks': ('list', ('c', [b[1] for b in blocks]))}
                name = f'{tag}{len(out)}'
                os.makedirs(outdir, exist_ok=True)
                open(f'{outdir}/{name}.nbt', 'wb').write(gzip.compress(nbtlib.dumps(root), 6))
                out.append((name, tx, y0, tz, bx1, y1, bz1))
        return out

# ---------- 데이터팩 파일 쓰기
class Pack:
    def __init__(s, root):
        s.root = root
    def w(s, p, t):
        p = f'{s.root}/{p}'; os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8', newline='\n').write(t if isinstance(t, str) else json.dumps(t, ensure_ascii=False, indent=1))
    def fn(s, name, *lines):
        L = []
        for l in lines:
            if l is None: continue
            if isinstance(l, (list, tuple)): L += [x for x in l if x is not None]
            else: L.append(l)
        s.w(f'data/{NS}/function/{name}.mcfunction', '\n'.join(L) + '\n')
    def adv(s, name, obj): s.w(f'data/{NS}/advancement/{name}.json', obj)

def defeat(tids): return {"trigger": "rctmod:defeat_count", "conditions": {"count": 1, "trainer_ids": list(tids)}}

# ---------- rctmod 트레이너 (팀, 대사, 종류)
def trainer_files(pk, tid, name, identity, team, dialog, kind='normal', bag=None, item_uses=0, margin=0.5, loot='gym'):
    pk.w(f'data/rctmod/trainers/{tid}.json', {"name": {"literal": name}, "identity": identity, "ai": {"type": "rct", "data": {"maxSelectMargin": margin}},
         "battleRules": {"maxItemUses": item_uses}, "bag": bag or [], "team": team})
    pk.w(f'data/rctmod/mobs/trainers/single/{tid}.json', {"type": kind, "series": [], "optional": True, "requiredDefeats": [], "spawnWeightFactor": 0,
         "maxTrainerDefeats": -1, "maxTrainerWins": -1, "battleCooldownTicks": 100, "biomeTagWhitelist": [], "biomeTagBlacklist": []})
    pk.w(f'data/rctmod/dialogs/trainers/single/{tid}.json', {k: [{"translatable": t} for t in (v if isinstance(v, list) else [v])] for k, v in dialog.items()})
    pk.w(f'data/rctmod/loot_table/trainers/single/{tid}.json', {"pools": [{"rolls": 1, "entries": [{"type": "minecraft:loot_table", "value": "cbv:trainers/gym"}]}]} if loot == 'gym' else {"pools": []})
def mon(species, level, moves, ability, nature='hardy', iv=8, item=None, gender=None):
    m = {"species": species, "level": level, "nature": nature, "ability": ability, "moveset": moves, "ivs": {k: iv for k in ('hp', 'atk', 'def', 'spa', 'spd', 'spe')}}
    if item: m["heldItem"] = [item]
    if gender: m["gender"] = gender
    return m
def summon_trainer(tid, x, y, z, yaw):
    return [f'execute in {DIM} positioned {x}.5 {y} {z}.5 rotated {yaw} 0 run rctmod trainer summon_persistent {tid} ~ ~ ~',
            f'execute in {DIM} positioned {x}.5 {y} {z}.5 as @e[type=rctmod:trainer,distance=..1.5,limit=1,sort=nearest] run data merge entity @s {{NoAI:1b,Invulnerable:1b,Rotation:[{yaw}f,0f],PersistenceRequired:1b,Tags:["cbv.egym"]}}']

# ---------- 빛 계산 (블록 빛만, 하늘빛 무시) 후 어두운 칸 위에 빛 블록 추가
TRANSP = ('air', 'light', 'barrier', 'lever', 'lantern', 'poppy', 'red_tulip', 'dandelion', 'cornflower', 'blue_orchid', 'water', 'allium', 'oxeye_daisy', 'azure_bluet', 'pink_tulip', 'lily_of_the_valley', 'orange_tulip', 'white_tulip', 'dead_bush', 'short_grass', 'fern', 'moss_carpet', 'flowering_azalea_leaves', 'azalea_leaves', 'glass', 'lime_stained_glass')
def _tr(b):
    n = nm(b)
    return n in TRANSP or n.endswith(('_sign', '_stairs', '_slab', '_carpet', '_pane', '_fence', '_wall')) or n.startswith('potted_')
def relight(g, cells, need=11, hy=3):
    import collections
    for it in range(6):
        lv = {}
        q = collections.deque()
        for p, b in g.E.items():
            n = nm(b)
            if n == 'light': lv[p] = 15; q.append(p)
            elif n == 'lantern': lv[p] = 15; q.append(p)
        while q:
            p = q.popleft(); v = lv[p] - 1
            if v <= 0: continue
            x, y, z = p
            for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                r = (x+d[0], y+d[1], z+d[2])
                b = g.E.get(r)
                if b is None or not _tr(b): continue
                if lv.get(r, 0) < v: lv[r] = v; q.append(r)
        bad = [c for c in cells if lv.get(c, 0) < need]
        if not bad: return 0
        for (x, y, z) in bad:
            for dy in (hy, hy - 1, hy + 1, 1):
                p = (x, y - 1 + dy, z)
                if g.E.get(p) == 'air': g.E[p] = LIGHT; break
    return len(bad)

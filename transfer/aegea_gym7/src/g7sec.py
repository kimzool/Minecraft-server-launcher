# ---------------------------------------------------------------- 체육관 7: 별자리 순간이동 (egpack.py 안에서 exec)
GYMS[7]['loaded'] = 'positioned 0 64 1200 if loaded 0 64 1200 if loaded 25 64 1200 if loaded 45 64 1200 if loaded 65 64 1200 if loaded 95 64 1200'
queue(7)
F7 = f'{NS}:eg/g7'; Z7 = M7.Z
DOORS7 = M7.DOORS
BTN7 = 'minecraft:' + M7.BTN
pk.w(f'data/{NS}/tags/block/g7pad.json', {"values": [f'minecraft:{c}_concrete' for c in M7.COLORS]})
pk.fn('eg/g7/close', *[f'execute in {DIM} run fill {xw} {G+1} {Z7-1} {xw} {G+3} {Z7+1} minecraft:{M7.DOORB}' for xw in DOORS7])
def g7init(k):
    L = [f'setblock {M7.PXZ[k][p][0]} {G} {M7.PXZ[k][p][1]} minecraft:{M7.PCOL[k][p]}_concrete' for p in sorted(M7.PADS[k], key=M7.PADS[k].get)]
    L += [f'setblock {bx} {G+2} {bz} {BTN7}' for bx, bz in M7.BTNS[k]]
    L += [f'scoreboard players set #g7.s{k}_{i} cbv.eg 0' for i in range(len(M7.BTNS[k]))]
    return L
rw = [f'function {F7}/close']
for k in (1, 2, 3):
    pk.fn(f'eg/g7/init{k}', *g7init(k)); rw.append(f'execute in {DIM} run function {F7}/init{k}')
pk.fn('eg/g7/reset_world', *rw)
TAGS7 = [f'tag @s remove cbv.eg7{t}{k}' for t in 'dbg' for k in (1, 2, 3)]
pk.fn('eg/g7/reset', 'scoreboard players set @s cbv.eg7p 0', *TAGS7, f'function {F7}/close')
pk.fn('eg/g7/kick', 'tag @s remove cbv.egch7', 'scoreboard players set @s cbv.eg7p 0', *TAGS7,
      f'execute at @s if dimension {DIM} in {TOWN} run tp @s {GYMS[7]["lobby_ret"]}', 'tag @s remove cbv.eglost')
pk.fn('eg/g7/idle', 'scoreboard players set #p cbv.eg 0',
      *[f'execute if entity @s[tag=cbv.eg7d{i}] run scoreboard players add #p cbv.eg {i * 1000}' for i in (1, 2, 3)],
      *[f'execute if entity @s[tag=cbv.eg7g{i}] run scoreboard players add #p cbv.eg {i * 100}' for i in (1, 2, 3)],
      *[f'execute if entity @s[advancements={{{NS}:eg7/t{i}=true}}] run scoreboard players add #p cbv.eg {i * 10000}' for i in (1, 2, 3)],
      'execute store result score #x cbv.eg run data get entity @s Pos[0]', 'scoreboard players operation #p cbv.eg += #x cbv.eg',
      'execute store result score #x cbv.eg run data get entity @s Pos[2]', 'scoreboard players operation #p cbv.eg += #x cbv.eg',
      'scoreboard players operation #p cbv.eg += #g7.push cbv.eg',
      'execute if score #p cbv.eg = #g7.prog cbv.eg run scoreboard players add #g7.idle cbv.eg 1',
      'execute unless score #p cbv.eg = #g7.prog cbv.eg run scoreboard players set #g7.idle cbv.eg 0',
      'scoreboard players operation #g7.prog cbv.eg = #p cbv.eg',
      f'execute if score #g7.idle cbv.eg matches 1500 run {tell("5분 동안 더 진행이 없으면 체육관 밖으로 나가요.", "yellow")}',
      f'execute if score #g7.idle cbv.eg matches 1800.. run {tell("30분 동안 진행이 없어서 도전이 끝났어요.", "gray")}',
      f'execute if score #g7.idle cbv.eg matches 1800.. run function {F7}/out')
RB7 = {k: box(M7.ZX[k-1], M7.ZX[k-1] + 18, G, Z7 - 9, Z7 + 9, 7) for k in (1, 2, 3)}
TRN7 = {k: M7.TR[k][1].split()[-1] for k in (1, 2, 3)}
JOSA7 = {'멜리사': '와', '오르페우스': '와', '네스토르': '와'}
show = []; pt = []
for k in (1, 2, 3):
    xb = M7.ZX[k - 1]; xw = xb + 19; L = []; nb = len(M7.BTNS[k]); ids = M7.PADS[k]; pxz = M7.PXZ[k]
    pk.fn(f'eg/g7/show{k}',
          f'execute if entity @s[tag=cbv.eg7d{k}] run return run title @s actionbar {T(f"{k}번 별 방 · 문이 열렸어요", "green")}',
          f'execute if entity @s[tag=cbv.eg7g{k}] run return run title @s actionbar {T(f"{k}번 별 방 · 출구에 닿았어요! 관원 {TRN7[k]}{JOSA7[TRN7[k]]} 겨뤄 이기세요", "gold")}',
          f'title @s actionbar ["",{{"text":"{k}번 별 방  ","color":"light_purple"}},{{"text":"같은 색 별판끼리 순간이동. 동쪽 가운데 방 출구로","color":"white"}},{{"text":"{"   수정 구슬 버튼: 별판 두 개 색 바꾸기" if nb else ""}","color":"gray"}}]')
    show.append(f'execute if entity @s[{RB7[k]}] run return run function {F7}/show{k}')
    # 짝 찾기: 손잡이 상태에 따라
    fixed = {}
    for a, b in M7.ROOMS[k]['fixed']: fixed[a] = b; fixed[b] = a
    gp = {}
    for i, (a, b, c, d) in enumerate(M7.GRP[k]):
        for p, s0, s1 in ((a, b, d), (b, a, c), (c, d, b), (d, c, a)): gp[p] = (i, s0, s1)
    for p, pid in ids.items():
        x, z = pxz[p]
        L.append(f'execute if entity @s[{box(x, x, G + 1, z, z)}] unless score @s cbv.eg7p matches {pid} run return run function {F7}/w{k}_{pid}')
        if p in fixed:
            body = [f'function {F7}/to{k}_{ids[fixed[p]]}']
        else:
            i, s0, s1 = gp[p]
            body = [f'execute if score #g7.s{k}_{i} cbv.eg matches 1 run return run function {F7}/to{k}_{ids[s1]}', f'function {F7}/to{k}_{ids[s0]}']
        pk.fn(f'eg/g7/w{k}_{pid}', 'particle minecraft:portal ~ ~0.8 ~ 0.3 0.6 0.3 0.6 30 normal @s', *body)
        pk.fn(f'eg/g7/to{k}_{pid}', f'tp @s {x}.5 {G+1} {z}.5 ~ ~', f'scoreboard players set @s cbv.eg7p {pid}', 'scoreboard players add #g7.push cbv.eg 1',
              'playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.6 1.3', f'particle minecraft:reverse_portal {x}.5 {G+1.5} {z}.5 0.3 0.6 0.3 0.05 30 normal @s')
    L.append(f'execute unless block ~ {G} ~ #{NS}:g7pad run scoreboard players set @s cbv.eg7p 0')
    # 출구
    L.append(f'execute unless entity @s[tag=cbv.eg7g{k}] if entity @s[{box(xb + 16, xb + 16, G + 1, Z7 - 1, Z7 + 1, 2)}] run function {F7}/goal{k}')
    pk.fn(f'eg/g7/goal{k}', f'tag @s add cbv.eg7g{k}', 'scoreboard players add #g7.push cbv.eg 1',
          'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.6', 'particle minecraft:end_rod ~ ~1 ~ 0.6 0.8 0.6 0.02 30 normal @s',
          f'tellraw @s {T(f"별길을 따라 출구에 닿았어요! 관원 {TRN7[k]}{JOSA7[TRN7[k]]} 겨뤄 이기면 다음 방 문이 열려요.", "gold")}', f'function {F7}/show')
    # 수정 구슬
    for i, (bx, bz) in enumerate(M7.BTNS[k]):
        a, b, c, d = M7.GRP[k][i]; ca, cc = M7.PCOL[k][a], M7.PCOL[k][c]
        (bx_, bz_), (dx_, dz_) = pxz[b], pxz[d]
        L.append(f'execute if block {bx} {G+2} {bz} minecraft:polished_blackstone_button[powered=true] run function {F7}/press{k}_{i}')
        pk.fn(f'eg/g7/on{k}_{i}', f'setblock {bx_} {G} {bz_} minecraft:{cc}_concrete', f'setblock {dx_} {G} {dz_} minecraft:{ca}_concrete', f'scoreboard players set #g7.s{k}_{i} cbv.eg 1')
        pk.fn(f'eg/g7/off{k}_{i}', f'setblock {bx_} {G} {bz_} minecraft:{ca}_concrete', f'setblock {dx_} {G} {dz_} minecraft:{cc}_concrete', f'scoreboard players set #g7.s{k}_{i} cbv.eg 0')
        pk.fn(f'eg/g7/press{k}_{i}', f'setblock {bx} {G+2} {bz} {BTN7}', 'scoreboard players add #g7.push cbv.eg 1',
              f'execute if score #g7.s{k}_{i} cbv.eg matches 1 run return run function {F7}/flip{k}_{i}b',
              f'function {F7}/on{k}_{i}', f'function {F7}/flipfx{k}_{i}')
        pk.fn(f'eg/g7/flip{k}_{i}b', f'function {F7}/off{k}_{i}', f'function {F7}/flipfx{k}_{i}')
        pk.fn(f'eg/g7/flipfx{k}_{i}', *[f'particle minecraft:end_rod {x}.5 {G+1.2} {z}.5 0.3 0.3 0.3 0.01 8 normal @a[tag=cbv.egch7]' for x, z in (pxz[b], pxz[d])],
              f'playsound minecraft:block.amethyst_block.resonate master @a[tag=cbv.egch7] {bx} {G+2} {bz} 1 1.2',
              f'title @s actionbar {T("수정 구슬이 울리며 별판 두 개의 색이 서로 바뀌었어요.", "light_purple")}')
    db = box(xw - 2, xw - 1, G + 1, Z7 - 1, Z7 + 1)
    L.append(f'execute unless entity @s[tag=cbv.eg7d{k}] unless entity @s[tag=cbv.eg7b{k}] if entity @s[{db}] run function {F7}/door{k}')
    L.append(f'execute if entity @s[tag=cbv.eg7b{k}] unless entity @s[{db}] run tag @s remove cbv.eg7b{k}')
    pk.fn(f'eg/g7/pt{k}', *L)
    pt.append(f'execute if entity @s[{RB7[k]}] run return run function {F7}/pt{k}')
    pk.fn(f'eg/g7/door{k}', f'tag @s add cbv.eg7b{k}',
          f'execute unless entity @s[advancements={{{NS}:eg7/t{k}=true}}] run playsound minecraft:block.note_block.bass master @s ~ ~ ~ 0.8 0.7',
          f'execute unless entity @s[advancements={{{NS}:eg7/t{k}=true}}] run return run {tell(f"자수정 문이 꿈쩍도 하지 않아요. 먼저 관원 {TRN7[k]}{JOSA7[TRN7[k]]} 겨뤄 이기세요.", "yellow")}',
          f'function {F7}/open{k}')
    pk.fn(f'eg/g7/open{k}', f'tag @s add cbv.eg7d{k}', f'fill {xw} {G+1} {Z7-1} {xw} {G+3} {Z7+1} minecraft:air',
          f'particle minecraft:portal {xw}.5 {G+2} {Z7}.5 0.4 1 1.2 0.5 80 normal @s',
          'playsound minecraft:block.amethyst_block.break master @s ~ ~ ~ 1 0.8', 'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.6',
          f'title @s actionbar {T("자수정 문이 열렸어요!" if k < 3 else "마지막 문이 열렸어요! 관장 카산드라가 기다려요.", "green")}')
pk.fn('eg/g7/show', *show)
pk.fn('eg/g7/ptick', f'execute unless dimension {DIM} run return 0', *pt)
for k in (1, 2, 3): pk.adv(f'eg7/t{k}', {"criteria": {"win": defeat([M7.TR[k][0]] + [M7.TR[k][0] + s for s in ('_t2', '_t3')])}})

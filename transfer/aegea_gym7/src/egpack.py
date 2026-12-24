# -*- coding: utf-8 -*-
"""에게아 체육관 데이터팩 cbv_aegea_gym: 공통 틀(eg) + 미르토스 체육관(eg/g1) + 배지(ebadge) + 트레이너(rctmod)
알비아 체육관 틀(cbv_albia:ag)과 같은 방식. 점수판·태그는 모두 cbv.eg* / cbv.ebadges 로 따로 써서 알비아와 섞이지 않아요.
체육관을 더할 때는 GYMS 에 한 줄 + 퍼즐 함수만 더하면 돼요."""
import sys, json, os, shutil, glob
sys.path.insert(0, '/tmp/eg')
import eg1 as M
import eg2 as M2
import eg3 as M3
import eg4 as M4
import eg5 as M5
import eg6 as M6
import eg7 as M7
from gymlib import *
from chk_mon import check
G = M.G
OUT = M.OUT
pk = Pack(OUT)
def tell(t, c='white', b=False): return f'tellraw @s {T(t, c, b)}'
SEL = lambda b: 'x=%d,y=%d,z=%d,dx=%d,dy=%d,dz=%d' % b
TOWN = 'cbv:aegea'
# 미르토스 체육관 로비: 뒤벽 가운데 짙은 참나무 문 (520, 78~79, 1048). 그 앞 칸(520, 78, 1049)에 서면 들어가요.
GYMS = {1: dict(name='미르토스 체육관', city='미르토스', z=0, box=(-4, 55, -16, 116, 30, 32), spawn='3.5 %d 0.5 -90 0' % (G + 1),
                lobby_ret='520.5 78 1056.5 180 0', lobby_wait='520.5 78 1052.5 180 0',
                trybox='x=519.3,y=78,z=1049.3,dx=1.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=-1,dx=2,dy=2,dz=2' % (G + 1),
                door_hint='로비 안쪽 짙은 나무 문 앞', leader='e_g1_daphne', leader_name='다프니',
                trainers=[M.TR[k][0] for k in (1, 2, 3)])}
GYMS[2] = dict(name='페트라 체육관', city='페트라', z=200, box=(-4, 55, 184, 116, 30, 32), spawn='3.5 %d 200.5 -90 0' % (G + 1),
               lobby_ret='770.5 94 1176.5 180 0', lobby_wait='770.5 94 1172.5 180 0',
               trybox='x=769.3,y=94,z=1169.3,dx=2.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=199,dx=2,dy=2,dz=2' % (G + 1),
               door_hint='신전 안쪽 짙은 나무 문 앞', leader='e_g2_petros', leader_name='페트로스',
               trainers=[M2.TR[k][0] for k in (1, 2, 3)])
# 칼리포르토 체육관 로비: 뒤벽 가운데 짙은 참나무 문 (1080, 74~75, 990). 그 앞 칸(1080, 74, 991)에 서면 들어가요. 로비 가운데 물길(x 1079~1081, z 993~1004)은 피해서 돌려보내요
GYMS[3] = dict(name='칼리포르토 체육관', city='칼리포르토', z=400, box=(-4, 55, 384, 116, 30, 32), spawn='3.5 %d 400.5 -90 0' % (G + 1),
               lobby_ret='1077.5 74 998.5 180 0', lobby_wait='1077.5 74 994.5 180 0',
               trybox='x=1079.3,y=74,z=991.3,dx=2.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=399,dx=2,dy=2,dz=2' % (G + 1),
               door_hint='신전 안쪽 짙은 나무 문 앞', leader='e_g3_tethys', leader_name='테티스',
               trainers=[M3.TR[k][0] for k in (1, 2, 3)])
# 테라 체육관 로비: 뒤벽 가운데 짙은 참나무 문 (1490, 97~98, 1072). 그 앞 칸(1490, 97, 1073)에 서면 들어가요
GYMS[4] = dict(name='테라 체육관', city='테라', z=600, box=(-4, 55, 584, 116, 30, 32), spawn='3.5 %d 600.5 -90 0' % (G + 1),
               lobby_ret='1490.5 97 1082.5 180 0', lobby_wait='1490.5 97 1078.5 180 0',
               trybox='x=1489.3,y=97,z=1073.3,dx=2.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=599,dx=2,dy=2,dz=2' % (G + 1),
               door_hint='대장간 신전 안쪽 짙은 나무 문 앞', leader='e_g4_hestia', leader_name='헤스티아',
               trainers=[M4.TR[k][0] for k in (1, 2, 3)])
# 아레나 체육관: 콜로세움 정문 복도 끝 짙은 참나무 문 (880, 83~84, 593). 그 앞 칸(880, 83, 594)에 서면 들어가요. 복도는 x 878~882, z 594~602
GYMS[5] = dict(name='아레나 체육관', city='아레나시티', z=800, box=(-4, 55, 784, 116, 30, 32), spawn='3.5 %d 800.5 -90 0' % (G + 1),
               lobby_ret='880.5 83 601.5 180 0', lobby_wait='880.5 83 598.5 180 0',
               trybox='x=879.3,y=83,z=594.3,dx=2.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=799,dx=2,dy=2,dz=2' % (G + 1),
               door_hint='콜로세움 정문 복도 끝 짙은 나무 문 앞', leader='e_g5_leonidas', leader_name='레오니다스',
               trainers=[M5.TR[k][0] for k in (1, 2, 3)])
# 아이올로스 체육관: 바람 신전 남쪽 짙은 참나무 문 (1460, 81~82, 396). 그 앞 칸(1460, 81, 397, 회랑)에 서면 들어가요
GYMS[6] = dict(name='아이올로스 체육관', city='아이올로스시티', z=1000, box=(-4, 55, 984, 116, 30, 32), spawn='3.5 %d 1000.5 -90 0' % (G + 1),
               lobby_ret='1460.5 80 406.5 180 0', lobby_wait='1460.5 80 402.5 180 0',
               trybox='x=1459.3,y=81,z=397.3,dx=2.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=999,dx=2,dy=2,dz=2' % (G + 1),
               door_hint='바람 신전 남쪽 짙은 나무 문 앞', leader='e_g6_zephyros', leader_name='제피로스',
               trainers=[M6.TR[k][0] for k in (1, 2, 3)])
# 델포스 체육관: 별의 관측탑 남쪽 짙은 참나무 문 (330, 110~111, 624). 그 앞 칸(330, 110, 625)에 서면 들어가요
GYMS[7] = dict(name='델포스 체육관', city='델포스시티', z=1200, box=(-4, 55, 1184, 116, 30, 32), spawn='3.5 %d 1200.5 -90 0' % (G + 1),
               lobby_ret='330.5 109 633.5 180 0', lobby_wait='330.5 109 629.5 180 0',
               trybox='x=329.3,y=110,z=625.3,dx=1.4,dy=1,dz=0.4', quitbox='x=-3,y=%d,z=1199,dx=2,dy=2,dz=2' % (G + 1),
               door_hint='별의 관측탑 남쪽 짙은 나무 문 앞', leader='e_g7_cassandra', leader_name='카산드라',
               trainers=[M7.TR[k][0] for k in (1, 2, 3)])
# ---------------------------------------------------------------- pack
pk.w('pack.mcmeta', {"pack": {"pack_format": 48, "description": "CBV 에게아 체육관 (미르토스, 페트라, 칼리포르토, 테라, 아레나시티, 아이올로스시티, 델포스시티)"}})
pk.w('data/minecraft/tags/function/tick.json', {"values": [f"{NS}:eg/tick"]})
pk.w('data/minecraft/tags/function/load.json', {"values": [f"{NS}:eg/load"]})
pk.w(f'data/{NS}/predicate/eg/flying.json', {"condition": "minecraft:entity_properties", "entity": "this", "predicate": {"flags": {"is_flying": True}}})
# ---------------------------------------------------------------- 공통
load = ['scoreboard objectives add cbv.eg dummy', 'scoreboard objectives add cbv.egd deathCount',
        'scoreboard objectives add cbv.eglv minecraft.custom:minecraft.leave_game', 'scoreboard objectives add cbv.egch minecraft.used:minecraft.chorus_fruit',
        'scoreboard objectives add cbv.eglt dummy', 'scoreboard objectives add cbv.ebadges dummy', 'scoreboard objectives add cbv.eg1p dummy', 'scoreboard objectives add cbv.eg2p dummy', 'scoreboard objectives add cbv.eg2c dummy', 'scoreboard players add #g2.push cbv.eg 0', 'scoreboard objectives add cbv.eg3p dummy', 'scoreboard players add #g3.push cbv.eg 0', 'scoreboard objectives add cbv.eg4p dummy', 'scoreboard players add #g4.push cbv.eg 0', 'scoreboard objectives add cbv.eg5p dummy', 'scoreboard players add #g5.push cbv.eg 0', 'scoreboard objectives add cbv.eg6p dummy', 'scoreboard players add #g6.push cbv.eg 0', 'scoreboard objectives add cbv.eg7p dummy', 'scoreboard players add #g7.push cbv.eg 0',
        'execute unless score #q.next cbv.eg matches 0.. run scoreboard players set #q.next cbv.eg 0', 'scoreboard players set #t cbv.eg 0']
for n in GYMS:
    load += [f'scoreboard objectives add cbv.egq{n} dummy',
             f'execute unless score #g{n}.busy cbv.eg matches 0..1 run scoreboard players set #g{n}.busy cbv.eg 0',
             f'execute unless score #g{n}.hold cbv.eg matches 0.. run scoreboard players set #g{n}.hold cbv.eg 0']
pk.fn('eg/load', *load)
tick = [f'execute as @a[scores={{cbv.eglv=1..}}] run function {NS}:eg/join',
        f'execute in {DIM} run kill @e[type=minecraft:ender_pearl,distance=0..]',
        f'execute in {DIM} as @a[distance=0..,scores={{cbv.egch=1..}}] run function {NS}:eg/chorus']
for n, g in GYMS.items(): tick.append(f'execute in {TOWN} as @a[{g["trybox"]},gamemode=!spectator] run function {NS}:eg/g{n}/try')
for n, g in GYMS.items(): tick.append(f'execute in {DIM} as @a[tag=cbv.egch{n},{g["quitbox"]}] run function {NS}:eg/g{n}/quit')
for n, g in GYMS.items(): tick.append(f'execute if score #g{n}.busy cbv.eg matches 1 in {DIM} as @a[tag=cbv.egch{n},distance=0..] at @s run function {NS}:eg/g{n}/ptick')
tick += ['scoreboard players add #t cbv.eg 1', f'execute if score #t cbv.eg matches 20.. run function {NS}:eg/sec']
pk.fn('eg/tick', *tick)
pk.fn('eg/sec', 'scoreboard players set #t cbv.eg 0',
      f'execute in {DIM} as @a[distance=0..,gamemode=!creative,gamemode=!spectator] run function {NS}:eg/noflight',
      *[f'function {NS}:eg/g{n}/sec' for n in GYMS],
      f'execute in {DIM} as @a[distance=0..,gamemode=!creative,gamemode=!spectator] at @s run function {NS}:eg/stray')
join = ['scoreboard players set @s cbv.eglv 0']
for n, g in GYMS.items():
    join += [f'scoreboard players reset @s cbv.egq{n}',
             f'execute if entity @s[tag=cbv.egch{n}] run {tell(f"접속이 끊겨서 {g["name"]} 도전이 끝났어요. 다시 도전하려면 {g["door_hint"]}에 서세요.", "gray")}',
             f'execute if entity @s[tag=cbv.egch{n}] run function {NS}:eg/g{n}/kick']
for n, g in sorted(GYMS.items(), reverse=True):
    join.append(f'execute at @s if dimension {DIM} if entity @s[z={g["z"] - 100},dz=200] in {TOWN} run tp @s {g["lobby_ret"]}')
join.append(f'execute at @s if dimension {DIM} in {TOWN} run tp @s {GYMS[1]["lobby_ret"]}')
pk.fn('eg/join', *join)
pk.fn('eg/chorus', 'scoreboard players set @s cbv.egch 0', tell('체육관 안에서는 순간이동할 수 없어요.', 'red'), f'function {NS}:eg/stray_back')
pk.fn('eg/noflight', 'ride @s dismount',
      f'execute if predicate {NS}:eg/flying run {tell("체육관 안에서는 날 수 없어요.", "red")}',
      f'execute if predicate {NS}:eg/flying run function {NS}:eg/stray_back')
stray = [f'execute if entity @s[{SEL(g["box"])}] run return 0' for g in GYMS.values()]
stray += [f'execute if entity @s[tag=cbv.egch{n}] run return run tp @s {g["spawn"]}' for n, g in GYMS.items()]
stray += [f'execute if entity @s[z={g["z"] - 100},dz=200] in {TOWN} run return run tp @s {g["lobby_ret"]}' for n, g in sorted(GYMS.items(), reverse=True)]
stray.append(f'execute in {TOWN} run tp @s {GYMS[1]["lobby_ret"]}')
pk.fn('eg/stray', *stray)
pk.fn('eg/stray_back', *[f'execute if entity @s[tag=cbv.egch{n}] in {DIM} run tp @s {g["spawn"]}' for n, g in GYMS.items()])
# ---------------------------------------------------------------- 체육관마다 같은 대기열·입장·나가기
def queue(n):
    g = GYMS[n]; N = g['name']; ch = f'cbv.egch{n}'; q = f'cbv.egq{n}'; nx = f'cbv.egnext{n}'; F = f'{NS}:eg/g{n}'
    pk.fn(f'eg/g{n}/try', f'execute if entity @s[tag={ch}] run return run function {F}/send',
          f'execute if score #g{n}.busy cbv.eg matches 1 run return run function {F}/wait',
          f'execute if score #g{n}.hold cbv.eg matches 1.. unless entity @s[tag={nx}] run return run function {F}/wait',
          f'function {F}/start')
    pk.fn(f'eg/g{n}/wait', f'tp @s {g["lobby_wait"]}',
          f'execute unless score @s {q} matches 1.. run scoreboard players add #q.next cbv.eg 1',
          f'execute unless score @s {q} matches 1.. run scoreboard players operation @s {q} = #q.next cbv.eg',
          f'scoreboard players operation #my cbv.eg = @s {q}', 'scoreboard players set #pos cbv.eg 1',
          f'execute as @a[scores={{{q}=1..}}] if score @s {q} < #my cbv.eg run scoreboard players add #pos cbv.eg 1',
          f'execute if score #g{n}.busy cbv.eg matches 1 run tellraw @s ["",{{"selector":"@a[tag={ch}]","color":"yellow"}},{{"text":"님이 {N}에 도전 중이에요. 대기 순서 ","color":"white"}},{{"score":{{"name":"#pos","objective":"cbv.eg"}},"color":"aqua"}},{{"text":"번. 차례가 되면 알려 드릴게요.","color":"white"}}]',
          f'execute unless score #g{n}.busy cbv.eg matches 1 run tellraw @s ["",{{"text":"다음 차례인 분이 들어갈 시간이에요. 잠시만 기다려 주세요. 대기 순서 ","color":"white"}},{{"score":{{"name":"#pos","objective":"cbv.eg"}},"color":"aqua"}},{{"text":"번.","color":"white"}}]',
          'playsound minecraft:block.note_block.bass master @s ~ ~ ~ 0.6 0.8')
    pk.fn(f'eg/g{n}/call', f'tag @s add {nx}', f'scoreboard players set #g{n}.hold cbv.eg 60', 'title @s times 5 60 10',
          f'title @s title {T(N + " 차례예요!", "gold", True)}', f'title @s subtitle {T("60초 안에 " + g["door_hint"] + "에 서세요", "yellow")}',
          tell(f'{N} 차례예요! 60초 안에 {g["door_hint"]}에 서세요.', 'gold'), 'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2')
    pk.fn(f'eg/g{n}/hold', f'scoreboard players remove #g{n}.hold cbv.eg 1',
          f'execute if score #g{n}.hold cbv.eg matches 0 as @a[tag={nx}] run {tell("들어갈 시간이 지나서 순서가 다음 분께 넘어갔어요. 문 앞에 다시 서면 대기열에 들어가요.", "gray")}',
          f'execute if score #g{n}.hold cbv.eg matches 0 as @a[tag={nx}] run scoreboard players reset @s {q}',
          f'execute if score #g{n}.hold cbv.eg matches 0 run tag @a remove {nx}',
          f'execute if score #g{n}.hold cbv.eg matches 0 if score #g{n}.busy cbv.eg matches 0 run function {F}/next')
    pk.fn(f'eg/g{n}/next', 'scoreboard players set #min cbv.eg 2147483647',
          f'execute as @a[scores={{{q}=1..}}] run scoreboard players operation #min cbv.eg < @s {q}',
          'execute if score #min cbv.eg matches 2147483647 run return 0',
          f'execute as @a[scores={{{q}=1..}}] if score @s {q} = #min cbv.eg run function {F}/call')
    pk.fn(f'eg/g{n}/start', f'scoreboard players set #g{n}.busy cbv.eg 1', f'scoreboard players set #g{n}.hold cbv.eg 0', f'scoreboard players set #g{n}.idle cbv.eg 0',
          f'scoreboard players set #g{n}.prog cbv.eg -1', f'scoreboard players set #g{n}.win cbv.eg 0', f'tag @a remove {nx}', f'tag @s add {ch}',
          f'scoreboard players reset @s {q}', 'scoreboard players set @s cbv.egd 0', f'tag @s remove cbv.eghad{n}',
          f'execute if entity @s[advancements={{{NS}:ebadges/badge{n}=true}}] run tag @s add cbv.eghad{n}',
          f'function {F}/reset', *[f'advancement revoke @s only {NS}:eg{n}/t{k}' for k in (1, 2, 3)],
          f'function {F}/send',
          tell(f'{N}에 들어왔어요. 혼자 도전하는 동안 다른 분은 기다려요. 그만두려면 뒤쪽 빨간 나가기 칸으로 걸어가세요. 30분 동안 진행이 없으면 자동으로 나가요.', 'aqua'),
          'playsound minecraft:block.beacon.activate master @s ~ ~ ~ 0.7 1.4',
          f'scoreboard players set #g{n}.rst cbv.eg 1', f'scoreboard players set #g{n}.rstt cbv.eg 0')
    pk.fn(f'eg/g{n}/send', f'execute in {DIM} run tp @s {g["spawn"]}')
    pk.fn(f'eg/g{n}/free', f'scoreboard players set #g{n}.busy cbv.eg 0', f'function {F}/close',
          f'execute in {DIM} as @a[{SEL(g["box"])},gamemode=!creative,gamemode=!spectator] run function {F}/kick', f'function {F}/next')
    pk.fn(f'eg/g{n}/out', f'function {F}/kick', f'function {F}/free')
    pk.fn(f'eg/g{n}/quit', tell(f'{N} 도전을 그만두고 나왔어요.', 'gray'), f'function {F}/out')
    pk.fn(f'eg/g{n}/away', tell(f'{N}을 벗어나서 도전이 끝났어요. 다시 도전하려면 {g["door_hint"]}에 서세요.', 'gray'), f'function {F}/kick',
          f'execute unless entity @a[tag={ch}] run function {F}/free')
    pk.fn(f'eg/g{n}/lost', f'execute unless entity @s[tag={ch}] run return 0', 'tag @s add cbv.eglost', 'scoreboard players set @s cbv.eglt 3',
          'title @s times 5 50 10', f'title @s title {T("관장에게 졌어요", "red", True)}', f'title @s subtitle {T("3초 뒤 로비로 돌아가요", "gray")}',
          tell(f'관장 {g["leader_name"]}에게 져서 도전이 끝났어요. 포켓몬을 회복하고 {g["door_hint"]}에 다시 서면 처음부터 도전할 수 있어요.', 'gray'))
    pk.fn(f'eg/g{n}/won', f'scoreboard players add #g{n}.win cbv.eg 1',
          f'execute if score #g{n}.win cbv.eg matches 1 run {tell("축하해요! 10초 뒤에 체육관 로비로 돌아가요.", "gold", True)}',
          f'execute if score #g{n}.win cbv.eg matches 10.. run function {F}/out')
    pk.fn(f'eg/g{n}/rst', f'function {F}/reset_world', f'scoreboard players set #g{n}.rst cbv.eg 0')
    pk.fn(f'eg/g{n}/sec',
          f'execute if score #g{n}.busy cbv.eg matches 1 unless entity @a[tag={ch}] run function {F}/free',
          f'execute if score #g{n}.busy cbv.eg matches 1 as @a[tag={ch},scores={{cbv.egd=1..}}] run {tell(f"쓰러져서 {N} 도전이 끝났어요.", "gray")}',
          f'execute if score #g{n}.busy cbv.eg matches 1 as @a[tag={ch},scores={{cbv.egd=1..}}] run function {F}/out',
          f'execute as @a[tag={ch}] at @s unless dimension {DIM} run function {F}/away',
          f'execute if score #g{n}.busy cbv.eg matches 1 as @a[tag={ch}] run function {F}/idle',
          f'execute as @a[tag={ch},tag=!cbv.eghad{n},advancements={{{NS}:ebadges/badge{n}=true}}] run function {F}/won',
          f'execute in {DIM} as @a[{SEL(g["box"])},tag=!{ch},gamemode=!creative,gamemode=!spectator] run function {F}/kick',
          f'execute if score #g{n}.hold cbv.eg matches 1.. run function {F}/hold',
          f'execute as @a[tag={ch}] at @s if dimension {DIM} run function {F}/show',
          f'execute if score #g{n}.rst cbv.eg matches 1 run scoreboard players add #g{n}.rstt cbv.eg 1',
          f'execute if score #g{n}.rst cbv.eg matches 1 as @a[tag={ch},limit=1] at @s if dimension {DIM} {g["loaded"]} run function {F}/rst',
          f'execute if score #g{n}.rstt cbv.eg matches 16.. run scoreboard players set #g{n}.rst cbv.eg 0',
          f'scoreboard players remove @a[tag=cbv.eglost,tag={ch}] cbv.eglt 1',
          f'execute as @a[tag=cbv.eglost,tag={ch},scores={{cbv.eglt=..0}}] run function {F}/out')
    pk.fn(f'eg/admin/status{n}', f'tellraw @s ["",{{"text":"에게아 체육관{n} busy="}},{{"score":{{"name":"#g{n}.busy","objective":"cbv.eg"}}}},{{"text":" hold="}},{{"score":{{"name":"#g{n}.hold","objective":"cbv.eg"}}}},{{"text":" 도전자="}},{{"selector":"@a[tag={ch}]"}}]')
    pk.fn(f'eg/admin/reset{n}', f'execute as @a[tag={ch}] run function {F}/out', f'scoreboard players set #g{n}.busy cbv.eg 0', f'scoreboard players set #g{n}.hold cbv.eg 0',
          f'tag @a remove {nx}', f'scoreboard players reset * {q}', f'function {F}/close', tell(f'{N} 상태를 초기화했어요.', 'green'))
# ---------------------------------------------------------------- 체육관 1: 시든 화단 꽃피우기
GYMS[1]['loaded'] = 'positioned 0 64 0 if loaded 0 64 0 if loaded 25 64 0 if loaded 45 64 0 if loaded 65 64 0 if loaded 95 64 0'
queue(1)
F1 = f'{NS}:eg/g1'
def box(x0, x1, y, z0, z1, dy=0):   # 칸 x0..x1, z0..z1 안에 발 중심이 있을 때
    return f'x={x0 + 0.3:.1f},y={y},z={z0 + 0.3:.1f},dx={x1 - x0 - 0.6:.1f},dy={dy},dz={z1 - z0 - 0.6:.1f}'
PL = M.PLOTS; W0 = {k: M.wilted0(k) for k in (1, 2, 3)}
def fills(k, i, bloom):
    sx, sz = PL[k][i]
    if bloom: return [f'fill {sx} {G} {sz} {sx+2} {G} {sz+2} minecraft:grass_block', f'fill {sx} {G+1} {sz} {sx+2} {G+1} {sz+2} minecraft:{M.flower(k, i)}']
    return [f'fill {sx} {G} {sz} {sx+2} {G} {sz+2} minecraft:coarse_dirt', f'fill {sx} {G+1} {sz} {sx+2} {G+1} {sz+2} minecraft:dead_bush']
def count(k):
    return ['scoreboard players set #b cbv.eg 0'] + [f'execute if block {PL[k][i][0]+1} {G} {PL[k][i][1]+1} minecraft:grass_block run scoreboard players add #b cbv.eg 1' for i in range(9)]
DOORS = [34, 54, 74]
pk.fn('eg/g1/close', *[f'execute in {DIM} run fill {xw} {G+1} -1 {xw} {G+3} 1 minecraft:{M.VINE}' for xw in DOORS])
# 처음 상태로 (블록): 문 닫기 + 화단 처음 모양
rw = [f'function {F1}/close']
for k in (1, 2, 3):
    pk.fn(f'eg/g1/init{k}', *[c for i in range(9) for c in fills(k, i, i not in W0[k])])
    rw.append(f'execute in {DIM} run function {F1}/init{k}')
pk.fn('eg/g1/reset_world', *rw)
# 사람 상태
pk.fn('eg/g1/reset', 'scoreboard players set @s cbv.eg1p 0', *[f'tag @s remove cbv.eg1{t}{k}' for t in 'db' for k in (1, 2, 3)], f'function {F1}/close')
pk.fn('eg/g1/kick', 'tag @s remove cbv.egch1', 'scoreboard players set @s cbv.eg1p 0', *[f'tag @s remove cbv.eg1{t}{k}' for t in 'db' for k in (1, 2, 3)],
      f'execute at @s if dimension {DIM} in {TOWN} run tp @s {GYMS[1]["lobby_ret"]}', 'tag @s remove cbv.eglost')
pk.fn('eg/g1/idle', 'scoreboard players set #p cbv.eg 0',
      *[f'execute if entity @s[tag=cbv.eg1d{i}] run scoreboard players add #p cbv.eg {i * 1000}' for i in (1, 2, 3)],
      *[f'execute if entity @s[advancements={{{NS}:eg1/t{i}=true}}] run scoreboard players add #p cbv.eg {i * 10000}' for i in (1, 2, 3)],
      'execute store result score #x cbv.eg run data get entity @s Pos[0]', 'scoreboard players operation #p cbv.eg += #x cbv.eg',
      'execute store result score #x cbv.eg run data get entity @s Pos[2]', 'scoreboard players operation #p cbv.eg += #x cbv.eg',
      'execute if score #p cbv.eg = #g1.prog cbv.eg run scoreboard players add #g1.idle cbv.eg 1',
      'execute unless score #p cbv.eg = #g1.prog cbv.eg run scoreboard players set #g1.idle cbv.eg 0',
      'scoreboard players operation #g1.prog cbv.eg = #p cbv.eg',
      f'execute if score #g1.idle cbv.eg matches 1500 run {tell("5분 동안 더 진행이 없으면 체육관 밖으로 나가요.", "yellow")}',
      f'execute if score #g1.idle cbv.eg matches 1800.. run {tell("30분 동안 진행이 없어서 도전이 끝났어요.", "gray")}',
      f'execute if score #g1.idle cbv.eg matches 1800.. run function {F1}/out')
RB = {k: box(M.ZX[k-1], M.ZX[k-1] + 18, G + 1, -9, 9, 2) for k in (1, 2, 3)}
TRN = {k: M.TR[k][1].split()[-1] for k in (1, 2, 3)}
JOSA = {'소피아': '와', '야니스': '와', '클리오': '와'}
show = []
for k in (1, 2, 3):
    pk.fn(f'eg/g1/show{k}', *count(k),
          f'execute if entity @s[tag=cbv.eg1d{k}] run return run title @s actionbar {T(f"{k}번 정원 · 덩굴 문이 열렸어요", "green")}',
          f'title @s actionbar ["",{{"text":"{k}번 정원  ","color":"gold"}},{{"text":"꽃핀 화단 ","color":"white"}},{{"score":{{"name":"#b","objective":"cbv.eg"}},"color":"green","bold":true}},{{"text":" / 9","color":"white"}}]')
    show.append(f'execute if entity @s[{RB[k]}] run return run function {F1}/show{k}')
pk.fn('eg/g1/show', *show)
pt = []
for k in (1, 2, 3):
    xb = M.ZX[k - 1]; xw = xb + 19
    L = []
    for i in range(9):
        sx, sz = PL[k][i]; code = k * 10 + i + 1
        L.append(f'execute if entity @s[{box(sx, sx + 2, G + 1, sz, sz + 2)}] unless score @s cbv.eg1p matches {code} run function {F1}/step{k}{i}')
        body = [f'scoreboard players set @s cbv.eg1p {code}']
        for j in M.nbrs(i):
            jx, jz = PL[k][j]
            body += ['scoreboard players set #f cbv.eg 0', f'execute if block {jx+1} {G} {jz+1} minecraft:grass_block run scoreboard players set #f cbv.eg 1']
            body += [f'execute if score #f cbv.eg matches 1 run {c}' for c in fills(k, j, False)]
            body += [f'execute if score #f cbv.eg matches 0 run {c}' for c in fills(k, j, True)]
        body += ['playsound minecraft:block.grass.step master @s ~ ~ ~ 1 0.8', 'playsound minecraft:item.bone_meal.use master @s ~ ~ ~ 0.8 1.2',
                 f'particle minecraft:happy_villager {sx+1}.5 {G+1.3} {sz+1}.5 1.2 0.3 1.2 0 20 normal @s', f'function {F1}/show{k}']
        pk.fn(f'eg/g1/step{k}{i}', *body)
    wx, wz = M.WELL[k]
    wb = box(wx, wx, G + 1, wz, wz)
    L.append(f'execute if entity @s[{wb}] unless score @s cbv.eg1p matches 99 run function {F1}/well{k}')
    pk.fn(f'eg/g1/well{k}', 'scoreboard players set @s cbv.eg1p 99', f'function {F1}/init{k}',
          'playsound minecraft:item.bucket.empty master @s ~ ~ ~ 1 1', f'particle minecraft:splash {wx}.5 {G+1.5} {wz-1}.5 0.4 0.3 0.4 0 30 normal @s',
          f'title @s actionbar {T("샘물을 뿌려서 이 방 화단이 처음 모양으로 돌아갔어요.", "aqua")}')
    L.append('scoreboard players set #on cbv.eg 0')
    L += [f'execute if entity @s[{box(PL[k][i][0], PL[k][i][0] + 2, G + 1, PL[k][i][1], PL[k][i][1] + 2)}] run scoreboard players set #on cbv.eg 1' for i in range(9)]
    L.append(f'execute if entity @s[{wb}] run scoreboard players set #on cbv.eg 1')
    L.append('execute if score #on cbv.eg matches 0 run scoreboard players set @s cbv.eg1p 0')
    # 덩굴 문 앞 (문 바로 앞 두 칸)
    db = box(xw - 2, xw - 1, G + 1, -1, 1)
    L.append(f'execute unless entity @s[tag=cbv.eg1d{k}] unless entity @s[tag=cbv.eg1b{k}] if entity @s[{db}] run function {F1}/door{k}')
    L.append(f'execute if entity @s[tag=cbv.eg1b{k}] unless entity @s[{db}] run tag @s remove cbv.eg1b{k}')
    pk.fn(f'eg/g1/pt{k}', *L)
    pt.append(f'execute if entity @s[{RB[k]}] run function {F1}/pt{k}')
    pk.fn(f'eg/g1/door{k}', f'tag @s add cbv.eg1b{k}',
          f'execute unless entity @s[advancements={{{NS}:eg1/t{k}=true}}] run playsound minecraft:block.note_block.bass master @s ~ ~ ~ 0.8 0.7',
          f'execute unless entity @s[advancements={{{NS}:eg1/t{k}=true}}] run return run {tell(f"덩굴 문이 꿈쩍도 하지 않아요. 먼저 관원 {TRN[k]}{JOSA[TRN[k]]} 겨뤄 이기세요.", "yellow")}',
          *count(k),
          'execute unless score #b cbv.eg matches 9 run playsound minecraft:block.note_block.bass master @s ~ ~ ~ 0.8 0.7',
          'execute unless score #b cbv.eg matches 9 run return run tellraw @s ["",{"text":"아직 시든 화단이 있어요 (꽃핀 화단 ","color":"yellow"},{"score":{"name":"#b","objective":"cbv.eg"},"color":"green"},{"text":"/9). 화단을 밟으면 그 화단과 앞뒤좌우 화단이 함께 바뀌어요. 꼬였으면 샘물 돌을 밟아 처음부터 해 보세요.","color":"yellow"}]',
          f'function {F1}/open{k}')
    pk.fn(f'eg/g1/open{k}', f'tag @s add cbv.eg1d{k}', f'fill {xw} {G+1} -1 {xw} {G+3} 1 minecraft:air',
          f'particle minecraft:cherry_leaves {xw}.5 {G+2} 0.5 0.4 1 1.2 0 60 normal @s',
          'playsound minecraft:block.azalea_leaves.break master @s ~ ~ ~ 1 0.8', 'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.6',
          f'title @s actionbar {T("덩굴이 걷히고 문이 열렸어요!" if k < 3 else "마지막 덩굴 문이 열렸어요! 관장 다프니가 기다려요.", "green")}')
pk.fn('eg/g1/ptick', f'execute unless dimension {DIM} run return 0', *pt)
for k in (1, 2, 3): pk.adv(f'eg1/t{k}', {"criteria": {"win": defeat([M.TR[k][0]] + [M.TR[k][0] + s for s in ('_t2', '_t3')])}})
exec(open('/tmp/eg/g2sec.py', encoding='utf-8').read())
exec(open('/tmp/eg/g3sec.py', encoding='utf-8').read())
exec(open('/tmp/eg/g4sec.py', encoding='utf-8').read())
exec(open('/tmp/eg/g5sec.py', encoding='utf-8').read())
exec(open('/tmp/eg/g6sec.py', encoding='utf-8').read())
exec(open('/tmp/eg/g7sec.py', encoding='utf-8').read())
# ---------------------------------------------------------------- 배지
pk.adv('ebadges/root', {"display": {"icon": {"id": "cobblemon:premier_ball"}, "title": {"text": "에게아 지방 챌린지"},
       "description": {"text": "에게아 지방 체육관 배지 8개를 모아 리그에 도전하세요"}, "background": "minecraft:textures/block/calcite.png",
       "show_toast": False, "announce_to_chat": False}, "criteria": {"join": {"trigger": "minecraft:tick"}}})
pk.fn('ebadge/count', 'scoreboard players set @s cbv.ebadges 0',
      *[f'execute if entity @s[advancements={{{NS}:ebadges/badge{i}=true}}] run scoreboard players add @s cbv.ebadges 1' for i in range(1, 9)])
BADGES = {1: dict(name='월계관 배지', color='green', icon='minecraft:popped_chorus_fruit', cmd=7821, city='미르토스', type='풀', leader='다프니', item='cobblemon:miracle_seed', ball='cobblemon:great_ball', money=3000,
                  line='시든 정원을 끝까지 돌본 사람이라면 자격이 충분해요. 월계관 배지를 드릴게요. 정원은 하루아침에 피지 않아요. 당신 포켓몬들도 그렇고요.',
                  reward='3,000 코블달러, 기적의씨, 슈퍼볼 5개')}
BADGES[2] = dict(name='기둥 배지', color='gold', icon='minecraft:popped_chorus_fruit', cmd=7822, city='페트라', type='바위', leader='페트로스', item='cobblemon:hard_stone', ball='cobblemon:great_ball', money=4000,
                 line='무너진 신전의 기둥을 다시 세운 사람이라면 자격이 있다. 기둥 배지를 주마. 기둥은 혼자 서지 않는다. 받침이 있어야 서지. 네 포켓몬들의 받침이 되어 주어라.',
                 reward='4,000 코블달러, 딱딱한돌, 슈퍼볼 5개')
BADGES[3] = dict(name='파도 배지', color='aqua', icon='minecraft:popped_chorus_fruit', cmd=7823, city='칼리포르토', type='물', leader='테티스', item='cobblemon:mystic_water', ball='cobblemon:great_ball', money=5000,
                 line='수문을 모두 열고 바다를 건너온 사람이라면 자격이 있어요. 파도 배지를 드릴게요. 파도는 밀려왔다 물러나도 끝내 바위를 깎아요. 그 끈기를 잊지 마세요.',
                 reward='5,000 코블달러, 신비의물방울, 슈퍼볼 5개')
BADGES[4] = dict(name='화로 배지', color='red', icon='minecraft:popped_chorus_fruit', cmd=7824, city='테라', type='불꽃', leader='헤스티아', item='cobblemon:charcoal_stick', ball='cobblemon:great_ball', money=6000,
                 line='세 화로에 모두 불을 붙인 사람이라면 자격이 있어요. 화로 배지를 드릴게요. 화로의 불은 크게 타오르는 것보다 꺼지지 않는 것이 더 어려워요. 그 불씨를 잘 지켜요.',
                 reward='6,000 코블달러, 목탄, 슈퍼볼 5개')
BADGES[5] = dict(name='투사 배지', color='dark_red', icon='minecraft:popped_chorus_fruit', cmd=7825, city='아레나시티', type='격투', leader='레오니다스', item='cobblemon:black_belt', ball='cobblemon:ultra_ball', money=7000,
                 line='사범의 동작을 끝까지 따라 하고 여기까지 온 자라면 자격이 있다. 투사 배지를 주마. 이기는 것보다 물러서지 않는 것이 먼저다. 네 포켓몬들 곁에서 끝까지 서 있어라.',
                 reward='7,000 코블달러, 검은띠, 하이퍼볼 5개')
BADGES[6] = dict(name='돌풍 배지', color='aqua', icon='minecraft:popped_chorus_fruit', cmd=7826, city='아이올로스시티', type='비행', leader='제피로스', item='cobblemon:sharp_beak', ball='cobblemon:ultra_ball', money=8000,
                 line='세 바람 방을 건너온 너라면 자격이 있어. 돌풍 배지를 줄게. 바람은 거스를수록 거세지고, 탈수록 멀리 데려가 줘. 네 포켓몬들과 같은 바람을 타.',
                 reward='8,000 코블달러, 예리한부리, 하이퍼볼 5개')
BADGES[7] = dict(name='신탁 배지', color='light_purple', icon='minecraft:popped_chorus_fruit', cmd=7827, city='델포스시티', type='에스퍼', leader='카산드라', item='cobblemon:twisted_spoon', ball='cobblemon:ultra_ball', money=9000,
                 line='세 별 방을 지나 내가 본 미래까지 바꾼 사람이라면 자격이 있어요. 신탁 배지를 드릴게요. 앞날은 보는 사람의 것이 아니라 걸어가는 사람의 것이에요.',
                 reward='9,000 코블달러, 휘어진스푼, 하이퍼볼 5개')
for n, b in BADGES.items():
    lid = GYMS[n]['leader']
    pk.adv(f'ebadges/badge{n}', {"parent": f"{NS}:ebadges/root", "display": {"icon": {"id": b['icon'], "components": {"minecraft:custom_model_data": b['cmd']}}, "title": {"text": b['name'], "color": b['color']},
           "description": {"text": f"{b['city']} 체육관 관장 {b['leader']}에게 승리 ({b['type']} 타입)"}, "frame": "goal", "announce_to_chat": True, "show_toast": True},
           "criteria": {"win": defeat([lid, lid + '_t2', lid + '_t3'])}, "rewards": {"function": f"{NS}:ebadge/got{n}"}})
    name_json = json.dumps({"text": b['name'], "color": b['color'], "bold": True, "italic": False}, ensure_ascii=False)
    lore = [json.dumps({"text": f"{b['city']} 체육관 · {b['type']} 타입", "color": "gray", "italic": False}, ensure_ascii=False),
            json.dumps({"text": f"관장 {b['leader']}에게 이겨서 받은 배지", "color": "gray", "italic": False}, ensure_ascii=False)]
    pk.fn(f'ebadge/got{n}', '# 처음 이겼을 때 딱 한 번만 실행됨',
          f'title @s title {T(b["name"], b["color"], True)}', f'title @s subtitle {T("배지를 획득했습니다!", "yellow")}',
          'tellraw @s ["",%s,%s]' % (T(f'관장 {b["leader"]}: ', b['color'], True), T(b['line'])),
          f"give @s {b['icon']}[minecraft:custom_name='{name_json}',minecraft:lore=['{lore[0]}','{lore[1]}'],minecraft:custom_model_data={b['cmd']},minecraft:custom_data={{ebadge:{n}}},minecraft:max_stack_size=1]",
          f"give @s {b['item']} 1", f"give @s {b['ball']} 5", f'function cbv:money/give {{amount:{b["money"]}}}',
          'tellraw @s ["",%s,%s]' % (T('보상: ', 'gold'), T(b['reward'], 'yellow')),
          'playsound minecraft:ui.toast.challenge_complete player @s', f'function {NS}:ebadge/count',
          f'function cbv:log/write {{msg:"에게아 배지 획득 {n}번 {b["name"]}"}}')
# ---------------------------------------------------------------- 트레이너 (1단계 + 손으로 만든 2·3단계)
DLG_T = lambda start, won, lost, again: {"on_battle_start": start, "on_battle_won": won, "on_battle_lost": lost, "trainer_won": won, "trainer_lost": again,
                                         "missing_required_trainer": "먼저 앞 정원의 관원과 겨뤄 주세요.", "missing_required_trainer_leader": "먼저 앞 정원의 관원과 겨뤄 주세요.",
                                         "on_cooldown": "잠깐 물 좀 주고 올게요. 조금 있다가 해요.", "low_level_cap": "포켓몬 레벨이 아직 상한에 묶여 있어요.",
                                         "over_level_cap": "레벨 상한을 넘긴 포켓몬이 있어요. 상한 안의 포켓몬으로 와 주세요."}
AB = dict(smoliv='earlybird', dolliv='earlybird', arboliva='seedsower', bounsweet='leafguard', tsareena='queenlymajesty', petilil='chlorophyll', lilligant='chlorophyll',
          skiddo='sapsipper', gogoat='sapsipper', fomantis='leafguard', lurantis='leafguard', deerling='chlorophyll', sawsbuck='sapsipper', cottonee='prankster',
          whimsicott='prankster', roserade='naturalcure', leavanny='swarm', meganium='overgrow', torterra='overgrow', venusaur='overgrow')
NAT = dict(arboliva='modest', tsareena='adamant', lilligant='timid', gogoat='adamant', whimsicott='timid', sawsbuck='jolly', lurantis='adamant', roserade='modest',
           leavanny='jolly', meganium='bold', torterra='adamant', venusaur='modest')
CHECK = []
def m(sp, lv, moves, iv, nature=None, item=None):
    CHECK.append((sp, lv, moves, AB[sp]))
    return mon(sp, lv, moves, AB[sp], nature or NAT.get(sp, 'hardy'), iv, item)
T1, T2, T3 = (M.TR[k][0] for k in (1, 2, 3)); LD = GYMS[1]['leader']
TEAMS = {   # tid: (이름, 정체, {단계: 팀}, 대사)
 T1: ('정원 견습생 소피아', 'Aegea Gym 1 Trainer 1', {
     1: [m('smoliv', 10, ['tackle', 'absorb', 'growth', 'razorleaf'], 8), m('petilil', 11, ['absorb', 'growth', 'stunspore', 'megadrain'], 8)],
     2: [m('arboliva', 47, ['energyball', 'seedbomb', 'leechseed', 'growth'], 20), m('lilligant', 47, ['petaldance', 'quiverdance', 'megadrain', 'stunspore'], 20),
         m('whimsicott', 48, ['moonblast', 'gigadrain', 'leechseed', 'tailwind'], 20)],
     3: [m('arboliva', 72, ['petaldance', 'energyball', 'leechseed', 'mirrorcoat'], 28), m('lilligant', 72, ['petaldance', 'quiverdance', 'gigadrain', 'sleeppowder'], 28),
         m('whimsicott', 73, ['moonblast', 'energyball', 'hurricane', 'tailwind'], 28), m('meganium', 73, ['petalblizzard', 'bodyslam', 'synthesis', 'reflect'], 28)]},
     DLG_T('화단 하나를 밟으면 옆 화단도 같이 바뀌어요. 그 전에 저랑 한 판!', '물은 천천히 줘야 해요. 다시 와요.', '졌다! 가운데 화단을 잘 봐요.', '또 왔네요! 정원 손질하다 말았는데, 좋아요.')),
 T2: ('포도밭 일꾼 야니스', 'Aegea Gym 1 Trainer 2', {
     1: [m('skiddo', 12, ['tackle', 'vinewhip', 'tailwhip', 'leechseed'], 8), m('bounsweet', 12, ['razorleaf', 'rapidspin', 'playnice', 'splash'], 8)],
     2: [m('gogoat', 49, ['hornleech', 'bulldoze', 'bulkup', 'takedown'], 20), m('tsareena', 48, ['tropkick', 'stomp', 'magicalleaf', 'playnice'], 20),
         m('sawsbuck', 49, ['hornleech', 'doubleedge', 'jumpkick', 'charm'], 20)],
     3: [m('gogoat', 74, ['hornleech', 'earthquake', 'bulkup', 'doubleedge'], 28), m('tsareena', 74, ['powerwhip', 'highjumpkick', 'tropkick', 'aromatherapy'], 28),
         m('sawsbuck', 74, ['hornleech', 'doubleedge', 'zenheadbutt', 'jumpkick'], 28), m('torterra', 75, ['woodhammer', 'earthquake', 'crunch', 'stoneedge'], 28)]},
     DLG_T('포도 넝쿨처럼 끈질기게 가 볼까!', '포도는 한철이 지나야 익지. 다시 와.', '허허, 졌네. 모서리 화단 두 개를 생각해 봐.', '수확 철엔 바쁜데, 그래도 한 판 더!')),
 T3: ('향초 조향사 클리오', 'Aegea Gym 1 Trainer 3', {
     1: [m('fomantis', 12, ['furycutter', 'leafage', 'growth', 'ingrain'], 8), m('cottonee', 13, ['fairywind', 'absorb', 'stunspore', 'megadrain'], 8),
         m('deerling', 13, ['tackle', 'doublekick', 'leechseed', 'sandattack'], 8)],
     2: [m('lurantis', 50, ['leafblade', 'xscissor', 'slash', 'synthesis'], 20), m('roserade', 50, ['gigadrain', 'sludgebomb', 'shadowball', 'toxicspikes'], 20),
         m('leavanny', 51, ['leafblade', 'xscissor', 'swordsdance', 'strugglebug'], 20)],
     3: [m('lurantis', 76, ['leafblade', 'xscissor', 'nightslash', 'synthesis'], 28), m('roserade', 76, ['gigadrain', 'sludgebomb', 'shadowball', 'toxicspikes'], 28),
         m('leavanny', 76, ['leafblade', 'xscissor', 'swordsdance', 'lunge'], 28), m('venusaur', 77, ['petalblizzard', 'sludgebomb', 'earthquake', 'synthesis'], 28)]},
     DLG_T('허브 향이 좋죠? 정신이 맑아질 거예요. 한번 겨뤄 봐요.', '향이 너무 진했나 봐요. 쉬었다 와요.', '좋은 승부였어요. 시든 화단 수만 세지 말고 바뀌는 모양을 봐요.', '새 향초를 만들었어요. 다시 한 판 해요!')),
 LD: ('관장 다프니', 'Aegea Leader 1', {
     1: [m('skiddo', 13, ['vinewhip', 'tailwhip', 'leechseed', 'razorleaf'], 12, 'adamant'), m('petilil', 14, ['megadrain', 'stunspore', 'charm', 'growth'], 12, 'modest'),
         m('dolliv', 15, ['razorleaf', 'absorb', 'growth', 'helpinghand'], 12, 'modest', 'cobblemon:sitrus_berry')],
     2: [m('gogoat', 52, ['hornleech', 'earthquake', 'bulkup', 'doubleedge'], 25), m('tsareena', 52, ['powerwhip', 'tropkick', 'stomp', 'aromatherapy'], 25),
         m('lilligant', 53, ['petaldance', 'quiverdance', 'sleeppowder', 'gigadrain'], 25), m('whimsicott', 53, ['moonblast', 'gigadrain', 'cottonguard', 'tailwind'], 25),
         m('arboliva', 55, ['energyball', 'petalblizzard', 'leechseed', 'mirrorcoat'], 25, None, 'cobblemon:sitrus_berry')],
     3: [m('sawsbuck', 77, ['hornleech', 'doubleedge', 'zenheadbutt', 'swordsdance'], 31), m('gogoat', 78, ['hornleech', 'earthquake', 'bulkup', 'milkdrink'], 31),
         m('tsareena', 78, ['powerwhip', 'highjumpkick', 'tropkick', 'aromatherapy'], 31), m('lilligant', 78, ['petaldance', 'quiverdance', 'sleeppowder', 'gigadrain'], 31),
         m('whimsicott', 79, ['moonblast', 'energyball', 'hurricane', 'tailwind'], 31),
         m('arboliva', 80, ['petaldance', 'energyball', 'leechseed', 'mirrorcoat'], 31, None, 'cobblemon:miracle_seed')]},
     DLG_T('정원을 다 피우고 왔군요. 올리브나무는 백 년을 살아요. 그 끈기를 보여 줄게요!',
           '아직 뿌리가 얕아요. 조금 더 길러서 와요.', '훌륭해요. 당신 포켓몬들은 햇볕을 듬뿍 받은 포도처럼 단단하네요.',
           '또 왔군요. 배지는 이미 드렸지만 정원은 언제든 열려 있어요. 한 판 더 해요!')),
}
for tid, (name, ident, tiers, dlg) in TEAMS.items():
    lead = tid == LD
    for t, team in tiers.items():
        sfx = '' if t == 1 else f'_t{t}'
        bag = ([{"item": "cobblemon:super_potion", "quantity": 1}] if t == 1 else [{"item": "cobblemon:hyper_potion", "quantity": 2}]) if lead else []
        trainer_files(pk, tid + sfx, name, ident, team, dlg, kind='normal', bag=bag, item_uses=2 if lead else 0, margin=0.35 if lead else 0.5, loot='none' if lead else 'gym')
bad = []
for sp, lv, mv, ab in CHECK:
    b, okab, abl = check(sp, lv, mv, ab)
    if b or not okab: bad.append((sp, lv, b, ab, abl))
print('team check', 'OK' if not bad else bad)
# ---------------------------------------------------------------- 짓기 (바닐라 블록)
tl = json.load(open('/tmp/eg/g1_meta.json'))['tiles']
x0, y0, z0, x1, y1, z1 = M.g.bbox()
pk.fn('eg/g1/build', f'execute in {DIM} run forceload add {x0} {z0} {x1} {z1}', tell('미르토스 체육관 짓는 중… 4초 기다려요', 'yellow'),
      f'schedule function {NS}:eg/g1/build2 80t')
TXT = lambda x, y, z, t, c='gold': f'execute in {DIM} run summon minecraft:text_display {x} {y} {z} {{billboard:"center",text:{json.dumps(json.dumps({"text": t, "color": c, "bold": True}, ensure_ascii=False), ensure_ascii=False)},background:1073741824,Tags:["cbv.egym1"]}}'
RULE = '미르토스 체육관 · 시든 화단 꽃피우기\n화단을 밟으면 그 화단과 앞뒤좌우 화단이 함께 바뀌어요.\n시든 화단은 피어나고, 핀 화단은 시들어요.\n아홉 화단을 모두 꽃피우고 관원을 이기면 덩굴 문이 열려요.\n꼬였으면 샘물 돌을 밟아 처음 모양으로 되돌려요.'
import random
rnd = random.Random(11)
COLS = [0x7CB342, 0xF5F5F5, 0x8E24AA, 0xFFB300, 0x1E88E5, 0xE53935, 0x43A047]
stands = []
for i in range(9):
    s = rnd.choice((-1, 1)); r = rnd.randint(0, 4); x = 79 + rnd.randrange(0, 29)
    if x % 6 == 0: x += 1
    z = s * (11 + r); yaw = 0 if s < 0 else 180
    c = rnd.choice(COLS); c2 = rnd.choice(COLS)
    stands.append(f'execute in {DIM} run summon minecraft:armor_stand {x}.5 {G + 1 + r + 0.5} {z}.5 {{NoGravity:1b,Invulnerable:1b,ShowArms:1b,DisabledSlots:4144959,Rotation:[{yaw}f,0f],Tags:["cbv.egym1"],'
                  f'ArmorItems:[{{id:"minecraft:leather_boots",count:1,components:{{"minecraft:dyed_color":{{rgb:{c2}}}}}}},{{id:"minecraft:leather_leggings",count:1,components:{{"minecraft:dyed_color":{{rgb:{c2}}}}}}},'
                  f'{{id:"minecraft:leather_chestplate",count:1,components:{{"minecraft:dyed_color":{{rgb:{c}}}}}}},{{}}],'
                  f'HandItems:[{{id:"minecraft:{rnd.choice(["sunflower", "oxeye_daisy", "poppy", "allium", "sweet_berries", "wheat"])}",count:1}},{{}}]}}')
pk.fn('eg/g1/build2', f'execute in {DIM} run kill @e[type=minecraft:text_display,tag=cbv.egym1]', f'execute in {DIM} run kill @e[type=minecraft:armor_stand,tag=cbv.egym1]',
      *[f'execute in {DIM} run place template {NS}:{n} {tx} {ty} {tz}' for n, tx, ty, tz, *_ in tl],
      f'schedule function {NS}:eg/g1/build3 20t')
pk.fn('eg/g1/build3', f'execute in {DIM} run kill @e[type=minecraft:text_display,tag=cbv.egym1]', f'execute in {DIM} run kill @e[type=minecraft:armor_stand,tag=cbv.egym1]',
      TXT(7.5, G + 3.6, 5.5, RULE),
      *[TXT(xb + 8.5, G + 4.5, 0.5, f'{k}번 온실 정원', 'green') for k, xb in enumerate(M.ZX, 1)],
      TXT(109.5, G + 4.6, 0.5, '관장 다프니 · 풀 타입'),
      *stands,
      f'execute in {DIM} run kill @e[type=minecraft:item,x={x0},y={y0 - 5},z={z0},dx={x1 - x0},dy=40,dz={z1 - z0}]',
      tell('미르토스 체육관 건물·표시 완료. 이어서 모드 블록과 트레이너를 놓으려면 function cbv_aegea:eg/g1/build_mod', 'green'))
tsum = []
for k, xb in enumerate(M.ZX, 1): tsum += summon_trainer(M.TR[k][0], xb + 17, G + 1, 5, 90)
tsum += summon_trainer(LD, 105, G + 1, 0, 90)
tsum = [t.replace('Tags:["cbv.egym"]', 'Tags:["cbv.egym1"]') for t in tsum]
pk.fn('eg/g1/build_mod', f'execute in {DIM} run kill @e[type=rctmod:trainer,tag=cbv.egym1]',
      f'execute in {DIM} run setblock 7 {G+1} -6 cobblemon:healing_machine[facing=south]',
      f'execute in {DIM} run setblock 72 {G+1} -9 cobblemon:healing_machine[facing=south]',
      *tsum, f'schedule function {NS}:eg/g1/build_done 40t')
pk.fn('eg/g1/build_done', f'execute in {DIM} run forceload remove {x0} {z0} {x1} {z1}', 'function cbv:log/write {msg:"aegea gym1 build done"}')
SIGN = "minecraft:dark_oak_wall_sign[facing=south,waterlogged=false]{front_text:{messages:['\"\"','{\"text\":\"체육관 입구\"}','{\"text\":\"문 앞에 서세요\"}','\"\"'],color:\"black\"},back_text:{messages:['\"\"','\"\"','\"\"','\"\"']},is_waxed:1b}"
pk.fn('eg/g1/entrance', f'execute in {TOWN} run forceload add 520 1049', f'schedule function {NS}:eg/g1/entrance2 20t')
pk.fn('eg/g1/entrance2', f'execute in {TOWN} run setblock 520 80 1049 {SIGN}', f'execute in {TOWN} run forceload remove 520 1049',
      f'tellraw @a[tag=cbv.admin] {T("미르토스 체육관 입구 표지 설치", "green")}')
pk.fn('eg/g1/entrance_undo', f'execute in {TOWN} run forceload add 520 1049', f'schedule function {NS}:eg/g1/entrance_undo2 20t')
pk.fn('eg/g1/entrance_undo2', f'execute in {TOWN} run setblock 520 80 1049 minecraft:air', f'execute in {TOWN} run forceload remove 520 1049')
pk.fn('eg/g1/apply', f'function {NS}:eg/g1/build', f'function {NS}:eg/g1/entrance', f'schedule function {NS}:eg/g1/build_mod 160t',
      'function cbv:log/write {msg:"aegea gym1 apply start"}')
# 되돌리기: 체육관 블록·표시·트레이너 지우기 (팩을 빼기 전에)
pk.fn('eg/g1/undo', f'execute in {DIM} run forceload add {x0} {z0} {x1} {z1}', f'schedule function {NS}:eg/g1/undo2 80t', f'function {NS}:eg/g1/entrance_undo')
pk.fn('eg/g1/undo2', f'execute in {DIM} run kill @e[tag=cbv.egym1]', f'execute in {DIM} run kill @e[type=rctmod:trainer,tag=cbv.egym1]',
      *[f'execute in {DIM} run fill {t[1]} {t[2]} {t[3]} {t[4]} {t[5]} {t[6]} minecraft:air' for t in tl],
      f'execute in {DIM} run forceload remove {x0} {z0} {x1} {z1}', tell('미르토스 체육관을 지웠어요.', 'gray'))
pk.fn('eg/admin/test_open1', *[f'execute in {DIM} run fill {xw} {G+1} -1 {xw} {G+3} 1 air' for xw in DOORS])
pk.fn('eg/admin/solve1', *[f'execute in {DIM} run {c}' for k in (1, 2, 3) for i in range(9) for c in fills(k, i, True)])
pk.fn('eg/admin/tp1', f'execute in {TOWN} run tp @s 520.5 78 1054.5 180 0')
exec(open('/tmp/eg/g2build.py', encoding='utf-8').read())
exec(open('/tmp/eg/g3build.py', encoding='utf-8').read())
exec(open('/tmp/eg/g4build.py', encoding='utf-8').read())
exec(open('/tmp/eg/g5build.py', encoding='utf-8').read())
exec(open('/tmp/eg/g6build.py', encoding='utf-8').read())
exec(open('/tmp/eg/g7build.py', encoding='utf-8').read())
# ---------------------------------------------------------------- 테라스탈 (에게아 지방 기믹): 관장 에이스 테라 + 배지 1 뒤 테라 오브
TERA = {'e_g1_daphne': {'dolliv': 'grass', 'arboliva': 'grass'}, 'e_g2_petros': {'tyrunt': 'rock', 'tyrantrum': 'rock'}, 'e_g3_tethys': {'quaxwell': 'water', 'quaquaval': 'water'}, 'e_g4_hestia': {'charcadet': 'fire', 'armarouge': 'fire'}, 'e_g5_leonidas': {'riolu': 'fighting', 'lucario': 'fighting'}, 'e_g6_zephyros': {'altaria': 'flying'}, 'e_g7_cassandra': {'gardevoir': 'psychic'}}
for lid, tm in TERA.items():
    for sfx in ('', '_t2', '_t3'):
        p = f'{OUT}/data/rctmod/trainers/{lid}{sfx}.json'; d = json.load(open(p, encoding='utf-8'))
        for mm in d['team']:
            if mm['species'] in tm: mm['gimmicks'] = {"tera": tm[mm['species']]}
        assert any('gimmicks' in mm for mm in d['team']), p
        pk.w(f'data/rctmod/trainers/{lid}{sfx}.json', d)
pk.fn('ebadge/tera_orb', '# 테라스탈 오브 주기: 에게아 스토리 이벤트(아직 없음)에서 부를 함수. 지금은 아무 데서도 부르지 않아요',
      'give @s mega_showdown:tera_orb 1', 'title @s times 10 60 10', f'title @s title {T("테라스탈 오브", "light_purple", True)}', f'title @s subtitle {T("에게아의 포켓몬이 빛나기 시작해요", "aqua")}',
      'tellraw @s ["",%s,%s]' % (T('[에게아] ', 'aqua', True), T('테라스탈 오브를 받았어요. 액세서리 칸에 끼워야 배틀에서 쓸 수 있어요(손이나 가방에만 있으면 안 돼요). 배틀 중 한 번 포켓몬을 테라 타입으로 빛나게 하고, 회복하면 다시 채워져요.', 'white')),
      'playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1.2', 'function cbv:log/write {msg:"에게아 테라 오브 받음"}')
# 리소스팩 그림 (RCT jar 에서 복사)
import zipfile
RP = '/tmp/eg/out/rp_add/assets/rctmod/textures/trainers/single'; shutil.rmtree('/tmp/eg/out/rp_add', ignore_errors=True); os.makedirs(RP)
with zipfile.ZipFile('/tmp/dl/rct.jar') as zj:
    for nid, src in list(M.TEX.items()) + list(M2.TEX.items()) + list(M3.TEX.items()) + list(M4.TEX.items()) + list(M5.TEX.items()) + list(M6.TEX.items()) + list(M7.TEX.items()):
        data = zj.read(f'assets/rctmod/textures/trainers/single/{src}.png')
        for sfx in ('', '_t2', '_t3'): open(f'{RP}/{nid}{sfx}.png', 'wb').write(data)
json.dump({"_설명": "에게아 체육관 1·2·3·4·5·6·7 고유 ID -> 그림을 빌려 온 RCT 기본 ID. 리소스팩 assets/rctmod/textures/trainers/single/<새 ID>.png (와 _t2, _t3) 로 복사", "map": {**M.TEX, **M2.TEX, **M3.TEX, **M4.TEX, **M5.TEX, **M6.TEX, **M7.TEX}},
          open('/tmp/eg/out/texture_map_aegea_gyms.json', 'w'), ensure_ascii=False, indent=1)
print('pack ok', sum(len(f) for _, _, f in os.walk(OUT)), 'files')

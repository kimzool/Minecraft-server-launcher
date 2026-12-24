import sys, os, subprocess, time, json, shutil, random, glob
sys.path.insert(0, '/tmp/eg')
import eg7 as M
import tele as TL
G = M.G; E = M.g.E; Z = M.Z
SRV = '/tmp/mcs'; DP = f'{SRV}/world/datapacks'
shutil.rmtree(f'{DP}/cbv_aegea_gym', ignore_errors=True); shutil.copytree('/tmp/eg/out/cbv_aegea_gym', f'{DP}/cbv_aegea_gym')
st = f'{DP}/zz_egtest'; shutil.rmtree(st, ignore_errors=True)
for d in ('eg1', 'eg2', 'eg3', 'eg4', 'eg5', 'eg6', 'eg7', 'ebadges'): os.makedirs(f'{st}/data/cbv_aegea/advancement/{d}')
json.dump({"pack": {"pack_format": 48, "description": "t"}}, open(f'{st}/pack.mcmeta', 'w'))
for a in [f'eg{n}/t{k}' for n in (1, 2, 3, 4, 5, 6, 7) for k in (1, 2, 3)] + [f'ebadges/badge{n}' for n in (1, 2, 3, 4, 5, 6, 7)]:
    json.dump({"criteria": {"x": {"trigger": "minecraft:impossible"}}}, open(f'{st}/data/cbv_aegea/advancement/{a}.json', 'w'))
D = 'cbv:aegea_gym'; NSF = 'cbv_aegea:eg/g7'
def nm(b): return b.split('[')[0]
def props(b): return dict(kv.split('=') for kv in b[:-1].split('[')[1].split(',')) if '[' in b else {}
def mk(n, p): return n + ('[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ']' if p else '')
cmds = ['gamerule doDaylightCycle false', 'gamerule doMobSpawning false', 'gamerule randomTickSpeed 0', 'gamerule doFireTick false', 'time set midnight', 'gamerule maxCommandChainLength 65536',
        f'function {NSF}/build', 'SLEEP 7', f'execute in {D} run forceload add -4 1184 112 1216', 'SLEEP 3']
random.seed(7); keys = list(E); states = {}
for k in keys: states.setdefault(E[k], k)
samp = list(states.values()) + random.sample(keys, 3000)
for (x, y, z) in samp:
    b = E[(x, y, z)]; n = nm(b); p = props(b)
    if n in ('polished_blackstone_button',) or n.endswith('_concrete') and z > 1100 and x < 75: continue
    cmds.append(f'execute in {D} unless block {x} {y} {z} minecraft:{mk(n, p)} run say FAIL_B {x} {y} {z} {b}')
for (x, y, z) in M.CHK:
    cmds.append('execute in %s positioned %d %d %d unless predicate {"condition":"minecraft:location_check","predicate":{"light":{"light":{"min":11}}}} run say FAIL_LIGHT %d %d %d' % (D, x, y, z, x, y, z))
def at(x, z): return [f'execute in {D} run tp @e[tag=tst] {x}.5 {G+1} {z}.5']
def tick(n=1): return [f'execute in {D} as @e[tag=tst] at @s run function {NSF}/ptick'] * n
def isat(x, z, lab): return [f'execute in {D} unless entity @e[tag=tst,x={x},y={G},z={z},dx=0.99,dy=2,dz=0.99] run say FAIL_LOGIC {lab} want {x} {z}']
def colors(k, stt, lab):
    out = []; col = dict(M.PCOL[k])
    for i, (a, b, c, d) in enumerate(M.GRP[k]):
        if stt >> i & 1: col[b], col[d] = col[c], col[a]
    for p, (x, z) in M.PXZ[k].items():
        out.append(f'execute in {D} unless block {x} {G} {z} minecraft:{col[p]}_concrete run say FAIL_LOGIC {lab} pad {x} {z}')
    return out
cmds += ['scoreboard objectives add cbv.eg dummy', 'scoreboard objectives add cbv.eg7p dummy', 'kill @e[type=armor_stand,tag=tst]',
         f'execute in {D} summon armor_stand run tp @s 3.5 {G+1} {Z}.5', f'execute in {D} as @e[type=armor_stand,x=3,y={G+1},z={Z},distance=..2] run tag @s add tst', 'tag @e[tag=tst] add cbv.egch7', 'SLEEP 1',
         f'execute in {D} as @e[tag=tst] run function {NSF}/reset', f'execute in {D} run function {NSF}/reset_world', 'SLEEP 1']
for k in (1, 2, 3): cmds += colors(k, 0, f'init{k}')
cmds += [f'execute in {D} unless block {xw} {G+2} {Z} minecraft:{M.DOORB} run say FAIL_LOGIC closed{xw}' for xw in M.DOORS]
NSTEP = 0
def center(xb, isl):
    c, r = isl; x0, _ = M.IX(xb, c); z0, _ = M.IZ(r); return x0 + 2, z0 + 1 + Z
for k in (1, 2, 3):
    P = M.ROOMS[k]; xb = M.ZX[k - 1]; sol = M.SOL[k]
    cmds += at(xb, Z) + tick()
    prev = sol[0]
    for (isl, stt) in sol[1:]:
        i0, s0 = prev
        if stt != s0:
            i = (stt ^ s0).bit_length() - 1; bx, bz = M.BTNS[k][i]
            cmds += [f'execute in {D} run setblock {bx} {G+2} {bz} minecraft:polished_blackstone_button[face=wall,facing=south,powered=true]'] + tick() + \
                    [f'execute in {D} unless block {bx} {G+2} {bz} minecraft:polished_blackstone_button[powered=false] run say FAIL_LOGIC button_not_reset {k} {i}'] + colors(k, stt, f'press{k}_{i}_{stt}')
        else:
            cand = [(a, b) for a, b in TL.pairs(P, s0) if a[0] == i0 and b[0] == isl] + [(b, a) for a, b in TL.pairs(P, s0) if b[0] == i0 and a[0] == isl]
            assert cand, (k, prev, isl)
            src, dst = cand[0]
            sx, sz = M.PXZ[k][src]; dx, dz = M.PXZ[k][dst]
            cmds += at(*center(xb, i0)) + tick() + at(sx, sz) + tick() + isat(dx, dz, f'warp{k}_{NSTEP}') + tick(3) + isat(dx, dz, f'stay{k}_{NSTEP}')
            NSTEP += 1
        prev = (isl, stt)
    cmds += at(xb + 16, Z) + tick() + [f'execute unless entity @e[tag=tst,tag=cbv.eg7g{k}] run say FAIL_LOGIC goal{k}']
xw = M.DOORS[0]
cmds += at(xw - 2, Z) + tick() + [
         f'execute in {D} unless block {xw} {G+2} {Z} minecraft:{M.DOORB} run say FAIL_LOGIC opened_without_trainer',
         f'execute in {D} unless entity @e[tag=tst,tag=cbv.eg7b1] run say FAIL_LOGIC doorpad_tag',
         f'execute in {D} as @e[tag=tst] at @s run function {NSF}/open1', f'execute in {D} unless block {xw} {G+2} {Z} air run say FAIL_LOGIC open1',
         f'execute in {D} unless block {M.DOORS[1]} {G+2} {Z} minecraft:{M.DOORB} run say FAIL_LOGIC open1_other',
         f'execute in {D} as @e[tag=tst] at @s run function {NSF}/idle', f'execute in {D} as @e[tag=tst] at @s run function {NSF}/show',
         f'execute in {D} as @e[tag=tst] run function {NSF}/reset', f'execute in {D} run function {NSF}/rst', 'SLEEP 1']
for k in (1, 2, 3): cmds += colors(k, 0, f'rst{k}')
cmds += [f'execute in {D} unless block {xw} {G+2} {Z} minecraft:{M.DOORB} run say FAIL_LOGIC reclosed{xw}' for xw in M.DOORS]
cmds += [f'execute in {D} as @e[tag=tst] run function {NSF}/kick', f'execute if entity @e[tag=tst,tag=cbv.eg7d1] run say FAIL_LOGIC kicktag', f'execute if entity @e[tag=tst,tag=cbv.eg7g1] run say FAIL_LOGIC kicktag_g',
         'execute in cbv:aegea run forceload add 320 615 340 640', 'SLEEP 3',
         'execute in cbv:aegea unless block 330 110 626 minecraft:quartz_pillar run say FAIL_LOGIC pillar_before',
         f'function {NSF}/entrance', 'SLEEP 3',
         'execute in cbv:aegea unless block 330 110 626 minecraft:air run say FAIL_LOGIC entrance_open',
         'execute in cbv:aegea unless block 330 116 626 minecraft:air run say FAIL_LOGIC entrance_open_top',
         'execute in cbv:aegea unless block 330 117 626 minecraft:smooth_quartz_slab run say FAIL_LOGIC roof_kept',
         'execute in cbv:aegea unless block 330 113 625 minecraft:dark_oak_wall_sign run say FAIL_LOGIC sign_kept',
         'execute in cbv:aegea unless block 330 110 624 minecraft:dark_oak_door run say FAIL_LOGIC door_kept',
         'execute in cbv:aegea unless block 330 109 633 minecraft:air run say FAIL_LOGIC lobby_ret_blocked',
         'execute in cbv:aegea unless block 330 110 633 minecraft:air run say FAIL_LOGIC lobby_ret_blocked2',
         'execute in cbv:aegea unless block 330 109 629 minecraft:air run say FAIL_LOGIC lobby_wait_blocked',
         'execute in cbv:aegea unless block 330 110 625 minecraft:air run say FAIL_LOGIC trybox_blocked',
         'execute in cbv:aegea unless block 330 108 633 minecraft:polished_diorite run say FAIL_LOGIC lobby_floor',
         'kill @e[type=armor_stand,tag=tst]',
         f'function {NSF}/entrance_undo', f'execute in {D} run function {NSF}/undo2b', 'SLEEP 3',
         f'execute in {D} unless block 20 {G} {Z} air run say FAIL_LOGIC undo_left',
         'execute in cbv:aegea unless block 330 110 626 minecraft:quartz_pillar run say FAIL_LOGIC undo_pillar',
         'execute in cbv:aegea unless block 330 116 626 minecraft:chiseled_quartz_block run say FAIL_LOGIC undo_top',
         'say CHECKS_DONE', 'SLEEP 2', 'stop']
print('commands', len(cmds), 'warps', NSTEP)
os.chdir(SRV); open('log.txt', 'w').close()
p = subprocess.Popen(['java', '-Xmx3G', '-jar', 'server.jar', 'nogui'], stdin=subprocess.PIPE, stdout=open('log.txt', 'w'), stderr=subprocess.STDOUT, text=True)
while 'Done (' not in open('log.txt').read():
    time.sleep(2)
    if p.poll() is not None: print('server died'); sys.exit(1)
for c in cmds:
    if c.startswith('SLEEP'): p.stdin.flush(); time.sleep(int(c.split()[1])); continue
    p.stdin.write(c + '\n')
p.stdin.flush(); p.wait(timeout=500)
log = open('log.txt').read()
fails = [l for l in log.splitlines() if 'FAIL' in l or 'NOTE' in l or 'OK_' in l]
print('samples', len(samp), 'light cells', len(M.CHK), 'CHECKS_DONE' in log, 'fails', len(fails)); print('\n'.join(l[-160:] for l in fails[:40]))
bad = sorted(set(l.split('Failed to load function ')[1] for l in log.splitlines() if 'Failed to load function' in l))
print('failed functions', [b for b in bad if 'g7' in b or 'eg/' in b], len(bad))
print([l[-200:] for l in log.splitlines() if 'ERROR' in l or 'Unknown' in l][:10])

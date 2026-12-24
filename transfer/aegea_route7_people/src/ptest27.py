import sys,os,subprocess,time,shutil,json,re
srv='/tmp/mcs'; OUT='/tmp/ae/p27/out'; dp=srv+'/world/datapacks'
for r in ('r.0.0','r.1.0','r.0.1','r.1.1'): shutil.copy(f'/tmp/ae/p26/region/{r}.mca',srv+f'/world/dimensions/cbv/aegea/region/{r}.mca')
shutil.rmtree(dp+'/cbv_aegea_people',ignore_errors=True); shutil.copytree(OUT+'/cbv_aegea_people',dp+'/cbv_aegea_people')
R=json.load(open(OUT+'/report_p27.json'))
D='execute in cbv:aegea'
import numpy as np
HM=np.load('/tmp/ae/p26/hm.npy')
def count(label,sel): return [f'{D} store result score #{label} cbv.t if entity @e[{sel}]',f'scoreboard players get #{label} cbv.t']
cmds=['gamerule maxCommandChainLength 65536','gamerule doMobSpawning false','scoreboard objectives add cbv.t dummy',f'{D} run forceload add 400 416 655 623','SLEEP 15']
def exp(x,z,stage):
    if stage=='on': return [f'{D} positioned {x+2} {yy} {z+2} unless biome ~ ~ ~ cbv:aegea_r7 run say FAIL_BIO_on {x} {yy} {z}' for yy in (int(HM[z+2,x+2])+1,)]
    return [f'{D} positioned {x+2} {yy} {z+2} if biome ~ ~ ~ cbv:aegea_r7 run say FAIL_BIO_{stage} {x} {yy} {z}' for yy in (int(HM[z+2,x+2])+1,)]
for x,z,bi in R['biome_cells']: cmds+=exp(x,z,'pre')
cmds+=['function cbv_aegea:route7_hidden/apply','function cbv_aegea:route7_spot/apply','function cbv_aegea:route7_biome/apply','SLEEP 8']
cmds+=count('r7hid','tag=cbv.er7hid')
for (name,place,x,y,z,orig,_) in R['spots']:
    cmds.append(f'{D} unless block {x} {y-1} {z} minecraft:light_blue_glazed_terracotta run say FAIL_SPOT')
    cmds.append(f'{D} unless block {x-1} {y+1} {z-1} minecraft:lantern run say FAIL_LANT')
for x,z,bi in R['biome_cells']: cmds+=exp(x,z,'on')
cmds+=['function cbv_aegea:route7_hidden/apply','SLEEP 8']+count('r7hid_again','tag=cbv.er7hid')
cmds+=['say APPLY_DONE','function cbv_aegea:route7_hidden/undo','function cbv_aegea:route7_spot/undo','function cbv_aegea:route7_biome/undo','SLEEP 8']
for (name,place,x,y,z,orig,_) in R['spots']:
    o=orig if ':' in orig else 'minecraft:'+orig
    cmds.append(f'{D} unless block {x} {y-1} {z} {o} run say FAIL_UNSPOT'); cmds.append(f'{D} unless block {x-1} {y+1} {z-1} minecraft:air run say FAIL_UNLANT')
for x,z,bi in R['biome_cells']: cmds+=exp(x,z,'post')
cmds+=count('r7hid2','tag=cbv.er7hid')
# 숨은 아이템 한 번 받기 시험 (advancement 함수 직접)
cmds+=[f'{D} run summon armor_stand 520 95 505 {{Tags:["pt"],NoGravity:1b}}']
cmds+=[f'say UNDO_DONE',f'{D} run forceload remove all','SLEEP 2','stop']
os.chdir(srv); open('log.txt','w').close()
p=subprocess.Popen(['java','-Xmx3G','-jar','server.jar','nogui'],stdin=subprocess.PIPE,stdout=open('log.txt','w'),stderr=subprocess.STDOUT,text=True)
while 'Done (' not in open('log.txt').read():
    time.sleep(2)
    if p.poll() is not None: print('server died'); sys.exit(1)
for c in cmds:
    if c.startswith('SLEEP'): p.stdin.flush(); time.sleep(int(c.split()[1])); continue
    p.stdin.write(c+'\n')
p.stdin.flush(); p.wait(timeout=300)
log=open('log.txt').read()
print('\n'.join(l[-120:] for l in log.splitlines() if 'FAIL' in l or (' has ' in l and 'cbv.t' in l) or '_DONE' in l or 'Unknown' in l or 'rror' in l)[:4000])
bad=sorted(set(re.findall(r"Failed to load function (\S+)",log)))
print('failed functions',len(bad)); print('\n'.join(b for b in bad if any(k in b for k in ('route7','routes7','hidden/h37','hidden/h38','hidden/h39','dl_nguard'))))

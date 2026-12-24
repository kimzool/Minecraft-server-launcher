import sys,os,subprocess,time,shutil,json,re
srv='/tmp/mcs'; OUT='/tmp/ae/p24/out'; dp=srv+'/world/datapacks'
for r,src in (('r.0.1','p23'),('r.1.1','p21')): shutil.copy(f'/tmp/ae/{src}/region/{r}.mca',srv+f'/world/dimensions/cbv/aegea/region/{r}.mca')
shutil.rmtree(dp+'/cbv_aegea_people',ignore_errors=True); shutil.copytree(OUT+'/cbv_aegea_people',dp+'/cbv_aegea_people')
R=json.load(open(OUT+'/report_p24.json'))
D='execute in cbv:aegea'
def count(label,sel): return [f'{D} store result score #{label} cbv.t if entity @e[{sel}]',f'scoreboard players get #{label} cbv.t']
FA=[f'{D} run forceload add 240 576 431 735']
cmds=['gamerule maxCommandChainLength 65536','gamerule doMobSpawning false','scoreboard objectives add cbv.t dummy']+FA+['SLEEP 25',
 'function cbv_aegea:stamp/apply','function cbv_aegea:delfos_shop/apply','function cbv_aegea:delfos_hidden/apply','function cbv_aegea:delfos_spot/apply','SLEEP 8']
for lab,sel in (('stamp_dl','tag=cbv.estamp.delfos'),('stamp_all','type=minecraft:interaction,tag=cbv.estamp'),('aishop','tag=cbv.edlshop'),('aihid','tag=cbv.edlhid')): cmds+=count(lab,sel)
for (name,place,x,y,z,orig,*_) in R['spots']:
    cmds.append(f'{D} unless block {x} {y-1} {z} minecraft:light_blue_glazed_terracotta run say FAIL_SPOT {x} {z}')
    cmds.append(f'{D} unless block {x-1} {y+1} {z-1} minecraft:lantern run say FAIL_LANT {x} {z}')
cmds+=['function cbv_aegea:delfos_shop/apply','function cbv_aegea:delfos_hidden/apply','function cbv_aegea:stamp/apply','SLEEP 8']
for lab,sel in (('aishop_again','tag=cbv.edlshop'),('aihid_again','tag=cbv.edlhid'),('stamp_again','type=minecraft:interaction,tag=cbv.estamp')): cmds+=count(lab,sel)
cmds+=['say APPLY_DONE','function cbv_aegea:delfos_spot/undo','function cbv_aegea:delfos_shop/undo','function cbv_aegea:delfos_hidden/undo','SLEEP 8']
for (name,place,x,y,z,orig,*_) in R['spots']:
    o=orig if ':' in orig else 'minecraft:'+orig
    cmds.append(f'{D} unless block {x} {y-1} {z} {o} run say FAIL_UNSPOT {x} {z}'); cmds.append(f'{D} unless block {x-1} {y+1} {z-1} minecraft:air run say FAIL_UNLANT {x} {z}')
for lab,sel in (('aishop2','tag=cbv.edlshop'),('aihid2','tag=cbv.edlhid')): cmds+=count(lab,sel)
cmds+=['say UNDO_DONE',f'{D} run forceload remove all','SLEEP 2','stop']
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
print('\n'.join(l[-110:] for l in log.splitlines() if 'FAIL' in l or (' has ' in l and 'cbv.t' in l) or '_DONE' in l)[:4000])
bad=sorted(set(re.findall(r"Failed to load function (\S+)",log)))
print('failed functions',len(bad)); print('\n'.join(b for b in bad if any(k in b for k in ('delfos','stamp','tutor','hidden/h34','hidden/h35','hidden/h36'))))

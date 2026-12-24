import sys,os,subprocess,time,shutil,json,re,pickle
sys.argv=[sys.argv[0]]
exec(open('/tmp/ae/p28/gen28.py').read().split("OUT='/tmp/ae/p28/rout'")[0].replace("print('changed'","pass #"))
RG='/tmp/mcs/world/dimensions/cbv/aegea/region/'
shutil.copy('/tmp/ae/p26/region/r.0.0.mca',RG+'r.0.0.mca'); shutil.copy('/tmp/ae/p26/region/r.0.1.mca',RG+'r.0.1.mca'); shutil.copy('/tmp/ae/p26/region/r.1.0.mca',RG+'r.1.0.mca'); shutil.copy('/tmp/ae/p26/region/r.1.1.mca',RG+'r.1.1.mca'); 
srv='/tmp/mcs'; dp=srv+'/world/datapacks'
for n in ('cbv_aegea_route7','cbv_aegea_arena','cbv_aegea_route5','cbv_aegea_arena_check','cbv_aegea_astra','cbv_aegea_route6','cbv_aegea_astra'): shutil.rmtree(dp+'/'+n,ignore_errors=True)
shutil.copytree('/tmp/ae/p28/rout/cbv_aegea_astra',dp+'/cbv_aegea_astra')
T=dp+'/zz_ptest/data/cbv_aegea_astra/function'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
NP={}
def chk(name,fn,keys):
    keys=sorted(keys); L=[f'execute in cbv:aegea unless block {x} {y} {z} {fn((x,y,z))} run say FAIL_{name} {x} {y} {z} {fn((x,y,z))}' for (x,y,z) in keys]
    P=[L[i:i+6000] for i in range(0,len(L),6000)]
    for i,p in enumerate(P): open(f'{T}/chk_{name}{i}.mcfunction','w').write('\n'.join(p)+'\n')
    NP[name]=len(P)
chk('old0',old,ch); chk('new',new,ch); chk('old1',old,ch)
def run(name): return [f'function cbv_aegea_astra:chk_{name}{i}' for i in range(NP[name])]
import json as _j
M=_j.load(open('/tmp/ae/p28/meta.json'))
LT=[tuple(v) for v in M['as']['gchk']]
LL=['execute in cbv:aegea positioned %d %d %d unless predicate {"condition":"minecraft:location_check","predicate":{"light":{"light":{"min":11}}}} run say FAIL_LIGHT %d %d %d %s' % (x,y,z,x,y,z,new((x,y,z))) for x,y,z in LT if new((x,y,z)).split('[')[0] in ('minecraft:air',)]
open(f'{T}/chk_light.mcfunction','w').write('\n'.join(LL)+'\n'); print('light cells',len(LL))
FA=['execute in cbv:aegea run forceload add 672 304 863 463']
SG=lambda: []
cmds=['gamerule maxCommandChainLength 65536','gamerule doMobSpawning false','gamerule randomTickSpeed 0']+FA+['SLEEP 40']+run('old0')+['say C0_DONE','function cbv_aegea_astra:apply','SLEEP 25']+run('new')+['say C1_DONE',
 'gamerule randomTickSpeed 3','SLEEP 20']+run('new')+['say C1b_DONE','gamerule randomTickSpeed 0']+FA+['SLEEP 10']+SG()+['function cbv_aegea_astra:chk_light','say L_DONE','function cbv_aegea_astra:check','SLEEP 15','scoreboard players get #new cbv.asc','scoreboard players get #bad cbv.asc',
 'function cbv_aegea_astra:apply','SLEEP 20']+run('new')+['say C2_DONE','function cbv_aegea_astra:undo','SLEEP 25']+FA+['SLEEP 10']+run('old1')+['say C4_DONE','function cbv_aegea_astra:check','SLEEP 15','scoreboard players get #new cbv.asc','scoreboard players get #bad cbv.asc','say C3_DONE','SLEEP 2','stop']
os.chdir(srv); open('log.txt','w').close()
p=subprocess.Popen(['java','-Xmx8G','-jar','server.jar','nogui'],stdin=subprocess.PIPE,stdout=open('log.txt','w'),stderr=subprocess.STDOUT,text=True)
while 'Done (' not in open('log.txt').read():
    time.sleep(2)
    if p.poll() is not None: print('server died'); sys.exit(1)
for c in cmds:
    if c.startswith('SLEEP'): p.stdin.flush(); time.sleep(int(c.split()[1])); continue
    p.stdin.write(c+'\n')
p.stdin.flush(); p.wait(timeout=600)
log=open('log.txt').read()
from collections import Counter
print(Counter(re.findall(r'FAIL_(\w+)',log)))
print('\n'.join(l[-150:] for l in log.splitlines() if 'FAIL' in l)[:3000])
print([l[-70:] for l in log.splitlines() if '_DONE' in l or 'cbv.asc' in l or 'CHECK' in l or '확인' in l or 'LOG' in l or 'has the following' in l or 'chain' in l.lower()])
bad=sorted(set(re.findall(r"Failed to load function (\S+)",log))); print('failed',[b for b in bad if 'astra' in b])

# -*- coding: utf-8 -*-
"""P19 아이올로스시티 데이터팩 cbv_aegea_astra: 지도 교체 없이 함수로 블록 놓기. 칸마다 지금 블록이 예전(라이브 기준) 그대로일 때만 바꿔요."""
import sys; ARGV=sys.argv[:]
import numpy as np,importlib.util,pickle,io,contextlib,os,json,shutil
spec=importlib.util.spec_from_file_location('bk','/tmp/ae/bake.py'); bk=importlib.util.module_from_spec(spec); sys.argv=['bake.py']
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(bk)
Eo11=pickle.load(open('/tmp/ae/p11/edits.pkl','rb'))[0]
for (x,y,z),b in Eo11.items(): bk.sid(b if ':' in b else 'minecraft:'+b)      # 옛 vol 은 이 순서로 구워짐
STo=list(bk.ST)
E12,BE12=pickle.load(open('/tmp/ae/p26/edits.pkl','rb'))[:2]
E13,BE13=pickle.load(open('/tmp/ae/p28/edits.pkl','rb'))[:2]
full=lambda b:b if ':' in b else 'minecraft:'+b
VV={}
def vol(x,y,z):
    k=(x//512,z//512)
    if k not in VV: VV[k]=np.load(f'/tmp/ae/vol_{k[0]}_{k[1]}.npy',mmap_mode='r')
    return STo[VV[k][y-bk.YMIN,z%512,x%512]]
def old(k): return full(E12[k]) if k in E12 else vol(*k)
def new(k): return full(E13[k]) if k in E13 else vol(*k)
gone=set(E12)-set(E13); print('removed keys (tree clearing)',len(gone))
ch=[k for k in set(E13)|gone if new(k)!=old(k)]
xs=[k[0] for k in ch]; zs=[k[2] for k in ch]
print('changed',len(ch),'box',min(xs),min(zs),max(xs),max(zs))
SIGNK=[k for k in BE13 if k in BE12 and BE13[k]!=BE12[k] and full(E13[k])==old(k) and 'sign' in E13[k]]
print('sign text only changes',SIGNK)
far=[k for k in ch if not (670<=k[0]<870 and 296<=k[2]<470)]
assert not far, ('아스트라시티 밖 칸이 바뀜',far[:5])
OUT='/tmp/ae/p28/rout'; PK=OUT+'/cbv_aegea_astra'; F=PK+'/data/cbv_aegea_astra/function'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(F)
json.dump({"pack":{"pack_format":48,"description":"에게아 아스트라시티 (P28, 나눠 놓기)"}},open(PK+'/pack.mcmeta','w'),ensure_ascii=False)
D='cbv:aegea'
def snbt(nbt):
    # BE 표기 (lib sign_be 형식) -> SNBT
    def v(t):
        k,val=t
        if k=='str': return json.dumps(val,ensure_ascii=False)
        if k=='b': return f'{val}b'
        if k=='i': return str(val)
        if k=='c': return '{'+','.join(f'{a}:{v(b)}' for a,b in val.items())+'}'
        if k=='list':
            kk,items=val
            return '['+','.join(v((kk,i)) for i in items)+']'
        raise ValueError(k)
    return '{'+','.join(f'{a}:{v(b)}' for a,b in nbt.items() if a not in ('id','x','y','z','keepPacked'))+'}'
SOFTP={'short_grass','tall_grass','fern','large_fern','poppy','dandelion','oxeye_daisy','cornflower','azure_bluet','allium','blue_orchid','red_tulip','white_tulip','orange_tulip','pink_tulip','lily_of_the_valley','pink_petals','dead_bush','snow'}
CONN=('_pane','_fence','_wall','_stairs','_bars','iron_bars','_chest','chest','redstone_wire','tripwire','_vine','vine')
def lines_for(keys,src,dst,dstbe):
    ks=set(keys); out=[]; done=set()
    for k in sorted(keys,key=lambda k:(k[1],k[0],k[2])):
        if k in done: continue
        a,b=src(k),dst(k); x,y,z=k
        if a.split('[')[0].endswith('_door') and 'half=lower' in a and (x,y+1,z) in ks:
            u=(x,y+1,z)
            out+=[f'execute if block {x} {y} {z} {a} if block {x} {y+1} {z} {src(u)} run setblock {x} {y} {z} minecraft:barrier',
                  f'execute if block {x} {y} {z} minecraft:barrier run setblock {x} {y+1} {z} {dst(u)}',
                  f'execute if block {x} {y} {z} minecraft:barrier run setblock {x} {y} {z} {b}']
            done|={k,u}; continue
        be=dstbe.get(k)
        at=a.split('[')[0] if a.split('[')[0].endswith(CONN) else a        # 이웃 따라 모양이 바뀌는 블록은 이름만 비교
        if a.split('[')[0].endswith('_leaves') and 'persistent=false' in a: at=a.split('[')[0]+'[persistent=false]'   # 줄기가 먼저 바뀌면 거리 값이 달라짐
        out.append(f'execute if block {x} {y} {z} {at} run setblock {x} {y} {z} {b}'+(snbt(be) if be else '')); done.add(k)
        # 예전 블록이 풀꽃이면 아래 땅을 바꿀 때 먼저 떨어져 나가 공기가 돼요 -> 공기여도 놓기
        if a.split('[')[0].replace('minecraft:','') in SOFTP and b!='minecraft:air':
            out.append(f'execute if block {x} {y} {z} minecraft:air run setblock {x} {y} {z} {b}'+(snbt(be) if be else ''))
    return out
# 키 큰 풀·문 같은 두 칸 블록: 아래칸부터 놓으면 윗칸이 없어 깨질 수 있음 -> 윗칸(upper)을 같은 줄에서 먼저 처리하도록 정렬은 y 오름차순이지만
# tall_grass 아래칸을 놓으면 위가 공기라 바로 부서짐. 그래서 두 칸 풀은 아래칸을 놓을 때 윗칸도 함께 (fill 두 칸) 처리
def fix_double(lines):
    return lines
A=lines_for(ch,old,new,{k:BE13[k] for k in ch if k in BE13})
U=lines_for(ch,new,old,{k:BE12[k] for k in ch if k in BE12})
for k in SIGNK:
    x,y,z=k; b=full(E13[k])
    A.append(f'execute if block {x} {y} {z} {b} run data merge block {x} {y} {z} '+snbt(BE13[k]))
    U.append(f'execute if block {x} {y} {z} {b} run data merge block {x} {y} {z} '+snbt(BE12[k]))
# 두 칸 풀 처리: 아래칸 setblock 은 윗칸이 없으면 부서지므로, 'half=lower' 풀 줄을 윗칸과 함께 묶음
def pair_plants(L,src,dst):
    out=[]; skip=set()
    idx={}
    for i,l in enumerate(L):
        p=l.split(' ')
        if p[0]=='execute' and p[1]=='if' and p[2]=='block': idx[(int(p[3]),int(p[4]),int(p[5]))]=i
    for i,l in enumerate(L):
        if i in skip: continue
        p=l.split(' ')
        if 'half=lower' in l and ('tall_grass' in p[-1] or 'large_fern' in p[-1]) and p[-2]==p[5]:
            x,y,z=int(p[3]),int(p[4]),int(p[5]); j=idx.get((x,y+1,z))
            if j is not None:
                up=L[j].split(' ')
                out.append(f'execute if block {x} {y} {z} {p[6]} if block {x} {y+1} {z} {up[6]} run setblock {x} {y+1} {z} minecraft:barrier')
                out.append(f'execute if block {x} {y+1} {z} minecraft:barrier run setblock {x} {y} {z} {p[-1]}')
                out.append(f'execute if block {x} {y+1} {z} minecraft:barrier run setblock {x} {y+1} {z} {up[-1]}')
                skip.add(j); continue
        out.append(l)
    return out
A=pair_plants(A,None,None)
# 묶음: 한 함수 6만 줄 아래로 (명령 줄 제한 65536)
CH=5000   # 한 줄이 명령 3개로 세어짐 -> 한 틱 15,000 아래 (maxCommandChainLength 65536)
parts=[A[i:i+CH] for i in range(0,len(A),CH)]; uparts=[U[i:i+CH] for i in range(0,len(U),CH)]
X0,Z0,X1,Z1=min(xs)>>4,min(zs)>>4,max(xs)>>4,max(zs)>>4
FL0=[k for k in SIGNK]
fl=[]
for cx in range(X0,X1+1,16):
    fl.append((cx,min(cx+15,X1)))
FL=[f'execute in {D} run forceload add {a*16} {Z0*16} {b*16+15} {Z1*16+15}' for a,b in fl]
FR=[f'execute in {D} run forceload remove {a*16} {Z0*16} {b*16+15} {Z1*16+15}' for a,b in fl]
for (x,y,z) in SIGNK:
    FL.append(f'execute in {D} run forceload add {x} {z}'); FR.append(f'execute in {D} run forceload remove {x} {z}')
def chain(pre,P,tail):
    for i,p in enumerate(P):
        nxt=f'schedule function cbv_aegea_astra:{pre}{i+1} 1t' if i+1<len(P) else tail
        open(f'{F}/{pre}{i}.mcfunction','w').write(f'# 자동 생성 ({i+1}/{len(P)}) 한 틱에 이 파일만\n'+'\n'.join(f'execute in {D} run '+l for l in p)+'\n'+nxt+'\n')
chain('go',parts,'\n'.join(FR)+'\nfunction cbv:log/write {msg:"에게아 아스트라시티 놓음"}')
chain('ugo',uparts,'\n'.join(FR)+'\nfunction cbv:log/write {msg:"에게아 아스트라시티 되돌림"}')
open(f'{F}/apply.mcfunction','w').write('# 관리자: 아스트라시티 놓기. 강제 로드 뒤 5초 후, 한 틱에 5천 줄씩 나눠 놓음. 다시 실행해도 이미 바뀐 칸은 그대로\n'+'\n'.join(FL)+'\nschedule function cbv_aegea_astra:go0 100t\n')
open(f'{F}/undo.mcfunction','w').write('# 관리자: 아스트라시티 되돌리기 (새것 그대로인 칸만 예전으로, 한 틱에 5천 줄씩)\n'+'\n'.join(FL)+'\nschedule function cbv_aegea_astra:ugo0 100t\n')
open(f'{F}/tp.mcfunction','w').write(f'execute in {D} run tp @s 770.5 119 412.5 180 0\n')
open(f'{F}/tp_gym.mcfunction','w').write(f'execute in {D} run tp @s 770.5 119 362.5 180 0\n')
open(f'{F}/tp_gate.mcfunction','w').write(f'execute in {D} run tp @s 693.5 119 436.5 -90 0\n')
REP=dict(signs=len(SIGNK),changed=len(ch),cmds=len(A),parts=len(parts),forceload=FL)
json.dump(REP,open(OUT+'/report_astra.json','w'),ensure_ascii=False,indent=1)
pickle.dump(ch,open('/tmp/ae/p28/ch.pkl','wb'))
# 확인 함수 (읽기만): 새 블록 수 / 예전도 새것도 아닌 칸 수. 블록 이름만 비교. 한 틱 4천 줄
bn=lambda b:b.split('[')[0]
CL=[];CN=[]
for k in sorted(ch):
    x,y,z=k; a,b=bn(old(k)),bn(new(k))
    CL.append(f'execute in {D} unless block {x} {y} {z} {b} unless block {x} {y} {z} {a} run scoreboard players add #bad cbv.asc 1')
    CN.append(f'execute in {D} if block {x} {y} {z} {b} run scoreboard players add #new cbv.asc 1')
CC=4000; cparts=[(CL[i:i+CC],CN[i:i+CC]) for i in range(0,len(CL),CC)]
for i,(p,q) in enumerate(cparts):
    nxt=f'schedule function cbv_aegea_astra:c{i+1} 1t' if i+1<len(cparts) else 'function cbv_aegea_astra:cdone'
    open(f'{F}/c{i}.mcfunction','w').write('\n'.join(p+q)+'\n'+nxt+'\n')
open(f'{F}/check.mcfunction','w').write('# 관리자: 아스트라시티 칸 확인 (읽기만). 강제 로드 5초 뒤 한 틱 4천 칸씩\nscoreboard objectives add cbv.asc dummy\nscoreboard players set #bad cbv.asc 0\nscoreboard players set #new cbv.asc 0\n'+'\n'.join(FL)+'\nschedule function cbv_aegea_astra:c0 100t\n')
open(f'{F}/cdone.mcfunction','w').write('\n'.join(FR)+f'\ntellraw @a[tag=cbv.admin] ["",{{"text":"[아스트라시티 확인] 새 블록 "}},{{"score":{{"name":"#new","objective":"cbv.asc"}}}},{{"text":" / {len(CL)}, 예전도 새것도 아닌 칸 "}},{{"score":{{"name":"#bad","objective":"cbv.asc"}}}}]\nsay ASTRA_CHECK done\n')
REP['check_parts']=len(cparts)
json.dump(REP,open(OUT+'/report_astra.json','w'),ensure_ascii=False,indent=1)
shutil.make_archive(OUT+'/cbv_aegea_astra','zip',PK)
print(REP)

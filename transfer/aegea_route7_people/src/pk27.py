# -*- coding: utf-8 -*-
"""에게아 P27 사람 팩: 7번 도로 · 신탁의 계곡. 라이브 사람 팩(P24 델포스: /tmp/ae/p24/out/cbv_aegea_people) 위에 더함.
땅은 7번 도로 적용 뒤 모습(/tmp/ae/p26/vol_*.npy)으로 읽음"""
exec(open('/tmp/ae/p3/mhdr.py',encoding='utf-8').read().replace("/tmp/ae/p4/edits.pkl","/tmp/ae/p26/edits.pkl").replace("OUT='/tmp/ae/p3/out'","OUT='/tmp/ae/p27/out'"))
sys.path.insert(0,'/tmp/ae'); from chk_mon import check,info
VV={}
def get(x,y,z):
    k=(x//512,z//512)
    if k not in VV: VV[k]=np.load(f'/tmp/ae/p26/vol_{k[0]}_{k[1]}.npy' if k in((0,0),(1,0),(0,1),(1,1)) else f'/tmp/ae/vol_{k[0]}_{k[1]}.npy',mmap_mode='r')
    return bk.ST[VV[k][y-bk.YMIN,z%512,x%512]].replace('minecraft:','')
assert get(496,92,486)=='cauldron' and get(545,91,520)=='water' and get(598,94,474).startswith('bone_block'),(get(496,92,486),get(545,91,520))
META=json.load(open('/tmp/ae/p26/meta.json')); R6=META['r7']
shutil.rmtree(OUT,ignore_errors=True); shutil.copytree('/tmp/ae/p24/out/cbv_aegea_people',PK)
pm=json.load(open(PK+'/pack.mcmeta')); pm['pack']['description']='에게아 사람과 물건 (마을 8곳, 1~7번 도로)'; w(PK+'/pack.mcmeta',pm)
def dense(pts):
    out=[]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        k=max(1,int(math.hypot(c-a,d-b)))
        for i in range(k): out.append((a+(c-a)*i/k,b+(d-b)*i/k))
    return out+[pts[-1]]
DP=dense(R6['path'])
def pdist(x,z): return min(math.hypot(p[0]-x,p[1]-z) for p in DP)
HI=135
# =============================== NPC ===============================
TX,TY,TZ=R6['tholos']; SBX,SBY,SBZ=R6['sibyl']; FX,FY,FZ=R6['pond']; DX,DY,DZ=R6['fossil']
NP=[('r7_herder','염소치기 다몬',(440,584),0,
     ['이 계곡 풀은 염소들이 제일 좋아해. 신탁소 돌 틈에 자란 풀은 특히 더.','계곡 아래로 내려가면 공기가 달라져. 옛날엔 땅 틈에서 따뜻한 숨이 올라왔대.'],
     dict(skin=T,hair=(90,60,40),shirt=(150,120,80),pants=(90,80,60),shoes=BR,hat=(200,180,130),beard=(90,60,40))),
    ('r7_seer','바위지기 노파 피티스',(SBX-7,SBZ+5),0,
     ['시빌의 바위에 올라가 봤니? 첫 예언자는 저 위에 앉아 노래로 앞날을 읊었단다.','그 노래 한 소절이 아직 남아 있지. "얼음 산 꼭대기에 사람 모양 돌이 잠들어 있다"고. 무슨 뜻인지는 나도 몰라.'],
     dict(skin=P,hair=WH,shirt=(110,80,130),pants=(70,60,80),shoes=BK,hat=(80,60,100),beard=None)),
    ('r7_digger','화석 학자 아낙시메네스',(DX+6,DZ+6),180,
     ['이 뼈 좀 봐! 머리가 정확히 동쪽 고원을 향하고 있어. 우연일까?','고원 위에는 용을 기르는 사람들이 산다고 들었어. 이 뼈의 주인도 거기서 날아왔을지 몰라.'],
     dict(skin=D,hair=(40,34,30),shirt=(160,140,100),pants=(100,90,70),shoes=BR,hat=(150,130,90),beard=(40,34,30))),
    ('r7_watcher','고원 파수꾼 테론',(672,446),-90,
     ['여기부터 아스트라 고원이야. 위에 용을 다루는 마을이 들어설 자리지. 아직은 공사 중이라 더 못 들어가.','배지 7개쯤 모았으면 이 오르막도 금방이야. 용의 바람이 불어오는 걸 느낄 수 있을 거야.'],
     dict(skin=T,hair=(30,26,24),shirt=(80,90,120),pants=(60,60,70),shoes=BR,hat=(70,80,110),beard=None))]
lines=[f'# 에게아 7번 도로 NPC {len(NP)}명','kill @e[tag=cbv.er7npc,type=!minecraft:player]'];pts=[];sk_l=[];POS={}
for id_,name,(x,z),yw,dl,sk in NP:
    r=near(x,z,3,hi=HI); assert r,id_; x,y,z=r; POS[id_]=(x,y,z); pts.append((x,z))
    sk={k:v for k,v in sk.items() if v is not None}
    A,tex=texof(id_,sk); sk_l.append((A,name))
    src=json.load(open(f'{PK}/data/cbv_aegea/npcs/r3_hiker.json')); src['names']=[name]
    w(f'{Z}/npcs/{id_}.json',json.loads(json.dumps(src).replace('r3_hiker',id_)))
    dsrc=json.load(open(f'{PK}/data/cbv_aegea/dialogues/r3_hiker.json'))
    dsrc['pages'][0]['lines']=[dl[0]]; dsrc['pages'][1]['lines']=[dl[1]]
    w(f'{Z}/dialogues/{id_}.json',dsrc)
    lines.append(f'summon cobblemon:npc {x}.5 {y} {z}.5 {{NPCClass:"cbv_aegea:{id_}",Tags:["cbv.enpc","cbv.er7npc"],PersistenceRequired:1b,Invulnerable:1b,AppliedAspects:["model-default"],Rotation:[{yw}f,0f],NPCPlayerTexture:{{Model:"DEFAULT",Texture:[B;{tex}]}}}}')
    REP.setdefault('npc',[]).append((id_,name,x,y,z,yw))
sheetof(sk_l,OUT+'/route7_npc_skins_v1.png')
group('route7_npc',pts,lines,f'7번 도로 NPC {len(NP)}명',['kill @e[tag=cbv.er7npc,type=!minecraft:player]'])
# =============================== 사진 명소 ===============================
def topy(x,z):
    for y in range(HI,60,-1):
        if nm(get(x,y,z)) not in SOFT: return y
BADK=('leaves','log','water','slab','stairs','fence','wall','lantern','pot','glass','door','sign','farmland','path','lectern','pillar','campfire','quartz','brick','stone','rod')
def spot_ok(x,z):
    y=topy(x,z); b=nm(get(x,y,z))
    if any(k in b for k in BADK): return None
    if not all(nm(get(x,yy,z)) in SOFT for yy in (y+1,y+2,y+3)): return None
    cx,cz=x-1,z-1; cy=topy(cx,cz)
    if cy!=y or any(k in nm(get(cx,cy,cz)) for k in BADK): return None
    if not all(nm(get(cx,yy,cz)) in SOFT for yy in (y+1,y+2,y+3)): return None
    return y
SPOTS=[('aegea_r7_tholos','7번 도로','무너진 신탁소',(TX-3,TZ+10),['부러진 흰 기둥들이 둥글게 선 옛 신탁소 앞에 섰다.','빈 세발솥 위로 계곡 바람이 지나갔다.']),
       ('aegea_r7_fossil','7번 도로','용의 화석',(DX+3,DZ+7),['땅에 반쯤 묻힌 거대한 뼈 곁에 섰다.','뼈의 머리는 동쪽 고원을 바라보고 있었다.'])]
spl=['# 에게아 7번 도로 사진 명소 표식'];sun=[];places=[];spp=[]
for (id_,place,name,t,ln) in SPOTS:
    best=None
    for r in range(0,9):
        c=[(x,z) for x in range(t[0]-r,t[0]+r+1) for z in range(t[1]-r,t[1]+r+1) if max(abs(x-t[0]),abs(z-t[1]))==r and spot_ok(x,z) and pdist(x,z)>2.5 and all(max(abs(x-p[0]),abs(z-p[2]))>2 for p in POS.values())]
        if c: best=min(c,key=lambda p:(p[0]-t[0])**2+(p[1]-t[1])**2); break
    assert best,id_
    x,z=best; y=spot_ok(x,z); orig=get(x,y,z); spp+=[(x,z),(x-1,z-1)]
    o1,o2=get(x,y+1,z),get(x,y+2,z); c1,c2,c3=get(x-1,y+1,z-1),get(x-1,y+2,z-1),get(x-1,y+3,z-1)
    spl+=[f'setblock {x} {y+1} {z} air',f'setblock {x} {y+2} {z} air',f'setblock {x} {y} {z} light_blue_glazed_terracotta',f'setblock {x-1} {y+3} {z-1} air',f'setblock {x-1} {y+2} {z-1} lantern[hanging=false]',f'setblock {x-1} {y+1} {z-1} birch_fence']
    sun+=[f'setblock {x-1} {y+2} {z-1} air',f'setblock {x-1} {y+1} {z-1} air',f'setblock {x} {y} {z} {orig}']
    places.append({"id":"spot_"+id_,"region":"aegea","name":name,"kind":"spot","dim":DIM,"box":[x-1,z-1,x+1,z+1],"need_badges":7,"lines":ln})
    REP.setdefault('spots',[]).append((name,place,x,y+1,z,orig,(o1,o2,c1,c2,c3)))
group('route7_spot',spp,spl,f'7번 도로 사진 명소 {len(SPOTS)}곳',sun)
# =============================== 숨은 아이템 ===============================
HID=[('h37','용의 화석 머리 앞',(DX+15,DZ),'cobblemon:dragon_fang',1,'화석 머리 앞 흙 속에서 용의이빨을 찾았다! 저 뼈의 주인 것일까?'),
     ('h38','고요한 못 동쪽 물가',(FX+8,FZ+2),'cobblemon:mystic_water',1,'못가 돌 틈에서 신비의물방울을 찾았다!'),
     ('h39','무너진 신탁소 뒤',(TX-10,TZ-4),'cobblemon:wise_glasses',1,'쓰러진 기둥 뒤에서 박식안경을 찾았다! 옛 신관이 쓰던 걸까?')]
for h in HID: assert not os.path.exists(f'{Z}/advancement/hidden/{h[0]}.json'),h[0]
hl=['# 에게아 7번 도로 숨은 아이템','kill @e[type=minecraft:interaction,tag=cbv.er7hid]'];hp=[]
for hid,desc,(x,z),item,cnt,msg in HID:
    r=near(x,z,4,hi=HI); assert r,hid; x,y,z=r; hp.append((x,z))
    hl.append(f'summon minecraft:interaction {x}.5 {y} {z}.5 {{width:1.0f,height:1.0f,response:1b,Tags:["cbv.er7hid","cbv.i.ehid_{hid}"]}}')
    a=json.load(open(f'{Z}/advancement/hidden/h11.json')); w(f'{Z}/advancement/hidden/{hid}.json',json.loads(json.dumps(a).replace('ehid_h11',f'ehid_{hid}').replace('hidden/h11',f'hidden/{hid}')))
    w(f'{Z}/function/hidden/{hid}.mcfunction','\n'.join([f'advancement revoke @s only cbv_aegea:hidden/{hid}',
      f'execute if entity @s[tag=cbv.egot.{hid}] run return run tellraw @s {{"text": "여기는 이미 살펴봤다.", "color": "gray"}}',
      f'tag @s add cbv.egot.{hid}',f'give @s {item} {cnt}','playsound minecraft:entity.item.pickup master @s ~ ~ ~ 1 1',f'tellraw @s {{"text": "{msg}", "color": "aqua"}}'])+'\n')
    REP.setdefault('hidden',[]).append((hid,desc,x,y,z,item,cnt))
group('route7_hidden',hp,hl,f'7번 도로 숨은 아이템 {len(HID)}곳',['kill @e[type=minecraft:interaction,tag=cbv.er7hid]'])
# =============================== 풀숲 바이옴 (다른 바이옴에 걸친 풀숲 칸을 6번 도로 바이옴으로) ===============================
B4=np.load('/tmp/ae/biome4.npy'); BION=['sea','land','town','league','mountain','volcano','isle']+[f'r{i}' for i in range(1,9)]
cells={}
for (x,y,z),v in pickle.load(open('/tmp/ae/p26/edits.pkl','rb'))[0].items():
    if v.split('[')[0].replace('minecraft:','')=='tall_grass':
        for cx,cz,rx,rz,sd,ov in R6['grass']:
            if abs(x-cx)<=rx+1 and abs(z-cz)<=rz+1:
                bi=BION[B4[z//4,x//4]]
                if bi!='r7': cells[(x//4*4,z//4*4)]=bi
bl=['# 7번 도로 풀숲 칸의 바이옴을 cbv:aegea_r7 로 (지금 바이옴이 예전 그대로인 칸만)'];bu=['# 되돌리기: 그 칸만 예전 바이옴으로']
for (x,z),bi in sorted(cells.items()):
    bl.append(f'fillbiome {x} 85 {z} {x+3} 125 {z+3} cbv:aegea_r7 replace cbv:aegea_{bi}')
    bu.append(f'fillbiome {x} 85 {z} {x+3} 125 {z+3} cbv:aegea_{bi} replace cbv:aegea_r7')
if cells: group('route7_biome',list(cells),bl,f'7번 도로 풀숲 바이옴 {len(cells)}칸',bu)
REP['biome_cells']=sorted((x,z,bi) for (x,z),bi in cells.items())
# =============================== 야생 ===============================
GRASSB=["minecraft:grass_block","minecraft:coarse_dirt","minecraft:podzol","minecraft:dirt"]
TG=["minecraft:tall_grass","minecraft:large_fern"]
def sp_(i,pk,bucket,weight,lv,extra=None):
    c={"dimensions":[DIM],"biomes":["cbv:aegea_r7"],"canSeeSky":True,"neededBaseBlocks":GRASSB,"neededNearbyBlocks":TG}
    if extra: c.update(extra)
    return {"id":f"aegea-aegea_r7-{pk}-{i}","type":"pokemon","pokemon":pk,"bucket":bucket,"weight":weight,"level":lv,"spawnablePositionType":"grounded","condition":c}
R4S=[sp_(0,'swablu','common',60.0,'44-47',{"timeRange":"day"}),sp_(1,'noibat','common',55.0,'44-47',{"timeRange":"night"}),sp_(2,'drilbur','common',45.0,'44-47'),
     sp_(3,'trapinch','uncommon',24.0,'45-47',{"timeRange":"day"}),sp_(4,'axew','uncommon',22.0,'45-47'),sp_(5,'bagon','uncommon',18.0,'45-47'),
     sp_(6,'sandile','uncommon',20.0,'45-47',{"timeRange":"day"}),sp_(7,'golett','uncommon',16.0,'45-47',{"timeRange":"night"}),
     sp_(8,'gible','rare',4.0,'46-48'),sp_(9,'deino','rare',3.0,'46-48',{"timeRange":"night"}),sp_(10,'jangmoo','rare',3.0,'46-48',{"timeRange":"day"})]
for s in R4S: assert info(s['pokemon']).get('implemented'),s['pokemon']
w(f'{Z}/spawn_pool_world/aegea_r7.json',{"enabled":True,"neededInstalledMods":[],"neededUninstalledMods":[],"spawns":R4S})
REP['spawn']=[(s['pokemon'],s['bucket'],s['level'],s['condition'].get('timeRange','항상')) for s in R4S]
# =============================== 트레이너 (e_r7_*, 그림은 RCT 기본에서 빌림. 1단계 + _t2/_t3) ===============================
exec(open('/tmp/ae/p27/teams27.py').read())
def mon(sp,lv):
    d=info(sp); ab=d['abilities'][0].replace('h:','')
    lm=[(int(m.split(':')[0]),m.split(':')[1]) for m in d['moves'] if m.split(':')[0].isdigit() and int(m.split(':')[0])<=lv]
    mv=[]
    for _,m in sorted(lm,key=lambda x:x[0]):
        if m in mv: mv.remove(m)
        mv.append(m)
    return {"species":sp,"level":lv,"nature":"hardy","ability":ab,"moveset":mv[-4:],"ivs":{k:12 for k in ('hp','atk','def','spa','spd','spe')}}
TR=[('e_r7_chrysa','psychic_kendra_0418',(478,522),'점술가 크리사',[('meowstic',44),('swoobat',44),('gothorita',45)],"시빌의 바위 아래에선 점괘가 잘 맞아. 네 승부도 점쳐 볼까?","점괘가 빗나갔네... 바위가 심술을 부렸나 봐.","내 점괘는 틀리지 않아!"),
    ('e_r7_kallias','ruin_maniac_calvin_03cb',(507,496),'유적 마니아 칼리아스',[('claydol',44),('golett',45),('krokorok',45)],"신탁소 기둥이 몇 개 서 있는지 세고 있었어! 방해하면 배틀이야!","세던 숫자를 잊어버렸잖아...","돌기둥처럼 버텨 냈지!"),
    ('e_r7_nereus','fisherman_andrew_00e9',(538,512),'낚시꾼 네레우스',[('dratini',45),('seaking',45),('quagsire',46)],"쉿! 이 못에 용이 산다는 소문이 있어. 대신 너랑 한 판 낚아 보자!","오늘은 허탕이네...","대어를 낚았다!"),
    ('e_r7_drakon','dragon_tamer_darien_0497',(590,462),'드래곤 조련사 드라콘',[('gabite',46),('fraxure',46),('shelgon',47)],"저 화석을 보러 왔어? 고원 위 용들의 조상일지도 몰라. 내 용들이 먼저 인사할게!","너희, 꽤 하는구나. 고원에서 다시 보자.","용의 힘을 봤지?"),
    ('e_r7_pelops','hiker_alan_00b9',(646,454),'등산가 펠롭스',[('boldore',46),('gurdurr',46),('graveler',47)],"이 오르막 끝이 아스트라 고원이야. 다리 힘은 남았어? 확인해 보자!","다리가 풀렸어... 너 대단하다.","오르막에선 내가 한 수 위지!")]
TEXL=[l.strip() for l in open('/tmp/dl/tex.txt')]
assert all(t[1] in TEXL for t in TR)
for tid,*_ ,team,intro,win,lose in [(t[0],t[1],t[2],t[3],t[4],t[5],t[6],t[7]) for t in TR]:
    for sp,lv in team: assert info(sp).get('implemented'),sp
TR_YAW={'east':-90,'west':90,'south':0,'north':180}
sight=[];pl=[];tp=[];trep=[];TEX={};rev=[]
def put_tr(nid,name,team_json,intro,win,lose,potion,ivl):
    w(f'{PK}/data/rctmod/trainers/{nid}.json',{"name":{"literal":name},"identity":TRID,"ai":{"type":"rct","data":{"maxSelectMargin":0.3}},"battleRules":{"maxItemUses":1},"bag":[{"item":potion,"quantity":1}],"team":team_json})
    w(f'{PK}/data/rctmod/mobs/trainers/single/{nid}.json',MOB)
    w(f'{PK}/data/rctmod/dialogs/trainers/single/{nid}.json',{k:[{"translatable":v}] for k,v in {"on_battle_start":intro,"on_battle_won":lose,"on_battle_lost":win,"trainer_won":lose,"trainer_lost":win,"on_cooldown":"잠깐 쉬는 중이야."}.items()})
    w(f'{PK}/data/rctmod/loot_table/trainers/single/{nid}.json',{"type":"minecraft:entity","pools":[{"rolls":1,"entries":[{"type":"minecraft:item","name":potion}]}]})
MOB0=json.load(open(f'{PK}/data/rctmod/mobs/trainers/single/e_r3_tassos.json'))
for tid,texid,(x0,z0),name,team,intro,win,lose in TR:
    r=near(x0,z0,4,hi=HI); assert r,(name,x0,z0); x,y,z=r
    assert pdist(x,z)>=1.5,(tid,pdist(x,z))
    q=min(DP,key=lambda p:(p[0]-x)**2+(p[1]-z)**2); dx,dz=q[0]-x,q[1]-z
    face=('east' if dx>0 else 'west') if abs(dx)>=abs(dz) else ('south' if dz>0 else 'north'); yaw=TR_YAW[face]
    TRID=tid; MOB=MOB0
    put_tr(tid,name,[mon(s,l) for s,l in team],intro,win,lose,"cobblemon:super_potion",12); TEX[tid]=texid
    for t,tm in T[tid].items():
        iv=20 if t==2 else 28
        for sp,lv,mv in tm: assert not check(sp,lv,mv,'x')[0],(tid,sp)
        put_tr(f'{tid}_t{t}',name,[{"species":sp,"level":lv,"nature":"hardy","ability":info(sp)['abilities'][0].replace('h:',''),"moveset":mv,"ivs":{k:iv for k in ('hp','atk','def','spa','spd','spe')}} for sp,lv,mv in tm],intro,win,lose,"cobblemon:hyper_potion",iv)
        TEX[f'{tid}_t{t}']=texid; rev.append(f"[{tid}_t{t}] {name}: "+', '.join(f'{sp} {lv}' for sp,lv,_ in tm))
    pl.append(f'execute in {DIM} positioned {x}.5 {y} {z}.5 rotated {yaw} 0 run rctmod trainer summon_persistent {tid} ~ ~ ~')
    pl.append(f'execute in {DIM} positioned {x}.5 {y} {z}.5 as @e[type=rctmod:trainer,distance=..1.5,limit=1,sort=nearest] run data merge entity @s {{NoAI:1b,Invulnerable:1b,Rotation:[{yaw}f,0f],PersistenceRequired:1b,Tags:["cbv.eroute7"]}}')
    tp.append((x,z))
    sight.append({"id":tid,"route":"aegea_r7","name":name,"dim":DIM,"pos":[x+0.5,y,z+0.5],"facing":face,"range":6,"intro":intro,"win":win,"lose":lose})
    trep.append((name,tid,x,y,z,face,', '.join(f'{s} Lv.{l}' for s,l in team)))
w(f'{Z}/function/routes7/place.mcfunction','# 관리자: 에게아 7번 도로 트레이너 놓기 (다시 실행해도 겹치지 않음)\n'+fa(tp)+'\nschedule function cbv_aegea:routes7/place2 60t\n')
w(f'{Z}/function/routes7/place2.mcfunction',f'execute in {DIM} run kill @e[type=rctmod:trainer,tag=cbv.eroute7]\n'+'\n'.join(pl)+'\nschedule function cbv_aegea:routes7/place3 40t\n')
w(f'{Z}/function/routes7/place3.mcfunction',fr(tp)+f'\ntellraw @a[tag=cbv.admin] {{"text": "[에게아] 7번 도로 트레이너 {len(TR)}명 배치 완료", "color": "green"}}\n')
w(f'{Z}/function/routes7/undo.mcfunction',fa(tp)+'\nschedule function cbv_aegea:routes7/undo2 60t\n')
w(f'{Z}/function/routes7/undo2.mcfunction',f'execute in {DIM} run kill @e[type=rctmod:trainer,tag=cbv.eroute7]\n'+fr(tp)+'\n')
REP['trainers']=trep; open(OUT+'/review_r7_tiers.txt','w').write('\n'.join(rev)+'\n')
RP=OUT+'/rp_add/assets/rctmod/textures/trainers/single'; os.makedirs(RP)
with zipfile.ZipFile('/tmp/dl/rct.jar') as zj:
    for nid,src in TEX.items(): open(f'{RP}/{nid}.png','wb').write(zj.read(f'assets/rctmod/textures/trainers/single/{src}.png'))
shutil.make_archive(OUT+'/rp_add_aegea_r7','zip',OUT+'/rp_add')
w(OUT+'/texture_map_aegea_r7.json',{"_설명":"에게아 7번 도로 트레이너 ID(1·2·3단계) -> 그림을 빌려 온 RCT 기본 ID. 리소스팩 assets/rctmod/textures/trainers/single/<새 ID>.png","map":TEX})
w(OUT+'/sight_aegea_add_p27.json',{"_설명":"config/cbv/sight.json 의 trainers 배열 끝에 이 5줄을 더해요 (다른 줄은 그대로).","trainers":sight})
# =============================== 서문 경비 대사 ===============================
def setdl(id_,dl):
    w(f'{Z}/dialogues/{id_}.json',{"speakers":{"npc":{"face":"q.npc.face(false);","name":{"type":"expression","expression":"q.npc.name"}}},"pages":[{"id":f"p{i}","speaker":"npc","lines":[ln],"input":(f"q.dialogue.set_page('p{i+1}');" if i+1<len(dl) else "q.dialogue.close();")} for i,ln in enumerate(dl)]})
assert os.path.exists(f'{Z}/dialogues/dl_nguard.json')
setdl('dl_nguard',['북동문 밖은 7번 도로, 신탁의 계곡이야. 계곡으로 내려갔다가 동쪽 고원까지 올라가는 길이지.','고원 위엔 용을 다루는 마을이 들어설 거래. 길 트레이너들도 용을 써. 배지 7개는 있어야 편할 거야.'])
# =============================== 묶음 / 순간이동 / 설정 ===============================
PARTS=('route7_npc','route7_spot','route7_hidden')+(('route7_biome',) if cells else ())
w(f'{Z}/function/route7/all.mcfunction','# 관리자: 7번 도로 사람과 물건 전부 놓기 (다시 실행해도 겹치지 않음). 새 NPC·트레이너 종류라 서버 재시작 뒤에 실행\n'+'\n'.join(f'function cbv_aegea:{d}/apply' for d in PARTS)+'\nfunction cbv_aegea:routes7/place\n')
w(f'{Z}/function/route7/all_undo.mcfunction','# 관리자: 7번 도로 것만 치우기\n'+'\n'.join(f'function cbv_aegea:{d}/undo' for d in PARTS)+'\nfunction cbv_aegea:routes7/undo\n')
for n,(x,z,yaw) in {'tp':(424,592,-90),'tp_tholos':(TX+2,TZ+10,180),'tp_fossil':(DX,DZ+8,180)}.items():
    r=near(x,z,3,hi=HI); assert r,n; x,y,z=r; w(f'{Z}/function/route7/{n}.mcfunction',f'execute in {DIM} run tp @s {x}.5 {y} {z}.5 {yaw} 0\n'); REP.setdefault('tp',{})[n]=(x,y,z)
jp=[{"id":"aegea_r7","region":"aegea","name":"7번 도로 · 신탁의 계곡","kind":"route","dim":DIM,"box":[405,417,706,610],"need_badges":7,"lines":["델포스 북동문을 나와 신탁의 계곡으로 내려갔다.","무너진 신탁소와 용의 화석을 지나 동쪽 고원으로 올라갔다."]}]+places
w(OUT+'/journal_aegea_add_p27.json',{"_설명":"journal.json 에 더할 P27 줄. places 3줄(7번 도로, 사진 명소 2). 배지 7개 기준(델포스 체육관 다음). id 에 aegea 를 넣었어요.","places":jp,"advancements":[]})
titles=[{"id":"aegea_starlit_pond","name":"✧ 별을 비춘 못","grade":"rare","desc":"한밤중 고요한 못가에 섰다.","condition":{"type":"at","dim":DIM,"box":[FX-6,FY-1,FZ-5,FX+6,FY+4,FZ+5],"weather":"clear","time":"midnight","need_badges":7},"hidden":True}]
w(OUT+'/titles_aegea_add_p27.json',{"_설명":"titles.json 의 titles 에 더할 P27 칭호 1개 (숨은 칭호).","titles":titles})
json.dump(REP,open(OUT+'/report_p27.json','w'),ensure_ascii=False,indent=1,default=int)
shutil.make_archive(OUT+'/cbv_aegea_people','zip',PK)
for k in ('npc','spots','hidden','trainers'):
    for r in REP[k]: print(k,*r)
print('biome',len(cells),'tp',REP['tp'])

# -*- coding: utf-8 -*-
"""에게아 P24 사람 팩: 델포스시티. 라이브 사람 팩(P22: 6번 도로까지, /tmp/ae/p22/out/cbv_aegea_people) 위에 더함.
땅은 델포스시티가 들어간 모습(/tmp/ae/p23/vol_0_1, /tmp/ae/p21/vol_1_1). 스탬프·기술 스승은 people24.py 결과로 덮어씀(다른 마을 것 그대로 + 델포스)."""
exec(open('/tmp/ae/p3/mhdr.py',encoding='utf-8').read().replace("/tmp/ae/p4/edits.pkl","/tmp/ae/p23/edits.pkl").replace("OUT='/tmp/ae/p3/out'","OUT='/tmp/ae/p24/out'"))
VV={}
def get(x,y,z):
    k=(x//512,z//512)
    if k not in VV: VV[k]=np.load({(0,1):'/tmp/ae/p23/vol_0_1.npy',(1,1):'/tmp/ae/p21/vol_1_1.npy'}.get(k,f'/tmp/ae/vol_{k[0]}_{k[1]}.npy'),mmap_mode='r')
    return bk.ST[VV[k][y-bk.YMIN,z%512,x%512]].replace('minecraft:','')
assert get(330,113,625).startswith('dark_oak_wall_sign') and get(330,110,662)=='calcite',(get(330,113,625),get(330,110,662))
META=json.load(open('/tmp/ae/p23/meta.json')); AI=META['dl']
HOUSES={n:(b['ox'],b['oz'],b['k'],b['w'],b['d']) for n,b in META['dlb'].items()}
HY=109; HI=140
# ---- 스승 자리 먼저 정하고 스탬프·스승 생성기 실행
tx,tz=L('dltutor',5,4); r=near(tx,tz,2,hi=HI); assert r; json.dump(list(r),open('/tmp/ae/p24/tutor_pos.json','w'))
assert os.system('cd /tmp/ae/p24 && python3 people24.py')==0
shutil.rmtree(OUT,ignore_errors=True); shutil.copytree('/tmp/ae/p22/out/cbv_aegea_people',PK)
G='/tmp/ae/p24/pgen/cbv_aegea_people'
for sub in ('data/cbv_aegea/function/stamp','data/cbv_aegea/advancement/stamp','data/cbv_aegea/function/tutor','data/cbv_aegea/npcs/e_t_psy.json'):
    s,d=G+'/'+sub,PK+'/'+sub
    if os.path.isdir(s): shutil.copytree(s,d,dirs_exist_ok=True)
    else: shutil.copy(s,d)
shutil.copy('/tmp/ae/p24/pgen/tutor.aegea.json',OUT+'/tutor.aegea.json')
pm=json.load(open(PK+'/pack.mcmeta')); pm['pack']['description']='에게아 사람과 물건 (마을 8곳, 1~6번 도로)'; w(PK+'/pack.mcmeta',pm)
PU=(120,70,150); LV=(190,160,220)
HS=AI['houses']; KIND=['seer','weaver','baker','kids']
def hs(kind,i=0): return [n for j,n in enumerate(HS) if KIND[j%4]==kind][i]
GFX,GFZ=AI['gym_front']; PCX,PCZ=AI['plaza']; EGX,EGZ=AI['egate']; NGX,NGZ=AI['ngate']; THX,THY,THZ=AI['theater']; TMX,TMY,TMZ=AI['temple']
NP=[
('dl_nurse','간호사 엘피스','dlcenter',(6,3),None,['델포스 포켓몬센터예요. 먼 길 걸어온 포켓몬들 여기서 쉬어 가요.','카산드라 관장님은 에스퍼 타입을 써요. 벌레, 고스트, 악 기술이 잘 통할 거예요.'],dict(skin=P,hair=(60,40,30),hairstyle='bun',shirt=(240,170,190),pants=WH,shoes=WH,hat=WH,apron=WH)),
('dl_clerk','프렌들리숍 점원 니코스','dlmart',(3,3),None,['프렌들리숍 델포스점입니다. 순례자분들은 상처약을 많이 사 가요.','빛의점토 써 봤어요? 벽 기술이 훨씬 오래 가요.'],dict(skin=T,hair=(40,34,30),shirt=(70,120,190),pants=(50,50,60),shoes=BK,apron=(90,150,220))),
('dl_guide','체육관 안내원 셀레네','out',(GFX-4,GFZ+6),0,['별의 관측탑, 델포스 체육관에 온 걸 환영해요!','관측탑 남쪽 문 앞에 서면 들어가요. 안은 별자리를 읽어야 길이 열린대요.','관장 카산드라님은 에스퍼 타입이에요. 벌레, 고스트, 악 기술을 챙겨 가요.'],dict(skin=P,hair=(230,220,240),hairstyle='long',shirt=PU,pants=(60,60,70),skirt=(60,60,70),shoes=WH)),
('dl_inn','월계수 여관 주인 다프네','dlinn',(6,4),None,['월계수 여관이에요. 순례자분은 첫날 묵는 값을 반만 받아요.','밤에 극장 쪽에서 노랫소리가 들려도 놀라지 마요. 옛날 합창단 연습이래요.'],dict(skin=T,hair=GY,hairstyle='bun',shirt=(120,150,90),pants=(80,70,60),skirt=(80,70,60),shoes=BR,apron=(236,232,220))),
('dl_archivist','문서관지기 헤로도로스','dllib',(6,6),None,['이 서가에는 천 년 치 신탁이 적혀 있어. 맞은 것도 틀린 것도 다.','가장 오래된 두루마리엔 "물이 하늘을 비출 때 별이 내려온다"고 적혀 있지. 무슨 뜻인지는 아무도 몰라.'],dict(skin=D,hair=WH,shirt=(110,90,140),pants=(70,60,80),shoes=BR,beard=WH)),
('dl_priestess','신전 무녀 테미스토','out',(TMX,TMZ+14),180,['신탁 신전이에요. 물음을 품고 들어가 세발솥 앞에 서 보세요.','신탁은 언제나 두 가지로 읽혀요. 어느 쪽을 믿을지는 듣는 사람 몫이에요.'],dict(skin=P,hair=(30,24,20),hairstyle='long',shirt=WH,pants=WH,skirt=WH,shoes=WH,hat=LV)),
('dl_actor','극장 배우 아리온','out',(THX+5,THZ+2),-90,['이 무대에서 옛사람들은 영웅 이야기를 노래했지. 메아리가 객석 끝까지 닿아.','극장 맨 윗줄에 앉아 봐. 무대 위 속삭임도 들린다고!'],dict(skin=T,hair=(110,70,40),shirt=(220,180,60),pants=(90,60,40),shoes=BR)),
('dl_seer','점술가 시빌라',hs('seer'),(2,3),None,['손바닥 말고 눈을 보여 줘. 음, 너는 곧 아주 높은 곳에 오를 거야.','하늘의 계단 끝에 전당이 있다지. 거기 닿는 사람은 손에 꼽아.'],dict(skin=P,hair=(70,50,90),hairstyle='long',shirt=PU,pants=(60,40,80),skirt=(60,40,80),shoes=BK,hat=LV)),
('dl_weaver','보라 천 짜는 사람 필로멜라',hs('weaver'),(2,3),None,['신전 휘장의 보라색은 바닷가 조개에서 얻은 물감이래. 무척 귀했지.','보라 지붕도 그 색을 흉내 낸 거야. 그래서 마을이 온통 보라빛이지.'],dict(skin=T,hair=(140,90,50),hairstyle='long',shirt=LV,pants=(90,90,100),skirt=(90,90,100),shoes=BR)),
('dl_baker','빵 굽는 사람 키릴로스',hs('baker'),(2,3),None,['순례자들은 새벽에 길을 나서. 그래서 내 화덕은 해 뜨기 전에 불이 붙지.','월계수 잎 한 장 얹은 빵은 운이 좋아진대. 믿거나 말거나!'],dict(skin=D,hair=(40,34,30),shirt=(230,220,180),pants=(100,80,60),shoes=BR,apron=WH)),
('dl_kid','광장 아이 이오','plaza',(PCX+4,PCZ+11),180,['배꼽돌이 세상 한가운데래. 그럼 여기서 뛰면 세상이 흔들려?','나는 커서 관장님처럼 앞날을 보는 트레이너가 될 거야!'],dict(skin=F,hair=(60,40,30),hairstyle='long',shirt=(200,150,230),pants=(60,90,140),skirt=(60,90,140),shoes=WH)),
('dl_elder','배꼽돌 할아버지 피토클레스','plaza',(PCX-4,PCZ-11),0,['옛날 옛적, 하늘의 큰 새 두 마리가 세상 끝에서 마주 날아와 여기서 만났대. 그래서 여기가 한가운데지.','배꼽돌을 지키는 건 우리 집안 일이야. 돌은 말이 없지만, 밤엔 가끔 따뜻해.'],dict(skin=T,hair=WH,shirt=WH,pants=(140,130,120),shoes=BR,beard=WH)),
('dl_eguard','동문 경비 파우사니아스','out',(EGX-4,EGZ+5),90,['동문 밖은 6번 도로, 성스러운 길이야. 아레나시티까지 쭉 내리막이지.','길가 보물창고에 손대면 안 돼. 학자 양반이 엄청 화낸다고.'],dict(skin=D,hair=(30,26,24),shirt=PU,pants=(70,70,80),shoes=BR,hat=(90,70,110))),
('dl_nguard','북동문 경비 아낙시만드로스','out',(NGX-4,NGZ+5),90,['북동문 밖은 7번 도로, 신탁의 계곡으로 가는 길이야. 아직 길을 내는 중이라 막아 뒀어.','계곡 끝 높은 곳에 용을 부리는 마을이 있대. 거긴 배지 7개는 있어야 갈 수 있을 거야.'],dict(skin=T,hair=(50,40,30),shirt=PU,pants=(70,70,80),shoes=BR,hat=(90,70,110))),
('dl_pilgrim','순례자 크산티페','out',(PCX+14,PCZ+18),180,['드디어 델포스야! 물어볼 게 잔뜩 있었는데, 막상 오니 하나도 생각이 안 나.','신탁은 하루에 한 번밖에 안 내려준대. 그러니까 잘 골라야 해.'],dict(skin=P,hair=(140,100,60),hairstyle='long',shirt=(200,190,160),pants=(120,100,80),skirt=(120,100,80),shoes=BR,hat=(180,160,120))),
]
lines=[f'# 에게아 델포스시티 NPC {len(NP)}명. delfos_npc/apply 가 강제 로드 후 실행해요','kill @e[tag=cbv.edlnpc,type=!minecraft:player]']
POS={};sk_l=[];pts=[]
for (id_,name,house,ab,yaw,dl,sk) in NP:
    if house in ('out','plaza'):
        tx,tz=ab; yw=yaw; r=near(tx,tz,3,hi=HI)
    else:
        tx,tz=L(house,*ab); yw=yaw if yaw is not None else yawof(house); r=near(tx,tz,2,hi=HI)
    assert r,(id_,tx,tz); x,y,z=r
    assert all(max(abs(x-p[0]),abs(z-p[2]))>1 for p in POS.values()),id_
    POS[id_]=(x,y,z); pts.append((x,z)); A,tex=texof(id_,sk); sk_l.append((A,name))
    w(f'{Z}/npcs/{id_}.json',{"names":[name],"resourceIdentifier":"cobblemon:standard","hitbox":"player","canDespawn":False,"isInvulnerable":True,"isMovable":False,"isLeashable":False,"allowProjectileHits":False,"battleConfiguration":{"canChallenge":False},"interaction":{"type":"dialogue","dialogue":f"cbv_aegea:{id_}"}})
    w(f'{Z}/dialogues/{id_}.json',{"speakers":{"npc":{"face":"q.npc.face(false);","name":{"type":"expression","expression":"q.npc.name"}}},"pages":[{"id":f"p{i}","speaker":"npc","lines":[ln],"input":(f"q.dialogue.set_page('p{i+1}');" if i+1<len(dl) else "q.dialogue.close();")} for i,ln in enumerate(dl)]})
    lines.append(f'summon cobblemon:npc {x}.5 {y} {z}.5 {{NPCClass:"cbv_aegea:{id_}",Tags:["cbv.enpc","cbv.edlnpc"],PersistenceRequired:1b,Invulnerable:1b,AppliedAspects:["model-default"],Rotation:[{yw}f,0f],NPCPlayerTexture:{{Model:"DEFAULT",Texture:[B;{tex}]}}}}')
    REP.setdefault('npc',[]).append((id_,name,x,y,z,yw))
for i in range(0,len(sk_l),10): sheetof(sk_l[i:i+10],OUT+f'/delfos_npc_skins_v1{"abc"[i//10]}.png')
group('delfos_npc',pts,lines,f'델포스시티 NPC {len(NP)}명',['kill @e[tag=cbv.edlnpc,type=!minecraft:player]'])
# 회복 기계 · PC (센터 k1: 정면 서쪽)
hx,hz=AI['center_heal']; px,pz=AI['center_pc']
for (x,y,z) in ((hx,HY,hz),(px,HY,pz),(px,HY+1,pz)): assert nm(get(x,y,z)) in EMPTY,(x,y,z,get(x,y,z))
assert nm(get(hx,HY-1,hz))=='red_concrete',get(hx,HY-1,hz)
pc_l=[f'setblock {hx} {HY} {hz} cobblemon:healing_machine[facing=west]',f'setblock {px} {HY} {pz} cobblemon:pc[facing=west,part=bottom,on=false]',f'setblock {px} {HY+1} {pz} cobblemon:pc[facing=west,part=top,on=false]']
group('delfos_center',[(hx,hz)],pc_l,'델포스 포켓몬센터 회복 기계·PC',[f'setblock {px} {HY+1} {pz} air',f'setblock {px} {HY} {pz} air',f'setblock {hx} {HY} {hz} air'])
REP['heal']=(hx,HY,hz); REP['pc']=(px,HY,pz)
# =============================== 상점 ===============================
MART=json.load(open('/tmp/alp/data/cbv_albia/cobbledollars/shop/o_shop.json',encoding='utf-8'))[:2]
def it(item,name,lore,price,key,color):
    return {"item":item,"components":{"minecraft:item_name":json.dumps({"text":name,"italic":False,"color":color},ensure_ascii=False),
      "minecraft:lore":[json.dumps({"text":l,"italic":False,"color":"gray"},ensure_ascii=False) for l in lore]+[json.dumps({"text":"에게아 지방 특산품","italic":False,"color":"dark_aqua"},ensure_ascii=False)],
      "minecraft:custom_data":'{cbv_region:"aegea",cbv_item:"%s"}'%key},"price":str(price)}
S_=lambda *a: it(*a,'light_purple'); Fd=lambda *a: it(*a,'gold'); Hh=lambda item,price:{"item":item,"price":str(price)}
SH={
'dl_shop':('델포스 프렌들리숍','dl_clerk','프렌들리숍 점원 니코스','어서 오세요, 델포스점이에요.',True,[('델포스 특산품',[Hh('cobblemon:twisted_spoon',20000),Hh('cobblemon:light_clay',10000),Hh('cobblemon:psychic_seed',8000),Hh('cobblemon:mental_herb',6000),
   S_('minecraft:paper','배꼽돌 광장 엽서',['보라 별빛 바닥과 배꼽돌 그림'],500,'dl_postcard')])]),
'dl_cloth':('보라 천 공방','dl_weaver','보라 천 짜는 사람 필로멜라','신전 휘장과 같은 보라 천이야. 하나 들여갈래?',False,[('천과 깃발',[
   S_('minecraft:purple_banner','신전 휘장 깃발',['신탁 신전에 거는 보라 휘장'],900,'dl_banner'),
   S_('minecraft:purple_wool','조개 보라 천',['바닷가 조개 물감으로 물들인 천'],300,'dl_wool'),
   S_('minecraft:magenta_carpet','순례자 깔개',['순례자들이 쉼터에 펴던 깔개'],250,'dl_carpet'),
   Hh('cobblemon:resist_feather',300),Hh('cobblemon:genius_feather',300)])]),
'dl_bakery':('새벽 화덕 빵집','dl_baker','빵 굽는 사람 키릴로스','해 뜨기 전에 구운 거야. 아직 따뜻해!',False,[('먹을거리',[
   Fd('minecraft:bread','월계수 잎 빵',['월계수 잎 한 장을 얹은 둥근 빵'],200,'dl_laurelbread'),
   Fd('minecraft:honey_bottle','신전 꿀',['신전 뒤 벌통에서 뜬 꿀'],250,'dl_honey'),
   Fd('minecraft:pumpkin_pie','무화과 파이',['순례자들이 아껴 먹는 달콤한 파이'],350,'dl_figpie')])]),
}
for item in ('twisted_spoon','light_clay','psychic_seed','mental_herb','resist_feather','genius_feather'):
    assert any(f.endswith(f'/models/item/{item}.json') for f in os.popen("unzip -l /tmp/dl/cm.jar 'assets/cobblemon/models/item/*'").read().split()),item
shl=['# 에게아 델포스 상점: 가게 주인을 감싸는 interaction 개체','kill @e[type=minecraft:interaction,tag=cbv.edlshop]'];rows=[];sp=[]
for sid,(name,npc,npcname,greet,mart,cats) in SH.items():
    x,y,z=POS[npc]; sp.append((x,z))
    w(f'{Z}/cobbledollars/shop/{sid}.json',(MART if mart else [])+[{"name":c,"offers":o} for c,o in cats])
    w(f'{Z}/advancement/shop/{sid}.json',{"criteria":{"i":{"trigger":"minecraft:player_interacted_with_entity","conditions":{"entity":{"type":"minecraft:interaction","nbt":"{Tags:[\"cbv.i.eshop_%s\"]}"%sid}}}},"rewards":{"function":f"cbv_aegea:shop/{sid}"}})
    w(f'{Z}/function/shop/{sid}.mcfunction',f'advancement revoke @s only cbv_aegea:shop/{sid}\ntellraw @s [{{"text":"<{npcname}> ","color":"yellow"}},{{"text":"{greet}","color":"white"}}]\nfunction cbv:shop/open {{kind:"shop",id:"cbv_aegea:{sid}"}}\n')
    shl.append(f'summon minecraft:interaction {x}.5 {y} {z}.5 {{width:0.9f,height:2.0f,response:1b,Tags:["cbv.edlshop","cbv.i.eshop_{sid}"]}}')
    for c,o in cats:
        for e in o: rows.append((name,json.loads(e['components']['minecraft:item_name'])['text'] if 'components' in e else e['item'],e['item'],e['price']))
for sid in SH: assert not os.path.exists(f'/tmp/ae/p22/out/cbv_aegea_people/data/cbv_aegea/cobbledollars/shop/{sid}.json'),sid
group('delfos_shop',sp,shl,f'델포스 상점 {len(SH)}곳',['kill @e[type=minecraft:interaction,tag=cbv.edlshop]'])
REP['shops']=rows
# =============================== 사진 명소 ===============================
def topy(x,z):
    for y in range(HI,60,-1):
        if nm(get(x,y,z)) not in SOFT: return y
BADK=('leaves','log','water','slab','stairs','fence','wall','lantern','pot','glass','door','sign','farmland','lectern','pillar','campfire','rod','quartz','wool')
def spot_ok(x,z):
    y=topy(x,z); b=nm(get(x,y,z))
    if any(k in b for k in BADK): return None
    if not all(nm(get(x,yy,z)) in SOFT for yy in (y+1,y+2,y+3)): return None
    cx,cz=x-1,z-1; cy=topy(cx,cz)
    if cy!=y or any(k in nm(get(cx,cy,cz)) for k in BADK): return None
    if not all(nm(get(cx,yy,cz)) in SOFT for yy in (y+1,y+2,y+3)): return None
    return y
SPOTS=[('aegea_dl_observatory','델포스시티','별의 관측탑 앞',(GFX+6,GFZ+8),['별의 관측탑 보라 돔 아래에 섰다.','돔 꼭대기 끝에서 희미한 빛이 하늘을 가리켰다.']),
       ('aegea_dl_omphalos','델포스시티','배꼽돌 광장',(PCX+8,PCZ+12),['세상의 한가운데라는 배꼽돌 곁에 섰다.','보라 별빛 무늬가 발밑에서 사방으로 퍼져 나갔다.']),
       ('aegea_dl_theater','델포스시티','원형 극장 무대',(THX+12,THZ-10),['원형 극장 무대 옆에 섰다.','텅 빈 객석에서 옛 노래의 메아리가 들리는 것 같았다.'])]
spl=['# 에게아 델포스 사진 명소 표식'];sun=[];places=[];spp=[]
for (id_,place,name,t,ln) in SPOTS:
    best=None
    for r in range(0,9):
        c=[(x,z) for x in range(t[0]-r,t[0]+r+1) for z in range(t[1]-r,t[1]+r+1) if max(abs(x-t[0]),abs(z-t[1]))==r and spot_ok(x,z) and all(max(abs(x-p[0]),abs(z-p[2]))>2 for p in POS.values())]
        if c: best=min(c,key=lambda p:(p[0]-t[0])**2+(p[1]-t[1])**2); break
    assert best,id_
    x,z=best; y=spot_ok(x,z); orig=get(x,y,z); spp+=[(x,z),(x-1,z-1)]
    spl+=[f'setblock {x} {y+1} {z} air',f'setblock {x} {y+2} {z} air',f'setblock {x} {y} {z} light_blue_glazed_terracotta',f'setblock {x-1} {y+3} {z-1} air',f'setblock {x-1} {y+2} {z-1} lantern[hanging=false]',f'setblock {x-1} {y+1} {z-1} birch_fence']
    sun+=[f'setblock {x-1} {y+2} {z-1} air',f'setblock {x-1} {y+1} {z-1} air',f'setblock {x} {y} {z} {orig}']
    places.append({"id":"spot_"+id_,"region":"aegea","name":name,"kind":"spot","dim":DIM,"box":[x-1,z-1,x+1,z+1],"need_badges":6,"lines":ln})
    REP.setdefault('spots',[]).append((name,place,x,y+1,z,orig))
group('delfos_spot',spp,spl,f'델포스 사진 명소 {len(SPOTS)}곳',sun)
# =============================== 숨은 아이템 ===============================
GX,GZ,GR=AI['gym']
HID=[('h34','관측탑 북쪽 기단 뒤',(GX,GZ-GR-5),'cobblemon:light_clay',1,'관측탑 기단 뒤 풀숲에서 빛의점토를 찾았다!'),
     ('h35','원형 극장 뒤',(THX-17,THZ),'cobblemon:metronome',1,'극장 뒤 풀밭에서 메트로놈을 찾았다! 박자 맞추던 합창단 물건일까?'),
     ('h36','신탁 신전 뒤',(TMX,TMZ-14),'cobblemon:psychic_seed',1,'신전 뒤 돌 틈에서 사이코시드를 찾았다!')]
for h in HID: assert not os.path.exists(f'{Z}/advancement/hidden/{h[0]}.json'),h[0]
hl=['# 에게아 델포스 숨은 아이템','kill @e[type=minecraft:interaction,tag=cbv.edlhid]'];hp=[]
for hid,desc,(x,z),item,cnt,msg in HID:
    r=near(x,z,4,hi=HI); assert r,hid; x,y,z=r; hp.append((x,z))
    hl.append(f'summon minecraft:interaction {x}.5 {y} {z}.5 {{width:1.0f,height:1.0f,response:1b,Tags:["cbv.edlhid","cbv.i.ehid_{hid}"]}}')
    w(f'{Z}/advancement/hidden/{hid}.json',{"criteria":{"i":{"trigger":"minecraft:player_interacted_with_entity","conditions":{"entity":{"type":"minecraft:interaction","nbt":"{Tags:[\"cbv.i.ehid_%s\"]}"%hid}}}},"rewards":{"function":f"cbv_aegea:hidden/{hid}"}})
    w(f'{Z}/function/hidden/{hid}.mcfunction','\n'.join([f'advancement revoke @s only cbv_aegea:hidden/{hid}',
      f'execute if entity @s[tag=cbv.egot.{hid}] run return run tellraw @s {{"text": "여기는 이미 살펴봤다.", "color": "gray"}}',
      f'tag @s add cbv.egot.{hid}',f'give @s {item} {cnt}','playsound minecraft:entity.item.pickup master @s ~ ~ ~ 1 1',f'tellraw @s {{"text": "{msg}", "color": "aqua"}}'])+'\n')
    REP.setdefault('hidden',[]).append((hid,desc,x,y,z,item,cnt))
group('delfos_hidden',hp,hl,f'델포스 숨은 아이템 {len(HID)}곳',['kill @e[type=minecraft:interaction,tag=cbv.edlhid]'])
# =============================== 도시 야생 (흰 돌바닥 근처) ===============================
GRASSB=["minecraft:grass_block","minecraft:calcite","minecraft:polished_diorite","minecraft:smooth_stone","minecraft:dirt","minecraft:stone"]
def sp_(i,pk_,bucket,weight,lv,near_,extra=None):
    c={"dimensions":[DIM],"biomes":["cbv:aegea_town"],"canSeeSky":True,"neededBaseBlocks":GRASSB,"neededNearbyBlocks":near_}
    if extra: c.update(extra)
    return {"id":f"aegea-aegea_town-{pk_}-{i}","type":"pokemon","pokemon":pk_,"bucket":bucket,"weight":weight,"level":lv,"spawnablePositionType":"grounded","condition":c}
NB=["minecraft:calcite","minecraft:purpur_block","minecraft:smooth_quartz"]
TOWN=[sp_(70,'espurr','common',16.0,'39-42',NB),sp_(71,'natu','uncommon',8.0,'39-42',NB,{"timeRange":"day"}),sp_(72,'solosis','rare',2.0,'40-43',NB,{"timeRange":"night"})]
for s in TOWN:
    f=glob.glob(f'/tmp/dl/cm/data/cobblemon/species/*/{s["pokemon"]}.json'); assert f and json.load(open(f[0])).get('implemented'),s['pokemon']
w(f'{Z}/spawn_pool_world/aegea_town_delfos.json',{"enabled":True,"neededInstalledMods":[],"neededUninstalledMods":[],"spawns":TOWN})
REP['spawn']=[('cbv:aegea_town(흰 돌바닥 근처)',s['pokemon'],s['bucket'],s['level']) for s in TOWN]
# =============================== 묶음 / 순간이동 ===============================
PARTS=('delfos_npc','delfos_center','delfos_shop','delfos_spot','delfos_hidden')
w(f'{Z}/function/delfos/all.mcfunction','# 관리자: 델포스시티 사람과 물건 전부 놓기 (다시 실행해도 겹치지 않음). 새 NPC 종류라 서버 재시작 뒤에 실행. 스탬프대·기술 스승도 다시 놓아요(다른 마을 것 포함, 겹치지 않음)\n'+'\n'.join(f'function cbv_aegea:{d}/apply' for d in PARTS)+'\nfunction cbv_aegea:stamp/apply\nfunction cbv_aegea:tutor/npc\n')
w(f'{Z}/function/delfos/all_undo.mcfunction','# 관리자: 델포스 것만 치우기 (스탬프대·스승은 다른 마을과 같은 함수라 그대로 둬요)\n'+'\n'.join(f'function cbv_aegea:{d}/undo' for d in PARTS)+'\n')
TPS={'tp':(PCX,PCZ+18,180),'tp_center':(AI['center_heal'][0]-12,AI['center_heal'][1]+4,90),'tp_gym':(GFX,GFZ+6,180),'tp_temple':(TMX,TMZ+16,180),'tp_theater':(THX+12,THZ,-90)}
for n,(x,z,yaw) in TPS.items():
    r=near(x,z,3,hi=HI); assert r,n; x,y,z=r
    w(f'{Z}/function/delfos/{n}.mcfunction',f'execute in {DIM} run tp @s {x}.5 {y} {z}.5 {yaw} 0\n'); REP.setdefault('tp',{})[n]=(x,y,z)
# =============================== 설정 줄 ===============================
jp=[{"id":"aegea_delfos","region":"aegea","name":"델포스시티","kind":"town","dim":DIM,"box":[250,578,416,724],"need_badges":6,"lines":["성스러운 길 끝 고원, 신탁의 마을 델포스에 도착했다.","보랏빛 지붕들 사이로 별의 관측탑 돔이 솟아 있었다."]}]+places
adv=[{"tag":"cbv.stamp.aegea.delfos","type":"stamp","region":"aegea","name":"델포스시티 스탬프","lines":["델포스시티 스탬프대에서 배꼽돌 도장을 찍었다."]}]
w(OUT+'/journal_aegea_add_p24.json',{"_설명":"journal.json 에 더할 P24 줄. places 4줄(델포스, 사진 명소 3), advancements 스탬프 1줄. 앞서 넣은 줄은 그대로 두고 추가만 해요. 배지 6개 기준. id 에 aegea 를 넣었어요.","places":jp,"advancements":adv})
titles=[{"id":"aegea_delfos_guest","name":"☽ 신탁의 손님","grade":"common","desc":"신탁의 마을 델포스에 들렀다.","condition":{"type":"key","key":"place:aegea_delfos"}},
        {"id":"aegea_omphalos_night","name":"✦ 한가운데의 밤","grade":"rare","desc":"한밤중 델포스 배꼽돌 곁에 섰다.","condition":{"type":"at","dim":DIM,"box":[PCX-3,HY-1,PCZ-3,PCX+3,HY+4,PCZ+3],"weather":"any","time":"midnight","need_badges":6},"hidden":True}]
w(OUT+'/titles_aegea_add_p24.json',{"_설명":"titles.json 의 titles 에 더할 P24 칭호 2개 (숨은 칭호 1개).","titles":titles})
mx,my,mz=AI['merchant']; assert ok(mx,my,mz),'merchant'
mc=json.load(open('/tmp/ae/p20/out/merchant.aegea.json',encoding='utf-8'))
mc['spots']=[s for s in mc['spots'] if s['id']!='delfos']+[{"id":"delfos","name":"델포스 광장 좌판","place":"델포스시티","dim":DIM,"pos":[mx,my,mz],"yaw":0,"need_badges":6,"greet":["보라 천막이야. 순례 길에 필요한 건 다 있어.","신탁 듣기 전에 배부터 채워야지."]}]
mc['_설명']=mc['_설명'].replace('테라, 아레나, 아이올로스 일곱 곳이고','테라, 아레나, 아이올로스, 델포스 여덟 곳이고')
w(OUT+'/merchant.aegea.json',mc)
rg=json.load(open('/tmp/ae/p20/out/regions_aegea_add_p20.json',encoding='utf-8'))
cb=META['dlb']['dlcenter']['bbox']
cp=near(cb[0]-2,(cb[1]+cb[3])//2,2,hi=HI); assert cp
rg['region']['centers']=[c for c in rg['region']['centers'] if c['id']!='delfos']+[{"id":"delfos","name":"델포스시티","box":[cb[0]+1,HY,cb[1]+1,cb[2]-1,HY+3,cb[3]-1],"pos":[cp[0],cp[1],cp[2]],"yaw":90}]
rg['_설명']="config/cbv/regions.json 의 에게아 줄을 이것으로 바꿔요(앞서 넣은 줄 덮어쓰기). 바뀐 점: 델포스 포켓몬센터 추가. 나머지는 P20 때와 같아요. open 은 그대로 false."
w(OUT+'/regions_aegea_add_p24.json',rg)
REP['stamp']=AI['stamp']; REP['merchant']=(mx,my,mz); REP['tutor']=json.load(open('/tmp/ae/p24/tutor_pos.json'))
json.dump(REP,open(OUT+'/report_p24.json','w'),ensure_ascii=False,indent=1,default=int)
shutil.make_archive(OUT+'/cbv_aegea_people','zip',PK)
for k in ('npc','spots','hidden'):
    for r in REP[k]: print(k,*r)
print('heal',REP['heal'],'pc',REP['pc'],'merchant',(mx,my,mz),'tutor',REP['tutor'],'center_pos',cp,'tp',REP['tp'])

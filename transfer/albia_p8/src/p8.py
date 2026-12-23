# -*- coding: utf-8 -*-
"""P8 묶음: 6번 도로 · 옛 성벽길 · 글렌하트시티 · 호숫가 고성. 사람 팩(zip2)에 새 파일을 더하고, 함께 쓰는 함수에는 줄만 덧붙여요"""
import sys,os,json,io,contextlib,shutil
sys.path.insert(0,'/tmp/p3'); sys.path.insert(0,'/tmp/p1'); sys.path.insert(0,'/tmp/npc')
with contextlib.redirect_stdout(io.StringIO()): import main7 as M
get=M.fin.get; nm=lambda b:b.split('[')[0]; OCC=M.OCC
import skgen, spots
from PIL import Image, ImageDraw, ImageFont
F=(236,196,160);T=(214,168,128);P=(242,210,182);D=(150,104,72)
NV=(36,48,84);WH=(238,238,232);GD=(214,176,72);BK=(28,28,32);BR=(96,64,40);GY=(150,150,150);PU=(96,60,120)
Z='/tmp/npc/zip2/data/cbv_albia'; OUT='/tmp/npc/p8out'; shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
def w(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8',newline='\n').write(t)
EMPTY={'air','light'}
def ok(x,y,z):
    dn=nm(get(x,y-1,z)); a=nm(get(x,y,z)); c=nm(get(x,y+1,z))
    return dn not in EMPTY|{'water','short_grass','fern'} and not any(k in dn for k in('leaves','potted','lantern','slab','stairs','fence','carpet','sign','candle','wall','banner')) and a in EMPTY and c in EMPTY
def findy(x,z,lo=76,hi=96):
    for y in range(lo,hi):
        if ok(x,y,z): return y
font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',13)
def texof(cls,sk):
    a=skgen.make(cls,**sk); os.makedirs(OUT+'/skins',exist_ok=True); Image.fromarray(a).save(f'{OUT}/skins/{cls}.png')
    raw=open(f'{OUT}/skins/{cls}.png','rb').read(); return a,','.join('%dB'%(b-256 if b>127 else b) for b in raw)
def sheetof(L,path):
    sh=Image.new('RGB',(150*len(L),300),(222,226,216)); d=ImageDraw.Draw(sh)
    for i,(a,name) in enumerate(L):
        f=skgen.front(a,8); sh.paste(f,(150*i+11,12),f); tw=d.textlength(name,font=font); d.text((150*i+75-tw/2,276),name,fill=(20,20,20),font=font)
    sh.save(path)
# ---------- 함께 쓰는 함수에 줄 덧붙이기
def addforce(d,x,z,names=('apply','undo')):
    a=f'execute in cbv:albia run forceload add {x} {z}'; r=f'execute in cbv:albia run forceload remove {x} {z}'
    for n in names:
        p=f'{Z}/function/{d}/{n}.mcfunction'; s=open(p,encoding='utf-8').read()
        if a not in s: w(p,a+'\n'+s)
        p=f'{Z}/function/{d}/{n}_go.mcfunction'; s=open(p,encoding='utf-8').read().rstrip('\n').split('\n')
        if r not in s: s.insert(1,r); w(p,'\n'.join(s)+'\n')
def addlines(p,new,marker):
    s=open(p,encoding='utf-8').read()
    if '# P8 시작' in s: s=s[:s.index('# P8 시작')].rstrip('\n')+'\n'
    w(p,s.rstrip('\n')+'\n# P8 시작 ('+marker+')\n'+'\n'.join(new)+'\n')
def renum(p,old,new):
    s=open(p,encoding='utf-8').read(); w(p,s.replace(old,new))
GL=M.GL
_ok0=ok
def ok(x,y,z): return nm(get(x,y-1,z)) not in spots.SOFT and _ok0(x,y,z)
L=lambda n,lx,lz: GL[n].p(lx,lz)
def findy(x,z,lo=80,hi=104):
    for y in range(lo,hi):
        if ok(x,y,z): return y
HAIRR=(176,70,40)
NP=[
('g_nurse','간호사 마리',*L('pokecenter',8,1),0,['어서 오세요, 글렌하트 포켓몬센터예요. 고원 바람이 차갑죠?','격투 체육관에 간다면 에스퍼나 비행, 페어리 타입 기술을 챙겨 가세요. 관장님 포켓몬들은 정말 단단하거든요.'],dict(skin=P,hair=(232,150,160),hairstyle='bun',shirt=(244,186,196),pants=(244,186,196),skirt=(244,186,196),shoes=(240,240,240),apron=WH,hat=WH)),
('g_shop','프렌들리숍 점원 캘럼',*L('shop',6,1),0,['글렌하트 프렌들리숍입니다. 어서 오세요.','검은띠는 이 고장 사람들이 제일 많이 사 가요. 격투 기술이 한층 매서워지거든요.'],dict(skin=F,hair=HAIRR,shirt=(70,120,190),pants=(50,56,70),shoes=BK,apron=(40,70,130),hat=(70,120,190))),
('g_guide','경기장 안내원 피오나',*L('gym',17,11),0,['하일랜드 경기장에 온 걸 환영해요! 관장 앵거스 님은 고원의 장사랍니다.','경기장 안쪽은 아직 준비 중이에요. 문이 열리면 세 가지 고원 경기를 모두 이겨야 관장님을 만날 수 있어요.'],dict(skin=P,hair=HAIRR,hairstyle='long',shirt=(170,40,40),pants=(40,70,50),skirt=(40,70,50),shoes=BK,scarf=(40,90,60),buttons=GD)),
('g_weaver','타탄 직물점 주인 엘스페스',*L('weaver',6,1),0,['글렌하트 타탄 직물점이에요. 가문마다 무늬가 다 다르답니다.','빨강은 용기, 초록은 고원, 파랑은 호수를 뜻해요. 마음에 드는 무늬를 골라 봐요.'],dict(skin=P,hair=(200,200,200),hairstyle='bun',shirt=(40,90,60),pants=(170,40,40),skirt=(170,40,40),shoes=(60,44,32),apron=(236,230,220),glasses=True)),
('g_soup','수프 가게 주인 맬컴',*L('soup',5,1),0,['고원에서는 뜨끈한 수프가 최고지. 귀리 과자를 곁들이면 더 좋고.','경기 날이면 선수들이 줄을 서. 통나무를 던지려면 배가 든든해야 하니까!'],dict(skin=T,hair=(120,90,60),shirt=(230,220,190),pants=(80,70,60),shoes=(60,44,32),apron=(150,110,60),beard=(120,90,60))),
('g_inn','엉겅퀴 여관 주인 에일라',*L('inn',8,2),180,['엉겅퀴 여관이에요. 고원을 넘어온 길손은 누구든 반겨요.','밤이 되면 호숫가 고성 꼭대기에 불빛이 보일 때가 있대요. 아무도 살지 않는데 말이에요.'],dict(skin=P,hair=(150,60,50),hairstyle='bun',shirt=(110,60,120),pants=(60,60,70),skirt=(60,60,70),shoes=(60,44,32),apron=(236,230,220))),
('g_pub','백파이프 펍 주인 로리',*L('pub',5,1),180,['백파이프 펍에 온 걸 환영하네! 오늘 밤에도 노래가 끊이지 않을 거야.','앵거스 관장? 저 친구는 소년 시절에 통나무 던지기로 이 고장 기록을 깼지. 아직도 아무도 못 넘었어.'],dict(skin=T,hair=HAIRR,hairstyle='messy',shirt=(230,224,206),pants=(40,70,50),shoes=BK,beard=HAIRR,coat=(70,50,40))),
('g_vicar','고지대 예배당 목사 녹스',*L('kirk',5,4),0,['고지대 예배당입니다. 하일랜드 게임이 열리는 날엔 이 종이 시작을 알리지요.','서쪽 호숫가 고성은 오래전 국경을 지키던 성이에요. 성벽길의 무너진 돌벽도 그때 쌓은 것이랍니다.'],dict(skin=P,hair=WH,shirt=BK,pants=BK,shoes=BK,coat=(36,36,42),tie=WH,glasses=True)),
('g_piper','백파이프 연주자 이완',904,236,90,['(삐이이~) 아, 들었어? 백파이프 소리가 고원 끝까지 간다고.','장터 십자 기둥 옆 스탬프대 봤지? 타탄 무늬 도장이야. 꼭 찍고 가.'],dict(skin=F,hair=(90,60,40),shirt=(230,224,206),pants=(170,40,40),shoes=BK,hat=(40,40,48),scarf=(40,90,60),buttons=GD)),
('g_child','통나무를 나르는 아이 플로라',887,236,270,['영차, 영차! 이건 연습용 통나무야. 나도 크면 하일랜드 게임에 나갈 거야!','경기장 뒤 마당에 진짜 통나무가 누워 있어. 엄청 무거워.'],dict(skin=P,hair=HAIRR,hairstyle='long',shirt=(40,90,60),pants=(170,40,40),skirt=(170,40,40),shoes=(60,44,32),scarf=(240,220,120))),
('g_referee','경기 심판 해미시',902,163,0,['여기가 하일랜드 경기 마당이다! 통나무 던지기, 돌 던지기, 줄다리기. 고원의 세 종목이지.','관장님과 겨루려면 세 종목을 다 이겨야 해. 경기장이 열리는 날을 기다리라고!'],dict(skin=T,hair=GY,shirt=WH,pants=(40,70,50),shoes=BK,hat=(40,70,50),beard=GY,tie=(170,40,40))),
('g_caber','통나무 던지기 선수 브루스',874,154,0,['흐읍! 통나무는 끝을 잡고 세워서 던지는 거야. 똑바로 뒤집혀야 점수가 나.','내 파트너 차멍? 아니, 우리 집 근육몬이랑 같이 연습해. 무거운 건 둘이 드는 게 최고야.'],dict(skin=T,hair=(60,44,34),hairstyle='messy',shirt=WH,pants=(170,40,40),shoes=(60,44,32))),
('g_shepherd','양치기 모라그',838,293,0,['우리 양들 좀 봐, 털이 고원 구름처럼 폭신하지?','헤더브룩의 던컨 씨 알아? 거기 양들이 자꾸 도망간다던데, 고원 양들은 얌전해.'],dict(skin=F,hair=(200,160,80),hairstyle='long',shirt=(110,90,60),pants=(80,70,50),skirt=(80,70,50),shoes=(60,44,32),hat=(150,130,90),scarf=(170,40,40))),
('g_castle','고성 관리인 더글러스',781,264,270,['글렌하트 성이오. 지붕 아래 본성은 둘러봐도 좋소. 단, 성벽 위로 오르진 마시오.','이 성에는 오래된 이야기가 하나 있소. 안개 낀 밤 호수에서 큰 그림자가 떠올라 성을 바라본다는... 믿거나 말거나요.'],dict(skin=P,hair=GY,shirt=(60,60,70),pants=(40,70,50),shoes=BK,coat=(70,66,60),beard=GY,scarf=(170,40,40))),
('g_loch','호숫가 낚시꾼 키르스티',752,281,90,['쉿, 호수가 잔잔할 때가 제일 잘 잡혀.','저 깊은 호수엔 바닥이 없다는 말도 있어. 낚싯줄을 다 풀어도 바닥에 안 닿더라니까.'],dict(skin=F,hair=(120,90,50),hairstyle='long',shirt=(60,90,80),pants=(70,70,60),shoes=(40,60,50),hat=(150,140,100))),
('g_wall','성벽 연구가 에번',1057,452,0,['이 돌벽은 수백 년 전에 고원과 황야 사이에 쌓은 국경 벽이야.','무너진 틈마다 이끼가 다르게 자라. 이끼를 보면 어느 쪽이 먼저 무너졌는지 알 수 있지.'],dict(skin=F,hair=(110,80,60),shirt=(190,170,130),pants=(90,80,60),shoes=(80,60,44),hat=(150,130,90),glasses=True)),
('g_hiker','고원 도보 여행자 아일사',1008,381,0,['후, 이 오르막만 지나면 글렌하트 고원이야. 거의 다 왔어!','블랙모어 안개를 빠져나오니 하늘이 이렇게 파랗네.'],dict(skin=T,hair=(60,50,40),hairstyle='long',shirt=(40,90,60),pants=(90,90,70),shoes=(80,60,44),hat=(120,140,90),scarf=(170,40,40))),
('g_gate','마을 입구 경비 그레고르',957,312,0,['어서 오시오, 글렌하트시티요. 호수와 고성의 고지대 도시지.','광장은 이 길로 쭉 올라가서 왼쪽이오. 경기장은 광장에서 북쪽이고.'],dict(skin=T,hair=HAIRR,shirt=NV,pants=(40,70,50),shoes=BK,hat=NV,hatband=(170,40,40),buttons=GD,beard=HAIRR)),
]
lines=['# 알비아 6번 도로 · 글렌하트시티 · 호숫가 고성 NPC %d명. gl/npc 가 강제 로드 후 실행해요'%len(NP),'kill @e[tag=cbv.aglnpc,type=!minecraft:player]']
fa=[];fr=[];POS={};sk_l=[];rep=[]
for (id_,name,x,z,yaw,dl,sk) in NP:
    y=findy(x,z)
    if not y:
        for r in (1,2,3):
            c=[(x+dx,z+dz) for dx in range(-r,r+1) for dz in range(-r,r+1) if findy(x+dx,z+dz)]
            if c: print('moved',id_,(x,z),c[0]); x,z=c[0]; y=findy(x,z); break
    assert y and ok(x,y,z),(id_,x,z,[get(x,yy,z) for yy in range(84,96)])
    POS[id_]=(x,y,z); a,tex=texof(id_,sk); sk_l.append((a,name))
    w(f'{Z}/npcs/{id_}.json',json.dumps({"names":[name],"resourceIdentifier":"cobblemon:standard","hitbox":"player","canDespawn":False,"isInvulnerable":True,"isMovable":False,"isLeashable":False,"allowProjectileHits":False,"battleConfiguration":{"canChallenge":False},"interaction":{"type":"dialogue","dialogue":f"cbv_albia:{id_}"}},ensure_ascii=False,indent=1))
    w(f'{Z}/dialogues/{id_}.json',json.dumps({"speakers":{"npc":{"face":"q.npc.face(false);","name":{"type":"expression","expression":"q.npc.name"}}},"pages":[{"id":"p0","speaker":"npc","lines":[dl[0]],"input":"q.dialogue.set_page('p1');"},{"id":"p1","speaker":"npc","lines":[dl[1]],"input":"q.dialogue.close();"}]},ensure_ascii=False,indent=1))
    lines.append(f'summon cobblemon:npc {x}.5 {y} {z}.5 {{NPCClass:"cbv_albia:{id_}",Tags:["cbv.anpc","cbv.aglnpc"],PersistenceRequired:1b,Invulnerable:1b,AppliedAspects:["model-default"],Rotation:[{yaw}f,0f],NPCPlayerTexture:{{Model:"DEFAULT",Texture:[B;{tex}]}}}}')
    fa.append(f'execute in cbv:albia run forceload add {x} {z}'); fr.append(f'execute in cbv:albia run forceload remove {x} {z}')
    rep.append((id_,name,x,y,z,yaw))
sheetof(sk_l[:9],OUT+'/gl_npc_skins_v1a.png'); sheetof(sk_l[9:],OUT+'/gl_npc_skins_v1b.png')
Fn=f'{Z}/function/gl'
w(Fn+'/npc_place.mcfunction','\n'.join(lines)+'\n')
w(Fn+'/npc.mcfunction','\n'.join(fa)+'\nschedule function cbv_albia:gl/npc_go 60t\n')
w(Fn+'/npc_go.mcfunction','execute in cbv:albia run function cbv_albia:gl/npc_place\n'+'\n'.join(fr)+'\ntellraw @a[tag=cbv.admin] {"text": "[알비아] 글렌하트 일대 NPC %d명 배치 완료", "color": "green"}\n'%len(NP))
w(Fn+'/npc_undo.mcfunction','\n'.join(fa)+'\nschedule function cbv_albia:gl/npc_undo_go 60t\n')
w(Fn+'/npc_undo_go.mcfunction','execute in cbv:albia run kill @e[tag=cbv.aglnpc,type=!minecraft:player]\n'+'\n'.join(fr)+'\n')
# 회복 기계 · PC
hx,hz=L('pokecenter',8,2); px,pz=L('pokecenter',13,1); assert nm(get(hx,87,hz))=='red_concrete' and get(px,87,pz) in ('air','light[level=15,waterlogged=false]') and nm(get(px,88,pz)) in EMPTY,(get(px,87,pz),get(px,88,pz))
w(Fn+'/place_cobblemon.mcfunction',f'# 코블몬 블록: 글렌하트 포켓몬센터 회복 기계와 PC\nsetblock {hx} 87 {hz} cobblemon:healing_machine[facing=south]\nsetblock {px} 87 {pz} cobblemon:pc[facing=south,part=bottom,on=false]\nsetblock {px} 88 {pz} cobblemon:pc[facing=south,part=top,on=false]\n')
w(Fn+'/apply.mcfunction',f'execute in cbv:albia run forceload add 920 216 936 226\nschedule function cbv_albia:gl/apply_go 60t\n')
w(Fn+'/apply_go.mcfunction','execute in cbv:albia run function cbv_albia:gl/place_cobblemon\nexecute in cbv:albia run forceload remove 920 216 936 226\ntellraw @a[tag=cbv.admin] {"text": "[알비아] 글렌하트 회복 기계·PC 배치 완료", "color": "green"}\n')
TPS={'tp':(900,236,90),'tp_square':(896,232,90),'tp_field':(899,190,180),'tp_castle':(790,266,90),'tp_route6':(1080,505,180),'tp_wall':(1047,453,180)}
for n,(x,z,yaw) in TPS.items():
    y=findy(x,z); assert y,n; w(f'{Fn}/{n}.mcfunction',f'execute in cbv:albia run tp @s {x}.5 {y} {z}.5 {yaw} 0\n')
# ---------- 기술 스승 (격투)
tid,cls,tname=('al_glenhart','g_t_fight','기술 스승 이소벨')
tx,tz=L('tutorhouse',5,4); ty=findy(tx,tz); assert ty,(tx,tz)
a,tex=texof(cls,dict(skin=T,hair=(60,44,34),hairstyle='bun',shirt=WH,pants=(170,40,40),skirt=(170,40,40),shoes=BK,scarf=(40,90,60),tie=(170,40,40)))
sheetof([(a,tname)],OUT+'/gl_tutor_skin_v1.png')
w(f'{Z}/npcs/{cls}.json',json.dumps({"names":[tname],"resourceIdentifier":"cobblemon:standard","hitbox":"player","canDespawn":False,"isInvulnerable":True,"isMovable":False,"isLeashable":False,"allowProjectileHits":False,"battleConfiguration":{"canChallenge":False}},ensure_ascii=False,indent=1))
addlines(f'{Z}/function/tutor/npc_place.mcfunction',[f'summon cobblemon:npc {tx}.5 {ty} {tz}.5 {{NPCClass:"cbv_albia:{cls}",Tags:["cbv.anpc","cbv.atutor","cbv.tutor.{tid}"],PersistenceRequired:1b,Invulnerable:1b,AppliedAspects:["model-default"],Rotation:[0f,0f],NPCPlayerTexture:{{Model:"DEFAULT",Texture:[B;{tex}]}}}}'],'격투 스승')
addforce('tutor',tx,tz,('npc','npc_undo')); renum(f'{Z}/function/tutor/npc_go.mcfunction','스승 7명','스승 8명')
tc=json.load(open('/tmp/npc/p7out/tutor.albia.json',encoding='utf-8'))
tc['tutors']=[t for t in tc['tutors'] if t['id']!=tid]+[{"id":tid,"name":tname,"place":"글렌하트","kind":"tutor","types":["fighting"],"greet":["고원의 바람을 맞으며 단련한 기술이란다. 몸이 먼저 기억하지.","격투 타입 기술은 정직해. 쌓은 만큼 강해지거든. 배워 보겠니?"]}]
tc['_설명']=tc['_설명'].replace('7명','8명')
w(OUT+'/tutor.albia.json',json.dumps(tc,ensure_ascii=False,indent=1))
# ---------- 스탬프
cid,cname,sx,sy,sz,mark='glenhart','글렌하트',892,87,229,'타탄 무늬 도장'
assert nm(get(sx,sy,sz))=='lectern',get(sx,sy,sz)
tag=f'cbv.stamp.albia.{cid}'
old=open(f'{Z}/function/stamp/oxwell.mcfunction',encoding='utf-8').read()
w(f'{Z}/function/stamp/{cid}.mcfunction',old.replace('oxwell',cid).replace('옥스웰시티',cname).replace('둥근 도서관 도장',mark))
w(f'{Z}/advancement/stamp/{cid}.json',open(f'{Z}/advancement/stamp/oxwell.json',encoding='utf-8').read().replace('oxwell',cid))
pl=open(f'{Z}/function/stamp/place.mcfunction',encoding='utf-8').read().split('\n')
ox=[l for l in pl if '1341.5' in l]; assert len(ox)==2
addlines(f'{Z}/function/stamp/place.mcfunction',[l.replace('1341.5 73.0 1099.5',f'{sx}.5 {sy}.0 {sz}.5').replace('1341.5 74.75 1099.5',f'{sx}.5 {sy+1.75} {sz}.5').replace('oxwell',cid).replace('옥스웰시티',cname).replace('둥근 도서관 도장',mark) for l in ox],'글렌하트 스탬프')
addforce('stamp',sx,sz); renum(f'{Z}/function/stamp/apply_go.mcfunction','6곳','7곳')
# ---------- 사진 명소
ST=[('r6_gate','6번 도로 · 옛 성벽길','옛 성벽 문터','albia_r6',5,(1047,444),['무너진 옛 성벽의 문터를 지나 고원으로 들어섰다.','이끼 낀 국경 돌벽 앞에서 지나온 황야를 돌아보았다.']),
('gl_castle','글렌하트시티','호숫가 고성 전망','glenhart',5,(796,248),['호숫가 언덕 위 고성이 물에 비치는 것을 보았다.','바람 부는 언덕에서 고성과 호수를 한참 바라보았다.']),
('gl_cross','글렌하트시티','장터 십자 기둥','glenhart',5,(890,242),['타탄 깃발이 펄럭이는 광장에서 장터 십자 기둥을 올려다보았다.','백파이프 소리가 울리는 글렌하트 광장에 섰다.']),
('gl_field','글렌하트시티','하일랜드 경기 마당','glenhart',5,(944,160),['통나무와 돌이 놓인 하일랜드 경기 마당을 바라보았다.','고원의 장사들이 겨루는 경기 마당 옆에 섰다.'])]
spl=[];sun=[];places=[];sp_rep=[]
for (id_,place,name,pid,nb,t,ln) in ST:
    best=None
    for occ in ((0,7),(0,7,2)):
        for r in range(0,8):
            c=[(x,z) for x in range(t[0]-r,t[0]+r+1) for z in range(t[1]-r,t[1]+r+1) if max(abs(x-t[0]),abs(z-t[1]))==r and spots.good(x,z,occ)]
            if c: best=min(c,key=lambda p:(p[0]-t[0])**2+(p[1]-t[1])**2); break
        if best: break
    assert best,id_
    x,z=best; y=spots.top(x,z)[0]; orig=get(x,y,z); sp_rep.append((name,place,x,y+1,z,nb)); print('spot',id_,t,'->',best,y,orig,OCC[z,x])
    spl+=[f'setblock {x} {y+1} {z} air',f'setblock {x} {y+2} {z} air',f'setblock {x} {y} {z} light_blue_glazed_terracotta',f'setblock {x-1} {y+3} {z-1} air',f'setblock {x-1} {y+2} {z-1} lantern[hanging=false]',f'setblock {x-1} {y+1} {z-1} birch_fence']
    sun+=[f'setblock {x-1} {y+2} {z-1} air',f'setblock {x-1} {y+1} {z-1} air',f'setblock {x} {y} {z} {orig}']
    for (cx,cz) in ((x,z),(x-1,z-1)): addforce('spot',cx,cz)
    places.append({"id":"spot_"+id_,"region":"albia","name":name,"kind":"spot","dim":"cbv:albia","box":[x-1,z-1,x+1,z+1],"need_badges":nb,"lines":ln})
addlines(f'{Z}/function/spot/place.mcfunction',spl,'사진 명소 4곳'); addlines(f'{Z}/function/spot/remove.mcfunction',sun,'사진 명소 4곳')
renum(f'{Z}/function/spot/apply_go.mcfunction','18곳','22곳')
# ---------- 상점
MART=json.load(open(f'{Z}/cobbledollars/shop/o_shop.json',encoding='utf-8'))[:2]
def it(item,name,lore,price,key,color):
    return {"item":item,"components":{"minecraft:item_name":json.dumps({"text":name,"italic":False,"color":color},ensure_ascii=False),
      "minecraft:lore":[json.dumps({"text":l,"italic":False,"color":"gray"},ensure_ascii=False) for l in lore]+[json.dumps({"text":"알비아 지방 특산품","italic":False,"color":"dark_green"},ensure_ascii=False)],
      "minecraft:custom_data":'{cbv_region:"albia",cbv_item:"%s"}'%key},"price":str(price)}
S=lambda *a: it(*a,'light_purple'); Fd=lambda *a: it(*a,'gold'); H=lambda item,price: {"item":item,"price":str(price)}
SH={
'g_shop':('글렌하트 프렌들리숍','g_shop','프렌들리숍 점원 캘럼','어서 오세요, 글렌하트점이에요.',True,[('글렌하트 특산품',[H('cobblemon:black_belt',20000),S('minecraft:spruce_sapling','고원 가문비 묘목',['바람 센 고원에서도 곧게 자란다'],800,'gl_sapling'),S('minecraft:stripped_spruce_log','연습용 통나무',['하일랜드 게임 통나무 던지기용'],1000,'gl_caber'),S('minecraft:cobblestone','글렌하트 던지기 돌',['돌 던지기 종목에 쓰는 돌'],500,'gl_stone')])]),
'g_weaver':('글렌하트 타탄 직물점','g_weaver','타탄 직물점 주인 엘스페스','가문마다 무늬가 다른 타탄, 골라 봐요.',False,[('타탄 직물',[S('minecraft:red_wool','붉은 타탄 천',['용기를 뜻하는 빨강 무늬'],600,'gl_tartan_red'),S('minecraft:green_wool','초록 타탄 천',['고원을 뜻하는 초록 무늬'],600,'gl_tartan_green'),S('minecraft:blue_wool','파란 타탄 천',['호수를 뜻하는 파랑 무늬'],600,'gl_tartan_blue'),S('minecraft:red_carpet','타탄 무릎 담요',['고원의 밤을 따뜻하게'],800,'gl_blanket'),S('minecraft:white_wool','고원 양털 목도리',['모라그네 양털로 짰다'],900,'gl_scarf'),S('minecraft:green_banner','하일랜드 응원 깃발',['초록 바탕에 빨강 줄무늬'],1200,'gl_banner'),S('minecraft:paper','호숫가 고성 엽서',['호수에 비친 고성이 그려진 엽서'],600,'gl_postcard')])]),
'g_soup':('오트케이크와 수프','g_soup','수프 가게 주인 맬컴','뜨끈한 수프 한 그릇 하고 가!',False,[('수프 가게 차림표',[Fd('minecraft:mushroom_stew','양고기 보리 수프',['보리와 뿌리채소를 오래 끓였다'],900,'gl_soup'),Fd('minecraft:cookie','바삭한 오트케이크',['귀리로 구운 고원 과자'],300,'gl_oatcake'),Fd('minecraft:bread','고원 귀리 빵',['경기 날 선수들의 아침'],300,'gl_bread')])]),
'g_pub':('백파이프 펍','g_pub','백파이프 펍 주인 로리','오늘 밤도 노래가 끊이지 않을 걸세!',False,[('펍 차림표',[Fd('minecraft:honey_bottle','헤더 꿀차',['고원 헤더꽃 꿀을 탔다'],500,'gl_tea'),Fd('minecraft:cooked_mutton','구운 양고기',['고원 양으로 구웠다'],800,'gl_mutton'),Fd('minecraft:beetroot_soup','붉은 비트 수프',['펍 할머니의 비법'],600,'gl_beet')])]),
}
shl=[];rows=[]
for sid,(name,npc,npcname,greet,mart,cats) in SH.items():
    x,y,z=POS[npc]
    w(f'{Z}/cobbledollars/shop/{sid}.json',json.dumps((MART if mart else [])+[{"name":c,"offers":o} for c,o in cats],ensure_ascii=False,indent=1))
    w(f'{Z}/advancement/shop/{sid}.json',json.dumps({"criteria":{"i":{"trigger":"minecraft:player_interacted_with_entity","conditions":{"entity":{"type":"minecraft:interaction","nbt":"{Tags:[\"cbv.i.ashop_%s\"]}"%sid}}}},"rewards":{"function":f"cbv_albia:shop/{sid}"}},indent=1))
    w(f'{Z}/function/shop/{sid}.mcfunction',f'advancement revoke @s only cbv_albia:shop/{sid}\ntellraw @s [{{"text":"<{npcname}> ","color":"yellow"}},{{"text":"{greet}","color":"white"}}]\nfunction cbv:shop/open {{kind:"shop",id:"cbv_albia:{sid}"}}\n')
    shl.append(f'summon minecraft:interaction {x}.5 {y} {z}.5 {{width:0.9f,height:2.0f,response:1b,Tags:["cbv.ashop","cbv.i.ashop_{sid}"]}}'); addforce('shop',x,z)
    for c,o in cats:
        for e in o: rows.append((name,'공통 상점 물건 + ' if mart else '',json.loads(e['components']['minecraft:item_name'])['text'] if 'components' in e else '검은띠 (격투 타입 강화)',e['price']))
addlines(f'{Z}/function/shop/place.mcfunction',shl,'글렌하트 상점 4곳'); renum(f'{Z}/function/shop/apply_go.mcfunction','26곳','30곳')
# ---------- 설정 줄
jp=[{"id":"albia_r6","region":"albia","name":"6번 도로 · 옛 성벽길","kind":"route","dim":"cbv:albia","box":[950,316,1100,510],"need_badges":5,"lines":["블랙모어의 안개를 뒤로하고 옛 성벽길을 올랐다.","무너진 국경 돌벽을 지나 고원으로 들어섰다."]},
{"id":"glenhart","region":"albia","name":"글렌하트시티","kind":"town","dim":"cbv:albia","box":[740,145,1000,315],"need_badges":5,"lines":["호수와 고성의 고지대 도시 글렌하트에 도착했다.","타탄 깃발이 펄럭이는 글렌하트의 거리를 처음 걸었다."]}]+places
adv=[{"tag":tag,"type":"stamp","region":"albia","name":f"{cname} 스탬프","lines":[f"{cname} 스탬프대에서 {mark}을 찍었다."]}]
w(OUT+'/journal_albia_add_p8.json',json.dumps({"_설명":"journal.json 에 더할 P8 줄. places 에 6줄(장소 2 + 사진 명소 4), advancements 에 스탬프 1줄. 이미 넣은 알비아 줄과 한울 줄은 바꾸지 않고 추가만 해요.","places":jp,"advancements":adv},ensure_ascii=False,indent=1))
titles=[{"id":"albia_old_wall","name":"🧱 옛 성벽을 넘은 자","grade":"common","desc":"무너진 국경 돌벽을 지나 고원에 들어섰다.","condition":{"type":"key","key":"place:albia_r6"}},
{"id":"albia_castle_night","name":"☾ 고성의 밤","grade":"rare","desc":"밤에 글렌하트 고성 본성 안에 섰다.","condition":{"type":"at","dim":"cbv:albia","box":[769,93,263,775,96,269],"weather":"any","time":"night","need_badges":5},"hidden":True}]
w(OUT+'/titles_albia_add_p8.json',json.dumps({"_설명":"titles.json 의 titles 에 더할 P8 칭호 2개 (숨은 칭호 1개).","titles":titles},ensure_ascii=False,indent=1))
mx,mz=909,228; my=findy(mx,mz); assert my
w(OUT+'/merchant_albia_spots_p8.json',json.dumps({"_설명":"merchant.albia.json 의 spots 에 더할 글렌하트 자리 1곳.","spots":[{"id":"glenhart","name":"글렌하트 타탄 시장","place":"글렌하트","dim":"cbv:albia","pos":[mx,my,mz],"yaw":0,"need_badges":5,"greet":["고원까지 짐을 지고 오느라 혼났어. 그만큼 귀한 물건이지.","타탄 노점 옆이 목이 좋아. 백파이프 소리 들으며 구경해 봐."]}]},ensure_ascii=False,indent=1))
json.dump({'npc':rep,'tutor':(tid,tname,tx,ty,tz),'stamp':(cname,sx,sy,sz,mark),'spots':sp_rep,'shops':rows,'merchant':(mx,my,mz),'heal':(hx,87,hz),'pc':(px,87,pz)},open(OUT+'/report.json','w'),ensure_ascii=False,indent=1)
for r in rep: print(*r)
print('tutor',tx,ty,tz,'merchant',mx,my,mz)

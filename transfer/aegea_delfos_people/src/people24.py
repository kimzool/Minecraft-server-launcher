# -*- coding: utf-8 -*-
# 에게아 올리바마을: 스탬프대 1곳 + 알 기억 스승 1명 (albia p6n 방식 그대로)
import sys,os,json,shutil
sys.path.insert(0,'/tmp/ae/p3')
import skgen
from PIL import Image, ImageDraw, ImageFont
OUT='/tmp/ae/p24/pgen'; shutil.rmtree(OUT,ignore_errors=True)
PK=OUT+'/cbv_aegea_people'; B=PK+'/data/cbv_aegea'
def w(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8',newline='\n').write(t)
w(PK+'/pack.mcmeta',json.dumps({"pack":{"pack_format":48,"description":"에게아 사람과 물건 (올리바마을, 미르토스시티, 페트라시티, 칼리포르토시티)"}},ensure_ascii=False,indent=1))
D='cbv:aegea'
TUTOR_POS=tuple(json.load(open('/tmp/ae/p11/ppl/tutor_pos.json')))
TUTOR_POS5=tuple(json.load(open('/tmp/ae/p15/tutor_pos.json')))
TUTOR_POS6=tuple(json.load(open('/tmp/ae/p20/tutor_pos.json')))
TUTOR_POS7=tuple(json.load(open('/tmp/ae/p24/tutor_pos.json')))
DLST=tuple(json.load(open('/tmp/ae/p23/meta.json'))['dl']['stamp'])
AIST=tuple(json.load(open('/tmp/ae/p19/meta.json'))['ai']['stamp'])
AST=tuple(json.load(open('/tmp/ae/p14/meta.json'))['arena']['stamp'])
# ---- 스탬프대 ----
STAMPS=[('oliva','올리바마을','올리브 가지',(292,75,1276)),('myrtos','미르토스시티','도금양 꽃',(526,78,1094)),('petra','페트라시티','장군 석상',(764,91,1246)),('kaliporto','칼리포르토시티','조개 분수',(1074,74,1056)),('thera','테라시티','화산 화로',(1435,97,1124)),('arena','아레나시티','원반 투사',AST),('aiolos','아이올로스시티','바람개비',AIST),('delfos','델포스시티','배꼽돌',DLST)]
FL=sorted({(x//16*16,z//16*16) for _,_,_,(x,y,z) in STAMPS})
fa=lambda L:'\n'.join(f'execute in {D} run forceload add {x} {z}' for x,z in L)
fr=lambda L:'\n'.join(f'execute in {D} run forceload remove {x} {z}' for x,z in L)
pl=['# 에게아 스탬프대: 받침대(독서대)를 감싸는 interaction 개체와 그 위 안내 글씨. stamp/apply 가 강제 로드 후 실행해요','kill @e[tag=cbv.estamp,type=!minecraft:player]']
jr=[]
for cid,town,mark,(x,y,z) in STAMPS:
    pl.append(f'summon minecraft:interaction {x}.5 {y}.0 {z}.5 {{width:1.1f,height:1.15f,response:1b,Tags:["cbv.estamp","cbv.estamp.{cid}"]}}')
    txt=json.dumps([{"text":f"✎ {town} 스탬프대\n","color":"gold","bold":True},{"text":f"{mark} 도장 · 우클릭으로 찍기","color":"white","bold":False}],ensure_ascii=False).replace("'","\\'").replace('\\n','\\\\n')
    pl.append(f"summon minecraft:text_display {x}.5 {y+1.75} {z}.5 {{billboard:\"center\",see_through:0b,shadow:1b,line_width:200,background:1073741824,text:'{txt}',transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}},Tags:[\"cbv.estamp\",\"cbv.estamp.label\"]}}")
    w(f'{B}/advancement/stamp/{cid}.json',json.dumps({"criteria":{"use":{"trigger":"minecraft:player_interacted_with_entity","conditions":{"entity":{"type":"minecraft:interaction","nbt":"{Tags:[\"cbv.estamp.%s\"]}"%cid}}}},"rewards":{"function":f"cbv_aegea:stamp/{cid}"}},ensure_ascii=False,indent=1))
    w(f'{B}/function/stamp/{cid}.mcfunction','\n'.join([
      f'advancement revoke @s only cbv_aegea:stamp/{cid}',
      f'execute if entity @s[tag=cbv.stamp.aegea.{cid}] run return run title @s actionbar {{"text":"{town} 스탬프는 이미 찍었어요","color":"gray"}}',
      f'tag @s add cbv.stamp.aegea.{cid}',
      'playsound minecraft:block.wood.place master @s ~ ~ ~ 1 0.7',
      'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.4',
      f'title @s actionbar {{"text":"여행 수첩에 {town} 스탬프({mark} 도장)를 찍었다!","color":"gold"}}',
      f'tellraw @s [{{"text":"[스탬프] ","color":"gold"}},{{"text":"{town} · {mark} 도장","color":"white"}}]'])+'\n')
    jr.append({"tag":f"cbv.stamp.aegea.{cid}","type":"stamp","region":"aegea","name":f"{town} 스탬프","lines":[f"{town} 스탬프대에서 {mark} 도장을 찍었다."]})
w(B+'/function/stamp/place.mcfunction','\n'.join(pl)+'\n')
w(B+'/function/stamp/apply.mcfunction',fa(FL)+'\nschedule function cbv_aegea:stamp/apply_go 60t\n')
w(B+'/function/stamp/apply_go.mcfunction',f'execute in {D} run function cbv_aegea:stamp/place\n'+fr(FL)+f'\ntellraw @a[tag=cbv.admin] {{"text": "[에게아] 스탬프대 {len(STAMPS)}곳 배치 완료", "color": "green"}}\n')
w(B+'/function/stamp/undo.mcfunction',fa(FL)+'\nschedule function cbv_aegea:stamp/undo_go 60t\n')
w(B+'/function/stamp/undo_go.mcfunction',f'execute in {D} run kill @e[tag=cbv.estamp,type=!minecraft:player]\n'+fr(FL)+'\n')
w(OUT+'/journal_aegea_stamps.json',json.dumps(jr,ensure_ascii=False,indent=1))
# ---- 기술 스승 ----
TU=[('ae_oliva_egg','e_t_egg','알 기억 할머니 엘레니','올리바마을','egg',[],(295,75,1263),-45,
  ['어서 오렴. 플라타너스 그늘에서 쉬어 가렴. 알 속에서 듣던 파도 소리를 그 아이는 아직 기억한단다.',
   '깃털을 가져왔니? 잊고 있던 기술을 떠올리게 해 주마.'],
  dict(skin=(226,186,150),hair=(200,200,200),hairstyle='bun',shirt=(34,32,36),pants=(34,32,36),shoes=(24,22,24),hat=(30,30,36),hatband=(60,60,70),apron=(236,232,220),skirt=(34,32,36))),
 ('ae_myrtos','e_t_bug','기술 스승 멜리사','미르토스시티','tutor',['bug'],(486,78,1063),0,
  ['정원에 벌이 없으면 꽃도 없단다. 벌레 포켓몬도 마찬가지야.','벌레 타입 기술은 작아도 매섭지. 한 수 배워 가겠니?'],
  dict(skin=(236,196,160),hair=(220,170,60),hairstyle='long',shirt=(240,200,60),pants=(60,60,60),skirt=(60,60,60),shoes=(60,44,32),hat=(240,230,200),apron=(250,246,230))),
 ('ae_petra','e_t_rock','기술 스승 레안드로스','페트라시티','tutor',['rock'],(812,91,1213),0,
  ['이 성벽 돌 하나하나를 내 손으로 다듬었지. 돌은 거짓말을 하지 않아.','바위 타입 기술은 무겁고 단단하단다. 한 수 배워 가겠나?'],
  dict(skin=(200,150,110),hair=(150,150,150),shirt=(150,130,110),pants=(80,70,60),shoes=(60,44,32),apron=(120,110,100),beard=(150,150,150))),
 ('ae_kaliporto','e_t_water','기술 스승 네레우스','칼리포르토시티','tutor',['water'],(1057,74,1090),180,
  ['파도는 바위도 깎는단다. 천천히, 하지만 쉬지 않고.','물 타입 기술은 부드럽지만 깊지. 한 수 배워 가겠나?'],
  dict(skin=(200,150,110),hair=(200,200,200),shirt=(60,110,160),pants=(40,60,90),shoes=(60,44,32),hat=(230,226,210),beard=(200,200,200))),
 ('ae_thera','e_t_fire','기술 스승 헤파이스티온','테라시티','tutor',['fire'],TUTOR_POS,180,
  ['이 섬의 불은 땅속에서 올라온단다. 대장간 화로도 화산이 지펴 주지.','불꽃 타입 기술은 뜨겁고 거칠지. 한 수 배워 가겠나?'],
  dict(skin=(170,120,84),hair=(40,34,30),shirt=(150,50,30),pants=(50,46,44),shoes=(40,30,24),apron=(90,70,50),beard=(40,34,30))),
 ('ae_arena','e_t_fight','기술 스승 폴리데우케스','아레나시티','tutor',['fighting'],TUTOR_POS5,90,
  ['주먹은 힘으로 뻗는 게 아니야. 발끝에서 시작해 허리를 지나 나가는 거지.','격투 타입 기술은 정직하단다. 땀 흘린 만큼 세지지. 한 수 배워 가겠나?'],
  dict(skin=(190,140,100),hair=(30,26,24),shirt=(220,220,210),pants=(150,60,40),shoes=(60,44,32),beard=(30,26,24))),
 ('ae_aiolos','e_t_fly','기술 스승 다이달로스','아이올로스시티','tutor',['flying'],TUTOR_POS6,90,
  ['날개는 밀랍으로 붙이는 게 아니란다. 바람을 읽는 눈으로 다는 거지.','비행 타입 기술은 가볍지만 빠르단다. 한 수 배워 가겠나?'],
  dict(skin=(214,168,128),hair=(200,200,200),shirt=(90,130,170),pants=(70,70,80),shoes=(60,44,32),apron=(150,140,120),beard=(200,200,200))),
 ('ae_delfos','e_t_psy','기술 스승 피티아','델포스시티','tutor',['psychic'],TUTOR_POS7,180,
  ['눈을 감으렴. 앞날은 보는 게 아니라 듣는 거란다.','에스퍼 타입 기술은 마음에서 나오지. 한 수 배워 가겠니?'],
  dict(skin=(236,196,160),hair=(40,30,40),hairstyle='long',shirt=(120,70,150),pants=(60,40,80),skirt=(60,40,80),shoes=(40,30,40),hat=(230,226,240)))]
os.makedirs(OUT+'/skins',exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',13)
sheet=Image.new('RGB',(150*len(TU),300),(222,226,216)); d=ImageDraw.Draw(sheet)
tp=['# 에게아 기술 스승 (cbvcore 기술 스승 기능, 태그 cbv.tutor.<id>). tutor/npc 가 강제 로드 후 실행해요','kill @e[tag=cbv.etutor,type=!minecraft:player]']
conf=[];TL=sorted({(x//16*16,z//16*16) for *_,(x,y,z),_,_,_ in TU})
for i,(tid,cls,name,place,kind,types,(x,y,z),yaw,greet,sk) in enumerate(TU):
    a=skgen.make(cls,**sk); Image.fromarray(a).save(f'{OUT}/skins/{cls}.png')
    raw=open(f'{OUT}/skins/{cls}.png','rb').read(); tex=','.join('%dB'%(b-256 if b>127 else b) for b in raw)
    w(f'{B}/npcs/{cls}.json',json.dumps({"names":[name],"resourceIdentifier":"cobblemon:standard","hitbox":"player","canDespawn":False,"isInvulnerable":True,"isMovable":False,"isLeashable":False,"allowProjectileHits":False,"battleConfiguration":{"canChallenge":False}},ensure_ascii=False,indent=1))
    tp.append(f'summon cobblemon:npc {x}.5 {y} {z}.5 {{NPCClass:"cbv_aegea:{cls}",Tags:["cbv.enpc","cbv.etutor","cbv.tutor.{tid}"],PersistenceRequired:1b,Invulnerable:1b,AppliedAspects:["model-default"],Rotation:[{yaw}f,0f],NPCPlayerTexture:{{Model:"DEFAULT",Texture:[B;{tex}]}}}}')
    conf.append({"id":tid,"name":name,"place":place,"kind":kind,"types":types,"greet":greet})
    f=skgen.front(a,8); sheet.paste(f,(150*i+11,12),f); tw=d.textlength(name,font=font); d.text((150*i+75-tw/2,276),name,fill=(20,20,20),font=font)
sheet.save(OUT+'/aegea_tutor_skins_v1.png')
F_=B+'/function/tutor'
w(F_+'/npc_place.mcfunction','\n'.join(tp)+'\n')
w(F_+'/npc.mcfunction',fa(TL)+'\nschedule function cbv_aegea:tutor/npc_go 60t\n')
w(F_+'/npc_go.mcfunction',f'execute in {D} run function cbv_aegea:tutor/npc_place\n'+fr(TL)+f'\ntellraw @a[tag=cbv.admin] {{"text": "[에게아] 기술 스승 {len(TU)}명 배치 완료", "color": "green"}}\n')
w(F_+'/npc_undo.mcfunction',fa(TL)+'\nschedule function cbv_aegea:tutor/npc_undo_go 60t\n')
w(F_+'/npc_undo_go.mcfunction',f'execute in {D} run kill @e[tag=cbv.etutor,type=!minecraft:player]\n'+fr(TL)+'\n')
w(OUT+'/tutor.aegea.json',json.dumps({"_설명":"에게아 기술 스승. tutor.json(한울)을 물려받고 여기 적은 값만 바꿔요. badge_objective 는 에게아 배지 점수판(cbv.ebadges, 체육관을 만들 때 생김). 그 전에는 배지 0개로 보고 기초 기술만 열려요. 알 기억은 배지와 상관없이 깃털로 배워요. 스승 개체는 데이터팩 함수 cbv_aegea:tutor/npc 로 세워요. 마을을 지을 때마다 tutors 에 한 명씩 더해요. 지금 올리바 알 기억 1명, 미르토스 벌레 1명, 페트라 바위 1명, 칼리포르토 물 1명, 테라 불꽃 1명, 아레나 격투 1명, 아이올로스 비행 1명, 델포스 에스퍼 1명.","enabled":True,"region":"aegea","badge_objective":"cbv.ebadges","tutors":conf},ensure_ascii=False,indent=1))
shutil.make_archive(OUT+'/cbv_aegea_people','zip',PK)
print('ok')

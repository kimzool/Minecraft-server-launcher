"""P8: 6번 도로 · 옛 성벽길 (블랙모어 북쪽 -> 글렌하트) + 글렌하트시티 (cbv:albia, 중심 900,230, 땅 y86) + 호숫가 고성
고지대 도시. 회색 화강암과 흰 회반죽 집, 슬레이트 지붕, 타탄 시장, 하일랜드 경기장(격투 체육관 로비), 서쪽 호숫가 언덕 위 고성"""
from blackmoor import *
GY=86; GL={}
PAL['granite']=dict(wall=[('stone_bricks',4),('andesite',3),('cobblestone',1.5),('tuff',1),('polished_andesite',1)],base='cobblestone',corner='polished_andesite',
                    roof='deepslate_tile',trim='spruce',floor='spruce_planks',ceil='spruce_planks')
PAL['harl']=dict(wall=[('calcite',8),('diorite',1.5),('smooth_quartz',0.5)],base='stone_bricks',corner='stone_bricks',roof='deepslate_tile',trim='spruce',floor='spruce_planks',ceil='oak_planks')
PAL['gymfight']=dict(wall=[('stone_bricks',4),('polished_granite',2),('granite',1.5),('andesite',1)],base='polished_blackstone_bricks',corner='polished_andesite',
                     roof='deepslate_tile',trim='dark_oak',floor='spruce_planks',ceil='spruce_planks')
GSTREET=[('stone_bricks',4),('cobblestone',3),('andesite',2.5),('tuff',1),('cracked_stone_bricks',1),('gravel',0.8)]
GPAVE=[('polished_andesite',3),('stone_bricks',3),('andesite',2),('tuff',1)]
def HG(name,*a,**k):
    GL[name]=house(*a,name=name,**k); return GL[name]
# ================= 6번 도로 · 옛 성벽길 =================
RP6=[(1080,511),(1076,494),(1064,474),(1050,454),(1038,432),(1022,408),(1004,384),(988,360),(975,340),(964,324),(960,316)]
PATH6,DP6=trail(RP6,1.6,0.45,[('dirt_path',5),('coarse_dirt',2),('gravel',2.5),('cobblestone',1)])
# 옛 성벽: z 449..450, x 990..1112, 무너진 돌벽. 길이 지나는 곳은 문터(돌기둥 두 개)
WALLX=(990,1112); WZ=(449,450)
gatex=[x for x in range(*WALLX) if any((x,z) in PATH6 for z in WZ)]
GX0,GX1=min(gatex)-1,max(gatex)+1
RUIN2=[('stone_bricks',4),('mossy_stone_bricks',3),('cracked_stone_bricks',2.5),('cobblestone',1.5),('mossy_cobblestone',2),('andesite',1)]
nwall=0
for x in range(WALLX[0],WALLX[1]+1):
    if GX0<=x<=GX1: continue
    base=1+2.5*(0.5+0.5*math.sin(x/9.0))+3*h01(x//3,0,'wh')
    if h01(x//5,1,'wgap')<0.18: continue                                     # 무너져 사라진 구간
    for z in WZ:
        if OCC[z,x]!=0: continue
        h=int(base+(h01(x,z,'wz')-0.5)*1.6); h=max(1,min(6,h))
        g=G(x,z); OCC[z,x]=4
        for y in range(g-1,g+h+1): S(x,y,z,pick(x,y,z,RUIN2))
        for y in (g+h+1,g+h+2):
            if E.get((x,y,z),'air')!='air': S(x,y,z,'air')
        if h01(x,z,'wtop')<0.25: S(x,g+h+1,z,pick(x,0,z,[('mossy_stone_brick_slab[type=bottom]',2),('stone_brick_slab[type=bottom]',1)]))
        nwall+=1
for gx in (GX0-1,GX1+1):                                                     # 문터 기둥
    for z in WZ:
        g=G(gx,z); OCC[z,gx]=4
        for y in range(g-1,g+6): S(gx,y,z,pick(gx,y,z,[('stone_bricks',3),('mossy_stone_bricks',2),('chiseled_stone_bricks',0.6)]))
        S(gx,g+6,z,'stone_brick_slab[type=bottom]')
print('old wall cells',nwall,'gate',GX0,GX1)
fixsteps(PATH6,'route6')
for i,(cx,cz,r,cov) in enumerate(((1066,482,6,False),(1040,440,7,True),(1010,398,6,False),(980,352,7,False),(1030,420,5,False))):
    print('grass6',gpatchn(cx,cz,r,PATH6,cov,i+40))
sgn(1084,508,8,['6번 도로','옛 성벽길','↑ 글렌하트시티','배지 5개부터'])
sgn(GX1+3,447,0,['옛 성벽','','북쪽 국경을 지키던','무너진 돌벽'])
sgn(966,329,8,['↑ 글렌하트시티','','호수와 고성의','고지대 도시'])
# ================= 글렌하트시티 =================
for x in range(800,1001):
    for z in range(145,316): assert G(x,z)==GY,(x,z,G(x,z))
# ---- 건물 (k=0 정면 남쪽, k=2 정면 북쪽)
HG('gym',886,170,0,29,15,hw=6,pal='gymfight',chimney=False)
HG('kirk',941,178,0,11,17,hw=6,pal='granite',ridge='z',chimney=False)
HG('h1',812,186,0,9,9,pal='harl'); HG('h2',826,186,0,11,9,pal='granite',two=True); HG('h3',843,186,0,9,9,pal='harl')
HG('h4',960,186,0,11,9,pal='granite'); HG('h5',977,186,0,9,9,pal='harl')
# 하이 스트리트(z 232) 북쪽 줄: 정면 z 226
HG('weaver',862,218,0,13,9,pal='harl',chimney=False)
HG('h6',846,218,0,11,9,pal='granite',two=True); HG('h7',832,218,0,9,9,pal='harl'); HG('h8',815,218,0,11,9,pal='granite')
HG('pokecenter',920,216,0,17,11,hw=4,pal='granite',roof='red_nether_brick',chimney=False)
HG('shop',943,218,0,13,9,pal='granite',roof='dark_prismarine',chimney=False)
HG('soup',962,218,0,11,9,pal='harl'); HG('h9',979,218,0,9,9,pal='granite')
# 하이 스트리트 남쪽 줄: 정면 z 238
HG('inn',918,238,2,15,9,pal='harl',two=True)
HG('pub',939,238,2,13,9,pal='granite')
HG('h10',958,238,2,9,9,pal='harl'); HG('h11',973,238,2,11,9,pal='granite',two=True)
HG('h12',866,238,2,11,9,pal='granite'); HG('h13',850,238,2,9,9,pal='harl'); HG('h14',834,238,2,11,9,pal='granite'); HG('h15',816,238,2,9,9,pal='harl')
# 남쪽 거리(z 278) 양쪽
HG('h16',846,264,0,11,9,pal='harl'); HG('h17',864,264,0,9,9,pal='granite')
HG('h18',846,284,2,9,9,pal='granite'); HG('h19',862,284,2,11,9,pal='harl',two=True)
HG('tutorhouse',920,264,0,11,9,pal='granite')
for n,b in GL.items():
    if b.two: upper(b,wood='spruce')
    lamps(b)
# ---- 체육관 로비 정면 탑 두 개 (낮은 망루) 와 깃발
b=GL['gym']
for lx in (b.cx-3,b.cx+3):
    x,z=b.p(lx,b.d)
    assert OCC[z,x] in (0,1,2); OCC[z,x]=5; S(x,GY,z,'polished_blackstone_bricks')
    for y in (1,2,3): S(x,GY+y,z,'stone_brick_wall')
    S(x,GY+4,z,'lantern[hanging=false]')
# ================= 실내 =================
CANDLE=lambda c,n=3:'%scandle[candles=%d,lit=true,waterlogged=false]'%(c+'_' if c else '',n)
def gbanner(b,lx,col,lz=1,face='south'):
    x,y,z=b.S(lx,b.g+3,lz,col+'_wall_banner[facing=%s]'%face); BE[(x,y,z)]={'id':('str','minecraft:banner')}
b=GL['gym']                                                                 # 하일랜드 경기장 로비: 뒤쪽 벽 가운데 검은 문이 체육관 입구
for lx in (13,14,15):
    for y in (1,2,3): b.S(lx,b.g+y,0,'black_concrete' if y<3 or lx!=14 else 'chiseled_stone_bricks')
for lz in range(1,14): put(b,14,lz,'red_carpet'); put(b,13,lz,'green_carpet'); put(b,15,lz,'green_carpet')
for lx in (2,5,8,20,23,26): gbanner(b,lx,'red' if lx%2 else 'green')
for lx in (1,4,7,10,18,21,24,27): put(b,lx,1,'barrel[facing=up]' if lx%3 else 'stripped_spruce_log[axis=y]')
for (lx,lz) in ((3,6),(25,6)):                                               # 트로피 받침
    put(b,lx,lz,'polished_andesite'); put(b,lx,lz,'gold_block' if lx==3 else 'iron_block',dy=2)
for lx in (19,21):
    for lz in (6,9): chair(b,lx,lz,'east' if lx==21 else 'west','spruce')
table(b,20,6,'spruce','red_carpet'); table(b,20,9,'spruce','green_carpet')
for lx in (5,6,7):
    for lz in (9,10): put(b,lx,lz,'stripped_spruce_log[axis=x]' if lz==9 else 'spruce_slab[type=bottom]')
put(b,1,13,'spruce_planks'); put(b,1,13,'potted_fern',dy=2); put(b,27,13,'spruce_planks'); put(b,27,13,'potted_fern',dy=2)
put(b,9,12,'lectern[facing=north]'); hidden(b)
wsign(b,b.cx-3,b.d,'south',['글렌하트 경기장','','관장 앵거스','격투 타입'],dy=2)
wsign(b,b.cx+3,b.d,'south',['하일랜드 게임','세 종목을','모두 이겨야','관장을 만나요'],dy=2)
b=GL['kirk']                                                                # 고지대 예배당
for lz in range(6,15,2):
    for lx in (1,2,3,7,8,9): chair(b,lx,lz,'south','spruce')
for lz in range(4,16): put(b,5,lz,'red_carpet')
for lx in (4,5,6): put(b,lx,2,'chiseled_stone_bricks')
put(b,4,2,CANDLE('white',3),dy=2); put(b,6,2,CANDLE('white',3),dy=2); put(b,5,2,'potted_white_tulip',dy=2); put(b,3,4,'lectern[facing=south]')
hidden(b); wsign(b,b.cx-1,b.d,'south',['고지대 예배당','','종이 울리면','하일랜드 게임 시작'])
fit_pokecenter(GL['pokecenter'],'글렌하트'); fit_shop(GL['shop'],'글렌하트점','격투 도구 · 상처약')
b=GL['weaver']                                                              # 타탄 직물점 (기념품)
for lx,c in ((2,'red'),(4,'green'),(8,'blue'),(10,'yellow')): gbanner(b,lx,c)
for lx in (1,3,5,7,9,11): put(b,lx,4,'loom[facing=south]' if lx in (1,11) else ('red_wool' if lx in (3,9) else 'green_wool'))
for lx in (3,9): put(b,lx,4,'blue_carpet',dy=2)
put(b,5,4,'yellow_carpet',dy=2); put(b,7,4,'red_carpet',dy=2)
for lx in (5,6,7): put(b,lx,2,'spruce_planks')
put(b,5,2,'lantern',dy=2); put(b,7,2,'white_wool',dy=2)
wsign(b,b.cx-1,b.d,'south',['글렌하트 타탄 직물점','','타탄 목도리','고지대 기념품'])
b=GL['soup']                                                                # 오트케이크 · 수프 가게
for (tx,tz) in ((2,5),(5,6),(8,5)): table(b,tx,tz,'spruce','green_carpet'); chair(b,tx-1,tz,'west','spruce'); chair(b,tx+1,tz,'east','spruce')
put(b,1,1,'smoker[facing=south]'); put(b,2,1,'barrel[facing=up]'); put(b,3,1,'spruce_planks'); put(b,3,1,'cake',dy=2); put(b,9,1,'campfire[lit=false]')
wsign(b,b.cx-1,b.d,'south',['오트케이크와 수프','','뜨끈한 양고기 수프','바삭한 귀리 과자'])
b=GL['inn']                                                                 # 엉겅퀴 여관
for lx in (7,8,9): put(b,lx,3,'spruce_planks')
put(b,9,3,'lantern',dy=2); put(b,7,3,'bell[attachment=floor,facing=north]',dy=2,be={'id':('str','minecraft:bell')}); table(b,3,6,'spruce'); chair(b,2,6,'west','spruce'); chair(b,4,6,'east','spruce'); put(b,10,1,'bookshelf')
bed2(b,1,6,'red','north'); bed2(b,4,6,'green','north'); bed2(b,8,2,'red','north'); bed2(b,10,7,'green','north'); put2(b,6,7,'spruce_planks'); put2(b,6,7,'potted_fern',dy=6); put2(b,12,1,'barrel[facing=up]')
wsign(b,b.cx-1,b.d,'south',['엉겅퀴 여관','','고지대 길손을','따뜻하게'])
b=GL['pub']                                                                 # 백파이프 펍
for lx in range(2,8): put(b,lx,2,'spruce_planks')
for lx in (2,4,6): put(b,lx,1,'barrel[facing=south]')
put(b,7,2,'lantern',dy=2)
for (tx,tz) in ((3,5),(7,6),(10,4)): table(b,tx,tz,'spruce','red_carpet'); chair(b,tx-1,tz,'west','spruce'); chair(b,tx+1,tz,'east','spruce')
put(b,11,1,'jukebox'); gbanner(b,9,'red')
wsign(b,b.cx-1,b.d,'south',['백파이프 펍','','오늘 밤은','하일랜드 노래'])
b=GL['tutorhouse']                                                          # 기술 스승의 수련장 (격투)
for lx in (2,3,7,8):
    for lz in (3,4,5): put(b,lx,lz,'red_wool' if (lx+lz)%2 else 'white_wool')
put(b,5,1,'hay_block[axis=y]'); put(b,5,1,'hay_block[axis=y]',dy=2); put(b,1,1,'barrel[facing=up]'); put(b,9,1,'barrel[facing=up]')
wsign(b,b.cx-1,b.d,'south',['고지대 수련장','','기술을 배우려면','안으로'])
GHOMES=(('h1','red','potted_red_tulip'),('h2','green','potted_fern'),('h3','blue','potted_cornflower'),('h4','yellow','potted_dandelion'),('h5','purple','potted_allium'),
        ('h6','orange','potted_orange_tulip'),('h7','cyan','potted_blue_orchid'),('h8','lime','potted_oxeye_daisy'),('h9','brown','potted_poppy'),('h10','gray','potted_azure_bluet'),
        ('h11','pink','potted_pink_tulip'),('h12','light_blue','potted_lily_of_the_valley'),('h13','white','potted_white_tulip'),('h14','magenta','potted_allium'),('h15','red','potted_fern'),
        ('h16','green','potted_dandelion'),('h17','blue','potted_poppy'),('h18','yellow','potted_red_tulip'),('h19','light_gray','potted_cornflower'))
for n,c,f in GHOMES: furnish_home(GL[n],c,f,'spruce')
# ================= 뜰 =================
def gbench(x,z,f):
    for t in (0,1):
        xx,zz=(x,z+t) if f in ('east','west') else (x+t,z)
        if OCC[zz,xx] in (0,2): S(xx,GY+1,zz,'spruce_stairs[facing=%s,half=bottom]'%f); OCC[zz,xx]=5
        else: print('bench skip',xx,zz,OCC[zz,xx])
def glawn(x0,z0,x1,z1,dens=0.1):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if OCC[z,x]!=0: continue
            OCC[z,x]=7; r=h01(x,z,'lawng')
            if (x,GY+1,z) in E and E[(x,GY+1,z)]!='air': continue
            if r<dens: S(x,GY+1,z,'short_grass')
            elif r<dens+0.02: S(x,GY+1,z,'fern')
            elif r<dens+0.035: S(x,GY+1,z,'allium')
def gstall(x0,z,c1,goods):
    for x in range(x0,x0+4):
        for zz in (z,z+1): S(x,GY+3,zz,'spruce_slab[type=bottom]'); S(x,GY+4,zz,(c1 if (x+zz)%2 else 'white')+'_carpet'); OCC[zz,x]=5
    for x in (x0,x0+3): S(x,GY+1,z,'spruce_fence'); S(x,GY+2,z,'spruce_fence')
    for x,gd in zip((x0+1,x0+2),goods): S(x,GY+1,z,gd)
def gstreet(pts,r=2.6,mix=GSTREET):
    def f(x,z):
        if OCC[z,x]==0: mixground(x,z,mix,2)
    return brush(pts,r,f)
# --- 광장 (하이 스트리트와 경기장 길이 만나는 곳): 장터 십자 기둥, 스탬프대, 타탄 시장 노점
SQ=(882,222,916,244)
for x in range(SQ[0],SQ[2]+1):
    for z in range(SQ[1],SQ[3]+1):
        if OCC[z,x] in (0,2): ground(x,z,'polished_andesite' if (x-SQ[0])%6==0 or (z-SQ[1])%6==0 else pick(x,0,z,GPAVE),2)
mx,mz=899,233                                                               # 장터 십자 기둥 (머캣 크로스)
for dx in (-1,0,1):
    for dz in (-1,0,1):
        x,z=mx+dx,mz+dz; OCC[z,x]=5
        S(x,GY+1,z,'stone_brick_stairs[facing=%s,half=bottom]'%({(-1,0):'east',(1,0):'west',(0,-1):'south',(0,1):'north'}.get((dx,dz),'north')) if dx==0 or dz==0 else 'stone_bricks')
S(mx,GY+1,mz,'chiseled_stone_bricks')
for y in range(GY+2,GY+6): S(mx,y,mz,'stone_brick_wall')
S(mx,GY+6,mz,'chiseled_stone_bricks'); S(mx,GY+7,mz,'lantern[hanging=false]')
S(892,GY+1,229,'lectern[facing=east]'); OCC[229,892]=5                       # 스탬프대
gstall(884,238,'red',('red_wool','barrel[facing=up]')); gstall(908,238,'green',('green_wool','white_wool'))
gstall(884,225,'blue',('blue_wool','barrel[facing=up]')); gstall(908,225,'yellow',('hay_block[axis=y]','barrel[facing=up]'))   # 마지막은 떠돌이 상인 자리
gbench(893,240,'north'); gbench(904,240,'north')
# --- 하일랜드 게임 마당 (경기장 로비 북쪽): 통나무, 돌, 깃발, 나무 울타리
FD=(862,148,938,166)
for x in range(FD[0],FD[2]+1):
    for z in (FD[1],FD[3]):
        if x in (898,899,900,901) and z==FD[3]: continue
        if OCC[z,x]==0: wcell(x,z,'spruce_fence')
for z in range(FD[1],FD[3]+1):
    for x in (FD[0],FD[2]):
        if OCC[z,x]==0: wcell(x,z,'spruce_fence')
for x in range(FD[0]+1,FD[2]):
    for z in range(FD[1]+1,FD[3]):
        if OCC[z,x]!=0: continue
        OCC[z,x]=7; r=h01(x,z,'field')
        if (x-FD[0])%19==0 or z==157: S(x,GY,z,'white_concrete_powder' if False else 'stripped_birch_log[axis=%s]'%('z' if (x-FD[0])%19==0 else 'x')); TOPG[z,x]=False; continue
        if r<0.04: S(x,GY+1,z,'short_grass')
for (x,z,ax_,n) in ((868,152,'x',5),(868,162,'x',4),(910,151,'z',4)):          # 눕혀 둔 통나무 (외나무다리, 던지기용)
    for i in range(n):
        xx,zz=(x+i,z) if ax_=='x' else (x,z+i)
        S(xx,GY+1,zz,'stripped_spruce_log[axis=%s]'%ax_); OCC[zz,xx]=5
for (x,z) in ((922,152),(925,152),(928,152),(922,162),(926,161)):            # 무거운 돌
    S(x,GY+1,z,pick(x,0,z,[('cobblestone',2),('mossy_cobblestone',1),('andesite',1)])); OCC[z,x]=5
for (x,z,c) in ((864,150,'red'),(936,150,'green'),(864,164,'green'),(936,164,'red')):   # 깃대
    OCC[z,x]=5
    for y in range(GY+1,GY+5): S(x,y,z,'spruce_fence')
    S(x,GY+5,z,c+'_wool')
# --- 예배당 마당과 묘비 몇 개
otree(955,200,'spruce'); otree(936,200,'spruce')
# --- 남쪽 공원 (스승 수련장 앞): 연못, 의자
PK=(900,288,990,306)
gpath([(905,297),(985,297)],1.3)
for (a,c,a2,c2) in ((908,291,925,294),(935,291,955,294),(908,300,925,303),(935,300,955,303),(965,291,982,294),(965,300,982,303)):
    flowerbed(a,c,a2,c2,[('allium',2),('fern',2),('cornflower',1),('oxeye_daisy',1),('lilac',1)],0.55)
gbench(929,293,'south'); gbench(959,301,'north')
glawn(PK[0],PK[1],PK[2],PK[3],0.08)
# --- 양 목장 (서남쪽)
PF=(808,296,868,312)
for x in range(PF[0],PF[2]+1):
    for z in (PF[1],PF[3]):
        if not (x in (836,837) and z==PF[1]): wcell(x,z,'dry')
for z in range(PF[1],PF[3]+1):
    for x in (PF[0],PF[2]): wcell(x,z,'dry')
glawn(PF[0]+1,PF[1]+1,PF[2]-1,PF[3]-1,0.16)
for (x,z) in ((818,304),(850,302)):
    if OCC[z,x]==7: S(x,GY+1,z,'hay_block[axis=y]'); OCC[z,x]=5
# ================= 길 =================
gstreet([(806,232),(994,232)]); gstreet([(900,190),(900,232)],2.3); gstreet([(960,232),(960,316)],2.3)
gstreet([(820,278),(992,278)],2.0); gstreet([(806,200),(986,200)],2.0); gstreet([(820,200),(820,278)],2.0); gstreet([(986,200),(986,278)],2.0)
gstreet([(899,166),(899,190)],1.4,GRAVEL); gstreet([(900,278),(900,297)],1.4,GRAVEL)
gstreet([(800,266),(820,266)],1.6)                                          # 고성으로 가는 길 (서쪽)
for n,b in GL.items():
    if not dpath(b,b.cx,b.d,1): print('door path not connected',n)
def glamp(x,z):
    if OCC[z,x] in (0,2) and not (OCC[z-1:z+2,x-1:x+2]==6).any(): OCC[z,x]=0; S(x,GY,z,'stone_bricks'); lamp(x,z)
    else: print('lamp skip',x,z,OCC[z,x])
for (x,z) in ((812,229),(830,235),(848,229),(866,235),(918,229),(936,235),(954,229),(972,235),(990,229),(897,196),(903,210),(957,250),(963,270),(963,310),
              (840,275),(880,281),(920,275),(940,281),(980,275),(823,215),(817,250),(983,215),(989,250),(845,197),(880,203),(925,197),(965,203),(804,263),(893,247),(907,219)):
    glamp(x,z)
def gsign(x,z,rot,lines):
    if OCC[z,x] in (0,2): OCC[z,x]=0; S(x,GY,z,'stone_bricks'); sign(x,z,rot,lines,wood='spruce')
    else: print('sign skip',x,z)
gsign(964,313,8,['글렌하트시티','','호수와 고성의','고지대 도시'])
gsign(963,236,0,['← 광장 · 경기장','→ 포켓몬센터 · 가게','↓ 6번 도로',''])
gsign(896,246,8,['글렌하트 광장','','타탄 시장과','장터 십자 기둥'])
gsign(902,194,8,['↑ 하일랜드 경기장','','격투 체육관','관장 앵거스'])
gsign(803,262,0,['← 글렌하트 성','','호숫가 언덕 위','옛 성'])
gsign(902,286,8,['고지대 공원','','','남쪽 수련장'])
# ================= 호숫가 고성 =================
CX0,CZ0,CX1,CZ1=764,256,784,276; CF=92                                      # 성벽 안 바닥 높이
CASTLE=set()
CW=[('stone_bricks',5),('mossy_stone_bricks',2),('cracked_stone_bricks',1.5),('andesite',1),('cobblestone',1)]
def ccol(x,z,top,mix=CW):
    """땅부터 top 까지 꽉 찬 기둥. 기둥 위 2칸은 비움"""
    g=G(x,z)
    for y in range(min(g,CF)-2,top+1): S(x,y,z,pick(x,y,z,mix))
    for y in range(top+1,max(g,top)+3):
        if E.get((x,y,z),'air')!='air' or y<=g: S(x,y,z,'air')
    OCC[z,x]=1; CASTLE.add((x,z))
for x in range(CX0-1,CX1+2):                                                # 터 고르기: 성 안은 CF 높이 평지
    for z in range(CZ0-1,CZ1+2):
        assert OCC[z,x]==0,(x,z,OCC[z,x])
        g=G(x,z)
        for y in range(min(g,CF)-3,CF): S(x,y,z,pick(x,y,z,[('stone',3),('dirt',2)]) if y<CF-1 else 'dirt')
        S(x,CF,z,pick(x,0,z,[('gravel',2),('coarse_dirt',1),('grass_block[snowy=false]',3)]))
        for y in range(CF+1,max(g,CF)+3): S(x,y,z,'air')
        W.Hm[z,x]=CF; OCC[z,x]=7
nb=0                                                                        # 성 둘레 흙 둔덕: 한 칸에 한 칸씩 내려가는 비탈 (수직 벽 없음)
for d in range(1,10):
    for x in range(CX0-1-d,CX1+2+d):
        for z in range(CZ0-1-d,CZ1+2+d):
            if max(CX0-1-x,x-CX1-1,CZ0-1-z,z-CZ1-1)!=d or OCC[z,x]!=0: continue
            g=G(x,z); t=CF-d
            if g>=t: continue
            for y in range(g,t): S(x,y,z,'dirt')
            S(x,t,z,'grass_block[snowy=false]')
            for y in (t+1,t+2):
                if E.get((x,y,z),'air')!='air': S(x,y,z,'air')
            W.Hm[z,x]=t; nb+=1
print('castle berm',nb)
GATEZ=(265,266,267)
for x in range(CX0,CX1+1):                                                  # 성벽 (높이 6, 위에 총안)
    for z in range(CZ0,CZ1+1):
        edge=x in (CX0,CX1) or z in (CZ0,CZ1)
        if not edge: continue
        if x==CX1 and z in GATEZ: continue
        ccol(x,z,CF+6)
        if (x+z)%2==0: S(x,CF+7,z,pick(x,7,z,CW))
for (tx,tz) in ((CX0,CZ0),(CX1,CZ0),(CX0,CZ1),(CX1,CZ1)):                    # 모서리 탑 (5x5, 높이 10)
    for dx in range(-2,3):
        for dz in range(-2,3):
            if abs(dx)==2 and abs(dz)==2: continue
            x,z=tx+dx,tz+dz
            ccol(x,z,CF+10)
            if (abs(dx)==2 or abs(dz)==2) and (x+z)%2==0: S(x,CF+11,z,pick(x,11,z,CW))
for z in GATEZ:                                                              # 성문: 아치와 올린 쇠창살
    x=CX1; ccol(x,z,CF+6) if False else None
    for y in range(CF+1,CF+4): S(x,y,z,'air')
    S(x,CF,z,'cobblestone'); W.Hm[z,x]=CF; OCC[z,x]=2
    for y in range(CF+4,CF+7): S(x,y,z,pick(x,y,z,CW))
    S(x,CF+4,z,'iron_bars'); S(x,CF+7,z,pick(x,7,z,CW))
for z in (GATEZ[0]-1,GATEZ[-1]+1):                                           # 문 양옆 기둥 강조
    for y in range(CF+1,CF+8): S(CX1+1,y,z,'chiseled_stone_bricks' if y==CF+7 else 'stone_bricks')
    for y in range(G(CX1+1,z)-1,CF+1): S(CX1+1,y,z,'stone_bricks')
    OCC[z,CX1+1]=1
# 성 안: 작은 본성(keep) 9x9, 높이 9, 안은 넓은 홀 (빛 블록), 정면 동쪽
KX0,KZ0,KX1,KZ1=768,262,776,270
for x in range(KX0,KX1+1):
    for z in range(KZ0,KZ1+1):
        edge=x in (KX0,KX1) or z in (KZ0,KZ1)
        S(x,CF,z,'stone_bricks' if edge else 'spruce_planks'); S(x,CF-1,z,'stone')
        for y in range(CF+1,CF+10): S(x,y,z,pick(x,y,z,CW) if edge else 'air')
        S(x,CF+10,z,pick(x,10,z,CW) if edge else 'spruce_planks')
        if edge and (x+z)%2==0: S(x,CF+11,z,pick(x,11,z,CW))
        OCC[z,x]=1
for z in (265,266,267):
    for y in (CF+1,CF+2,CF+3): S(KX1,y,z,'air')
S(KX1,CF+4,266,'chiseled_stone_bricks')
for (x,z) in ((KX1,263),(KX1,269),(KX0,266)):                                # 좁은 창
    S(x,CF+5,z,'glass_pane'); S(x,CF+6,z,'glass_pane')
for x in range(KX0+2,KX1-1,3):                                               # 홀 빛 (보이지 않는 빛 블록) + 등 하나
    for z in range(KZ0+2,KZ1-1,3): S(x,CF+4,z,LIGHT)
S(772,CF+9,266,'chain[axis=y]'); S(772,CF+8,266,'lantern[hanging=true]')
for z in range(KZ0+1,KZ1): S(KX0+1,CF+1,z,'red_carpet') if z!=266 else S(KX0+1,CF+1,z,'spruce_stairs[facing=west,half=bottom]')
for x in range(KX0+2,KX1): S(x,CF+1,266,'red_carpet')
S(KX0+1,CF+1,KZ0+1,'barrel[facing=up]'); S(KX0+1,CF+1,KZ1-1,'barrel[facing=up]')
for (x,z,c) in ((KX0+1,264,'red'),(KX0+1,268,'green')):
    S(x+0,CF+3,z,c+'_wall_banner[facing=east]'); BE[(x,CF+3,z)]={'id':('str','minecraft:banner')}
CASTLE_IN=[(x,CF+1,z) for x in range(KX0+1,KX1) for z in range(KZ0+1,KZ1) if E.get((x,CF+1,z),'air') in ('air','red_carpet')]
# 마당: 우물, 횃대 등, 빛
wx,wz=780,260
for dx in (-1,0,1):
    for dz in (-1,0,1):
        x,z=wx+dx,wz+dz
        if dx==0 and dz==0: S(x,CF,z,'water'); S(x,CF-1,z,'stone_bricks')
        else: S(x,CF+1,z,'mossy_stone_bricks' if (dx+dz)%2 else 'stone_bricks')
        OCC[z,x]=5
for (x,z) in ((779,272),(767,259),(767,273),(781,268)):
    S(x,CF+1,z,'stone_brick_wall'); S(x,CF+2,z,'lantern[hanging=false]'); OCC[z,x]=5
for x in range(CX0+1,CX1):
    for z in range(CZ0+1,CZ1):
        if OCC[z,x]==7 and E.get((x,CF+1,z),'air')=='air' and (x%4==0 and z%4==0): S(x,CF+3,z,LIGHT)
# 성 앞 길 (마을 서쪽 끝 800,266 -> 성문 785,266): 계단처럼 오르는 흙길
CP=[(800,266),(786,266)]
for x in range(CX1+1,801):
    for z in (265,266,267):
        if OCC[z,x] in (0,7) and (x,z) not in CASTLE:
            mixground(x,z,[('cobblestone',3),('gravel',2),('dirt_path',2)],2)
            for y in (G(x,z)+1,G(x,z)+2):
                if E.get((x,y,z),'air')!='air': S(x,y,z,'air')
cps={(x,z) for x in range(CX1+1,801) for z in (265,266,267)}
fixsteps(cps,'castle path')
print('castle cells',len(CASTLE))
# ---- 마을 둘레 풀꽃과 나무
for x in range(800,1001):
    for z in range(145,316):
        if OCC[z,x]!=0 or not TOPG[z,x] or G(x,z)!=GY: continue
        if (x,GY,z) in E or (x,GY+1,z) in E: continue
        r=h01(x,z,'veg9')
        if r<0.12: S(x,GY+1,z,'short_grass')
        elif r<0.15: S(x,GY+1,z,'fern')
        elif r<0.165: S(x,GY+1,z,'allium')
        elif r<0.172: S(x,GY+1,z,'oxeye_daisy')
WBUF=[(x,z) for x in range(WALLX[0]-2,WALLX[1]+3) for z in (445,446,447,452,453,454) if OCC[z,x]==0]
for x,z in WBUF: OCC[z,x]=5
print('glenhart trees',plant(800,145,1000,315,24,2,96,kinds=(('spruce',5),('birch',2),('oak',2))))
print('route6 trees',plant(950,320,1100,505,40,4,97,kinds=(('spruce',5),('birch',2),('oak',2))))
print('castle hill trees',plant(740,240,799,300,10,0,98,kinds=(('spruce',4),('birch',1))))
for x,z in WBUF: OCC[z,x]=0
if __name__=='__main__':
    import floatcheck; fc,fx=floatcheck.run(E); print('float',dict(fc),{k:v[:6] for k,v in fx.items()})

import sys; sys.path.insert(0,'/tmp/p3'); sys.path.insert(0,'/tmp/p1')
import pickle
from glenhart import *
E2=dict(E)
# ---- 풀꽃
for x in range(612,774):
    for z in range(1152,1309):
        if OCC[z,x] not in (0,7) or (x,MY,z) in E or (x,MY+1,z) in E or not TOPG[z,x] or G(x,z)!=MY: continue
        r=h01(x,z,'veg3')
        if r<0.13: S(x,MY+1,z,'short_grass')
        elif r<0.145: S(x,MY+1,z,'oxeye_daisy')
        elif r<0.155: S(x,MY+1,z,'dandelion')
        elif r<0.162: S(x,MY+1,z,'cornflower')
        elif r<0.168: S(x,MY+1,z,'poppy')
# ---- 솔트클리프와 2번 도로 풀꽃
for x in range(150,616):
    for z in range(1225,1470):
        if x>345 and min(abs(z-(1250+(615-x)*120/270)),99)>60: continue
        if OCC[z,x] not in (0,7) or not TOPG[z,x]: continue
        g=G(x,z)
        if (x,g,z) in E and (x,z) not in RAISED or (x,g+1,z) in E and E[(x,g+1,z)]!='air': continue
        r=h01(x,z,'veg4'); sea=x<345
        if r<0.14: S(x,g+1,z,'short_grass')
        elif r<0.16: S(x,g+1,z,'oxeye_daisy' if sea else 'dandelion')
        elif r<0.172: S(x,g+1,z,'azure_bluet' if sea else 'cornflower')
        elif r<0.18: S(x,g+1,z,'fern')
# ---- 3번 도로 풀꽃과 나무
for x in range(300,720):
    for z in range(960,1330):
        t=(x-322)/(700-322); zc=1320+(966-1320)*t
        if abs(z-zc)>70 or OCC[z,x] not in (0,7) or not TOPG[z,x]: continue
        g=G(x,z)
        if (x,g,z) in E or (x,g+1,z) in E and E[(x,g+1,z)]!='air': continue
        r=h01(x,z,'veg5')
        if r<0.13: S(x,g+1,z,'short_grass')
        elif r<0.15: S(x,g+1,z,'fern')
        elif r<0.162: S(x,g+1,z,'dandelion')
        elif r<0.17: S(x,g+1,z,'poppy')
for (bx0,bz0,bx1,bz1,ns,nb,sd) in ((330,1200,470,1318,40,5,51),(430,1090,600,1210,45,6,52),(560,975,700,1110,40,5,53)):
    print('route3 trees',plant(bx0,bz0,bx1,bz1,ns,nb,sd))
# ---- 4번 도로와 옥스웰 둘레 풀꽃과 나무
for x in range(700,1420):
    for z in range(960,1190):
        if x<1190:
            t=(x-700)/(1205-700); zc=972+(1085-972)*t
            if abs(z-zc)>60: continue
        if OCC[z,x] not in (0,7) or not TOPG[z,x]: continue
        g=G(x,z)
        if (x,g,z) in E or (x,g+1,z) in E and E[(x,g+1,z)]!='air': continue
        r=h01(x,z,'veg6')
        if r<0.13: S(x,g+1,z,'short_grass')
        elif r<0.15: S(x,g+1,z,'fern' if x<1000 else 'oxeye_daisy')
        elif r<0.162: S(x,g+1,z,'dandelion')
        elif r<0.17: S(x,g+1,z,'cornflower' if x>1000 else 'poppy')
for (bx0,bz0,bx1,bz1,ns,nb,sd) in ((720,975,900,1070,45,5,81),(900,1020,1100,1120,45,6,82),(1100,1040,1196,1140,22,3,83),(1196,1104,1226,1168,5,1,84),(1196,992,1226,1060,6,1,85)):
    print('route4 trees',plant(bx0,bz0,bx1,bz1,ns,nb,sd))
print('saltcliff trees',plant(196,1322,344,1430,26,2,41,kinds=(('oak',4),('birch',3),('spruce',3))))
print('route2 trees',plant(346,1240,612,1380,70,8,42))
print('city trees',plant(616,1158,771,1304,46,5,31,kinds=(('oak',5),('birch',4),('spruce',1))))
# ---- 길 위 잎은 바닥에서 4칸 이상: 낮게 걸친 작은 나무는 통째로 지우고 같은 자리에 키 큰 나무로 다시 심기
reg=0
for t in list(TREES):
    x,z,kind,size,hgt=t
    if size=='big' or kind not in ('oak','birch'): continue
    g=G(x,z); cells=[(x+dx,y,z+dz) for dx in range(-2,3) for dz in range(-2,3) for y in range(g+1,g+hgt+3)]
    lv=[k for k in cells if E.get(k,'').startswith(kind+'_leaves') and 'persistent=true' not in E[k]]
    if not any(OCC[k[2],k[0]]==2 and k[1]-G(k[0],k[2])<4 for k in lv): continue
    for k in lv: del E[k]
    for y in range(g+1,g+hgt+1): E[(x,y,z)]='air'
    TREES.remove(t); tree(x,z,kind,None,seed=x*7+z,minh=6); reg+=1
print('raised street trees',reg)
# ---- 실내 등 줄이기: 층마다 가운데 한두 개만 남기고 나머지는 보이지 않는 빛 블록
kept=rep=0
for name,b in list(B.items())+list(M.items())+[('s_'+k,v) for k,v in SC.items()]+[('c_'+k,v) for k,v in CG.items()]+[('o_'+k,v) for k,v in OX.items()]+[('k_'+k,v) for k,v in BM.items()]+[('g_'+k,v) for k,v in GL.items()]:
    x0,z0,x1,z1=b.bbox(); floors={}
    for (x,y,z),v in list(E.items()):
        if x0<x<x1 and z0<z<z1 and b.g<y<=b.T and v=='lantern[hanging=true]':
            floors.setdefault(1 if (getattr(b,'two',False) and y>b.g+4) else 0,[]).append((x,y,z))
    for fl,L in floors.items():
        cx,cz=(x0+x1)/2,(z0+z1)/2; long_x=(x1-x0)>=(z1-z0); span=max(x1-x0,z1-z0)
        targets=[(cx,cz)] if span<15 else ([(cx-span/4,cz),(cx+span/4,cz)] if long_x else [(cx,cz-span/4),(cx,cz+span/4)])
        keep={min(L,key=lambda p:(p[0]-tx)**2+(p[2]-tz)**2) for tx,tz in targets}
        for p in L:
            if p in keep: kept+=1; continue
            E[p]='light[level=15,waterlogged=false]'; rep+=1
            up=(p[0],p[1]+1,p[2])
            while E.get(up)=='chain[axis=y]': E[up]='air'; up=(up[0],up[1]+1,up[2])
print('lanterns kept',kept,'replaced',rep)
orph=[k for k,v in E.items() if v=='chain[axis=y]' and E.get((k[0],k[1]-1,k[2])) not in ('chain[axis=y]','lantern[hanging=true]')]
print('orphan chains',len(orph),orph[:5])
fin.connect(); bad=fin.leafdist(); print('leaves>6 from log:',len(bad))
import floatcheck; fc,fx=floatcheck.run(E); print('float issues',dict(fc)); assert not fc,fx
pickle.dump((E,BE,TREES),open('/tmp/p3/edits.pkl','wb'))
fin.COL.update({'dark_oak_planks':(70,48,28),'soul_lantern':(90,200,220),'pumpkin':(220,130,30),'carved_pumpkin':(220,130,30),'hay_block':(200,170,40),'cobbled_deepslate':(80,80,85),'deepslate_bricks':(75,75,80),'polished_blackstone_bricks':(50,45,55)})
fin.render(1000,510,1168,646,'/tmp/p3/bm.png',6); fin.render(1230,760,1350,1000,'/tmp/p3/route5.png',4); fin.render(815,635,1245,805,'/tmp/p3/moorn.png',3)
fin.COL.update({'water':(70,130,200),'polished_andesite':(150,152,150),'dark_prismarine':(50,95,80),'dark_prismarine_stairs':(50,95,80),'dark_prismarine_slab':(50,95,80),'honeycomb_block':(230,150,30),'air':(70,130,200),'light':(70,130,200),'lightning_rod':(60,60,70),'deepslate_tile_stairs':(62,62,68),'deepslate_tile_slab':(62,62,68),'deepslate_tiles':(62,62,68),'white_concrete':(235,235,235),'red_nether_bricks':(110,20,24),'red_nether_brick_slab':(110,20,24),'diorite':(200,200,200),'white_terracotta':(210,180,160),'sugar_cane':(130,190,90),'smooth_stone_slab':(160,160,160),'iron_bars':(140,140,150),'white_wool':(240,240,240),'waxed_oxidized_cut_copper':(80,160,130),'waxed_oxidized_cut_copper_slab':(80,160,130),'waxed_oxidized_cut_copper_stairs':(80,160,130),'waxed_weathered_cut_copper':(110,150,110),'waxed_exposed_cut_copper':(160,120,100),'waxed_cut_copper':(190,110,80),'brick_wall':(150,90,75),'glass':(190,220,235),'polished_blackstone_bricks':(50,46,56),'blackstone':(45,40,48),'coal_block':(25,25,25),'hay_block':(200,170,40),'pink_tulip':(235,160,190),'mossy_cobblestone':(105,125,100)})
fin.render(608,1150,790,1310,'/tmp/p3/city.png',6)
from PIL import Image,ImageDraw,ImageFont
im=Image.open('/tmp/p3/city.png').convert('RGB'); d=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',17)
def lab(x,z,t):
    px,pz=(x-608)*6,(z-1150)*6; w=d.textlength(t,font=f)
    d.rectangle([px-w/2-3,pz-11,px+w/2+3,pz+11],fill=(255,255,255),outline=(40,40,40)); d.text((px-w/2,pz-10),t,fill=(20,20,20),font=f)
for x,z,t in ((728,1200,'포켓몬센터'),(752,1226,'프렌들리숍'),(657,1223,'벌레 체육관 로비'),(691,1260,'물방앗간'),(700,1248,'물레방아 다리'),(688,1220,'운하 찻집'),(700,1236,'찻배'),
              (717,1259,'기념품점'),(754,1259,'여관'),(739,1283,'밀브리지역'),(732,1222,'장터 광장'),(664,1283,'밀밭'),(718,1279,'운하 공원'),(700,1176,'북쪽 못'),(700,1287,'남쪽 못'),
              (777,1238,'1번 도로 →'),(628,1243,'← 2번 도로'),(700,1300,'알비아 철도 (선로)'),(709,1218,'시계탑'),(758,1278,'역 창고')):
    lab(x,z,t)
im.save('/tmp/p3/millbridge_plan_v2.png')
fin.render(535,680,800,975,'/tmp/p3/cg.png',5); fin.render(1190,980,1412,1182,'/tmp/p3/ox.png',6); fin.render(690,950,1240,1130,'/tmp/p3/route4.png',3); fin.render(300,950,720,1330,'/tmp/p3/route3.png',3); fin.render(760,780,1260,1020,'/tmp/p3/moor.png',3); fin.render(140,1310,350,1500,'/tmp/p3/salt.png',5); fin.render(340,1225,620,1385,'/tmp/p3/route2.png',4)
def plan(src,dst,x0,z0,sc,labs):
    im=Image.open(src).convert('RGB'); d=ImageDraw.Draw(im)
    for x,z,t in labs:
        px,pz=(x-x0)*sc,(z-z0)*sc; w=d.textlength(t,font=f)
        d.rectangle([px-w/2-3,pz-11,px+w/2+3,pz+11],fill=(255,255,255),outline=(40,40,40)); d.text((px-w/2,pz-10),t,fill=(20,20,20),font=f)
    im.save(dst)
plan('/tmp/p3/salt.png','/tmp/p3/saltcliff_plan_v1.png',140,1310,5,[(270,1357,'포켓몬센터'),(292,1378,'프렌들리숍'),(232,1346,'비행 체육관 로비'),(310,1386,'닻 여관'),(251,1424,'갈매기 식당'),(288,1418,'항구 사무소'),(270,1374,'닻 광장'),
    (266,1462,'항구'),(190,1440,'등대'),(190,1484,'밀수꾼 동굴 (절벽 아래)'),(180,1468,'하얀 절벽'),(330,1362,'2번 도로 →')])
plan('/tmp/p3/route2.png','/tmp/p3/route2_plan_v1.png',340,1225,4,[(488,1283,'바닷바람 풍차'),(420,1358,'갈대 못'),(520,1298,'풀숲 (길을 덮음)'),(575,1262,'풀숲'),(460,1334,'풀숲'),(380,1341,'풀숲'),(600,1240,'밀브리지 →'),(362,1372,'← 솔트클리프')])
import json
ints={}
for name,b in list(B.items())+list(M.items())+[('s_'+k,v) for k,v in SC.items()]+[('c_'+k,v) for k,v in CG.items()]+[('o_'+k,v) for k,v in OX.items()]+[('k_'+k,v) for k,v in BM.items()]+[('g_'+k,v) for k,v in GL.items()]:
    cells=[]
    for lx in range(1,b.w-1):
        for lz in range(1,b.d-1):
            x,z=b.p(lx,lz)
            if hasattr(b,'inside') and (lx,lz) not in b.inside: continue
            if E.get((x,b.g+1,z),'air')=='air': cells.append((x,b.g+1,z))
            if getattr(b,'two',False) and E.get((x,b.g+5,z),'air')=='air' and E.get((x,b.g+4,z),'air')!='air': cells.append((x,b.g+5,z))
    ints[name if name not in ints else name+'_m']=cells
json.dump({'interiors':ints,'trees':TREES,'shelter':route1.SHELTER,'buildings':{(n if (n not in B or b is B[n]) else 'm_'+n):dict(bbox=b.bbox(),door=b.p(b.cx,b.d-1),g=b.g) for n,b in list(B.items())+list(M.items())+[('s_'+k,v) for k,v in SC.items()]+[('c_'+k,v) for k,v in CG.items()]+[('o_'+k,v) for k,v in OX.items()]+[('k_'+k,v) for k,v in BM.items()]+[('g_'+k,v) for k,v in GL.items()]}},open('/tmp/p3/meta.json','w'))
print(len(E),len(BE),len(TREES))

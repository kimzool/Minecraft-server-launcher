"""아스트라시티 (cbv:aegea, 땅 y118, 서는 높이 y119): 8번 체육관(드래곤) = 광장 북쪽 '용 둥지 탑'(둥근 요새 탑 + 검붉은 원뿔 지붕).
용의 고원 요새: 짙은 돌(심층암·흑암) 벽 + 검붉은(붉은 네더 벽돌) 박공지붕, 마을을 두른 성벽과 네 모서리 망루,
광장 한가운데 날개를 편 용 석상. 서문 = 7번 도로(신탁의 계곡), 북문 = 8번 도로(천공의 전당 쪽, 아직 없음)."""
import math, numpy as np
from lib import *
import lib
import oliva as O
import route1 as R1
GY=118
WX0,WZ0,WX1,WZ1=688,312,852,454          # 성벽 바깥 줄
TX0,TZ0,TX1,TZ1=WX0+1,WZ0+1,WX1-1,WZ1-1
PC=(770,394)
cx,cz=PC
STREET=[('stone_bricks',3),('polished_andesite',2),('cracked_stone_bricks',1),('tuff_bricks',1)]
AVE=[('polished_blackstone_bricks',3),('stone_bricks',3),('polished_andesite',2),('deepslate_tiles',1)]
WALLM=[('deepslate_bricks',4),('polished_blackstone_bricks',3),('cracked_deepslate_bricks',1),('tuff_bricks',2)]
def street(pts,r=1.6,pal=STREET):
    def f(x,z):
        if OCC[z,x]==0: ground(x,z,pick(x,0,z,pal,83),2)
    return O.brush(pts,r,f)
# ================= 성벽 + 망루 + 문 =================
WGATE=(WX0,436); NGATE=(740,WZ0)
WALLTOP=GY+6
def gate_gap(x,z):
    return (x==WX0 and abs(z-WGATE[1])<=2) or (z==WZ0 and abs(x-NGATE[0])<=2)
WCELLS=[]
for x in range(WX0,WX1+1):
    for z in (WZ0,WZ1): WCELLS.append((x,z))
for z in range(WZ0+1,WZ1):
    for x in (WX0,WX1): WCELLS.append((x,z))
for (x,z) in WCELLS:
    if gate_gap(x,z):
        OCC[z,x]=2; continue
    assert OCC[z,x] in (0,2),('wall',x,z,OCC[z,x])
    OCC[z,x]=4; g=G(x,z)
    for y in range(g+1,WALLTOP+1): S(x,y,z,pick(x,y,z,WALLM,84))
    if (x+z)%2==0: S(x,WALLTOP+1,z,'polished_blackstone_brick_wall')
# 모서리 망루 (5x5, 꼭대기 톱니)
TOWERS=[(WX0,WZ0),(WX1,WZ0),(WX0,WZ1),(WX1,WZ1)]
for (tx,tz) in TOWERS:
    for x in range(tx-2,tx+3):
        for z in range(tz-2,tz+3):
            OCC[z,x]=4; g=G(x,z)
            for y in range(g+1,GY+10): S(x,y,z,'polished_blackstone_bricks' if (abs(x-tx)==2 and abs(z-tz)==2) else pick(x,y,z,WALLM,85))
            S(x,GY+10,z,'red_nether_bricks' if (abs(x-tx)<2 and abs(z-tz)<2) else ('polished_blackstone_brick_wall' if (x+z)%2==0 else 'red_nether_brick_slab[type=bottom,waterlogged=false]'))
    S(tx,GY+11,tz,'red_nether_brick_wall'); S(tx,GY+12,tz,'lightning_rod[facing=up,powered=false,waterlogged=false]')
# 문 (두 기둥 탑 + 붉은 들보)
def gate(x,z,axis):
    px,pz=(0,1) if axis=='x' else (1,0)
    for s in (-3,3):
        gx,gz_=x+px*s,z+pz*s
        OCC[gz_,gx]=4
        for y in range(G(gx,gz_)+1,GY+9): S(gx,y,gz_,'polished_blackstone_bricks' if y<GY+8 else 'chiseled_polished_blackstone')
        S(gx,GY+9,gz_,'red_nether_brick_wall')
    for s in range(-2,3):
        S(x+px*s,GY+6,z+pz*s,'red_nether_bricks'); S(x+px*s,GY+7,z+pz*s,'polished_blackstone_bricks')
        S(x+px*s,GY+8,z+pz*s,'red_nether_brick_slab[type=bottom,waterlogged=false]' if abs(s)<2 else 'polished_blackstone_brick_wall')
    S(x,GY+7,z,'chiseled_polished_blackstone')
gate(*WGATE,'x'); gate(*NGATE,'z')
# ================= 큰길 =================
GX,GZ,GR=770,346,9
street([(WGATE[0]-2,WGATE[1]),(736,436),(756,412),(cx-10,cz+10)],2.2,AVE)             # 서문 -> 광장
street([(NGATE[0],NGATE[1]+1),(740,366),(758,366)],2.2,AVE)                            # 북문 -> 체육관 앞 가로
street([(cx,cz-14),(GX,GZ+GR+5)],2.4,AVE)                                                # 광장 -> 체육관
street([(758,366),(782,366)],2.0,AVE)
street([(cx+14,cz),(806,394),(840,394)],2.0); street([(cx-14,cz),(700,394)],2.0)        # 동서 가로
street([(cx,cz+14),(cx,446)],1.8); street([(700,446),(844,446)],1.5)                    # 남쪽
street([(720,330),(720,446)],1.5); street([(820,330),(820,446)],1.5)                    # 남북 가로 둘
street([(700,330),(844,330)],1.5); street([(782,366),(840,366)],1.5); street([(700,366),(740,366)],1.5)
# ================= 광장: 비늘 무늬 + 용 석상 =================
for x in range(cx-15,cx+16):
    for z in range(cz-15,cz+16):
        dd=math.hypot(x-cx,z-cz)
        if dd<=14.4 and OCC[z,x] in (0,2):
            ring_=abs(dd-13.2)<0.6 or abs(dd-5.2)<0.5
            scale=((x//2+z//2)%2==0) and 6<dd<12.6
            b='red_nether_bricks' if ring_ else ('polished_blackstone_bricks' if scale else pick(x,0,z,[('stone_bricks',3),('polished_andesite',2),('deepslate_tiles',1)],86))
            ground(x,z,b,2)
for dx in range(-3,4):
    for dz in range(-3,4):
        OCC[cz+dz,cx+dx]=5
        S(cx+dx,GY+1,cz+dz,'polished_blackstone_bricks')
        if abs(dx)<=2 and abs(dz)<=2: S(cx+dx,GY+2,cz+dz,'chiseled_polished_blackstone' if (dx,dz)==(0,0) else 'polished_blackstone')
# 용 (남쪽을 보고 앉아 날개를 편 모습). 모든 블록은 면으로 이어져 있어요
DR=[]
def d(dx,dy,dz,b): S(cx+dx,GY+dy,cz+dz,b); DR.append((dx,dy,dz))
BK='polished_blackstone'; BB='polished_blackstone_bricks'; RN='red_nether_bricks'
for dx in (-1,0,1):
    for dz in (-1,0,1): d(dx,3,dz,BK)
for (dx,dz) in ((-1,0),(0,0),(1,0),(0,1),(-1,1),(1,1),(0,-1)): d(dx,4,dz,BK)
for (dx,dz) in ((-1,0),(0,0),(1,0),(0,1)): d(dx,5,dz,BK)
d(0,6,0,BK); d(0,6,1,BK); d(0,7,1,BK); d(0,7,2,BK); d(0,8,2,BB); d(0,8,3,BB); d(-1,8,2,BB); d(1,8,2,BB)
d(0,8,4,'polished_blackstone_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
d(-1,8,3,RN); d(1,8,3,RN)                                            # 눈
d(-1,9,2,'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]'); d(1,9,2,'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]')
for s in (-1,1):                                                     # 날개: 뼈대(흑암 벽) + 막(붉은 네더)
    for (a,y) in ((2,5),(3,5),(3,6),(4,6),(4,7),(5,7),(5,8)): d(s*a,y,0,BB if (a,y) in ((2,5),(3,6),(4,7),(5,8)) else RN)
    for (a,y) in ((3,4),(4,5),(5,6),(6,7)): d(s*a,y,0,RN)
    d(s*2,4,0,RN)
d(0,3,-2,BK); d(0,3,-3,BK); d(1,3,-3,'polished_blackstone_slab[type=bottom,waterlogged=false]')   # 꼬리
for dx,dy,dz in DR:
    pass
S(cx,GY+1,cz+5,'dark_oak_sign[rotation=0,waterlogged=false]'); BE[(cx,GY+1,cz+5)]=sign_be(['용의 석상','','고원을 지키는','옛 용의 모습']); OCC[cz+5,cx]=5
def bench(x,z,face):
    S(x,GY+1,z,f'dark_oak_stairs[facing={face},half=bottom,shape=straight,waterlogged=false]'); OCC[z,x]=5
for (x,z,f) in ((cx-9,cz-1,'west'),(cx-9,cz+1,'west'),(cx+9,cz-1,'east'),(cx+9,cz+1,'east'),(cx-2,cz+10,'south'),(cx+2,cz+10,'south')): bench(x,z,f)
STAMP=(cx-6,GY+1,cz+6); S(*STAMP,'lectern[facing=east,has_book=false,powered=false]'); OCC[cz+6,cx-6]=5
MERCHANT=(cx+7,GY+1,cz+6)
for x in range(cx+6,cx+10):
    for z in (cz+7,cz+8):
        OCC[z,x]=5; S(x,GY+3,z,'red_wool' if x%2 else 'black_wool')
for x,z in ((cx+6,cz+8),(cx+9,cz+8),(cx+6,cz+7),(cx+9,cz+7)): S(x,GY+1,z,'dark_oak_fence'); S(x,GY+2,z,'dark_oak_fence')
S(cx+7,GY+1,cz+8,'barrel[facing=up,open=false]'); S(cx+8,GY+1,cz+8,'dark_oak_planks')
# ================= 용 둥지 탑 (체육관) =================
def rr(x,z): return math.hypot(x-GX,z-GZ)
for x in range(GX-GR-4,GX+GR+5):
    for z in range(GZ-GR-4,GZ+GR+5):
        if rr(x,z)<=GR+3.5: assert OCC[z,x] in (0,2),('gym busy',x,z); OCC[z,x]=1
for x in range(GX-GR-3,GX+GR+4):
    for z in range(GZ-GR-3,GZ+GR+4):
        dd=rr(x,z)
        if dd<=GR+2.5: S(x,GY,z,'polished_blackstone_bricks' if dd>GR+1.5 else 'stone_bricks'); S(x,GY+1,z,'air')
        if GR+1.5<dd<=GR+2.5:
            a=math.atan2(z-GZ,x-GX); f=['east','south','west','north'][int(((a+math.pi/4)%(2*math.pi))//(math.pi/2))]
            S(x,GY+1,z,f'polished_blackstone_brick_stairs[facing={ {"east":"west","west":"east","south":"north","north":"south"}[f] },half=bottom,shape=straight,waterlogged=false]')
        elif dd<=GR+1.5: S(x,GY+1,z,'polished_blackstone_bricks' if dd>GR+0.5 else 'deepslate_tiles')
GF=GY+1
def ring(r0,r1,y0,y1,mat):
    for x in range(GX-r1-1,GX+r1+2):
        for z in range(GZ-r1-1,GZ+r1+2):
            dd=rr(x,z)
            if dd<=r1+0.4:
                for y in range(y0,y1+1):
                    S(x,y,z,(pick(x,y,z,mat,87) if isinstance(mat,list) else mat) if dd>r0-0.6 else 'air')
ring(GR-2,GR-1,GF+1,GF+9,WALLM)
for x in range(GX-GR,GX+GR+1):
    for z in range(GZ-GR,GZ+GR+1):
        dd=rr(x,z)
        if dd<=GR-0.6: S(x,GF+10,z,'deepslate_tiles')
        if GR-1.6<dd<=GR-0.6 and int(round(math.degrees(math.atan2(z-GZ,x-GX))))%24<12: S(x,GF+11,z,'polished_blackstone_brick_wall')
# 검붉은 원뿔 지붕 + 꼭대기 피뢰침
for i in range(0,9):
    y=GF+11+i; ro=GR-2.6-i*0.85
    if ro<0.4: break
    for x in range(GX-GR,GX+GR+1):
        for z in range(GZ-GR,GZ+GR+1):
            if rr(x,z)<=ro: S(x,y,z,'red_nether_bricks' if i%3 else 'nether_bricks')
    top=y
S(GX,top+1,GZ,'red_nether_brick_wall'); S(GX,top+2,GZ,'lightning_rod[facing=up,powered=false,waterlogged=false]')
# 좁은 창 (붉은 유리판)
for (dx,dz) in ((GR-1,0),(-(GR-1),0),(0,-(GR-1)),(GR-1,1),(-(GR-1),1),(1,-(GR-1)),(GR-1,-1),(-(GR-1),-1),(-1,-(GR-1))):
    if abs(dx)==GR-1 and abs(dz)==1 or abs(dz)==GR-1 and abs(dx)==1: continue
    for y in (GF+4,GF+5,GF+6): S(GX+dx,y,GZ+dz,'red_stained_glass_pane')
DZ=GZ+GR-1
for dx in (-1,0,1):
    for y in (GF+1,GF+2,GF+3): S(GX+dx,y,DZ,'air')
S(GX-1,GF+3,DZ,'polished_blackstone_brick_stairs[facing=east,half=top,shape=straight,waterlogged=false]'); S(GX+1,GF+3,DZ,'polished_blackstone_brick_stairs[facing=west,half=top,shape=straight,waterlogged=false]')
S(GX-1,GF+1,DZ,'polished_blackstone_bricks'); S(GX+1,GF+1,DZ,'polished_blackstone_bricks'); S(GX-1,GF+2,DZ,'polished_blackstone_bricks'); S(GX+1,GF+2,DZ,'polished_blackstone_bricks')
S(GX,GF+1,DZ-1,'air'); S(GX,GF+2,DZ-1,'air')
S(GX,GF+1,DZ,'dark_oak_door[facing=north,half=lower,hinge=left,open=false,powered=false]'); S(GX,GF+2,DZ,'dark_oak_door[facing=north,half=upper,hinge=left,open=false,powered=false]')
S(GX,GF+4,DZ+1,'dark_oak_wall_sign[facing=south,waterlogged=false]'); BE[(GX,GF+4,DZ+1)]=sign_be(['아스트라 체육관','','드래곤 타입','관장: 카드모스'])
for x in range(GX-GR+2,GX+GR-1):
    for z in range(GZ-GR+2,GZ+GR-1):
        if rr(x,z)<=GR-2.6:
            S(x,GF,z,'red_nether_bricks' if (abs(x-GX)+abs(z-GZ))%5==0 else 'deepslate_tiles')
            if (x-GX)%3==0 and (z-GZ)%3==0: S(x,GF+3,z,'light[level=15,waterlogged=false]')
for a_ in (-5,5):
    for b_ in (-2,2): S(GX+a_,GF+3,GZ+b_,'light[level=15,waterlogged=false]'); S(GX+b_,GF+3,GZ+a_,'light[level=15,waterlogged=false]')
for (dx,dz) in ((-4,-3),(4,-3),(-4,3),(4,3)):
    S(GX+dx,GF+1,GZ+dz,'decorated_pot[cracked=false,facing=south,waterlogged=false]'); BE[(GX+dx,GF+1,GZ+dz)]={'id':('str','minecraft:decorated_pot')}
S(GX,GF+1,GZ-4,'lectern[facing=south,has_book=false,powered=false]')
S(GX,GF+9,GZ,'lantern[hanging=true,waterlogged=false]')
GYM_DOOR=(GX,DZ); GYM_FRONT=(GX,DZ+1); GYM_G=GF
for sx in (-6,6):
    x,z=GX+sx,GZ+GR+5
    OCC[z,x]=5; S(x,GY+1,z,'polished_blackstone_bricks'); S(x,GY+2,z,'polished_blackstone_brick_wall'); S(x,GY+3,z,'polished_blackstone_brick_wall'); S(x,GY+4,z,'lantern[hanging=false,waterlogged=false]')
GCHK=[(x,GF+1,z) for x in range(GX-GR+2,GX+GR-1) for z in range(GZ-GR+2,GZ+GR-1) if rr(x,z)<=GR-2.6 and E.get((x,GF+1,z),'air')=='air']
# ================= 건물 =================
def near_street(x0,z0,x1,z1):
    for d_ in range(4,9):
        for x in range(x0-d_,x1+d_+1):
            for z in (z0-d_,z1+d_):
                if OCC[z,x]==2: return ('n' if z<z0 else 's')
        for z in range(z0-d_,z1+d_+1):
            for x in (x0-d_,x1+d_):
                if OCC[z,x]==2: return ('w' if x<x0 else 'e')
    return None
BUILT=[]
def tryh(name,ox,oz,k,w,d,**kw):
    try: house(name,ox,oz,k,w,d,**kw); BUILT.append(name); return True
    except AssertionError as e: return False
def place_key(name,w,d,tx,tz,**kw):
    cand=sorted(((ox,oz) for ox in range(tx-30,tx+31) for oz in range(tz-30,tz+31)),key=lambda p:(p[0]-tx)**2+(p[1]-tz)**2)
    for ox,oz in cand:
        for k,(fw,fd) in ((0,(w,d)),(1,(d,w))):
            x0,z0,x1,z1=ox,oz,ox+fw-1,oz+fd-1
            if x0<TX0+4 or z0<TZ0+4 or x1>TX1-4 or z1>TZ1-4: continue
            if OCC[z0-3:z1+4,x0-3:x1+4].any(): continue
            side=near_street(x0,z0,x1,z1)
            if side is None: continue
            kk={'s':0,'n':2,'w':1,'e':3}[side]
            if (kk in (0,2))!=(k==0): continue
            if tryh(name,ox,oz,kk,w,d,**kw): return True
    raise AssertionError(('no place',name))
place_key('ascenter',15,11,cx+24,cz-10,hw=4,col='blue',door3=True)
place_key('asmart',11,9,cx-24,cz-10,hw=4,col='blue',door3=True)
place_key('asinn',13,9,cx-22,cz+22,hw=4,col='brown',door3=True)
place_key('asstable',15,9,cx+24,cz+22,hw=4,col='brown',door3=True)
place_key('astutor',11,9,cx+40,cz-36,col='ochre')
HN=0
for oz in range(TZ0+4,TZ1-8,3):
    for ox in range(TX0+4,TX1-8,3):
        if HN>=40: break
        for k,(fw,fd) in ((0,(9,7)),(1,(7,9))):
            x0,z0,x1,z1=ox,oz,ox+fw-1,oz+fd-1
            if x1>TX1-4 or z1>TZ1-4: continue
            if OCC[max(0,z0-3):z1+4,max(0,x0-3):x1+4].any(): continue
            side=near_street(x0,z0,x1,z1)
            if side is None: continue
            kk={'s':0,'n':2,'w':1,'e':3}[side]
            if (kk in (0,2))!=(k==0): continue
            if tryh(f'ash{HN}',ox,oz,kk,9,7,hw=4,col=['brown','ochre','blue'][HN%3]): HN+=1; break
print('astra houses',HN)
# ================= 건물 안 =================
b=B['ascenter']
for lx in range(4,11): put(b,lx,4,'polished_blackstone_bricks' if lx in (4,10) else 'red_concrete')
put(b,4,4,'potted_red_tulip',dy=2); put(b,10,4,'potted_red_tulip',dy=2)
b.S(7,b.g,2,'red_concrete'); b.used.add((7,2)); b.used|={(12,1)}
for lx in (2,3): put(b,lx,8,'red_carpet')
put(b,1,7,'dark_oak_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]'); put(b,1,8,'dark_oak_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]')
put(b,13,7,'dark_oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'); put(b,13,8,'dark_oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]')
put(b,1,1,'bookshelf'); put(b,2,1,'bookshelf'); put(b,13,1,'barrel[facing=up,open=false]')
lights(b,visible=[(7,6)])
wsign(b,b.cx-3,b.d,'south',['포켓몬센터','','아스트라','어서 오세요'])
CENTER_HEAL=b.p(7,2); CENTER_PC=b.p(12,1)
b=B['asmart']
for lx in range(1,10):
    if lx==5: continue
    put(b,lx,1,'barrel[facing=south,open=false]' if lx%2 else 'bookshelf'); put(b,lx,1,'red_wool' if lx%2 else 'bookshelf',dy=2)
for lx in (2,3,4): put(b,lx,4,'polished_blackstone_bricks')
lights(b,visible=[(5,3)])
wsign(b,b.cx-3,b.d,'south',['프렌들리숍','','아스트라점'])
b=B['asinn']
for lx in (1,4,8,11): bed(b,lx,2,'red' if lx<6 else 'black','north')
for lx in (2,3,4,5): put(b,lx,6,'dark_oak_planks')
table(b,9,6,'dark_oak','red_carpet'); chair(b,8,6,'west','dark_oak'); chair(b,10,6,'east','dark_oak')
lights(b,visible=[(6,4)])
wsign(b,b.cx-3,b.d,'south',['용꼬리 여관','','고원 손님 환영'])
b=B['asstable']
for lx in (1,2,12,13):
    for lz in (1,2): put(b,lx,lz,'hay_block')
for lx in range(5,10): put(b,lx,1,'hay_block')
put(b,7,2,'hay_block'); put(b,6,2,'hay_block'); put(b,8,2,'hay_block')
put(b,1,6,'barrel[facing=up,open=false]'); put(b,13,6,'cauldron')
lights(b,visible=[(7,4)])
wsign(b,b.cx-3,b.d,'south',['용 사육장','','어린 용을','돌보는 곳'])
b=B['astutor']
put(b,1,1,'bookshelf'); put(b,2,1,'bookshelf'); put(b,4,1,'smithing_table'); put(b,5,1,'barrel[facing=up,open=false]')
bed(b,9,4,'red','north'); table(b,4,5,'dark_oak','red_carpet'); chair(b,3,5,'west','dark_oak')
lights(b,visible=[(5,3)])
KIND=['keeper','smith','baker','kids']
HOUSES=[n for n in BUILT if n.startswith('ash')]
for i,n in enumerate(HOUSES):
    b=B[n]; kd=KIND[i%4]
    if kd=='keeper':
        bed(b,1,2,'red','north'); put(b,3,1,'hay_block'); put(b,4,1,'barrel[facing=up,open=false]'); table(b,4,4,'dark_oak','red_carpet'); chair(b,3,4,'west','dark_oak')
    elif kd=='smith':
        bed(b,1,2,'black','north'); put(b,3,1,'blast_furnace[facing=south,lit=false]'); put(b,4,1,'anvil[facing=east]'); table(b,4,4,'dark_oak','gray_carpet'); chair(b,3,4,'west','dark_oak')
    elif kd=='baker':
        bed(b,1,2,'yellow','north'); put(b,3,1,'smoker[facing=south,lit=true]'); put(b,4,1,'barrel[facing=up,open=false]'); table(b,4,4,'oak','white_carpet'); chair(b,3,4,'west','oak')
    else:
        bed(b,1,2,'red','north'); bed(b,3,2,'orange','north'); put(b,5,1,'bookshelf'); table(b,4,4,'dark_oak','orange_carpet'); chair(b,3,4,'west','dark_oak')
    lights(b,visible=[(4,3)])
for nm_ in BUILT:
    bb=B[nm_]; px,pz=bb.p(bb.cx,bb.d+1)
    best=None
    for dx in range(-14,15):
        for dz in range(-14,15):
            x,z=px+dx,pz+dz
            if OCC[z,x]==2 and abs(dx)+abs(dz)>1:
                d_=abs(dx)+abs(dz)
                if best is None or d_<best[0]: best=(d_,x,z)
    if best: street([(px,pz),(best[1],best[2])],1.1)
    else: print('no road for',nm_)
# ================= 가로등 (흑암 기둥 + 등) =================
LAMPS=[]
def lamp(x,z):
    g=G(x,z); OCC[z,x]=5; S(x,g+1,z,'polished_blackstone_wall'); S(x,g+2,z,'dark_oak_fence'); S(x,g+3,z,'lantern[hanging=false,waterlogged=false]')
for z in range(TZ0,TZ1+1,2):
    for x in range(TX0,TX1+1,2):
        if OCC[z,x]!=0 or G(x,z)!=GY: continue
        if not any(OCC[z+dz,x+dx]==2 for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))): continue
        if any(abs(x-a)+abs(z-b)<16 for a,b in LAMPS): continue
        if any(OCC[z+dz,x+dx] in (1,4,5) for dx in (-2,-1,0,1,2) for dz in (-2,-1,0,1,2)): continue
        lamp(x,z); LAMPS.append((x,z))
print('astra lamps',len(LAMPS))
O.sign(696,442,4,['아스트라시티','','용이 깃든','고원의 요새']) if O.free(696,442) else print('town sign skip')
# ================= 나무·덤불 =================
rng=np.random.default_rng(88); nt=0; no=0
for t in range(8000):
    x=int(rng.integers(TX0+3,TX1-3)); z=int(rng.integers(TZ0+3,TZ1-3))
    if not O.free(x,z) or G(x,z)!=GY: continue
    if not O.clear_r(x,z,3) or not O.clear_r(x,z,6,(6,)): continue
    if nt<16: cypress(x,z,seed=81); nt+=1
    elif no<8 and O.clear_r(x,z,4): olive(x,z,seed=81); no+=1
    if nt>=16 and no>=8: break
nb=0
for t in range(8000):
    x=int(rng.integers(TX0,TX1)); z=int(rng.integers(TZ0,TZ1))
    if not O.free(x,z) or not R1.TOPG[z,x] or not O.clear_r(x,z,1,(1,2,4,5,6)): continue
    g=G(x,z); OCC[z,x]=5; S(x,g+1,z,'azalea_leaves[distance=7,persistent=true,waterlogged=false]' if h01(x,z,'as')<0.7 else 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]'); nb+=1
    if nb>=24: break
print('astra cypress',nt,'olive',no,'bushes',nb)
for x in range(TX0,TX1+1):
    for z in range(TZ0,TZ1+1):
        if OCC[z,x]!=0 or (x,G(x,z),z) in E and nm(E[(x,G(x,z),z)])!='grass_block' or (x,G(x,z)+1,z) in E or not R1.TOPG[z,x]: continue
        r=h01(x,z,'asveg'); g=G(x,z)
        if r<0.10: S(x,g+1,z,'short_grass')
        elif r<0.105: S(x,g+1,z,'poppy')
        elif r<0.109: S(x,g+1,z,'cornflower')

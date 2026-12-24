"""7번 도로 · 신탁의 계곡: 델포스시티 북동문(414,596) -> 고원에서 동북쪽 계곡으로 내려감 -> 계곡 바닥(520,505) -> 동쪽 능선 아래 -> 아스트라 고원(686,436)까지 오르막.
108 고원 -> 90 계곡 -> 118 고원. 돌판 길 + 흰 경계석.
볼거리: 무너진 신탁소(쓰러진 원형 열주), 시빌의 바위(예언자가 앉던 바위), 고요한 못(별을 비추는 못), 용의 화석(아스트라를 가리키는 뼈), 길가 석주."""
import math, numpy as np
from lib import *
import lib
import oliva as O
import route1 as R1
GROUND_TOP='grass_block[snowy=false]'
def setH(x,z,h,top=GROUND_TOP,fill='dirt'):
    old=G(x,z)
    if h<old:
        for y in range(h+1,old+2): S(x,y,z,'air')
    else:
        for y in range(old,h): S(x,y,z,fill)
        if (x,h+1,z) not in E: S(x,h+1,z,'air')
    S(x,h,z,top); lib.Hm[z,x]=h
PATH=[(414,596),(432,595),(450,592),(466,586),(480,576),(492,563),(502,549),(510,534),(516,519),(520,505),(526,491),(536,478),(550,468),
      (566,461),(584,457),(602,455),(620,453),(636,450),(650,446),(662,442),(674,438),(686,436)]
def dense(pts):
    out=[]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        k=max(1,int(math.hypot(c-a,d-b)))
        for i in range(k): out.append((a+(c-a)*i/k,b+(d-b)*i/k))
    return out+[pts[-1]]
DP=dense(PATH); NDP=len(DP)
BX0,BX1,BZ0,BZ1=400,712,412,616
_X,_Z=np.meshgrid(np.arange(BX0,BX1),np.arange(BZ0,BZ1))
PD=np.full(_X.shape,1e9); PI=np.zeros(_X.shape,int)
for i,(px,pz) in enumerate(DP):
    d=np.hypot(_X-px,_Z-pz); m=d<PD; PD[m]=d[m]; PI[m]=i
def pdist(x,z):
    if BX0<=x<BX1 and BZ0<=z<BZ1: return PD[z-BZ0,x-BX0]
    return 1e9
def pidx(x,z): return PI[z-BZ0,x-BX0]
# ---- 길 높이: 길을 따라 고르게, 양 끝은 땅 높이에 맞추기 (한 칸에 1 이하)
raw=np.array([G(int(round(x)),int(round(z))) for x,z in DP],float)
k=9; sm=np.convolve(np.pad(raw,k,mode='edge'),np.ones(2*k+1)/(2*k+1),mode='same')[k:-k]
PROF=[int(round(v)) for v in sm]
PROF[0]=G(414,596); PROF[-1]=G(686,436)
for it in range(3):
    for i in range(1,NDP): PROF[i]=max(PROF[i-1]-1,min(PROF[i-1]+1,PROF[i]))
    for i in range(NDP-2,-1,-1): PROF[i]=max(PROF[i+1]-1,min(PROF[i+1]+1,PROF[i]))
assert PROF[0]==G(414,596) and PROF[-1]==G(686,436),(PROF[0],PROF[-1])
RW=2.2
road=[(x,z) for x in range(BX0,BX1) for z in range(BZ0,BZ1) if PD[z-BZ0,x-BX0]<=RW+0.8 and OCC[z,x]==0]
RH={}
for x,z in road: RH[(x,z)]=PROF[pidx(x,z)]
for (x,z),h in RH.items():
    if G(x,z)!=h: setH(x,z,h)
NB=9
for d in range(1,NB+1):
    for x in range(BX0+1,BX1-1):
        for z in range(BZ0+1,BZ1-1):
            dd=PD[z-BZ0,x-BX0]
            if not (RW+0.8+d-1<dd<=RW+0.8+d) or OCC[z,x]!=0 or lib.BK.wl[z,x]: continue
            h=PROF[pidx(x,z)]; nat=G(x,z); want=max(h-d,min(h+d,nat))
            if want!=nat: setH(x,z,want)
PAVE=[('polished_andesite',3),('stone_bricks',3),('calcite',2),('smooth_stone',1),('cracked_stone_bricks',1)]
for (x,z) in road:
    dd=PD[z-BZ0,x-BX0]
    ground(x,z,'polished_diorite' if dd>RW else pick(x,0,z,PAVE,71),2)
OPP={'north':'south','south':'north','east':'west','west':'east'}
nst=0
for (x,z),h in RH.items():
    if OCC[z,x]!=2 or PD[z-BZ0,x-BX0]>RW: continue
    i=pidx(x,z); a=DP[max(0,i-3)]; b=DP[min(NDP-1,i+3)]; tx,tz=b[0]-a[0],b[1]-a[1]
    order=(['east','west','south','north'] if abs(tx)>=abs(tz) else ['south','north','east','west'])
    for dn in order:
        dx,dz=DIRS[dn]; n=(x+dx,z+dz)
        if n in RH and RH[n]==h-1 and G(*n)==h-1 and PD[n[1]-BZ0,n[0]-BX0]<=RW+0.8:
            S(x,h,z,f'stone_brick_stairs[facing={OPP[dn]},half=bottom,shape=straight,waterlogged=false]'); nst+=1; break
# ================= 도구 =================
def padlevel(x0,z0,x1,z1,h=None,occ=5,ring=4,top=GROUND_TOP):
    cells=[(x,z) for x in range(x0,x1+1) for z in range(z0,z1+1)]
    assert all(OCC[z,x]==0 for x,z in cells),('pad busy',x0,z0,np.unique([OCC[z,x] for x,z in cells]))
    if h is None: h=int(round(np.median([G(x,z) for x,z in cells])))
    for x,z in cells:
        if G(x,z)!=h: setH(x,z,h,top=top)
        OCC[z,x]=occ
    for d in range(1,ring+1):
        for x in range(x0-d,x1+d+1):
            for z in range(z0-d,z1+d+1):
                if max(x0-x,x-x1,z0-z,z-z1)!=d or OCC[z,x]!=0: continue
                nat=G(x,z); want=max(h-d,min(h+d,nat))
                if want!=nat: setH(x,z,want)
    return h
def path(pts,r):
    def f(x,z):
        if OCC[z,x]==0: mixground(x,z,[('dirt_path',5),('coarse_dirt',2),('gravel',1)],2)
    return O.brush(pts,r,f)
def near_path(x,z):
    i=min(range(NDP),key=lambda j:(DP[j][0]-x)**2+(DP[j][1]-z)**2); return int(round(DP[i][0])),int(round(DP[i][1]))
CHK=[]
# ================= 무너진 신탁소 (원형 기단 + 쓰러진 열주) =================
TX,TZ,TR=496,486,6
tg=padlevel(TX-TR-1,TZ-TR-1,TX+TR+1,TZ+TR+1,ring=5)
for x in range(TX-TR-1,TX+TR+2):
    for z in range(TZ-TR-1,TZ+TR+2):
        d=math.hypot(x-TX,z-TZ)
        if d<=TR+0.5:
            S(x,tg,z,'chiseled_stone_bricks' if d<1 else ('mossy_stone_bricks' if h01(x,z,'tm')<0.3 else ('cracked_stone_bricks' if h01(x,z,'tc')<0.3 else 'stone_bricks')))
            S(x,tg+1,z,'stone_brick_slab[type=bottom,waterlogged=false]' if (d>TR-0.5 and h01(x,z,'ts')<0.6) else 'air')
        elif d<=TR+1.5: ground(x,z,pick(x,0,z,[('coarse_dirt',2),('gravel',1),('moss_block',1)],72))
NCOL=10; TCOLS=[]
for i in range(NCOL):
    a=2*math.pi*i/NCOL+0.3; x=int(round(TX+(TR-1)*math.cos(a))); z=int(round(TZ+(TR-1)*math.sin(a)))
    hgt=[5,1,3,0,4,2,5,1,0,3][i]          # 서 있는 기둥 높이 (0 = 받침돌만)
    S(x,tg+1,z,'chiseled_quartz_block' if hgt==0 else 'quartz_pillar[axis=y]')
    for y in range(tg+2,tg+1+hgt): S(x,y,z,'quartz_pillar[axis=y]')
    if hgt==5: S(x,tg+6,z,'chiseled_quartz_block')
    TCOLS.append((x,z,hgt))
# 쓰러진 기둥 둘 (땅에 누운 기둥, 기단 밖 풀밭)
for (x0,z0,ax,L) in ((TX+TR+3,TZ-3,'z',4),(TX-TR-4,TZ+2,'x',4)):
    for i in range(L):
        x,z=(x0,z0+i) if ax=='z' else (x0-i,z0)
        if OCC[z,x]!=0 and OCC[z,x]!=5: continue
        g=G(x,z); S(x,g+1,z,f'quartz_pillar[axis={ax}]'); OCC[z,x]=5
# 가운데 세발솥 자리 (돌 받침 + 가마솥, 빈 솥)
S(TX,tg+1,TZ,'polished_andesite'); S(TX,tg+2,TZ,'cauldron')
TEMPLE7=(TX,tg,TZ)
px,pz=near_path(TX+TR+2,TZ+3)
path([(TX+TR+2,TZ+3),(px,pz)],0.9)
O.sign(TX+3,TZ+TR+3,0,['무너진 신탁소','','옛날 첫 신탁이','내려지던 곳']) if O.free(TX+3,TZ+TR+3) else print('tholos sign skip')
# ================= 시빌의 바위 (바위 언덕 + 돌 의자) =================
SX,SZ=470,512
sgh=padlevel(SX-3,SZ-3,SX+3,SZ+3,ring=4)
ROCK=[('tuff',3),('andesite',3),('stone',2),('cobblestone',1)]
for x in range(SX-3,SX+4):
    for z in range(SZ-3,SZ+4):
        d=math.hypot(x-SX,(z-SZ)*1.2)
        hh=3 if d<1.6 else 2 if d<2.6 else 1 if d<3.6 else 0
        if z>=SZ+2 and abs(x-SX)<=1: hh=min(hh,1)       # 앞(남쪽) 계단 자리
        for y in range(sgh+1,sgh+1+hh): S(x,y,z,pick(x,y,z,ROCK,73))
S(SX,sgh+1,SZ+2,'stone_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
S(SX,sgh+2,SZ+1,'stone_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
S(SX,sgh+3,SZ,'polished_andesite_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')   # 예언자 자리 (바위 꼭대기 의자)
S(SX-1,sgh+4,SZ-1,'amethyst_cluster[facing=up,waterlogged=false]') if (SX-1,sgh+3,SZ-1) in E and nm(E[(SX-1,sgh+3,SZ-1)])!='air' else None
SIBYL=(SX,sgh+3,SZ)
O.sign(SX+4,SZ+5,0,['시빌의 바위','','예언자가 앉아','신탁을 읊던 바위']) if O.free(SX+4,SZ+5) else print('sibyl sign skip')
px,pz=near_path(SX+2,SZ+5)
path([(SX,SZ+5),(SX+12,SZ+12),(px,pz)],0.9)
# ================= 고요한 못 (고인 물, 둘레 돌) =================
FX,FZ=545,520
fg=padlevel(FX-5,FZ-4,FX+5,FZ+4,ring=4)
POND=[]
for x in range(FX-5,FX+6):
    for z in range(FZ-4,FZ+5):
        e=((x-FX)/4.6)**2+((z-FZ)/3.6)**2
        if e<=0.62:
            S(x,fg-2,z,'clay'); S(x,fg-1,z,'water'); S(x,fg,z,'water'); S(x,fg+1,z,'air'); POND.append((x,z))
        elif e<=1.15: ground(x,z,pick(x,0,z,[('mossy_cobblestone',2),('stone',2),('gravel',1)],74))
for x,z in POND:
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        n=(x+dx,z+dz)
        if n not in POND: assert nm(E.get((n[0],fg,n[1]),'x'))!='air'
for x,z in POND:
    if h01(x,z,'lp')<0.12 and (x+z)%2==0: S(x,fg+1,z,'lily_pad')
O.sign(FX,FZ+6,0,['고요한 못','','밤이면 별이','물에 비쳐요']) if O.free(FX,FZ+6) else print('pond sign skip')
px,pz=near_path(FX-6,FZ)
path([(FX-6,FZ),(px,pz)],0.9)
# ================= 용의 화석 (반쯤 묻힌 큰 뼈, 머리는 동쪽 = 아스트라 쪽) =================
DX,DZ=598,474
dg=padlevel(DX-10,DZ-4,DX+10,DZ+4,ring=4)
BONE=[]
for i in range(-9,10):
    x=DX+i; S(x,dg,DZ,'bone_block[axis=x]'); BONE.append((x,dg,DZ))          # 등뼈 (땅과 같은 높이로 묻힘)
for i in range(-6,5,2):                                                       # 갈비뼈: 양쪽으로 휘어 올라감
    x=DX+i; rh=2 if abs(i)<5 else 1
    for s in (-1,1):
        S(x,dg,DZ+s,'bone_block[axis=z]'); BONE.append((x,dg,DZ+s))
        S(x,dg,DZ+2*s,'bone_block[axis=z]'); BONE.append((x,dg,DZ+2*s))
        for y in range(dg+1,dg+1+rh): S(x,y,DZ+2*s,'bone_block[axis=y]'); BONE.append((x,y,DZ+2*s))
for (dx,dz) in ((10,0),(11,0),(10,1),(10,-1),(12,0)): S(DX+dx,dg,DZ+dz,'bone_block[axis=x]')
S(DX+10,dg+1,DZ,'bone_block[axis=y]'); S(DX+11,dg+1,DZ,'bone_block[axis=x]')
for x in range(DX+10,DX+13):
    for z in range(DZ-1,DZ+2): OCC[z,x]=5
FOSSIL=(DX,dg,DZ)
O.sign(DX-2,DZ+6,0,['용의 화석','','머리가 동쪽 고원을','바라보고 있어요']) if O.free(DX-2,DZ+6) else print('fossil sign skip')
px,pz=near_path(DX,DZ-6)
path([(DX,DZ-6),(px,pz)],0.9)
# ================= 길가 석주 =================
NST=0
for j,i in enumerate(range(16,NDP-10,16)):
    px,pz=DP[i]; a=DP[max(0,i-2)]; b=DP[min(NDP-1,i+2)]; tx,tz=b[0]-a[0],b[1]-a[1]; L=math.hypot(tx,tz); nx,nz=-tz/L,tx/L
    s=1 if j%2==0 else -1
    x,z=int(round(px+nx*4.2*s)),int(round(pz+nz*4.2*s))
    if not O.free(x,z) or not O.clear_r(x,z,1,(1,5,6)): continue
    hs=lib.Hm[z-1:z+2,x-1:x+2]
    if hs.max()-hs.min()>1: continue
    g=G(x,z); OCC[z,x]=5; r=h01(x,z,'stele7')
    ground(x,z,'polished_andesite')
    if r<0.45: S(x,g+1,z,'polished_diorite'); S(x,g+2,z,'quartz_pillar[axis=y]'); S(x,g+3,z,'chiseled_quartz_block')
    elif r<0.7: S(x,g+1,z,'polished_diorite'); S(x,g+2,z,'quartz_slab[type=bottom,waterlogged=false]')
    else: S(x,g+1,z,'polished_diorite_slab[type=top,waterlogged=false]'); S(x,g+2,z,'decorated_pot[facing=south,cracked=true,waterlogged=false]'); BE[(x,g+2,z)]={'id':('str','minecraft:decorated_pot')}
    NST+=1
# ================= 표지판 =================
R1.rsign(422,590,6,['7번 도로','신탁의 계곡','','→ 아스트라시티'])
R1.rsign(678,431,4,['7번 도로','신탁의 계곡','','↙ 델포스시티'])
# ================= 풀숲 =================
GRASS=[(450,580,6,4,'c1',False),(512,560,6,5,'c2',False),(482,532,7,5,'c3',False),(560,500,7,5,'c4',False),(575,445,6,4,'c5',False),(630,470,7,4,'c6',False)]
for cx,cz,rx,rz,sd,ov in GRASS: print('grass',sd,R1.grass_patch(cx,cz,rx,rz,sd,ov))
# ================= 나무 =================
rng=np.random.default_rng(77); nc=0
for (x,z) in [(TX-TR-3,TZ-TR-2),(TX+TR+3,TZ-TR-2),(SX-6,SZ-4),(SX+6,SZ-4),(FX-8,FZ-5),(FX+8,FZ-5)]:
    if O.free(x,z) and O.clear_r(x,z,1,(1,2,4,5,6)):
        hs=lib.Hm[z-1:z+2,x-1:x+2]
        if hs.max()-hs.min()<=1: cypress(x,z,seed=72); nc+=1
n=0
for t in range(40000):
    x=int(rng.integers(420,690)); z=int(rng.integers(420,610))
    if not O.free(x,z) or not R1.TOPG[z,x]: continue
    hs=lib.Hm[z-2:z+3,x-2:x+3]
    if hs.max()-hs.min()>1: continue
    dd=pdist(x,z)
    if dd<8 or dd>40: continue
    if not O.clear_r(x,z,4,(1,2,4,5,7)) or not O.clear_r(x,z,5,(6,)): continue
    olive(x,z,seed=77) if h01(x,z,'tk')<0.7 else cypress(x,z,seed=78); n+=1
    if n>=36: break
nb=0
for t in range(30000):
    x=int(rng.integers(420,690)); z=int(rng.integers(420,610))
    dd=pdist(x,z)
    if dd<4.5 or dd>8 or not O.free(x,z) or not R1.TOPG[z,x]: continue
    if not O.clear_r(x,z,1,(2,5,6)): continue
    g=G(x,z); OCC[z,x]=5
    S(x,g+1,z,'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]' if h01(x,z,'b7')<0.5 else 'azalea_leaves[distance=7,persistent=true,waterlogged=false]')
    nb+=1
    if nb>=24: break
print('route7 trees cypress',nc,'other',n,'bushes',nb,'steles',NST,'stairs',nst)
# ================= 들꽃 =================
for x in range(BX0+5,BX1-5):
    for z in range(BZ0+5,BZ1-5):
        if OCC[z,x]!=0 or (x,G(x,z),z) in E and nm(E[(x,G(x,z),z)])!='grass_block' or (x,G(x,z)+1,z) in E or not R1.TOPG[z,x]: continue
        if pdist(x,z)>40: continue
        r=h01(x,z,'r7veg'); g=G(x,z)
        if r<0.09: S(x,g+1,z,'short_grass')
        elif r<0.096: S(x,g+1,z,'allium')
        elif r<0.101: S(x,g+1,z,'oxeye_daisy')
        elif r<0.104: S(x,g+1,z,'azure_bluet')
print('tholos g',tg,'sibyl g',sgh,'pond g',fg,'fossil g',dg,'prof',PROF[0],min(PROF),PROF[-1],'len',NDP)

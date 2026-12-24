import sys,pickle,json,numpy as np
sys.path.insert(0,'/tmp/ae'); sys.path.insert(0,'/tmp/ae/p2')
from scipy import ndimage as ndi
import importlib.util
spec=importlib.util.spec_from_file_location('bk','/tmp/ae/bake.py'); bk=importlib.util.module_from_spec(spec); sys.argv=['bake.py']; spec.loader.exec_module(bk)
E,BE,TREES,BB=pickle.load(open('/tmp/ae/p28/edits.pkl','rb'))
for (x,y,z),b in E.items(): bk.sid(b if ':' in b else 'minecraft:'+b)
VV={(rx,rz):np.load(f'/tmp/ae/p28/vol_{rx}_{rz}.npy',mmap_mode='r') for rx in (0,1) for rz in (0,1)}
X0,X1,Z0,Z1,Y0,Y1=670,870,296,470,100,160
sub=np.zeros((Y1-Y0,Z1-Z0,X1-X0),np.int32)
for (rx,rz),v in VV.items():
    ax0,ax1=max(X0,rx*512),min(X1,rx*512+512); az0,az1=max(Z0,rz*512),min(Z1,rz*512+512)
    if ax0<ax1 and az0<az1: sub[:,az0-Z0:az1-Z0,ax0-X0:ax1-X0]=v[Y0-bk.YMIN:Y1-bk.YMIN,az0-rz*512:az1-rz*512,ax0-rx*512:ax1-rx*512]
class _V:
    def __getitem__(s,k):
        y,z,x=k; z+=1024; key=(x//512,z//512)
        if key not in VV: VV[key]=np.load(f'/tmp/ae/vol_{key[0]}_{key[1]}.npy',mmap_mode='r')
        return VV[key][y,z%512,x%512]
V=_V()
name=[s.split('[')[0].split(':')[1] for s in bk.ST]
A=lambda f: np.array([f(n) for n in name])
AIR=A(lambda n:n in('air','light','cave_air'))
PLANT=A(lambda n:n in('short_grass','fern','poppy','oxeye_daisy','dandelion','cornflower','azure_bluet','dead_bush','tall_grass','large_fern','pink_petals','wheat','carrots','potatoes','beetroots','melon_stem','snow'))
WATER=A(lambda n:n=='water')
solid=~AIR[sub]&~PLANT[sub]&~WATER[sub]
lab,n=ndi.label(solid)
g=set(np.unique(lab[0]))
fl=[i for i in range(1,n+1) if i not in g]
fl=[i for i in fl if not all(name[v]=='lily_pad' for v in sub[lab==i])]
print('뜬 덩어리',len(fl))
for i in fl[:10]:
    ys,zs,xs=np.nonzero(lab==i); print('  ',X0+xs[0],Y0+ys[0],Z0+zs[0],name[sub[ys[0],zs[0],xs[0]]],len(ys))
below=np.zeros_like(solid); below[1:]=solid[:-1]
# 풀꽃: 아래가 흙 계열이어야
SOIL=A(lambda n:n in('grass_block','dirt','coarse_dirt','podzol','farmland','rooted_dirt','moss_block','mud','packed_mud'))
b2=np.zeros(sub.shape,bool); b2[1:]=SOIL[sub[:-1]]
# 키 큰 풀 윗부분은 아래가 같은 풀
up=PLANT[sub]&~b2
ys,zs,xs=np.nonzero(up)
bad=[(X0+x,Y0+y,Z0+z,name[sub[y,z,x]]) for y,z,x in zip(ys,zs,xs) if not (name[sub[y,z,x]] in ('tall_grass','large_fern') and name[sub[y-1,z,x]]==name[sub[y,z,x]])]
print('받침 없는 풀꽃',len(bad),bad[:8])
# 받침이 필요한 소품 (아래가 고체)
NEED=lambda n: n in('lantern','lectern','barrel','cake','candle','decorated_pot','composter','cauldron','water_cauldron','grindstone','bell','brewing_stand') or n.startswith('potted_') or n.endswith('_bed') or n.endswith('_door') or n.endswith('_sign') and not n.endswith('wall_sign') or n.endswith('_pressure_plate')
cnt=0; ex=[]
for (x,y,z),b in [(k,v) for k,v in E.items() if X0<=k[0]<X1 and Z0<=k[2]<Z1]:
    n=b.split('[')[0]
    if not NEED(n): continue
    if n=='lantern' and 'hanging=true' in b:
        a=E.get((x,y+1,z)); ok=a is not None and a.split('[')[0] not in('air','light')
    else:
        bb=E.get((x,y-1,z)); bn=bb.split('[')[0] if bb else name[VV[(x//512,z//512)][y-1-bk.YMIN,z%512,x%512]]
        if n.endswith('_door') and 'upper' in b: ok=bn.endswith('_door')
        elif n.endswith('_bed'): ok=bn not in('air','light','water')
        else: ok=bn not in('air','light','water')
    if not ok: cnt+=1; ex.append((x,y,z,b))
print('받침 없는 소품',cnt,ex[:6])
# 새 물칸 / 새 공기칸 주변 물 샘
def at(x,y,z): return name[sub[y-Y0,z-Z0,x-X0]]
leak=[]
for (x,y,z),b in E.items():
    if not (X0<x<X1-1 and Z0<z<Z1-1 and Y0<y<Y1-1): continue
    n=b.split('[')[0]
    if n=='water':
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)):
            o=at(x+dx,y+dy,z+dz)
            if o in ('air','light','cave_air') or o in ('short_grass','tall_grass','poppy','cornflower','oxeye_daisy','allium','fern','large_fern'): leak.append((x,y,z,o))
    elif n in ('air','light'):
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0)):
            if at(x+dx,y+dy,z+dz)=='water': leak.append((x,y,z,'next to water'))
print('물 샘',len(leak),leak[:6])
# 잎 거리 7 (썩음)
dec=[k for k,b in E.items() if b.endswith('_leaves') or '_leaves[' in b and 'persistent=false' in b and 'distance=7' in b]
print('썩을 잎',len([k for k,b in E.items() if '_leaves[' in b and 'persistent=false' in b and 'distance=7' in b]))
# 나무 줄기 밑 흙, 건물에 닿은 잎
logs=[k for k,b in E.items() if b.split('[')[0].endswith('_log')]
badroot=0
for (x,y,z),b in [(k,v) for k,v in E.items() if X0<=k[0]<X1 and Z0<=k[2]<Z1]:
    if b.split('[')[0].endswith('_log') and E.get((x,y-1,z),'').split('[')[0] not in ('oak_log','spruce_log'):
        bb=E.get((x,y-1,z)); bn=bb.split('[')[0] if bb else name[VV[(x//512,z//512)][y-1-bk.YMIN,z%512,x%512]]
        if bn not in('dirt','coarse_dirt','grass_block','rooted_dirt','oak_log','spruce_log') and 'axis=y' in b: badroot+=1
print('흙 아닌 밑동(세운 줄기)',badroot)
BUILD=('white_concrete','calcite','smooth_quartz','polished_diorite','blue_concrete','quartz','stone_bricks')
touch=0
for (x,y,z),b in [(k,v) for k,v in E.items() if X0<=k[0]<X1 and Z0<=k[2]<Z1]:
    if '_leaves[' in b and 'persistent=false' in b:
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
            o=E.get((x+dx,y+dy,z+dz),'')
            if o.split('[')[0].startswith(BUILD): touch+=1; break
print('건물에 닿은 자연 잎',touch)
rr=[]
for (x,y,z),b in [(k,v) for k,v in E.items() if X0<=k[0]<X1 and Z0<=k[2]<Z1]:
    if b.split('[')[0].endswith('_log') and 'axis=y' in b and E.get((x,y-1,z),'').split('[')[0] not in ('oak_log','spruce_log'):
        bb=E.get((x,y-1,z)); bn=bb.split('[')[0] if bb else name[VV[(x//512,z//512)][y-1-bk.YMIN,z%512,x%512]]
        if bn not in('dirt','coarse_dirt','grass_block','rooted_dirt','oak_log','spruce_log'): rr.append((x,y,z,b.split('[')[0],bn))
import collections
print(collections.Counter((r[3], r[4]) for r in rr))

# 새로 생긴 2칸 넘는 높이 차 (윗면 기준, 이웃 4칸)
H=np.load('/tmp/ae/p28/hm.npy'); H0=np.load('/tmp/ae/p26/hm.npy')
cl=[]
for x in range(X0+1,X1-1):
    for z in range(Z0+1,Z1-1):
        for dx,dz in ((1,0),(0,1)):
            d1=abs(int(H[z,x])-int(H[z+dz,x+dx])); d0=abs(int(H0[z,x])-int(H0[z+dz,x+dx]))
            if d1>2 and d1>d0: cl.append((x,z,dx,dz,d1,d0))
print('새 높이차>2',len(cl),cl[:10])

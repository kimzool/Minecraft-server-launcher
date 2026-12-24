import sys; ARGV=sys.argv[:]
import numpy as np,importlib.util,pickle,io,contextlib
from PIL import Image,ImageDraw
spec=importlib.util.spec_from_file_location('bk','/tmp/ae/bake.py'); bk=importlib.util.module_from_spec(spec); sys.argv=['bake.py']
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(bk)
E=pickle.load(open('/tmp/ae/p28/edits.pkl','rb'))[0]
for (x,y,z),b in E.items(): bk.sid(b if ':' in b else 'minecraft:'+b)
sys.path.insert(0,'/tmp/ae/p2')
src2=open('/tmp/ae/p11/iso11.py').read(); i0=src2.index('exec(open'); i1=src2.index('def iso')
exec(src2[i0:i1])
X={'red_nether_bricks':(110,25,25),'red_nether_brick_stairs':(110,25,25),'red_nether_brick_slab':(110,25,25),'red_nether_brick_wall':(110,25,25),'nether_bricks':(55,28,33),'deepslate_bricks':(78,78,84),'polished_blackstone_bricks':(52,46,58),'polished_blackstone':(58,52,64),'polished_blackstone_brick_wall':(52,46,58),'polished_blackstone_brick_stairs':(52,46,58),'purpur_block':(170,120,170),'purpur_stairs':(170,120,170),'purpur_slab':(170,120,170),'purpur_pillar':(175,125,175),'amethyst_block':(140,95,200),'smooth_quartz_stairs':(238,234,224),'smooth_quartz_slab':(238,234,224),'smooth_sandstone':(222,208,160),'cut_sandstone':(214,198,148),'sandstone':(208,192,140),'chiseled_sandstone':(200,184,132),'sandstone_wall':(208,192,140),'smooth_sandstone_slab':(222,208,160),'cut_sandstone_slab':(214,198,148),'smooth_sandstone_stairs':(222,208,160),'mud_bricks':(140,108,78),'packed_mud':(150,112,82),'polished_granite':(170,110,90),'polished_granite_stairs':(176,104,82),'polished_granite_slab':(176,104,82),'terracotta':(152,94,68),'stripped_oak_wood':(176,140,86),'stripped_oak_log':(176,140,86),'sand':(219,207,163),'coarse_dirt':(119,85,59),'target':(220,200,190),'hay_block':(200,170,40),'stone_bricks':(150,150,150),'mossy_stone_bricks':(120,135,110),'cracked_stone_bricks':(135,135,135),'smooth_stone':(175,175,175),'water':(60,120,200),'quartz_pillar':(235,230,225),'smooth_quartz':(240,236,225),'cobblestone':(120,120,120),'calcite':(225,225,220),'quartz_bricks':(235,230,222),'chiseled_quartz_block':(230,225,215),'polished_diorite':(200,200,200),'spruce_planks':(115,85,50),'stripped_spruce_log':(140,110,70),'dirt_path':(150,125,70),'gravel':(130,125,120),'polished_andesite':(135,140,140),'grass_block':(110,160,70),'flowering_azalea_leaves':(200,110,170),'azalea_leaves':(90,140,60),'white_wool':(240,240,240),'mossy_cobblestone':(105,120,100),'deepslate_tiles':(70,70,75),'deepslate_tile_stairs':(70,70,75),'deepslate_tile_slab':(70,70,75),'andesite':(135,135,135),'tuff_bricks':(110,110,100),'polished_deepslate':(60,60,65),'bone_block':(235,230,200),'tuff':(110,110,100)}
_c=color
def color(n): return X.get(n) or _c(n)
def iso(sub,s=3):
    sub=sub[:,::-1,::-1]
    Y,Z,Xn=sub.shape; im=Image.new('RGB',((Xn+Z)*s+20,(Xn+Z)*s//2+Y*s+20),(150,200,240)); dr=ImageDraw.Draw(im)
    name=[q.split('[')[0].split(':')[1] for q in bk.ST]
    air=np.array([n in('air','light') for n in name]); solid=~air[sub]
    up=np.zeros_like(solid); up[:-1]=solid[1:]; fx=np.zeros_like(solid); fx[:,:,:-1]=solid[:,:,1:]; fz=np.zeros_like(solid); fz[:,:-1,:]=solid[:,1:,:]
    vis=solid&~(up&fx&fz); cache={}
    ys,zs,xs=np.nonzero(vis); order=np.lexsort((ys,xs+zs))
    for i in order:
        y,z,x=ys[i],zs[i],xs[i]; n=name[sub[y,z,x]]; c=cache.get(n) or cache.setdefault(n,color(n))
        px=(x-z+Z)*s+10; py=(x+z)*s//2+(Y-y)*s+10
        dr.polygon([(px,py),(px+s,py+s//2),(px,py+s),(px-s,py+s//2)],fill=c)
        dr.polygon([(px-s,py+s//2),(px,py+s),(px,py+2*s),(px-s,py+s+s//2)],fill=tuple(int(v*0.78) for v in c))
        dr.polygon([(px,py+s),(px+s,py+s//2),(px+s,py+s+s//2),(px,py+2*s)],fill=tuple(int(v*0.6) for v in c))
    return im
def box(x0,z0,x1,z1,y0,y1):
    parts=[]
    rz=z0//512; assert (z1-1)//512==rz
    for rx in range(x0//512,(x1-1)//512+1):
        V=np.load(f'/tmp/ae/p28/vol_{rx}_{rz}.npy',mmap_mode='r'); a=max(x0,rx*512); b=min(x1,rx*512+512)
        parts.append(np.array(V[y0-bk.YMIN:y1-bk.YMIN, z0-rz*512:z1-rz*512, a-rx*512:b-rx*512]))
    return np.concatenate(parts,axis=2)
a=[int(v) for v in ARGV[1:7]]; s=int(ARGV[8]) if len(ARGV)>8 else 3
iso(box(*a),s).save(ARGV[7])

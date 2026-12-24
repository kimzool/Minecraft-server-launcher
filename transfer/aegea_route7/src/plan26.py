import sys; ARG=sys.argv[1]
import sys,numpy as np,importlib.util,io,contextlib,pickle,json
from PIL import Image,ImageDraw,ImageFont
spec=importlib.util.spec_from_file_location('bk','/tmp/ae/bake.py'); bk=importlib.util.module_from_spec(spec); sys.argv=['bake.py']
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(bk)
E=pickle.load(open('/tmp/ae/p26/edits.pkl','rb'))[0]
for (x,y,z),b in E.items(): bk.sid(b if ':' in b else 'minecraft:'+b)
sys.path.insert(0,'/tmp/ae/p2')
src2=open('/tmp/ae/p11/iso11.py').read(); i0=src2.index('exec(open'); i1=src2.index('def iso'); exec(src2[i0:i1])
X0,X1,Z0,Z1=400,712,412,616; S=4
V={(rx,rz):np.load(f'/tmp/ae/p26/vol_{rx}_{rz}.npy',mmap_mode='r') for rx in (0,1) for rz in (0,1)}
name=[q.split('[')[0].split(':')[1] for q in bk.ST]
skip={'air','light','cave_air','short_grass','tall_grass','large_fern','poppy','cornflower','oxeye_daisy','allium','fern'}
X={'purpur_block':(170,120,170),'purpur_stairs':(170,120,170),'purpur_slab':(170,120,170),'purpur_pillar':(175,125,175),'amethyst_block':(140,95,200),'smooth_quartz_stairs':(238,234,224),'smooth_quartz_slab':(238,234,224),'dirt_path':(170,140,80),'coarse_dirt':(130,95,65),'gravel':(140,135,130),'sand':(220,205,160),'water':(60,120,200),'grass_block':(110,165,75),'spruce_planks':(120,85,50),'stone_bricks':(150,150,150),'stone_brick_stairs':(150,150,150),'smooth_stone':(190,190,190),'calcite':(230,230,225),'polished_andesite':(140,145,145),'polished_diorite':(205,205,205),'smooth_quartz':(240,236,225),'smooth_quartz_slab':(240,236,225),'white_concrete':(245,245,245),'flowering_azalea_leaves':(210,110,175),'azalea_leaves':(90,140,60),'white_wool':(250,250,250),'deepslate_tiles':(70,70,75),'deepslate_tile_stairs':(70,70,75),'deepslate_tile_slab':(70,70,75),'cobblestone':(120,120,120),'andesite':(135,135,135),'tuff_bricks':(110,110,100),'red_concrete':(160,40,35),'red_terracotta':(140,60,45),'blue_concrete':(45,50,145),'light_blue_concrete':(60,140,200),'polished_deepslate':(60,60,65),'bone_block':(235,230,200),'tuff':(110,110,100),'mossy_stone_bricks':(110,130,100),'cracked_stone_bricks':(140,140,140),'chiseled_stone_bricks':(140,140,140),'quartz_pillar':(240,236,225)}
im=Image.new('RGB',((X1-X0)*S,(Z1-Z0)*S+150),(245,242,235)); d=ImageDraw.Draw(im)
cache={}
for x in range(X0,X1):
    for z in range(Z0,Z1):
        col=V[(x//512,z//512)][:,z%512,x%512]
        for y in range(len(col)-1,0,-1):
            n=name[col[y]]
            if n not in skip: break
        c=X.get(n) or cache.get(n) or cache.setdefault(n,color(n))
        if n in ('grass_block',): c=tuple(max(0,min(255,int(cc*(0.75+0.012*(y+bk.YMIN-80))))) for cc in c)
        d.rectangle([(x-X0)*S,(z-Z0)*S,(x-X0+1)*S-1,(z-Z0+1)*S-1],fill=c)
F=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf',16)
def lab(x,z,t):
    px,py=(x-X0)*S,(z-Z0)*S; d.text((px+1,py+1),t,fill=(255,255,255),font=F); d.text((px,py),t,fill=(20,20,20),font=F)
lab(470,476,'무너진 신탁소'); lab(450,520,'시빌의 바위'); lab(532,530,'고요한 못'); lab(580,482,'용의 화석'); lab(404,604,'델포스 북동문'); lab(640,424,'아스트라 고원'); lab(540,420,'')
y=(Z1-Z0)*S+8
for t in ['7번 도로 · 신탁의 계곡 (위에서 본 모습, 1칸 = 4px)',
          '델포스 고원 y108 → 계곡 바닥 y90 → 아스트라 고원 y118']:
    d.text((8,y),t,fill=(0,0,0),font=F); y+=26
im.save(ARG); print(im.size)

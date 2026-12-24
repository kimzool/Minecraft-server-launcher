import sys; sys.path.insert(0,'/tmp/eg')
from PIL import Image, ImageDraw, ImageFont
import eg7 as M
g=M.g; G=M.G; Z=M.Z
x0,y0,z0,x1,y1,z1=g.bbox(); S=10; TOP=60; BOT=120
W=(x1-x0+1)*S; H=(z1-z0+1)*S
im=Image.new('RGB',(W,H+TOP+BOT),(245,242,235)); d=ImageDraw.Draw(im)
F=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf',16); FB=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf',24)
CC={'red':(200,40,40),'orange':(240,130,20),'yellow':(240,210,40),'lime':(120,200,40),'cyan':(30,150,160),'blue':(50,60,170),'magenta':(190,60,180),'pink':(240,140,170),'brown':(110,70,40),'black':(20,20,25),'green':(70,100,30),'light_blue':(90,170,230)}
C=[('purple_stained',(170,110,210)),('purpur',(170,120,170)),('amethyst',(150,90,200)),('sea_lantern',(200,230,230)),('blue_concrete',(40,50,120)),('black_concrete',(25,25,40)),('quartz',(240,238,232)),('calcite',(230,230,226)),('diorite',(200,200,200)),('red_wool',(200,50,50)),('red_terr',(170,70,60)),('lantern',(240,180,60)),('sign',(160,60,80)),('button',(40,40,40))]
def col(b):
    n=b.split('[')[0]
    if n.endswith('_concrete') and n[:-9] in CC: return CC[n[:-9]]
    for k,v in C:
        if k in n: return v
    return (150,150,150)
for x in range(x0,x1+1):
    for z in range(z0,z1+1):
        b=None
        for y in range(G+3,G-2,-1):
            t=g.E.get((x,y,z))
            if t and t.split('[')[0] not in ('air','light','barrier'): b=t; break
        if (x,z-Z) in g.wallh: c=(95,95,90)
        else: c=col(b) if b else (245,242,235)
        d.rectangle([(x-x0)*S,TOP+(z-z0)*S,(x-x0+1)*S-1,TOP+(z-z0+1)*S-1],fill=c)
for k,bl in M.BTNS.items():
    for i,(x,z) in enumerate(bl): d.text(((x-x0)*S-4,TOP+(z-z0)*S-2),'L%d'%(i+1),fill=(0,0,0),font=F)
d.text((10,10),'델포스 체육관 (에스퍼) · 별자리 순간이동  위에서 본 모습, 서쪽 입구 → 동쪽 관장실',fill=(0,0,0),font=FB)
d.text((10,TOP+H+10),'보라 = 유리벽, 색 칸 = 별판(같은 색끼리 순간이동), L = 수정 구슬 버튼(누르면 묶인 별판 두 개 색이 바뀜).',fill=(0,0,0),font=F)
for k in (1,2,3):
    d.text((10,TOP+H+30+k*20),f'{k}번 방 정답 순서(섬 칸, 손잡이 상태): '+' → '.join(f'{c},{r}' + ('*' if s else '') for (c,r),s in M.SOL[k]),fill=(0,0,0),font=F)
im.save('/tmp/eg/gym7_plan.png')

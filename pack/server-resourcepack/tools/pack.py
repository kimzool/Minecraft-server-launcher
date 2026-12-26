from lib import *
import os,json,glob,shutil
O='/tmp/rp/out/';G=O+'assets/minecraft/textures/gui/';S='/tmp/mc/a/assets/minecraft/textures/gui/'
shutil.rmtree(O,ignore_errors=True)
def save(im,p):
    os.makedirs(os.path.dirname(O+p),exist_ok=True);im.save(O+p)
def js(o,p):
    os.makedirs(os.path.dirname(O+p),exist_ok=True);json.dump(o,open(O+p,'w'),ensure_ascii=False)
# ---------- 메뉴 화면 틀 ----------
#  테마: 외곽선, 껍데기, 밝은면, 어두운면, 화면 위, 화면 아래, 줄무늬, 칸 테두리, 렌즈
TH=dict(red   =('#4A0A12','#E23A44','#F2656B','#B8242F','#CFEFF7','#A6DCEC','#BFE6F1','#2A6F88'),
        blue  =('#0E1F4A','#3568D4','#5F8DF0','#234BA3','#D6E6FF','#AEC9F5','#C5D9FB','#2B4F96'),
        green =('#0D3420','#2FA45C','#57C97F','#1F7A42','#DDF5DC','#B4E2B8','#CDEDCD','#2C7747'),
        gold  =('#4A2E05','#EDA51C','#FFC74F','#BD7C0B','#FFF4D2','#F6DD9C','#FBE9B8','#9A6A16'),
        purple=('#2A114A','#8A4FD0','#AC78EA','#65349F','#ECE0FF','#CDB6F2','#DECDF9','#5F3D96'),
        pink  =('#4A0E32','#EC5E9C','#FF8CBD','#BF3D77','#FFE4F0','#F9BFD8','#FDD3E5','#A24473'))
PX,TOP,BOT=8,14,6
def frame(rows,t):
    W=176;Ht=114+rows*18;im=new(W+PX*2,Ht+TOP+BOT);d=ImageDraw.Draw(im);PT=TOP
    ln,sh,hi,lo,s1,s2,st,_=map(H,TH[t]);x0,y0,x1,y1=PX-6,PT-8,PX+W+5,PT+Ht+4
    rr(d,x0,y0,x1,y1,ln,6);rr(d,x0+1,y0+1,x1-1,y1-1,lo,6);rr(d,x0+1,y0+1,x1-2,y1-3,hi,6);rr(d,x0+2,y0+3,x1-2,y1-3,sh,5)
    # 위쪽 램프
    for i,c in enumerate(('#FF7A7A','#FFD84D','#5BE08A')):
        x=PX+21+i*8;d.rectangle((x,PT-6,x+4,PT-2),fill=ln);d.rectangle((x+1,PT-5,x+3,PT-3),fill=H(c));im.putpixel((x+1,PT-5),H('#FFFFFF'))
    for i in range(5): d.line((PX+W-30+i*5,PT-5,PX+W-30+i*5,PT-3),fill=ln);d.line((PX+W-29+i*5,PT-5,PX+W-29+i*5,PT-3),fill=hi)
    # 화면
    yb=PT+rows*18+20
    rr(d,PX,PT+1,PX+W-1,yb,ln,3);rr(d,PX+1,PT+2,PX+W-2,yb-1,H('#F4F7FB'),3);grad(im,(PX+3,PT+15,PX+W-4,yb-2),s1,s2,1)
    for y in range(PT+17,yb-3,3):d.line((PX+4,y,PX+W-5,y),fill=st)
    d.line((PX+3,PT+15,PX+W-4,PT+15),fill=H(TH[t][7]))
    # 가방
    yb+=2;rr(d,PX,yb,PX+W-1,PT+Ht-2,ln,3);rr(d,PX+1,yb+1,PX+W-2,PT+Ht-3,H('#3A3F4E'),3)
    rr(d,PX+5,PT+rows*18+18,PX+53,PT+rows*18+33,ln,2);rr(d,PX+6,PT+rows*18+19,PX+52,PT+rows*18+33,H('#F4F7FB'),1);d.rectangle((PX+5,PT+rows*18+30,PX+53,PT+rows*18+33),fill=H('#3A3F4E'));d.line((PX+5,PT+rows*18+30,PX+53,PT+rows*18+30),fill=ln)
    for x,y in [(PX+8+c*18,PT+rows*18+32+r*18) for r in range(3) for c in range(9)]+[(PX+8+c*18,PT+rows*18+90) for c in range(9)]:
        rr(d,x-1,y-1,x+16,y+16,H('#20232D'),1);d.rectangle((x,y,x+15,y+15),fill=H('#565D70'));d.line((x,y+15,x+15,y+15),fill=H('#69718A'))
    # 렌즈
    cx,cy=PX+8,PT-4
    for r,c in((9,ln),(8,H('#F4F7FB')),(6,H('#14508F')),(5,H('#3FA9F5'))):d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
    d.rectangle((cx-3,cy-3,cx-1,cy-2),fill=H('#D8F1FF'));d.arc((cx-4,cy-4,cx+4,cy+4),20,80,fill=H('#8FD3FF'))
    return im
def cell(t):
    """18x18: 테두리 1칸 + 물건 자리 16칸. 옆 칸과 딱 맞물려요."""
    im=new(18,18);d=ImageDraw.Draw(im);rr(d,0,0,17,17,H(TH[t][7]),1);grad(im,(1,1,16,16),(255,255,255),H(TH[t][4])[:3],0);d.line((1,1,16,1),fill=H('#FFFFFF'));return im
prov=[];cp=0xE100;codes={}
for t in TH:
    codes[t]={'frame':[], 'cell':[]}
    save(cell(t),f'assets/cbv/textures/font/cell_{t}.png')
    for r in range(1,7):
        f=frame(r,t);save(f,f'assets/cbv/textures/font/{t}_{r}.png')
        prov.append({'type':'bitmap','file':f'cbv:font/{t}_{r}.png','height':f.height,'ascent':13+TOP,'chars':[chr(cp)]});codes[t]['frame'].append(cp);cp+=1
    for r in range(6):
        prov.append({'type':'bitmap','file':f'cbv:font/cell_{t}.png','height':18,'ascent':13-(17+18*r),'chars':[chr(cp)]});codes[t]['cell'].append(cp);cp+=1
# ---------- 위쪽 도감 띠 (보스 막대 제목으로 그려요) ----------
from logo import syl,bigball
CELLS=[(64,102),(170,114)];BW=289;BH=21
def band():
    im=new(BW,BH);d=ImageDraw.Draw(im);L=H('#4A0A12')
    rr(d,8,1,BW-1,BH-2,L,5);rr(d,9,2,BW-2,BH-3,H('#F2656B'),5);rr(d,10,4,BW-2,BH-3,H('#D92E3A'),4);d.line((14,BH-3,BW-7,BH-3),fill=H('#A51C28'))
    for x,w in CELLS: rr(d,x-1,3,x+w,BH-4,L,2);rr(d,x,4,x+w-1,BH-5,H('#14202B'),1);d.line((x+1,4,x+w-2,4),fill=H('#24384A'))
    im.alpha_composite(bigball(9,'#2B2E3B','ultra'),(0,0));x=23
    for ch in '김줄몬':
        m=syl(ch,'#FFFFFF',ol='#4A0A12',w=1);m=m.crop(m.getbbox());im.alpha_composite(half(ch),(x,5));x+=12
    return im
def half(ch):
    """10x10 글자: 테두리를 두른 작은 한글"""
    r=GL[ch];im=new(12,12);p=im.load()
    for y in range(12):
        for x in range(12):
            q=lambda a,b:0<=a<10 and 0<=b<10 and r[b][a]=='#'
            if q(x-1,y-1): p[x,y]=(255,255,255,255)
            elif any(q(x-1+a,y-1+b) for a in(-1,0,1) for b in(-1,0,1)): p[x,y]=H('#4A0A12')
    return im
GL={'김':['#####...#.','....#...#.','...#....#.','..#.....#.','##......#.','..........','.#######..','.#.....#..','.#.....#..','.#######..'],
'줄':['.#######..','....#.....','..##.##...','#########.','....#.....','.#######..','.......#..','.#######..','.#........','.#######..'],
'몬':['.#######..','.#.....#..','.#######..','....#.....','....#.....','#########.','..........','.#........','.#........','.#######..']}
b=band();BC=[]
for i,(x0,x1) in enumerate(((0,145),(145,BW))):
    save(b.crop((x0,0,x1,BH)),f'assets/cbv/textures/font/band_{i}.png');prov.append({'type':'bitmap','file':f'cbv:font/band_{i}.png','height':BH,'ascent':10,'chars':[chr(0xE180+i)]});BC.append((0xE180+i,x1-x0))
han=[bytes((h,l)).decode('euc-kr') for h in range(0xB0,0xC9) for l in range(0xA1,0xFF)]
F16=ImageFont.truetype(UF.path,16);rows=[''.join(han[i:i+64]).ljust(64,'\0') for i in range(0,len(han),64)]
sh=new(1024,16*len(rows));m=Image.new('L',sh.size,0);dd=ImageDraw.Draw(m);dd.fontmode='1'
for r,l in enumerate(rows):
    for c,ch in enumerate(l):
        if ch!='\0': dd.text((c*16,r*16),ch,font=F16,fill=255)
sh.paste((255,255,255,255),(0,0),m)
for r,l in enumerate(rows):
    for c,ch in enumerate(l):
        if ch!='\0': sh.putpixel((c*16+15,r*16+15),(255,255,255,1))      # 모든 한글이 9칸을 차지하게
save(sh,'assets/cbv/textures/font/hangul.png')
js({'providers':[{'type':'space','advances':{' ':4}},{'type':'bitmap','file':'cbv:font/hangul.png','height':8,'ascent':4,'chars':rows},
 {'type':'bitmap','file':'minecraft:font/ascii.png','height':8,'ascent':4,'chars':['\0'*16]*3+['0123456789'+'\0'*6]+['\0'*16]*12}]},'assets/cbv/font/board.json')
for n in('background','progress'): save(new(182,5),f'assets/minecraft/textures/gui/sprites/boss_bar/yellow_{n}.png')
adv={};
for i in range(9): adv[chr(0xE000+i)]=-(1<<i);adv[chr(0xE010+i)]=1<<i
js({'providers':[{'type':'space','advances':adv}]+prov},'assets/cbv/font/gui.json')
print(codes['red'],frame(6,'red').size)
# ---------- 바닐라 화면 ----------
def mask(im):
    p=im.load();w,h=im.size
    INF=99;D=[[INF]*w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if p[x,y][3]<20:D[y][x]=0
    for k in range(1,6):
        for y in range(h):
            for x in range(w):
                if D[y][x]==INF:
                    for dx in(-1,0,1):
                        for dy in(-1,0,1):
                            X,Y=x+dx,y+dy
                            if not(0<=X<w and 0<=Y<h) or D[Y][X]==k-1: D[y][x]=k
    return D
MAP={(198,198,198):'#EDF2F8',(139,139,139):'#BFDDEA',(55,55,55):'#2A6F88',(85,85,85):'#6B8797',(255,255,255):'#FFFFFF',(0,0,0):'#1B2230'}
RING={1:'#4A0A12',2:'#F2656B',3:'#E23A44',4:'#B8242F'}
def reskin(im,ring=4,bg=True):
    im=im.convert('RGBA');D=mask(im) if ring else None;p=im.load()
    for y in range(im.height):
        for x in range(im.width):
            c=p[x,y]
            if c[3]<20: continue
            r=c[0]
            gray=max(c[:3])-min(c[:3])<4
            if not gray: continue
            edge=ring and D[y][x]<=ring
            if edge and (r in(0,85,198,255) or (D[y][x]<=2)): p[x,y]=H(RING[D[y][x]],c[3]);continue
            if c[:3] in MAP: p[x,y]=H(MAP[c[:3]],c[3])
    return im
def tint(im,a,b):
    """회색조를 a(어두움)에서 b(밝음)로"""
    im=im.convert('RGBA');p=im.load();a=H(a);b=H(b)
    for y in range(im.height):
        for x in range(im.width):
            c=p[x,y]
            if c[3]: v=sum(c[:3])/765;p[x,y]=tuple(round(a[i]*(1-v)+b[i]*v) for i in range(3))+(c[3],)
    return im
def cpmeta(rel):
    if os.path.exists(S+rel+'.mcmeta'):shutil.copy(S+rel+'.mcmeta',G+rel+'.mcmeta')
def vs(im,rel): save(im,'assets/minecraft/textures/gui/'+rel);cpmeta(rel)
for f in glob.glob(S+'container/*.png')+glob.glob(S+'container/creative_inventory/*.png')+[S+'recipe_book.png',S+'advancements/window.png',S+'demo_background.png']:
    rel=f[len(S):]
    if 'gamemode' in rel: continue
    vs(reskin(Image.open(f)),rel)
for f in glob.glob(S+'sprites/container/**/*.png',recursive=True)+glob.glob(S+'sprites/recipe_book/*.png')+glob.glob(S+'sprites/advancements/tab*.png'):
    rel=f[len(S):];b=os.path.basename(f);im=Image.open(f)
    vs(reskin(im,2 if b.startswith('tab') else 0),rel)
def btn(w,h,ln,top,bot,hi):
    im=new(w,h);d=ImageDraw.Draw(im);rr(d,0,0,w-1,h-1,H(ln),2);grad(im,(1,1,w-2,h-2),H(top)[:3],H(bot)[:3],1);d.line((2,1,w-3,1),fill=H(hi));d.line((2,h-2,w-3,h-2),fill=H(ln,255));d.line((2,h-2,w-3,h-2),fill=tuple(int(v*.7) for v in H(bot)[:3])+(255,));return im
B=('#132A3A','#4F8FB5','#2F6687','#9AD2EE');R=('#4A0A12','#EE5059','#C62834','#FFB0B3');X=('#23262E','#565C68','#444955','#6B7280')
for n,c in(('button',B),('button_highlighted',R),('button_disabled',X),('slider_handle',B),('slider_handle_highlighted',R)):
    s=Image.open(S+f'sprites/widget/{n}.png').size;vs(btn(*s,*c),f'sprites/widget/{n}.png')
for n,c in(('slider','#2A6F88'),('slider_highlighted','#FFFFFF'),('text_field','#5FA9C6'),('text_field_highlighted','#FFFFFF')):
    s=Image.open(S+f'sprites/widget/{n}.png').size;im=new(*s);d=ImageDraw.Draw(im);d.rectangle((0,0,s[0]-1,s[1]-1),fill=H(c));d.rectangle((1,1,s[0]-2,s[1]-2),fill=H('#1B2230'));vs(im,f'sprites/widget/{n}.png')
for n in('tab','tab_highlighted','tab_selected','tab_selected_highlighted','scroller','page_forward','page_backward','page_forward_highlighted','page_backward_highlighted','locked_button','locked_button_highlighted','unlocked_button','unlocked_button_highlighted','cross_button','cross_button_highlighted','checkbox','checkbox_highlighted'):
    im=Image.open(S+f'sprites/widget/{n}.png');vs(tint(im,'#132A3A','#CDEBF7') if 'highlighted' not in n else tint(im,'#4A0A12','#FFE3E4'),f'sprites/widget/{n}.png')
for n in('checkbox_selected','checkbox_selected_highlighted'):
    im=Image.open(O+'assets/minecraft/textures/gui/sprites/widget/checkbox'+('_highlighted' if 'high' in n else '')+'.png').convert('RGBA');w=im.width
    d=ImageDraw.Draw(im);d.line((w*4//17,w*8//17,w*7//17,w*12//17),fill=H('#5BE08A'),width=2);d.line((w*7//17,w*12//17,w*13//17,w*4//17),fill=H('#5BE08A'),width=2);vs(im,f'sprites/widget/{n}.png')
# 단축바
im=new(182,22);d=ImageDraw.Draw(im);rr(d,0,0,181,21,H('#4A0A12'),2);rr(d,1,1,180,20,H('#F2656B'),1);d.rectangle((2,2,179,20),fill=H('#D92E3A'));d.line((2,20,179,20),fill=H('#A81F2A'))
for i in range(9):
    x=3+i*20;p=im.load();rr(d,x-1,2,x+16,19,H('#5A0F18'),1)
    for yy in range(3,19):
        for xx in range(x,x+16):p[xx,yy]=(30,36,50,205)
vs(im,'sprites/hud/hotbar.png')
s=Image.open(S+'sprites/hud/hotbar_selection.png').size;im=new(*s);d=ImageDraw.Draw(im);rr(d,0,0,s[0]-1,s[1]-1,H('#14303F'),2);rr(d,1,1,s[0]-2,s[1]-2,H('#FFFFFF'),2);rr(d,2,2,s[0]-3,s[1]-3,H('#7FD4F7'),1);d.rectangle((3,3,s[0]-4,s[1]-4 if s[1]==s[0] else s[1]-3),fill=(0,0,0,0));vs(im,'sprites/hud/hotbar_selection.png')
for n in('left','right'):
    f=Image.open(S+f'sprites/hud/hotbar_offhand_{n}.png').convert('RGBA');im=new(*f.size);d=ImageDraw.Draw(im);b=f.getbbox();x,y=b[0],b[1];rr(d,x,y,b[2]-1,b[3]-1,H('#4A0A12'),2);rr(d,x+1,y+1,b[2]-2,b[3]-2,H('#E23A44'),1);d.rectangle((x+3,y+3,b[2]-4,b[3]-4),fill=(30,36,50,255));vs(im,f'sprites/hud/hotbar_offhand_{n}.png')
vs(tint(Image.open(S+'sprites/hud/experience_bar_background.png'),'#0C1C28','#4A6B7C'),'sprites/hud/experience_bar_background.png')
vs(tint(Image.open(S+'sprites/hud/experience_bar_progress.png'),'#0A4A7A','#8FE3FF'),'sprites/hud/experience_bar_progress.png')
# 알림
for n in('advancement','recipe','system','tutorial'):
    f=Image.open(S+f'sprites/toast/{n}.png').convert('RGBA');w,h=f.size;lum=sum(f.getpixel((w//2,h//2))[:3])/3
    im=new(w,h);d=ImageDraw.Draw(im);rr(d,0,0,w-1,h-1,H('#4A0A12'),3);rr(d,1,1,w-2,h-2,H('#F2656B'),3);rr(d,2,2,w-3,h-3,H('#D92E3A'),3);rr(d,3,3,w-4,h-4,H('#EDF2F8' if lum>120 else '#252C3B'),2);vs(im,f'sprites/toast/{n}.png');print(n,(w,h),lum)
for n in('effect_background','effect_background_ambient'): vs(reskin(Image.open(S+f'sprites/hud/{n}.png'),2),f'sprites/hud/{n}.png')
# ---------- 아이콘 ----------
import icons
ov=[]
for n,im in icons.IC.items():
    save(im,f'assets/cbv/textures/item/icon/{n}.png');js({'parent':'minecraft:item/generated','textures':{'layer0':f'cbv:item/icon/{n}'}},f'assets/cbv/models/item/icon/{n}.json')
for n in icons.NAMES: ov.append({'predicate':{'custom_model_data':icons.CMD[n]},'model':f'cbv:item/icon/{n}'})
js({'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/paper'},'overrides':ov},'assets/minecraft/models/item/paper.json')
# ---------- 서버 모드 설정 ----------
SC={'blue':['Ladder','Cup','Contest','Raid','RaidLoot','Train','BtCap','BtDraft','BtSwap','Trek','Quiz','Tutor'],
 'green':['Fishing','Farm','Cooking','Workers','IslandGrow','IsleScore','Orders','Treasure','Goal','Daily'],
 'gold':['Market','Auction','Vault','Shops','Gacha','ItemBox','MerchantBook'],
 'purple':['Legend','Titles','Feats','Journal','QuestBook','Season','Rank','Nick','EventClown'],
 'pink':['Pageant','Starter','Combo','Swap']}
TT={'생활':'green','포켓몬 이벤트':'blue','매일 할 일':'green','내 기록':'purple','쪽빛':'blue','이름 없는 별':'purple','버스':'gold','불씨섬':'blue','뱃고동항':'blue','바위골':'blue'}
out={'_설명':'김줄몬 리소스팩. url 과 sha1 을 적으면 접속할 때 이 팩을 보내요(비우면 server.properties 의 팩). 팩을 받은 사람에게만 새 화면을 보여요. screens 는 화면 종류별 색, titles 는 제목 앞글자로 고르는 색, icons 는 물건 이름에 붙일 그림. 고친 뒤 /cbvcore reload',
 'enabled':True,'url':'','sha1':'','prompt':'김줄몬 화면 꾸미기 팩이에요. 받으면 메뉴가 예뻐져요!','width':frame(3,'red').getbbox()[2],'left':PX,'default':'red',
 'themes':{t:{'frame':[f'{c:04X}' for c in v['frame']],'cell':[f'{c:04X}' for c in v['cell']],'color':TH[t][0]} for t,v in codes.items()},
 'screens':{c:t for t,l in SC.items() for c in l},'titles':TT,
 'icons':{nm:icons.CMD[n] for n,l in icons.NAMES.items() for nm in l},'_icons':'#lock 은 잠긴 칸(회색 염료), #coin 은 가진 돈'}
out['board']={'enabled':True,'glyphs':[[f'{c:X}',w] for c,w in BC],'cells':[list(c) for c in CELLS],'contest_hours':3,'cup_hours':24,'soon_minutes':10}
json.dump(out,open('/tmp/w73/src/main/resources/cbvcore/pack.json','w'),ensure_ascii=False,indent=1)
js({'pack':{'pack_format':34,'description':'§c김줄몬 §7서버 리소스팩'}},'pack.mcmeta')
print(sum(len(f) for _,_,f in os.walk(O)))

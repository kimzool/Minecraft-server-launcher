"""배틀패스 전용 그림: 밤하늘과 금테 화면 틀, 칸, 경험치 막대, 아이콘, 레벨 배지, 모자 모형, 재화 그림 → out/"""
import sys,os,json,math,random
sys.path.insert(0,'/tmp/bp/tools')
from lib import *
from icons import art,outline,ic,center
O=os.path.dirname(os.path.abspath(__file__))+'/out/'
def save(im,p): os.makedirs(os.path.dirname(O+p),exist_ok=True);im.save(O+p)
def js(o,p): os.makedirs(os.path.dirname(O+p),exist_ok=True);json.dump(o,open(O+p,'w'),ensure_ascii=False)
PX,TOP,BOT=8,14,6
LN,GD,GH,GL_='#1B1030','#E8A92E','#FFE39A','#9A6212'
def star(d,x,y,c,big=False):
    d.point((x,y),fill=H(c))
    if big:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)): d.point((x+a,y+b),fill=H(c,170))
def frame(rows):
    W=176;Ht=114+rows*18;im=new(W+PX*2,Ht+TOP+BOT);d=ImageDraw.Draw(im);PT=TOP
    x0,y0,x1,y1=PX-6,PT-8,PX+W+5,PT+Ht+4
    rr(d,x0,y0,x1,y1,H(LN),6);rr(d,x0+1,y0+1,x1-1,y1-1,H(GL_),6);rr(d,x0+1,y0+1,x1-2,y1-3,H(GH),6);rr(d,x0+2,y0+2,x1-2,y1-3,H(GD),5)
    rr(d,x0+4,y0+4,x1-4,y1-5,H('#4B2A86'),4);rr(d,x0+5,y0+5,x1-5,y1-6,H('#6A3FB4'),4)
    # 모서리 보석
    for x,y in((x0+5,y0+5),(x1-5,y0+5),(x0+5,y1-6),(x1-5,y1-6)):
        d.polygon([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],fill=H(LN));d.polygon([(x-3,y),(x,y-3),(x+3,y),(x,y+3)],fill=H('#FF6FB5'));d.point((x-1,y-1),fill=H('#FFFFFF'));d.line((x,y+2,x+2,y),fill=H('#B83A7E'))
    yb=PT+rows*18+20
    # 밤하늘
    rr(d,PX,PT+1,PX+W-1,yb,H(LN),3);grad(im,(PX+1,PT+2,PX+W-2,yb-1),(22,18,62),(92,52,150),3)
    r=random.Random(7)
    for i in range(rows*11): star(d,r.randint(PX+4,PX+W-5),r.randint(PT+17,yb-4),r.choice(('#FFFFFF','#BFD0FF','#FFE39A')),r.random()<.18)
    # 제목 띠
    rr(d,PX+1,PT+2,PX+W-2,PT+14,H('#2A1758'),3);d.line((PX+2,PT+15,PX+W-3,PT+15),fill=H(GD));d.line((PX+2,PT+16,PX+W-3,PT+16),fill=H(GL_))
    if rows==6:
        Y=lambda r:PT+17+18*r
        # 별똥별과 첫 줄
        for k in range(14): im.putpixel((PX+122-k,Y(0)+3+k//2),H('#FFE39A',255-k*17))
        star(d,PX+123,Y(0)+3,'#FFFFFF',True)
        # 무료 줄(은빛) / 고급 줄(금빛)
        def band(r,a,b,edge):
            grad(im,(PX+3,Y(r)-1,PX+W-4,Y(r)+18),H(a)[:3],H(b)[:3],2);d.line((PX+5,Y(r)-1,PX+W-6,Y(r)-1),fill=H(edge));d.line((PX+5,Y(r)+18,PX+W-6,Y(r)+18),fill=H(edge))
        band(1,'#56679C','#39457A','#AFC0EE');band(3,'#B97A1D','#7A4712','#FFD974')
        # 레벨 길: 배지 사이를 잇는 선
        y=Y(2)+8;d.rectangle((PX+20,y-2,PX+W-21,y+3),fill=H(LN));d.rectangle((PX+20,y-1,PX+W-21,y+2),fill=H('#5A4A8C'));d.line((PX+20,y-1,PX+W-21,y-1),fill=H('#8878C0'))
        for i in range(7):
            x=PX+7+18*(i+1)+9
            for q in range(Y(2)-1,Y(2)+18): pass
        # 경험치 막대 자리
        y=Y(4)+6;rr(d,PX+4,y-1,PX+W-6,y+8,H(LN),2);rr(d,PX+5,y,PX+W-7,y+7,H(GD),2);d.rectangle((PX+6,y+1,PX+W-9+1,y+6),fill=H('#1A1238'));d.line((PX+6,y+1,PX+W-8,y+1),fill=H('#0E0922'))
    # 가방
    yb+=2;rr(d,PX,yb,PX+W-1,PT+Ht-2,H(LN),3);grad(im,(PX+1,yb+1,PX+W-2,PT+Ht-3),(58,40,104),(38,28,74),3)
    a=PT+rows*18;rr(d,PX+5,a+18,PX+53,a+33,H(LN),2);rr(d,PX+6,a+19,PX+52,a+30,H(GH),1);d.line((PX+5,a+30,PX+53,a+30),fill=H(LN));d.rectangle((PX+5,a+31,PX+53,a+33),fill=im.getpixel((PX+58,a+32)))
    for x,y in [(PX+8+c*18,a+32+q*18) for q in range(3) for c in range(9)]+[(PX+8+c*18,a+90) for c in range(9)]:
        rr(d,x-1,y-1,x+16,y+16,H('#150D2C'),1);d.rectangle((x,y,x+15,y+15),fill=H('#5A4C86'));d.line((x,y+15,x+15,y+15),fill=H('#7566A6'))
    # 왼쪽 위 별 메달
    cx,cy=PX+8,PT-4
    for q,c in((9,LN),(8,GH),(7,GD),(5,'#4B2A86')): d.ellipse((cx-q,cy-q,cx+q,cy+q),fill=H(c))
    pts=[(cx+(5 if i%2==0 else 2.2)*math.sin(i*math.pi/5),cy-(5 if i%2==0 else 2.2)*math.cos(i*math.pi/5)) for i in range(10)]
    d.polygon(pts,fill=H('#FFF6D0'))
    return im
def cell():
    im=new(18,18);d=ImageDraw.Draw(im);rr(d,0,0,17,17,H(GL_),1);d.line((1,0,16,0),fill=H(GH));d.line((0,1,0,16),fill=H(GD));grad(im,(1,1,16,16),(246,240,255),(203,188,240),0);d.line((1,1,16,1),fill=H('#FFFFFF'));return im
prov=[]
for r in range(1,7):
    f=frame(r);save(f,f'assets/cbv/textures/font/pass_{r}.png');prov.append({'type':'bitmap','file':f'cbv:font/pass_{r}.png','height':f.height,'ascent':13+TOP,'chars':[chr(0xE300+r-1)]})
save(cell(),'assets/cbv/textures/font/cell_pass.png')
for r in range(6): prov.append({'type':'bitmap','file':'cbv:font/cell_pass.png','height':18,'ascent':13-(17+18*r),'chars':[chr(0xE306+r)]})
# 막대 조각: 너비 1,2,4..128 (E310~E317)
for i in range(8):
    w=1<<i;im=new(w,6);d=ImageDraw.Draw(im)
    for y,c in enumerate(('#C9FBFF','#7CEBFF','#3FD0F7','#27B2EA','#1C8FD0','#176FAE')): d.line((0,y,w-1,y),fill=H(c))
    save(im,f'assets/cbv/textures/font/passbar_{i}.png');prov.append({'type':'bitmap','file':f'cbv:font/passbar_{i}.png','height':6,'ascent':13-(17+18*4+7),'chars':[chr(0xE310+i)]})
json.dump(prov,open(os.path.dirname(O[:-1])+'/prov.json','w'))
# ---------- 아이콘 ----------
IC={}
def ticket(a,b,hi,st):
    def f(R,P,L,E,im):
        R(1,4,14,11,a);R(1,4,14,4,hi);R(1,11,14,11,b);R(10,4,10,11,b)
        for y in(5,7,9): R(10,y,10,y,a)
        for x,y in((1,7),(1,8),(14,7),(14,8)): im.putpixel((x,y),(0,0,0,0))
        P([(5,5),(6,7),(8,7),(7,8),(8,10),(5,9),(3,10),(4,8),(3,7),(4,7)],st)
    return ic(f)
IC['ticket']=ticket('#C7D3EE','#8494C4','#FFFFFF','#5A6CB0');IC['ticket_gold']=ticket('#FFC83D','#C4830F','#FFF0A6','#FFFFFF')
def f(R,P,L,E,im):
    R(2,7,13,13,'#E23A6E');R(2,13,13,13,'#A81F4C');R(1,5,14,7,'#FF6C98');R(7,5,8,13,'#FFD84D');E(3,1,7,5,'#FFD84D');E(8,1,12,5,'#FFD84D');R(5,3,5,3,'#A8741A');R(10,3,10,3,'#A8741A')
IC['gift']=ic(f)
def f(R,P,L,E,im):
    R(3,2,12,13,'#FBEFCF');R(2,1,13,2,'#C99648');R(2,13,13,14,'#C99648')
    for y,c in((5,'#3FA45C'),(8,'#3FA45C'),(11,'#B9A67E')): R(4,y,5,y,c);R(7,y,11,y,'#8A7650')
IC['scroll']=ic(f)
def f(R,P,L,E,im):
    for i in range(8):
        a=i*math.pi/4;L((7.5,7.5,7.5+7*math.cos(a),7.5+7*math.sin(a)),'#FF9F1C',1)
    E(3,3,12,12,'#FFC93C');E(4,4,9,9,'#FFE27A')
IC['sun']=ic(f)
def f(R,P,L,E,im):
    R(2,3,13,13,'#F6F8FF');R(2,3,13,5,'#6A4FD0');R(4,1,5,3,'#B9C4E8');R(10,1,11,3,'#B9C4E8')
    for y in(7,9,11):
        for x in(4,7,10): R(x,y,x+1,y,'#8FA0D8')
    R(10,11,11,11,'#FF5C8A')
IC['week']=ic(f)
def f(R,P,L,E,im):
    for x,y in((3,9),(8,9),(5,5)): E(x-1,y,x+6,y+4,'#C4830F');E(x-1,y-1,x+6,y+3,'#FFC83D');R(x+1,y,x+3,y,'#FFF0A6')
IC['won']=ic(f)
def f(R,P,L,E,im):
    P([(8,1),(12,6),(9,14),(6,14),(4,6)],'#C77DFF');P([(8,1),(8,14),(6,14),(4,6)],'#E7B8FF');P([(8,1),(12,6),(8,7)],'#9D4EDD');R(6,5,6,8,'#FFFFFF')
IC['shard']=ic(f)
def chk(bg,fg):
    def f(R,P,L,E,im): E(1,1,14,14,bg);L((4,8,7,11),fg,2);L((7,11,12,5),fg,2)
    return ic(f)
IC['check']=chk('#3DBE6B','#FFFFFF');IC['done']=chk('#FFC83D','#7A4712')
def lock(a,b,hi):
    def f(R,P,L,E,im):
        E(4,1,11,9,hi);E(6,3,9,8,'#000000');R(3,7,12,14,a);R(3,14,12,14,b);R(3,7,12,7,hi);R(7,9,8,12,'#2A1758')
        for y in range(3,7):
            for x in(6,7,8,9): im.putpixel((x,y),(0,0,0,0))
    return ic(f)
IC['lock_free']=lock('#A9B6DC','#7382B4','#DDE5FA');IC['lock_gold']=lock('#FFC83D','#C4830F','#FFF0A6')
def flag(a,b,hi,crown):
    def f(R,P,L,E,im):
        P([(2,1),(13,1),(13,14),(7.5,10),(2,14)],a);R(2,1,13,2,hi);L((13,3,13,13),b)
        if crown: P([(4,8),(4,4),(6,6),(7.5,3),(9,6),(11,4),(11,8)],'#FFFFFF')
        else: P([(7.5,3),(9,6),(11,6),(9,8),(7.5,9),(6,8),(4,6),(6,6)],'#FFFFFF')
    return ic(f)
IC['row_free']=flag('#7F93D0','#56679C','#C7D3EE',0);IC['row_gold']=flag('#F0A71E','#A86A10','#FFE39A',1)
NUM={'ticket':9300,'ticket_gold':9301,'gift':9302,'scroll':9303,'sun':9304,'week':9305,'won':9306,'shard':9307,'check':9308,'lock_free':9309,'lock_gold':9310,'row_free':9311,'row_gold':9312,'done':9313}
assert set(NUM)==set(IC)
DG={'0':'###,#.#,#.#,#.#,###','1':'.#.,##.,.#.,.#.,###','2':'###,..#,###,#..,###','3':'###,..#,.##,..#,###','4':'#.#,#.#,###,..#,..#','5':'###,#..,###,..#,###','6':'###,#..,###,#.#,###','7':'###,..#,..#,.#.,.#.','8':'###,#.#,###,#.#,###','9':'###,#.#,###,..#,###'}
def badge(n,on):
    a,b,hi,ln,tx=('#FFC83D','#C4830F','#FFF4BE','#5A3206','#5A2A00') if on else ('#8E86B8','#645B92','#BDB6DE','#251A48','#FFFFFF')
    im=new(16,16);d=ImageDraw.Draw(im);hexa=lambda k:[(4+k,1+k),(11-k,1+k),(15-k,7.5),(11-k,14-k),(4+k,14-k),(k,7.5)]
    d.polygon(hexa(0),fill=H(ln));d.polygon(hexa(1),fill=H(b));d.polygon([(5,2),(10,2),(13,7),(2,7)],fill=H(hi));d.polygon([(5,4),(10,4),(12,7),(10,11),(5,11),(3,7)],fill=H(a))
    s=str(n);w=len(s)*4-1;x=(16-w)//2
    for ch in s:
        for yy,r in enumerate(DG[ch].split(',')):
            for xx,c in enumerate(r):
                if c=='#': im.putpixel((x+xx,5+yy),H(tx))
        x+=4
    return im
ov=[]
def item(n,im,cmd): save(im,f'assets/cbv/textures/item/pass/{n}.png');js({'parent':'minecraft:item/generated','textures':{'layer0':f'cbv:item/pass/{n}'}},f'assets/cbv/models/item/pass/{n}.json');ov.append((cmd,f'cbv:item/pass/{n}'))
for n,im in IC.items(): item(n,center(im),NUM[n])
for n in range(1,21): item(f'level_{n}',badge(n,0),9320+n);item(f'level_{n}_on',badge(n,1),9340+n) if n<20 else None
def over(vid,tex,l): js({'parent':'minecraft:item/generated','textures':{'layer0':tex},'overrides':[{'predicate':{'custom_model_data':c},'model':m} for c,m in sorted(l)]},f'assets/minecraft/models/item/{vid}.json')
over('paper','minecraft:item/paper',ov)
# ---------- 재화: 투지의 증표, 탐험 주화, 수확 메달 ----------
CO={}
def f(R,P,L,E,im):
    P([(7.5,0),(14,3),(13,10),(7.5,15),(2,10),(1,3)],'#C4263A');P([(7.5,2),(12,4),(11,9),(7.5,13),(4,9),(3,4)],'#F0505F');L((4,4,10,10),'#FFFFFF');L((11,4,5,10),'#FFFFFF');R(7,6,8,7,'#FFD84D')
CO['battle']=ic(f)
def f(R,P,L,E,im):
    E(1,1,14,14,'#1E7FA8');E(2,2,13,13,'#58C4E8');E(4,4,11,11,'#2F9CC6');P([(7.5,3),(9,7.5),(6,7.5)],'#FF5C5C');P([(7.5,12),(9,7.5),(6,7.5)],'#FFFFFF');L((4,3,6,2),'#D8F6FF')
CO['explore']=ic(f)
def f(R,P,L,E,im):
    P([(4,0),(7,0),(8,5),(5,6)],'#3FA45C');P([(11,0),(8,0),(7,5),(10,6)],'#2A7F44');E(2,4,13,15,'#C4830F');E(3,5,12,14,'#FFC83D');L((7.5,7,7.5,13),'#8A5A0C')
    for y in(8,10): R(5,y,6,y,'#8A5A0C');R(9,y,10,y,'#8A5A0C')
CO['harvest']=ic(f)
for (n,im),(vid,c) in zip(CO.items(),(('prize_pottery_sherd',7801),('explorer_pottery_sherd',7802),('sheaf_pottery_sherd',7803))):
    save(center(im),f'assets/cbv/textures/item/coin_{n}.png');js({'parent':'minecraft:item/generated','textures':{'layer0':f'cbv:item/coin_{n}'}},f'assets/cbv/models/item/coin_{n}.json');over(vid,f'minecraft:item/{vid}',[(c,f'cbv:item/coin_{n}')])
# ---------- 모자: 색판 하나와 네모 상자들 ----------
PAL={}
def pal(c):
    if c not in PAL: PAL[c]=len(PAL)
    return PAL[c]
def hat(n,boxes):
    els=[]
    for x0,y0,z0,x1,y1,z1,c in boxes: els.append((x0,y0,z0,x1,y1,z1,pal(c)))
    return n,els
R1,R2,W_,G1,G2='#D9323E','#A8202C','#F7F4EE','#FFC83D','#D08E12'
H1=hat('hat_cap',[(3,0,3,13,5,13,R1),(4,5,4,12,6.5,12,R1),(2.6,0,-2,13.4,1,3,R2),(3.4,1,2.6,12.6,5,3,W_),(6.5,1.8,2.2,9.5,4.4,2.7,'#2F6FD0'),(7.2,6.5,7.2,8.8,7.2,8.8,W_),(12.9,1,5,13.2,3,11,W_),(2.8,1,5,3.1,3,11,W_)])
fl=[];GR=('#3F9E4C','#2F7F3C');FC=('#FF7FB0','#FFD84D','#FFFFFF','#B48CFF','#FF9E5E')
ring=[(2,2),(5,1.4),(8,1.2),(11,1.4),(14,2),(14.6,5),(14.8,8),(14.6,11),(14,14),(11,14.6),(8,14.8),(5,14.6),(2,14),(1.4,11),(1.2,8),(1.4,5)]
fl+=[(2,0,2,14,2,3,GR[0]),(2,0,13,14,2,14,GR[0]),(2,0,3,3,2,13,GR[1]),(13,0,3,14,2,13,GR[1])]
for i,(x,z) in enumerate(ring):
    s=1.5 if i%2==0 else 1.1;fl.append((x-s,.6,z-s,x+s,.6+2*s*.8,z+s,FC[i%5]));fl.append((x-.5,.6+2*s*.8,z-.5,x+.5,.9+2*s*.8,z+.5,G1 if FC[i%5]!=G1 and i%5!=1 else '#E07B1A'))
H2=hat('hat_flower',fl)
N1,N2='#2F3C9E','#24307F'
H3=hat('hat_wizard',[(-1,0,-1,17,1,17,N2),(3,1,3,13,3,13,G1),(3.2,3,3.2,12.8,6,12.8,N1),(4.5,6,4.5,11.5,9.5,11.5,N1),(6,9.5,6.4,10.8,12.5,11.2,N2),(7.4,12.5,8.4,10.6,14.8,11.6,N1),(8.6,14.8,10.4,10.8,16.4,12.6,G1),(6.8,1,2.4,9.2,3.4,3,'#FFF4BE'),(4.8,4.2,2.9,5.8,5.2,3.2,'#FFF4BE'),(10.4,4.6,2.9,11.2,5.4,3.2,'#FFF4BE'),(6,7.6,4.2,7,8.6,4.5,'#FFF4BE')])
cr=[(2.6,0,2.6,13.4,2.6,3.6,G1),(2.6,0,12.4,13.4,2.6,13.4,G1),(2.6,0,3.6,3.6,2.6,12.4,G2),(12.4,0,3.6,13.4,2.6,12.4,G2)]
for x in(2.6,7.1,11.6):
    for z in(2.6,7.1,11.6):
        if x==7.1 and z==7.1: continue
        cr+=[(x,2.6,z,x+1.8,5.4 if 7.1 in(x,z) else 4.4,z+1.8,G1),(x+.4,5.4 if 7.1 in(x,z) else 4.4,z+.4,x+1.4,6.4 if 7.1 in(x,z) else 5.4,z+1.4,'#FFF4BE')]
cr+=[(7,.6,2.2,9,2.1,2.7,'#E83A6E'),(4,.7,2.3,5.2,1.9,2.7,'#3FA9F5'),(10.8,.7,2.3,12,1.9,2.7,'#3FA9F5')]
H4=hat('hat_crown',cr)
P_=new(16,16)
for c,i in PAL.items():
    a=H(c)
    for x in range(2):
        for y in range(2):P_.putpixel((i%8*2+x,i//8*2+y),a)
save(P_,'assets/cbv/textures/item/pass/hats.png')
HEAD={'hat_cap':([0,14.7,0],[1.4]*3),'hat_flower':([0,12.7,0],[1.15]*3),'hat_wizard':([0,15.4,0],[1.15]*3),'hat_crown':([0,13.9,0],[1.3]*3)}   # 머리(12.8칸)를 덮는 크기와 높이
hats=[]
for k,(n,els) in enumerate((H1,H2,H3,H4)):
    E=[]
    for x0,y0,z0,x1,y1,z1,i in els:
        u,v=i%8*2,i//8*2;uv=[u+.5,v+.5,u+1.5,v+1.5]
        E.append({'from':[x0,y0,z0],'to':[x1,y1,z1],'faces':{q:{'uv':uv,'texture':'#0'} for q in('north','south','east','west','up','down')}})
    js({'textures':{'0':'cbv:item/pass/hats','particle':'cbv:item/pass/hats'},'elements':E,'display':{
        'head':dict(zip(('translation','scale'),HEAD[n])),'gui':{'rotation':[25,205,0],'translation':[0,1 if n=='hat_wizard' else 3,0],'scale':[.72]*3 if n!='hat_wizard' else [.62]*3},
        'ground':{'translation':[0,3,0],'scale':[.5]*3},'fixed':{'rotation':[0,180,0],'scale':[.8]*3},
        'thirdperson_righthand':{'translation':[0,3,1],'scale':[.5]*3},'firstperson_righthand':{'rotation':[0,20,0],'translation':[1,4,0],'scale':[.6]*3}}},f'assets/cbv/models/item/pass/{n}.json');hats.append((7901+k,f'cbv:item/pass/{n}'))
over('globe_banner_pattern','minecraft:item/globe_banner_pattern',hats)
if __name__=='__main__':
    c=Image.new('RGBA',(1000,1000),H('#CBBCF0'));L=list(IC.values())+[badge(3,0),badge(3,1),badge(12,0),badge(12,1)]+list(CO.values())
    for i,m in enumerate(L): c.alpha_composite(m.resize((80,80),0),(10+i%8*90,10+i//8*90))
    f=frame(6);c.alpha_composite(f.resize((f.width*2,f.height*2),0),(10,390));c.save('/tmp/bp/sheet.png')

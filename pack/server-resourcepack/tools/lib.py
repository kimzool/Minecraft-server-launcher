from PIL import Image,ImageDraw,ImageFont
import math
T='/tmp/mc/a/assets/minecraft/textures/'
UF=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont_jp.otf',16)
def H(s,a=255): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in(0,2,4))+(a,)
def new(w,h): return Image.new('RGBA',(w,h),(0,0,0,0))
def rr(d,x0,y0,x1,y1,c,k=2):
    """모서리를 k 칸 깎은 네모 (끝 포함)"""
    for y in range(y0,y1+1):
        e=min(y-y0,y1-y); s=max(0,k-e)
        d.line((x0+s,y,x1-s,y),fill=c)
def grad(im,box,a,b,k=0,dither=False):
    x0,y0,x1,y1=box;px=im.load()
    for y in range(y0,y1+1):
        e=min(y-y0,y1-y);s=max(0,k-e);n=max(1,y1-y0);f=(y-y0)/n
        f=round(f*8)/8
        c=tuple(round(a[i]*(1-f)+b[i]*f) for i in range(3))+(255,)
        for x in range(x0+s,x1-s+1):px[x,y]=c
def ball(im,cx,cy,r,top,line=(24,24,30,255),low=(245,245,248,255),stripe=None):
    px=im.load()
    for y in range(-r,r+1):
        for x in range(-r,r+1):
            q=math.hypot(x,y)
            if q>r+.3: continue
            if q>r-.8:c=line
            elif abs(y)<=max(0,r//7): c=line
            elif y<0:
                c=top
                if stripe and r*.25<abs(x)<r*.62: c=stripe
                if x+y<-r*1.05: c=tuple(min(255,v+45) for v in c[:3])+(255,)
            else: c=low if x-y>-r*1.1 or 1 else low
            if y>0 and x+y>r*.85 and q<=r-.8: c=tuple(int(v*.82) for v in c[:3])+(255,)
            q2=math.hypot(x,y)
            if q2<=r*.34: c=line
            if q2<=r*.2: c=(255,255,255,255)
            if 0<=cx+x<im.width and 0<=cy+y<im.height: px[cx+x,cy+y]=c
def tex(n):
    im=Image.open(T+n+'.png').convert('RGBA');return im.crop((0,0,16,16))
def cube(top,side,tint=None):
    a=tex('block/'+top);b=tex('block/'+side)
    if tint:
        a=Image.composite(Image.new('RGBA',(16,16)),a,Image.new('L',(16,16),0));p=a.load()
        for y in range(16):
            for x in range(16):p[x,y]=tuple(int(p[x,y][i]*tint[i]/255) for i in range(3))+(255,)
    S=64;o=new(S,S)
    # 간단한 등각 투영
    def face(t,f,s):
        q=t.resize((32,32),0);p=q.load();op=o.load()
        for v in range(64):
            for u in range(64):
                c=p[u//2,v//2]
                if c[3]<128: continue
                x,y=f(u/64,v/64);op[min(S-1,int(x)),min(S-1,int(y))]=tuple(int(k*s) for k in c[:3])+(255,)
    face(a,lambda u,v:(32+(u-v)*28,4+(u+v)*14),1)
    face(b,lambda u,v:(4+u*28,18+u*14+v*30),.8)
    face(b,lambda u,v:(32+u*28,32-u*14+v*30),.6)
    return o
def text(im,x,y,s,c,k=4,bold=False,shadow=None):
    """k 배 그림에 마인크래프트 한글(8px 높이 = unifont 절반)로 적기"""
    d=ImageDraw.Draw(im);f=ImageFont.truetype(UF.path,8*k)
    d.fontmode='1'
    for o in((0,k//2) if bold else (0,)):
        if shadow: d.text((x*k+o+k//2,y*k+k//2),s,font=f,fill=shadow)
    for o in((0,k//2) if bold else (0,)): d.text((x*k+o,y*k),s,font=f,fill=c)
def tw(s,k=4):return ImageFont.truetype(UF.path,8*k).getlength(s)/k

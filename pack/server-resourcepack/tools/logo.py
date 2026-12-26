from lib import *
F16=ImageFont.truetype(UF.path,16)
def syl(ch,c,ol='#1B1420',hi=None,w=2):
    """16칸 한글을 두껍게 하고 테두리를 둘러요"""
    m=Image.new('L',(20,20),0);d=ImageDraw.Draw(m);d.fontmode='1'
    for i in range(w): d.text((2+i,1),ch,font=F16,fill=255)
    im=new(20,20);p=im.load();q=m.load()
    for y in range(20):
        for x in range(20):
            if q[x,y]: p[x,y]=H(hi if hi and y<9 else c)
            elif any(0<=x+a<20 and 0<=y+b<20 and q[x+a,y+b] for a in(-1,0,1) for b in(-1,0,1)): p[x,y]=H(ol)
    return im.crop(im.getbbox())
def bigball(r,top,kind=''):
    """지름 2r+2, 가운데가 비어 글자를 넣을 수 있는 볼"""
    S=2*r+2;im=new(S,S);p=im.load();c=(S-1)/2
    for y in range(S):
        for x in range(S):
            u,v=x-c,y-c;q=math.hypot(u,v)
            if q>r+.5: continue
            if q>r-.6: p[x,y]=H('#1B1420');continue
            if abs(v)<1.1: p[x,y]=H('#1B1420');continue
            if v<0:
                k=H(top)
                if kind=='ultra' and r*.36<abs(u)<r*.70: k=H('#FFD21F')
                if kind=='great' and abs(u)>r*.45 and v<-abs(u)*.35+1 and v>-abs(u)*1.15: k=H('#E5383B')
                if kind=='master' and (abs(abs(u)-r*.55)**2+(v+r*.55)**2)**.5<r*.24: k=H('#FF7BC0')
                if u+v<-r*1.02: k=tuple(min(255,t+50) for t in k[:3])+(255,)
                if u-v*.2>r*.78: k=tuple(int(t*.78) for t in k[:3])+(255,)
            else:
                k=H('#F6F7FB')
                if u+v>r*.80: k=H('#C6CCDA')
            p[x,y]=k
    return im
def paste(im,a,x,y): im.alpha_composite(a,(int(x),int(y)))
def A():
    r=14;im=new(3*34,31)
    for i,(ch,t,k) in enumerate((('김','#E5383B',''),('줄','#2B2E3B','ultra'),('몬','#7B3FC4','master'))):
        b=bigball(r,t,k);paste(im,b,i*34+2,0);g=syl(ch,'#FFFFFF');paste(im,g,i*34+2+15-g.width/2,15-g.height/2)
    return im
def B():
    b=bigball(17,'#2B2E3B','ultra');im=new(118,38);paste(im,b,41,0)
    for i,ch in enumerate('김줄몬'):
        g=syl(ch,'#F5B800',hi='#FFE97A',ol='#14151C',w=2);g=g.resize((g.width*3//2,g.height*3//2),0) if 0 else g
        paste(im,g,59+(i-1)*(24)-g.width/2,19-g.height/2+(4 if 0 else 0))
    d=ImageDraw.Draw(im)
    for x0,x1 in((4,20),(97,113)): d.line((x0,18,x1,18),fill=H('#14151C'),width=3);d.line((x0+1,18,x1-1,18),fill=H('#FFD21F'))
    return im
def C():
    im=new(170,27);d=ImageDraw.Draw(im)
    rr(d,0,3,169,24,H('#4A0A12'),5);rr(d,1,4,168,23,H('#F2656B'),5);rr(d,2,6,168,23,H('#D92E3A'),4);rr(d,62,7,164,20,H('#4A0A12'),2);rr(d,63,8,163,19,H('#CFEFF7'),1)
    paste(im,bigball(11,'#2B2E3B','ultra'),2,2)
    x=27
    g=[syl(c,'#FFFFFF',ol='#4A0A12',w=1) for c in '김줄몬']
    f=ImageFont.truetype(UF.path,16);d.fontmode='1'
    m=new(60,16);dd=ImageDraw.Draw(m);dd.fontmode='1'
    return im

"""기본 화면(체력, 배고픔, 경험치, 날씨, 하늘). pack.py 다음에 돌려요: 결과는 out/ 에 더해져요."""
from lib import *
import os,random
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/assets/minecraft/textures/')
def save(im,p): os.makedirs(os.path.dirname(OUT+p),exist_ok=True);im.save(OUT+p)
SP='gui/sprites/hud/'
BALL='''
..#####..
.#TtTTT#.
#TtTTTTD#
#TTT#TTD#
####W####
#WWW#WWS#
#WWWWWWS#
.#WWWSS#.
..#####..'''.strip().split('\n')
def ballsp(top,hi,lo,w='#FFFFFF',s='#C9D0DE',ln='#1A1A24',half=False,empty=False):
    im=new(9,9)
    for y,r in enumerate(BALL):
        for x,c in enumerate(r):
            if c=='.' : continue
            if empty: c='#' if c=='#' and (x in(0,8) or y in(0,8) or BALL[y][x]=='#' and (y in(1,7) )) else 'e'
            if half and x>4: continue
            im.putpixel((x,y),H({'#':ln,'T':top,'t':hi,'D':lo,'W':w,'S':s,'e':'#3A3D4C'}[c]))
    return im
KIND={'':('#E5383B','#FF9A9C','#B0222B'),'poisoned_':('#8BB72E','#C8E86E','#5E8218'),'withered_':('#3C3F4E','#71768C','#24262F'),'frozen_':('#59C7F0','#C2F0FF','#2E93C4'),'absorbing_':('#F7C325','#FFEFA0','#C68E0C')}
for hc in('','hardcore_'):
    for k,(t,h,l) in KIND.items():
        for half in(0,1):
            n=f'{k}{hc}{"half" if half else "full"}'
            save(ballsp(t,h,l,half=half),f'{SP}heart/{n}.png')
            save(ballsp(*(tuple(min(255,int(v*.5+128)) for v in H(c)[:3]) for c in(t,h,l)),half=half) if 0 else ballsp('#FFC9CA','#FFFFFF','#F2A3A6',half=half),f'{SP}heart/{n}_blinking.png')
    c='container'+('_hardcore' if hc else '')
    save(ballsp('','','',empty=True),f'{SP}heart/{c}.png');save(ballsp('','','',empty=True,ln='#FFFFFF'),f'{SP}heart/{c}_blinking.png')
save(ballsp('','','',empty=True),SP+'heart/vehicle_container.png')
for h in(0,1): save(ballsp('#3568D4','#8FB4FF','#234BA3',half=h),SP+f'heart/vehicle_{"half" if h else "full"}.png')
# 배고픔: 오랭열매
BERRY='''
...##GG..
..#GgG#..
.#BbBBB#.
#BbBBBBD#
#BbBBBBD#
#BBBBBBD#
#BBBBBDD#
.#BBDDD#.
..#####..'''.strip().split('\n')
def berry(b,hi,lo,half=False,empty=False,g='#4CC46C'):
    im=new(9,9)
    for y,r in enumerate(BERRY):
        for x,c in enumerate(r):
            if c=='.' or (half and x<4): continue
            if empty: c='#' if c=='#' else 'e'
            im.putpixel((x,y),H({'#':'#1A1A24','G':g,'g':'#2A8F48','B':b,'b':hi,'D':lo,'e':'#3A3D4C'}[c]))
    return im
for suf,c in(('',('#4C86F0','#B5D2FF','#2C57B5')),('_hunger',('#9AA83A','#D9E588','#667020'))):
    save(berry(*c),SP+f'food_full{suf}.png');save(berry(*c,half=True),SP+f'food_half{suf}.png');save(berry(*c,empty=True),SP+f'food_empty{suf}.png')
# 방어력: 도감 색 방패
AR='''
.##...##.
#Bc###BD#
#BcBBBBD#
#BcBBBBD#
.#cBBBD#.
.#cBBBD#.
.#BBBBD#.
.#BBBDD#.
..#####..'''.strip().split('\n')
for n in('full','half','empty'):
    im=new(9,9)
    for y,r in enumerate(AR):
        for x,c in enumerate(r):
            if c=='.':continue
            if c!='#' and (n=='empty' or n=='half' and x>4): c='e'
            im.putpixel((x,y),H({'#':'#1A1A24','B':'#9FB4CC','c':'#E8F1FB','D':'#64798F','e':'#3A3D4C'}[c]))
    save(im,SP+f'armor_{n}.png')
# 경험치: 포켓몬 경험치 막대
def bar(fill):
    im=new(182,5);d=ImageDraw.Draw(im);d.rectangle((1,0,180,4),fill=H('#14202B'));d.rectangle((0,1,181,3),fill=H('#14202B'))
    if fill:
        for y,c in((1,'#9BEBFF'),(2,'#3FC3F5'),(3,'#1C86C9')): d.line((1,y,180,y),fill=H(c))
    else:
        for y,c in((1,'#3B4D5E'),(2,'#4A5F73'),(3,'#3B4D5E')): d.line((1,y,180,y),fill=H(c))
    for i in range(1,10): d.line((i*18+1,1,i*18+1,3),fill=H('#14202B',150 if not fill else 255) if not fill else H('#1670AD'))
    return im
save(bar(0),SP+'experience_bar_background.png');save(bar(1),SP+'experience_bar_progress.png')
# ---------- 날씨 ----------
random.seed(7)
im=new(64,256);p=im.load()
for i in range(46):
    x=random.randrange(64);y=random.randrange(256);n=random.randint(12,30);a=random.randint(70,130)
    for k in range(n): p[x,(y+k)%256]=(200,226,255,int(a*(.35+.65*k/n)))
save(im,'environment/rain.png')
im=new(64,256);p=im.load();F=[(0,0,235),(1,0,170),(-1,0,170),(0,1,170),(0,-1,170)]
for i in range(70):
    x=random.randrange(64);y=random.randrange(256);big=random.random()<.4
    for dx,dy,a in(F if big else F[:1]): p[(x+dx)%64,(y+dy)%256]=(255,255,255,a)
save(im,'environment/snow.png')
# ---------- 해, 달 (더하기로 그려져서 검정은 안 보여요) ----------
S=64;im=Image.new('RGB',(S,S));p=im.load()
for y in range(S):
    for x in range(S):
        u,v=x-31.5,y-31.5;q=math.hypot(u,v)
        if q<10.5: p[x,y]=(255,240,170) if q<8.5 else (255,190,40)
        elif q<30:
            f=(1-(q-10.5)/19.5)**2;f=round(f*8)/8;p[x,y]=(int(70*f),int(48*f),int(10*f))
save(im,'environment/sun.png')
M=64;im=Image.new('RGB',(M*4,M*2))
for ph in range(8):
    ox,oy=ph%4*M,ph//4*M
    for y in range(M):
        for x in range(M):
            u,v=x-31.5,y-31.5;q=math.hypot(u,v)
            if q>22: continue
            if q<11.5:
                w=math.sqrt(max(0,11.5**2-v*v));k=math.cos(ph*math.pi/4)*w     # 밝은 쪽 경계
                lit=(u>-k) if ph<4 else (u<k)
                if ph==0: lit=True
                if ph==4: lit=False
                c=(236,240,255) if lit else (30,34,52)
                if lit and any(math.hypot(u-a,v-b)<r for a,b,r in((-4,-3,2.6),(3,4,3.1),(5,-5,1.7),(-3,6,1.5))): c=(196,204,232)
                im.putpixel((ox+x,oy+y),c)
            else:
                f=(1-(q-11.5)/10.5)**2*(.35 if ph==4 else .3+.7*(1+math.cos(ph*math.pi/4))/2);f=round(f*8)/8;im.putpixel((ox+x,oy+y),(int(60*f),int(75*f),int(120*f)))
save(im,'environment/moon_phases.png')
# ---------- 구름: 원래 구름 사이에 몬스터볼 모양 몇 개 ----------
im=Image.open('/tmp/mc/a/assets/minecraft/textures/environment/clouds.png').convert('RGBA');p=im.load()
C='''
...#####...
..#######..
.#########.
####...####
###..#..###
...#####...
###..#..###
####...####
.#########.
..#######..
...#####...'''.strip().split('\n')
for cx,cy in((20,30),(95,70),(170,25),(225,110),(60,150),(140,190),(210,215)):
    for y in range(-2,len(C)+2):
        for x in range(-2,len(C[0])+2):
            on=0<=y<len(C) and 0<=x<len(C[0]) and C[y][x]=='#';p[(cx+x)%256,(cy+y)%256]=(255,255,255,255) if on else (255,255,255,0)
save(im,'environment/clouds.png')
# ---------- 다른 사람이 만든 팩에서 필요한 것만 ----------
import zipfile,glob
def take(zf,ok,credit):
    z=zipfile.ZipFile(zf);n=0
    for i in z.namelist():
        if i.endswith('/') or not ok(i): continue
        q=os.path.join(os.path.dirname(OUT),'..','..','..',i);q=os.path.normpath(q);os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(z.read(i));n+=1
    print(credit,n)
take(glob.glob('/tmp/dl/Better-Leaves*')[0],lambda n:n.split('/')[1:2] and n.split('/')[1] in('minecraft','cobblemon','betterleaves'),'Better Leaves')
take(glob.glob('/tmp/dl/Wild*')[0],lambda n:n.startswith('assets/') and '/gui/' not in n and 'eyeblossom' not in n,'Wild Vanilla')
z=zipfile.ZipFile(glob.glob('/tmp/dl/Better-Leaves*')[0]);lic=[n for n in z.namelist() if 'licen' in n.lower() and '/' not in n]
open(os.path.join(os.path.dirname(OUT),'..','..','..','CREDITS_SCENERY.txt'),'w').write('''김줄몬 서버 리소스팩에는 아래 팩의 파일 일부가 들어 있어요.

Better Leaves 9.6 - Motschen (MIT Licence) - https://modrinth.com/mod/better-leaves
  minecraft, cobblemon, betterleaves 부분만 넣었어요.
Wild Vanilla v1.0 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/) - https://modrinth.com/resourcepack/wildvanilla (erikoussoren)
  시작 화면 그림과 1.21.4 전용 꽃은 빼고 넣었어요.

'''+(z.read(lic[0]).decode() if lic else '''MIT License. Copyright (c) Motschen
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
'''))

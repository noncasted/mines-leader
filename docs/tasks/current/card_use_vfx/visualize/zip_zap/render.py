# /// script
# dependencies = ["pillow"]
# ///
from PIL import Image,ImageDraw
from math import sin,cos,pi,hypot
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
P=Path('parts/apollo.txt').read_text().split()
navy,deep,blue,cyan,mint,white,ink,gold,sun,pink,violet=[P[i] for i in [0,1,3,4,5,45,36,22,23,35,32]]
def extract(name,w,h,count,columns,ramp):
    src=Image.open('parts/'+name+'.png').convert('RGB')
    frames=[]
    for i in range(count):
        x=6+i%columns*(2*w+6)
        y=20+i//columns*(2*h+20)
        a=src.crop((x,y,x+2*w,y+2*h)).resize((w,h),0)
        out=Image.new('RGBA',a.size)
        d=ImageDraw.Draw(out)
        for j in range(h):
            for k in range(w):
                rgb=a.getpixel((k,j))
                if rgb in [(30,30,40),(40,40,54),(14,14,18)]:continue
                l=sum(rgb)
                d.point((k,j),ramp[sum(l>v for v in [110,220,350,490,630,730])])
        frames.append(out)
    return frames
cool=[ink,navy,deep,blue,cyan,mint,white]
warm=[ink,P[18],P[20],P[29],gold,sun,white]
zap=extract('zap_hit',70,52,10,6,cool)
static=extract('lightning_arcs',43,49,12,8,cool)
orb=extract('magic_orb',54,25,8,8,[ink,P[30],P[31],P[32],P[34],pink,white])
burst=extract('crackle_burst',83,92,16,5,warm)
star=extract('hit_star',45,43,6,6,cool)
tiles=Image.open('parts/tiles.png').convert('RGBA')
closed=tiles.crop((67,19,79,31))
opened=tiles.crop((51,19,63,31))
flag=tiles.crop((2,19,14,31))
nums=['','010110010010010010111','111001001111100100111','111001001111001001111','101101101111001001001','111100100111001001111','111100100111101101111','111001001010010010010','111101101111101101111']
def center(p):return (12*p[0]+6,12*p[1]+6)
route=[(3,5),(5,4),(7,5)]
flags={(2,2),(9,2),(5,7)}
live=flags|{(1,6),(9,6),(4,1),(7,1),(1,3),(9,4)}
before={(x,y) for y,(a,b) in enumerate([(4,5),(3,6),(3,7),(2,8),(2,8),(4,6),(5,5),(9,1),(9,1)]) for x in range(a,b+1)}-live-set(route)
extra={(2,5),(3,6),(4,6),(6,6),(7,6),(8,5)}
def dist(a,b):return max(abs(a[0]-b[0]),abs(a[1]-b[1]))
def board(frame):
    for x in range(11):
        for y in range(9):
            p=x,y
            delay=0 if p in route else 2
            openNow=frame>=30+delay and p in extra|set(route)
            corner=x*12,y*12
            im.alpha_composite(opened if p in before or openNow else closed,corner)
            if p in flags:im.alpha_composite(flag,corner)
            if p in before or openNow:
                n=sum(dist(p,m)==1 for m in (live if frame>=30 else live|set(route)))
                if n:
                    for j,v in enumerate(nums[n]):
                        if v=='1':d.point((12*x+4+j%3,12*y+2+j//3),sun)
                if openNow and 0<=frame-30-delay<3:
                    col=[mint,cyan,blue][frame-30-delay]
                    d.line((x*12,y*12,x*12+10,y*12),col)
def stamp(a,x,y,w,h=None,ox=.5,oy=.5):
    h=h or w
    im.alpha_composite(a.resize((w,h),0),(round(x-w*ox),round(y-h*oy)))
def point(a,b,u,h=0):
    x,y=a; dx,dy=b[0]-x,b[1]-y
    length=hypot(dx,dy)
    return round(x+dx*u-h*dy/length),round(y+dy*u+h*dx/length)
def flash(p,r,c):
    x,y=p
    d.line((x-r,y,x+r,y),c)
    d.line((x,y-r,x,y+r),c)
    d.rectangle((x-1,y-1,x+1,y+1),white)
def beam(pts,c,m,core=True):
    if len(pts)<2:return
    d.line(pts,navy,4)
    d.line(pts,c,3)
    d.line(pts,m,1)
    if core:flash(pts[-1],2,white)
def tesla(a,b,t):
    # A branch grows from each electrode and makes contact on frame five.
    h=[0,-1,-3,-1,4,2,0,-2,-5,0,3,1,0]
    pts=[point(a,b,i/12,z if t<6 else -z*.67) for i,z in enumerate(h)]
    n=min(6,1+t)
    for ds in [pts,pts[::-1]]:
        if t<7:
            beam(ds[:n+1],blue if t<5 else cyan,white)
        else:d.line(ds[:n+1],cyan if t==7 else deep)
        if 2<=t<7:
            x,y=ds[3]
            sign=1 if ds[0]==a else -1
            d.line([(x,y),(x+3*sign,y+4*sign),(x+1*sign,y+5*sign),(x+4*sign,y+7*sign)],mint)
    if t>=5:stamp(star[t-5],*pts[6],19)
def braid(a,b,t):
    for sign,c,hi in [(1,P[33],pink),(-1,blue,mint)]:
        path=[point(a,b,j/24,sign*9*sin(pi*j/24)) for j in range(25)]
        if sign==-1:path.reverse()
        k=min(24,3*t+1)
        if t<=8:beam(path[max(0,k-18):k+1],c,hi,False)
        if t<=7:
            x,y=path[k]
            if sign==1:stamp(orb[t],x,y,23,11,.76,.5)
            else:stamp(orb[t].transpose(Image.Transpose.FLIP_LEFT_RIGHT),x,y,23,11,.24,.5)
            flash((x,y),3,hi)
    if t>=6:stamp(star[t-6],*point(a,b,.5),18)
def circuit(a,b,t):
    x,y=a; X,Y=b
    sy=1 if Y>y else -1
    for s in [-1,1]:
        pts=[(x,y),(x,y+6*s),(x+12,y+6*s),(x+12,Y+6*s),(X,Y+6*s),(X,Y)]
        path=[]
        for p,q in zip(pts,pts[1:]):
            n=int(hypot(q[0]-p[0],q[1]-p[1]))
            path.extend(point(p,q,i/n) for i in range(n))
        if s==sy:path.reverse()
        k=min(len(path)-1,(t+1)*7)
        d.line(path[:k+1],navy,3)
        d.line(path[:k+1],gold if s==sy else cyan)
        d.line(path[max(0,k-7):k+1],white)
        for j in (6,18,30,42):
            if k>=j:
                X0,Y0=path[j]
                d.rectangle((X0-1,Y0-1,X0+1,Y0+1),sun if s==sy else mint)
                d.point((X0,Y0),ink)
        flash(path[k],2,sun)
    if t>=7:stamp(burst[t-7],*b,25,27,.5,.32)
def storm(a,b,t):
    x,y=a; X,Y=b
    if t<6:
        pts=[a,(x+4,y-8),(x+1,y-8),(x+8,y-18),(x+6,y-19),(x+13,y-25),(X,y-26)]
        beam(pts[:t+2],blue,mint)
    if t>=3:
        pts=[(x+10,y-24),(X-4,Y-33),(X+5,Y-35),(X-3,Y-19),(X+2,Y-20),(X-4,Y-8),b]
        if t%2:pts[3]=(X+1,Y-17)
        k=min(7,(t-2)*2)
        beam(pts[:k],P[32],pink)
        if t>4:
            fork=pts[3]
            d.line([fork,(X+9,Y-15),(X+6,Y-14),(X+12,Y-10)],mint)
        if t>=6:
            beam(pts[2:],blue,white)
            stamp(star[t-6],X,Y,28)
def hit(p,t):
    x,y=p
    if 0<=t<4:
        if mode=='C':
            stamp(burst[t],x,y,32,36,.5,.32)
        else:stamp(zap[t],x,y,30,22,.40,.42)
    if 4<=t and f<30:
        d.rectangle((x-5,y-5,x+4,y+4),outline=blue)
        for sx in (-1,1):
            d.line((x+sx*3,y-1,x+sx*3,y+1),white)
        d.line([(x+1,y-4),(x-1,y),(x+1,y),(x-1,y+3)],sun if mode=='C' else mint)
if __name__=="__main__":
    for mode,slug,send in [('A','tesla',tesla),('B','braid',braid),('C','circuit',circuit),('D','storm',storm)]:
        folder=Path(mode+'_'+slug)
        folder.mkdir(exist_ok=True)
        for f in range(47):
            im=Image.new('RGBA',(132,108),ink);d=ImageDraw.Draw(im)
            board(f)
            for i,p in enumerate(route):
                t=f-6-9*i
                a=center(p)
                if -5<=t<0 and i==0:stamp(static[5+t],*a,17,19)
                if t>=0:hit(a,t)
                if i<2 and 0<=t<9:send(a,center(route[i+1]),t)
                if 28<=f<32:stamp(star[f-28],*a,17)
            im.convert('RGB').save(folder/f'{f:02}.png')

# /// script
# dependencies = ["pillow"]
# ///
from PIL import Image,ImageDraw
from math import sin,cos,pi,hypot
from pathlib import Path
import os
import sys
os.chdir(Path(__file__).parent)
palette=Path('parts/apollo.txt').read_text().split()
navy,ink,scarlet,red,orange,gold,cream,white=palette[36],palette[24],palette[27],palette[28],palette[29],palette[22],palette[23],palette[45]
teal,ice,blue=palette[5],palette[44],palette[3]
def extract(name,w,h,n,cols):
    src=Image.open('parts/'+name+'.png').convert('RGB')
    result=[]
    for i in range(n):
        x=6+i%cols*(2*w+6)
        y=20+i//cols*(2*h+20)
        a=src.crop((x,y,x+2*w,y+2*h)).resize((w,h),0)
        out=Image.new('RGBA',a.size)
        d=ImageDraw.Draw(out)
        for j in range(h):
            for k in range(w):
                r,g,b=a.getpixel((k,j))
                if (r,g,b) in [(30,30,40),(40,40,54),(14,14,18)]:continue
                c=white if b>180 else cream if g>205 else gold if g>145 else orange if g>75 else scarlet if r>115 else ink
                d.point((k,j),c)
        result.append(out)
    return result
star=extract('hit_star',45,43,6,6)
sparks=extract('spark_burst',64,35,8,7)
wave=extract('shockwave_ring',116,50,8,4)
fire=extract('fire_ring',70,48,8,7)
tiles=Image.open('parts/tiles.png').convert('RGBA')
closed=tiles.crop((67,3,79,15))
opened=tiles.crop((51,3,63,15))
flag=tiles.crop((2,19,14,31))
nums=['','010110010010010010111','111001001111100100111','111001001111001001111','101101101111001001001','111100100111001001111','111100100111101101111','111001001010010010010','111101101111101101111']
def center(p):return (12*p[0]+6,12*p[1]+6)
seeds=[(3,5),(6,4),(9,3)]
mines=set(seeds+[(1,2),(4,1),(8,7),(11,5),(1,7),(11,1)])
flags=[seeds[0],(1,2),(8,7)]
field={(x,y) for y,(a,b) in enumerate([(5,6),(3,9),(2,10),(1,10),(1,11),(2,10),(2,10),(4,9),(6,7)]) for x in range(a,b+1)}-mines
field-=set([(4,5),(6,3),(8,3),(2,6),(10,2),(3,6),(7,5)])
times=[7,16,25]
def drawtile(p,fly=0):
    x,y=center(p)
    if p not in visible:
        im.alpha_composite(closed,(x-6,y-6))
        if p in flags:im.alpha_composite(flag,(x-6,y-6))
    else:
        im.alpha_composite(opened,(x-6,y-6))
        v=sum(max(abs(p[0]-i),abs(p[1]-j))==1 for i,j in live)
        if v:
            for i,b in enumerate(nums[v]):
                if b=='1':d.point((x-2+i%3,y-4+i//3),cream)
def stamp(a,x,y,w,h=None):
    if not h:h=w
    im.alpha_composite(a.resize((w,h),0),(round(x)-w//2,round(y)-h//2))
def spark(x,y,r):
    x,y=round(x),round(y)
    d.polygon([(x-r-1,y),(x,y-r-1),(x+r+1,y),(x,y+r+1)],scarlet)
    d.line((x-r-1,y,x+r+1,y),cream)
    d.line((x,y-r-1,x,y+r+1),gold)
    d.rectangle((x-1,y-1,x+1,y+1),white)
def path(a,b):
    pts=[]
    for i in range(37):
        pts.append((a[0]+i,a[1]-6))
    pts.extend((b[0],a[1]-6-i) for i in range(1,7))
    return pts
def send(a,b,t):
    u=t/9
    x,y=a
    if mode=='A':
        pts=path(a,b)
        k=round(42*u)
        d.line((x,y-4,x,y-6),orange)
        for i in range(1,k+1):
            X,Y=pts[i]
            d.line((X,Y-1,X,Y+1),ink)
        for i in range(1,k+1):
            X,Y=pts[i]
            d.point((X,Y),[white,cream,gold,orange,red][min((k-i)//5,4)])
            if k-i<10:d.point((X,Y+1),orange)
            if i%6==0:d.point((X,Y-2-(t+i)%4),orange)
        spark(*pts[k],2)
    if mode=='B':
        for j in range(22,-1,-1):
            s=u-j*.036
            if s<0:continue
            X,Y=round(x+36*s),round(y-12*s-66*s*(1-s))
            r=max(0,3-j//5)
            d.ellipse((X-r,Y-r,X+r,Y+r),[white,cream,gold,orange,red][j//5])
            if j%3==0:d.point((X-1,Y+j//2+2),gold)
        stamp(star[1],X,Y,18)
    if mode=='C':
        for i in range(3):
            s=round(36*u)-i*9
            if s<=0:continue
            color=[cream,orange,scarlet][i]
            for j in range(-s,s+1):
                X,Y=x+round((s*s-j*j)**.5),y+j-s//3
                if abs(j)<s*.56:
                    d.point((X,Y),color)
                    if i==0:d.point((X-1,Y),gold)
    if mode=='D':
        for j in range(round(7*u)):
            X,Y=x+5*(j+1),y-round((j+1)*12/7)
            if j%2==0:
                d.rounded_rectangle((X-4,Y-3,X+4,Y+2),2,ink,ink)
                d.rounded_rectangle((X-3,Y-2,X+3,Y+1),1,ink,cream if j==round(7*u)-1 else palette[42])
                d.line((X-2,Y-2,X+1,Y-2),white)
            else:
                d.line((X-3,Y,X+3,Y-2),ink,4)
                d.line((X-3,Y,X+3,Y-2),palette[43],2)
        spark(x+round(36*u),y-round(12*u),2)
def strike(p,t):
    x,y=center(p)
    if mode=='A':
        if t<5:stamp(star[t],x,y,24)
        stamp(sparks[t],x,y,48,25)
    if mode=='B':
        r=[10,18,24,28,26,21,13,6][t]
        stamp(fire[t],x,y-2,r,round(r*.75))
        if t<4:stamp(star[t],x,y,18)
    if mode=='C':
        stamp(wave[t],x,y,38,34)
    if mode=='D':
        for i in range(4):
            X,Y=round(cos(i*pi/2)),round(sin(i*pi/2))
            r=[11,8,6,5,6,8,10,12][t]
            for j in range(-4,5):
                d.point((x+X*r+j*Y,y+Y*r-j*X),cream if t<5 else orange)
                if abs(j)<3:d.point((x+X*(r+1)+j*Y,y+Y*(r+1)-j*X),gold)
        stamp(sparks[t],x,y,36,21)
def close(p,frompos,t):
    x,y=center(p)
    if t<0:return
    if t<4:
        k=[2,5,9,12][t]
        if mode=='B':
            d.rectangle((x-6,y-6,x+5,y+5),ink)
            im.alpha_composite(closed.resize((12,k),0),(x-6,y-6))
            d.line((x-6,y+k-6,x+5,y+k-6),cream)
        elif mode=='D':
            for j in range(k//2):
                for sign in (-1,1):
                    X=x-6+j if sign==-1 else x+5-j
                    d.line((X,y-6,X,y+5),palette[26])
                    if j==k//2-1:d.line((X,y-6,X,y+5),cream)
        else:
            dx,dy=p[0]-frompos[0],p[1]-frompos[1]
            for j in range(k):
                X,Y=x+dx*(j-6),y+dy*(j-6)
                d.line((X-6*abs(dy),Y-6*abs(dx),X+5*abs(dy),Y+5*abs(dx)),cream if j==k-1 else palette[26])
    if 3<=t<9:
        d.rectangle((x-6,y-6,x+5,y+5),outline=[cream,gold,orange,red,scarlet,palette[25]][t-3])
# Preserve the sprite order serialized by Chain_Reaction.png.meta and the prefab.
if sys.argv[1:] == ['--pack-ember']:
    mode = 'B'
    sheet = Image.new('RGBA', (256, 192))
    index = 0
    for kind, count in [('Aim', 5), ('Impact', 8), ('Shutter', 9), ('Trail', 23)]:
        for t in range(count):
            im = Image.new('RGBA', (36, 36))
            d = ImageDraw.Draw(im)
            p = (1, 1)
            x, y = center(p)
            if kind == 'Aim':
                r = 11 - t
                for i in [-1, 1]:
                    for j in [-1, 1]:
                        X, Y = x + r*i, y + r*j
                        d.line((X-3*i, Y, X, Y, X, Y-3*j), cream)
            elif kind == 'Impact':
                strike(p, t)
            elif kind == 'Shutter':
                close(p, p, t)
                if t >= 3:
                    # After landing the underlying cell supplies its own board colour.
                    d.rectangle((x-5, y-5, x+4, y+4), (0, 0, 0, 0))
            else:
                r = max(0, 3 - t//5)
                color = [white, cream, gold, orange, red][t//5]
                if r:
                    d.ellipse((x-r, y-r, x+r, y+r), color)
                else:
                    d.point((x, y), color)
                if t % 3 == 0:
                    d.point((x-1, y+t//2+2), gold)
                if t == 0:
                    stamp(star[1], x, y, 18)
            half = 6 if kind == 'Shutter' else 16
            tile = im.crop((x-half, y-half, x+half, y+half))
            sheet.alpha_composite(tile, (32 * (index % 8), 32 * (index // 8)))
            index += 1
    sheet.save(Path(__file__).resolve().parents[6] / 'client/Assets/Art/Game/Vfx/Chain_Reaction.png')
    raise SystemExit

for mode,slug in zip('ABCD',['fuse','ember','shock','clamp']):
    folder=Path(mode+'_'+slug)
    folder.mkdir(exist_ok=True)
    for frame in range(52):
        im=Image.new('RGBA',(156,108),ink)
        d=ImageDraw.Draw(im)
        live=mines.copy()
        visible=field.copy()
        moving=[]
        for p,start in zip(seeds,times):
            for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                q=p[0]+dx,p[1]+dy
                if q in field:moving.append((q,p,frame-start-2))
                if frame>=start+5:
                    live.add(q)
                    visible.discard(q)
        for x in range(13):
            for y in range(9):drawtile((x,y))
        for args in moving:close(*args)
        if 2<=frame<7:
            x,y=center(seeds[0])
            r=13-frame
            for i in [-1,1]:
                for j in [-1,1]:
                    X,Y=x+r*i,y+r*j
                    d.line((X-3*i,Y,X,Y,X,Y-3*j),cream)
        for i,(p,start) in enumerate(zip(seeds,times)):
            t=frame-start
            if i<2 and 0<=t<9:send(center(p),center(seeds[i+1]),t)
            if 0<=t<8:strike(p,t)
        im.convert('RGB').save(folder/f'{frame:02}.png')

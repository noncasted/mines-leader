# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render the four Erosion Dozer studies from PixelLab sheets and game tiles."""
from math import sin, cos, pi
import random
from pathlib import Path
import os
from functools import lru_cache
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)
common = Path('../chain_reaction/parts')
P = [ImageColor.getrgb(c) for c in (common/'apollo.txt').read_text().split()]
fire = [36, 26, 27, 28, 29, 22, 23, 45]
dust = [36, 13, 15, 17]
brass = [36, 12, 20, 21, 22, 23, 17, 45]

def frames(name, w, h, count, colors, root=Path('parts'), scale=2):
    src = Image.open(root/(name+'.png')).convert('RGB')
    cols = (src.width-6)//(scale*w+6)
    result = []
    for i in range(count):
        x, y = 6+i%cols*(scale*w+6), 20+i//cols*(scale*h+20)
        result.append(src.crop((x,y,x+scale*w,y+scale*h)).resize((w,h),0))
    bg = {(30,30,40),(40,40,54),(14,14,18)}
    ramp = sorted(set(c for a in result for c in a.get_flattened_data())-bg,key=sum)
    mapping = {c:P[colors[round(i*(len(colors)-1)/(len(ramp)-1))]]+(255,) for i,c in enumerate(ramp)}
    for a in result:
        out = Image.new('RGBA', a.size)
        out.putdata([mapping.get(c,(0,0,0,0)) for c in a.get_flattened_data()])
        yield out

sparks = list(frames('spark_burst',64,35,8,brass,common))

tiles = Image.open(common/'tiles.png').convert('RGBA')
closed, opened, flag = [tiles.crop(box) for box in [(67,19,79,31),(51,19,63,31),(2,19,14,31)]]
digits = ['', '010110010010010010111','111001001111100100111','111001001111001001111',
          '101101101111001001001','111100100111001001111','111100100111101101111',
          '111001001010010010010','111101101111101101111']

initial = (
    "#############",
    "###3222222###",
    "##2#11#11F2##",
    "##211222112##",
    "##211###112##",
    "##2F1###1F2##",
    "##211###112##",
    "##211111112##",
    "##3#11F11#3##",
    "###3222222###",
    "#############",
)
X,Y = 78,54
mine = tiles.crop((35,19,47,31))
ice = [36,1,2,3,4,5,44,45]
chips = list(frames('debris_burst',53,43,12,[36,39,41,43,44]))
flames = list(frames('flame_tongue',46,56,8,fire))
spikes = list(frames('ice_spikes',56,65,14,ice))
swings = [list(frames('heavy_slash',63,94,14,r)) for r in [brass,dust,fire,ice]]

def shared(name):
    src=Image.open('parts/'+name+'.png').convert('RGBA')
    s=src.height
    return [src.crop((x,0,x+s,s)) for x in range(0,src.width,s)]

highlight,rupture,explosion = map(shared,['Highlight_Show','Open','Explosion_Normal'])
raw = Image.open('parts/vein.png').convert('RGB').crop((0,18,102,48))
atlas = Image.new('RGBA',raw.size)
atlas.putdata([c+(255,) if c in P else (0,0,0,0) for c in raw.get_flattened_data()])
ramps = [[36,38,40,41,12,13,22,43,23,45],[36,38,39,40,12,13,41,43,44,45],
         [36,18,26,27,12,13,29,28,22,45],[36,1,2,3,38,41,4,5,44,45]]
@lru_cache(None)
def part(i,k):
    if i==0:
        a = atlas.crop((0,0,26,29))
    else:
        x,y = 30+(i-1)%6*12,(i-1)//6*12
        a = atlas.crop((x,y,x+12,y+12))
        if i>3:a=a.crop(a.getbbox())
    mapping = {P[c]:P[ramps[k][n]] for n,c in enumerate(ramps[0])}
    a.putdata([mapping.get(c[:3],c[:3])+(c[3],) for c in a.get_flattened_data()])
    return a

def put(a,x,y,w=None,h=None,angle=0):
    if w:a = a.resize((w,h or w),0)
    if angle:a=a.rotate(angle,expand=True)
    im.alpha_composite(a,(round(x)-a.width//2,round(y)-a.height//2))

targets = [(X+12,Y),(X+12,Y+12),(X,Y)]
# Frames at 50 fps. Each hit marks a direct tile with a new crack.
contacts = [(19,25,31),(13,27,41),(17,24,29),(15,22,29)]
breaks = [(32,35,39),(19,33,47),(37,40,44),(33,38,43)]
def board(cascade):
    for j,row in enumerate(initial):
        for i,v in enumerate(row):
            x,y = i*12+6,j*12+6
            dx,dy = i-6,j-5
            if (x,y) in targets:continue
            if abs(dx)<=1 and abs(dy)<=1:
                put(opened if cascade>=15 else closed,x,y)
                continue
            put(closed if v in '#F' else opened,x,y)
            if v=='F':put(flag,x,y)
            if v.isdigit():
                update = j==3 and abs(dx)<=1 and cascade>=15
                for l,c in enumerate(digits[1 if update else int(v)]):
                    if c=='1':d.point((x-2+l%3,y-4+l//3-int(update and cascade<19)),P[45 if update and cascade<23 else 23])

def secondary(t):
    if not 0<=t<20:return
    # Exact unmodified shared sprites. Midpoint sampling at catalogue durations.
    sprite=highlight[(2*t+1)*8//30] if t<15 else rupture[(2*(t-15)+1)*9//10]
    for x in [X-12,X,X+12]:
        for y in [Y,Y+12,Y+24]:
            if (x,y) not in targets:put(sprite,x,y)

def swing(k,x,y,t,duration):
    if t< -duration or t>=10:return
    u=max(0,1+t/duration)
    a = 48-130*(1-u**2) if t<=0 else 48-7*t
    r=a*pi/180
    scale=[1.22,.89,1.15,1.16][k]*min(1,(t+duration+1)/4,(10-t)/6)
    w,h = max(1,round(26*scale)),max(1,round(29*scale))
    gx = x+16*scale+10*(1-min(1,u))
    gy = y-2*scale-max(0,t)*1.6-16*(1-min(1,u))
    if k==3 and t<0:
        a=48-15*(1-u)
        r=a*pi/180
        gx=x+16*scale
        gy=y-2*scale-25*(1-u*u)
        for j in range(3):
            put(part(9,k),gx-15+4*j,gy-6-4*j,3,14,angle=28)
    if k==2 and t<0:
        a=48-360*(1-u)
        r=a*pi/180
        gx=x+16*scale-10*(1-u)
        gy=y-2*scale-26*(1-u*u)
        put(flames[(t//2)%8],gx-11*scale*sin(r),gy-11*scale*cos(r)-6,26,31,angle=a)
    if -5<=t<=3 and k==0:
        s = 1+(t+5)//2
        put(swings[k][s].transpose(Image.Transpose.FLIP_LEFT_RIGHT),x-1,y-16,26,41,angle=-12)
    put(part(0,k),gx+scale*(3*cos(r)-11*sin(r)),gy+scale*(-3*sin(r)-11*cos(r)),w,h,angle=a)
    if 0<=t<13:
        put(sparks[t*8//13],x,y-3,45 if k!=1 else 28,24)

def fissure(k,i,n):
    x,y=targets[i]
    if n<0:return
    a=part(1+i,k)
    if k==1:a=part(1+i,0)
    if n<4:
        size=3*(n+1)
        a=a.crop((0,0,12,size))
        y+=size/2-6
    put(a,x,y)
    if k==2 and n>=3:
        put(a,x+1,y)
        h = min(21,8+n)
        put(flames[(n//2+i)%8],x,y-h//2+2,12,h)
        put(part(4,k),x+3*sin(n*.5),y-6-n%11,3,4)
    if k==3 and n>=2:
        put(spikes[min(10,(n-2)//2)],x-1,y-5,18,26)
    if k==0 and n%6<4:
        put(part(6,k),x+2,y-2,4,5)

def seam(k,f):
    if k==1:return
    for i,(dx,dy) in enumerate([(0,12),(-12,-12)]):
        a,b = contacts[k][i:i+2]
        if f<a or f>=breaks[k][i]:continue
        x,y=targets[i]
        for j in range(1,min(13,1+int(12*(f-a)/(b-a)))):
            p=x+round(j*dx/12)+[0,0,-1,-1,0,1,1,0,0,-1,0,0,0][j]
            q=y+round(j*dy/12)
            d.point((p-1,q),P[36])
            d.point((p,q),P[ramps[k][8 if (j-f)%5 else 9]])

@lru_cache(None)
def half(i,sign):
    a=closed.copy()
    rows=[[5,5,4,4,5,5,6,6,5,4,5,6],[8,7,7,6,5,5,4,4,3,2,2,1],[9,9,7,6,4,4,4,7,7,6,5,5]][i]
    for y in range(12):
        for x in range(12):
            if (x<rows[y])!=(sign<0):a.putpixel((x,y),(0,0,0,0))
    return a

def fracture(k,i,t):
    if not 0<=t<15:return
    x,y=targets[i]
    for sign in (-1,1):
        gap=t*(.65 if k!=1 else 1)
        lift=sin(t*pi/14)*(5+2*sign)
        if k==3:lift+=sin(t*pi/14)*7
        size=12 if t<5 else 16-t
        put(half(i,sign),x+sign*gap,y-lift+max(0,t-8),size,size,angle=-sign*t*6)
    if k==1:
        put(chips[t*12//15],x+5,y+4,42,29)
    rng=random.Random(i*36+4)
    for j in range([7,10,9,8][k]):
        angle=2*pi*rng.random()
        speed=rng.uniform(.5,1.6)
        dx,dy=cos(angle)*speed*t,sin(angle)*speed*t-.14*t*(13-t)
        h=max(1,round((1-t/15)*(4 if k!=3 else 9)))
        put(part([4+j%3,5,10,11][k],k),x+dx,y+dy,max(1,h//2),h,angle=angle*55+t*10)

def triplet(f):
    if f<2 or f>=51:return
    i=min(2,max(0,(f-13)//14))
    u=(f-13-14*i)/14
    x,y=targets[i]
    if u<0:
        a=48+120*u
        y+=20*u
    elif i<2:
        q=sin(pi*u)
        a=48-75*q
        x+=(targets[i+1][0]-x)*u
        y+=(targets[i+1][1]-y)*u-11*q
    else:
        a=48-75*u
        y-=18*u
    s=min(1,(f-1)/5,(51-f)/6)
    r=a*pi/180
    put(part(0,1),x+s*(16+3*cos(r)-11*sin(r)),y+s*(-2-3*sin(r)-11*cos(r)),round(26*s),round(29*s),angle=a)
    for i,(x,y) in enumerate(targets):
        n=f-contacts[1][i]
        if 0<=n<11:put(sparks[n*8//11],x,y-2,34,21)

def scene(k,f):
    hit=contacts[k]
    split=breaks[k]
    mine_age=f-split[-1]
    cascade=mine_age-25
    board(cascade)
    for i,(x,y) in enumerate(targets):
        put(closed if f<split[i] else opened,x,y)
    for i,(x,y) in enumerate(targets):
        if f<split[i]:fissure(k,i,f-hit[i])
        else:fracture(k,i,f-split[i])
    seam(k,f)
    if -5<=mine_age<0:
        put(mine,X,Y)
        put(part(6,k),X+3,Y-3,3,4)
    if k==1:
        triplet(f)
    else:
        swing(k,*targets[0],f-hit[0],hit[0]-1)
    if 0<=mine_age<25:put(explosion[(2*mine_age+1)*9//50],X,Y)
    secondary(cascade)

for k,name in enumerate(['A_vein','B_triplet','C_magma','D_crystal']):
    path=Path(name)
    path.mkdir(exist_ok=True)
    for f in range(104):
        im=Image.new('RGBA',(156,132),P[24])
        d=ImageDraw.Draw(im)
        scene(k,f)
        im.convert('RGB').save(path/f'{f:03}.png')

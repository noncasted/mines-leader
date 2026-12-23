# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render the four Erosion Dozer undermining studies from PixelLab sheets and game tiles."""
from math import sin, cos, pi
import random
from pathlib import Path
import os
from functools import lru_cache
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)
common = Path('../../chain_reaction/parts')
P = [ImageColor.getrgb(c) for c in (common/'apollo.txt').read_text().split()]
dust = [36, 13, 15, 17]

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
def shared(name):
    src=Image.open(("../parts/" if name!="Highlight_Select" else "parts/")+name+'.png').convert('RGBA')
    s=src.height
    return [src.crop((x,0,x+s,s)) for x in range(0,src.width,s)]

highlight,rupture,explosion = map(shared,['Highlight_Show','Open','Explosion_Normal'])
def put(a,x,y,w=None,h=None,angle=0):
    if w:a = a.resize((w,h or w),0)
    if angle:a=a.rotate(angle,expand=True)
    im.alpha_composite(a,(round(x)-a.width//2,round(y)-a.height//2))

targets = [(X+12,Y),(X+12,Y+12),(X,Y)]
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

primary = shared('Highlight_Select')
for a in primary:
    a.putdata([(252,255,55,c[3]) for c in a.get_flattened_data()])

raw = Image.open('parts/soil.png').convert('RGB').crop((0,18,144,66)).resize((72,24),0)
atlas = Image.new('RGBA',raw.size)
atlas.putdata([c+(255,) if c in P else (0,0,0,0) for c in raw.get_flattened_data()])
@lru_cache(None)
def soil(i,lit=False):
    x,y = i%6*12, i//6*12
    a = atlas.crop((x,y,x+12,y+12))
    if lit:
        lookup={P[c]:P[n] for c,n in [(12,13),(13,14),(14,16),(15,17),(17,45),(6,7),(7,8),(9,10)]}
        a.putdata([lookup.get(c[:3],c[:3])+(c[3],) for c in a.get_flattened_data()])
    return a.crop(a.getbbox())

cloud=list(frames('landing_dust',53,44,10,[36,13,15,16,17]))
kick=list(frames('dust_kick',52,28,8,dust))

def ridge(x,y,i,n):
    if n>=24:return
    offset=[(0,1),(-1,-1),(-1,0)][i]
    dx,dy=offset
    q=min(n/10,1)
    if n<9:
        put(soil(0,True),x,y)
        put(soil(7,True),x+dx*q*4,y+dy*q*4-3,12,max(1,12-n),angle=-35*q)
    rng=random.Random(i*71)
    for j in range(13):
        b=rng.uniform(-7,7)
        a=rng.uniform(-5,5)
        v=min(1,(n-rng.uniform(0,4))/13)
        if v<0:continue
        X=x+dx*(v*13-6)+b*.8
        Y=y+dy*(v*13-6)+a*.85-sin(v*pi)*5
        w=max(1,round((3+j%5)*min(1,(24-n)/10)))
        put(soil(2+j%3,True),X,Y,w+1,angle=n*18+i*47+j*32)
    if 3<=n<19:put(kick[(n-3)//2],x,y+3,33,16)

def sink(x,y,i,n):
    # Outer edges hang over the pit until the inner edges fold down.
    if n>=22:return
    q=min(1,n/13)
    if n<15:
        put(soil(1),x,y)
        put(soil(0).crop((0,0,12,4)),x,y-4)
    elif n<22:
        put(soil(1),x,y,22-n)
    if n<12:
        for side in (-1,1):
            w=round(6*(1-q))
            a=soil(7,True).crop((0 if side<0 else 6,0,6 if side<0 else 12,12))
            put(a,x+side*(4-q),y-2*sin(q*pi)+4*q,w,12-round(4*q),angle=side*q*60)
    for j in range(14):
        v=(n-j%8)/12
        if not 0<=v<1:continue
        r=(1-v*v)*10
        a=j*2.4+v*.78
        put(soil(4 if j%3 else 10,True),x+r*cos(a),y+r*sin(a)-sin(pi*v)*2,round(5-3*v),angle=v*150)

def shear(x,y,i,n):
    if n>=25:return
    if n<16:put(soil(0,True),x,y)
    for j in range(3):
        t=n-j*2
        if t>=16:continue
        sign=-1 if (j+i)%2 else 1
        u=max(0,t-3)/13
        width=4-round(3*u*u)
        h=12-round(10*u*u)
        x1=x+(j-1)*4+round((j-1)*4*u)
        y1=y+round(sign*10*u+u*u*5)
        put(soil(0,True),x1,y1+2,width,h)
        a=soil(7,True).crop((4*j,0,4*j+4,12))
        put(a,x1,y1,width,h)
        if t>=0:
            put(soil(8,True),x1-1,y1,3,h)
            if t<6:put(soil(11,True),x1-2,y1-6+t*2,4,7)
    for j in range(6):
        u=(n-j*2)/12
        if 0<=u<1:
            put(soil(5,True),x+j*2-5,y+(-1)**j*13*u,round(4-3*u),angle=120*u)

def heave(x,y,i,n):
    if n<13:
        h=round(7*sin(n*pi/14)**2)
        put(soil(0,True),x,y)
        put(soil(7,True),x,y-h,angle=(-1)**i*h*1.6)
        if n>4:put(soil(9),x,y-h)
        if n>8:put(soil(9).transpose(Image.Transpose.FLIP_LEFT_RIGHT),x,y-h+1)
    if 8<=n<28:put(cloud[(n-8)//2],x,y-4,38,26)
    rng=random.Random(i+34)
    for j in range(12):
        t=n-11-j%3
        v=t/(13+j%5)
        x1=x+rng.uniform(-1,1)*18*v
        y1=y+rng.uniform(-1,1)*8*v-4*v*(1-v)*(11+j)
        if not 0<=v<1:continue
        w=round((1-v)*(4+j%4))+1
        put(soil([10,4,5][j%3],True),x1,y1,w,angle=j*30+t*21)

def scene(k,f):
    starts=[[15,22,29],[15,23,31],[15,21,27],[15,20,25]][k]
    mine_age=f-[43,47,45,41][k]
    cascade=mine_age-25
    board(cascade)
    for i,(x,y) in enumerate(targets):
        put(closed if f<starts[i] else opened,x,y)
        if f<15:put(primary[(2*f+1)*8//30],x,y)
    for i,(x,y) in enumerate(targets):
        n=f-starts[i]
        if n>=0:[ridge,sink,shear,heave][k](x,y,i,n)
    if -5<=mine_age<0:
        rim=Image.new("RGBA",mine.size,P[17])
        rim.putalpha(mine.getchannel("A"))
        put(rim,X,Y-1)
        put(mine,X,Y)
    if 0<=mine_age<25:put(explosion[(2*mine_age+1)*9//50],X,Y)
    secondary(cascade)

for k,name in enumerate(['A_ridge','B_sinkhole','C_shear','D_heave']):
    path=Path(name)
    path.mkdir(exist_ok=True)
    for f in range(104):
        im=Image.new('RGBA',(156,132),P[24])
        d=ImageDraw.Draw(im)
        scene(k,f)
        im.crop((12,12,144,120)).convert('RGB').save(path/f'{f:03}.png')

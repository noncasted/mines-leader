# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render the four Bloodhound studies from PixelLab sheets and game tiles."""
from math import sin, cos, pi, atan2, degrees
import random
from pathlib import Path
import os
from functools import lru_cache
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)
common = Path('../../chain_reaction/parts')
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
dirs = [(0,-1),(-1,0),(0,0),(1,0),(0,1)]
mine = tiles.crop((35,19,47,31))

puff = list(frames('dust_puff',39,29,8,[36,39,40,42,44],scale=3))
jet = list(frames('muzzle_flash',35,20,6,fire,scale=3))
embers = list(frames('ember_rise',38,48,12,fire))
raw = Image.open('parts/powder.png').convert('RGB').crop((0,18,96,42))
atlas = Image.new('RGBA',raw.size)
atlas.putdata([c+(255,) if c in P else (0,0,0,0) for c in raw.get_flattened_data()])
silver = [36,1,2,3,41,42,43,5,44,45]
red = [36,18,19,20,21,26,27,28,29,23]
dark = [36,36,37,37,38,38,39,40,41,42]
ramps = [[36,38,39,40,42,20,28,29,23,45],silver,red,dark,brass,fire]
@lru_cache(None)
def part(i,k=0):
    x,y = i%8*12,i//8*12
    a = atlas.crop((x,y,x+12,y+12))
    a = a.crop(a.getbbox())
    ramp = ramps[k]
    mapping = {P[c]:P[ramp[round(n*(len(ramp)-1)/9)]] for n,c in enumerate(ramps[0])}
    a.putdata([mapping.get(c[:3],c[:3])+(c[3],) for c in a.get_flattened_data()])
    return a

def put(a,x,y,w=None,h=None,angle=0):
    if w:a = a.resize((w,h or w),0)
    if angle:a=a.rotate(angle,expand=True)
    im.alpha_composite(a,(round(x)-a.width//2,round(y)-a.height//2))

def grit(x,y,c,size=1):
    p=Image.new('RGBA',(size,size),P[c])
    p.putalpha(part(0).resize((size,size),0).getchannel('A'))
    put(p,x,y)

order = [(0,1),(-1,0),(1,0),(0,0),(0,-1)]
times = [[1,3,3,6,10],[3,0,0,5,9],[1,5,9,13,16],[3,0,8,5,11]]

def surface(k,p,x,y,f,t):
    core = p in dirs
    age = t-([0,2,1,2,3][dirs.index(p)] if core else 6)
    if age>=0:
        put(opened,x,y)
        if age<3:
            h = [10,6,2][age]
            put(closed,x,y-6+h/2,12,h)
            if core:
                for i in range(-5,5):
                    grit(x+i,y-6+h,([23,45,29,17][k] if abs(i)<4 else 20))
        return
    if not core:
        put(closed,x,y)
        return
    n = f-times[k][order.index(p)]
    if n<0:
        put(closed,x,y)
        return
    # Pressure or suction pulls the real tile face off its seat.
    tint = [20,41,26,12][k]
    lift = [1,2,2,1][min(n,3)]
    d.rectangle((x-6,y-6,x+5,y+5),P[36])
    put(closed,x,y-lift/2,12,12-lift)
    for i in range(-5,5):
        grit(x+i,y+4,([22,5,28,15][k] if n<3 and abs(i)<4 else tint))
    if k==2 and t<0:
        if n<4:put(embers[(n*2)%12],x,y-6,17,18)
        put(part(8,3),x,y)
        put(part(8,0 if n<2 or t>=-3 else 2),x,y-1)
    if k==3 and t<0:
        for index in range(3):
            b = n-index//2
            if b<0:continue
            sprite = part(10 if b<3 else 11,0 if b<=4 else 2)
            h = min(sprite.height,b*4+4)
            put(sprite.crop((0,0,sprite.width,h)),x+3*(index-1),y-6+h/2)
            if 0<=b<4:
                put(part(14),x+3*(index-1)-b,y-4+h+b,4,7)
                put(part(13),x-b*3+index*3,y+3-b*b,3)
def board(k,f,t):
    for j,row in enumerate(initial):
        for i,v in enumerate(row):
            x,y = i*12+6,j*12+6
            dx,dy = i-6,j-5
            if abs(dx)<=1 and abs(dy)<=1:
                surface(k,(dx,dy),x,y,f,t)
                continue
            put(closed if v in '#F' else opened,x,y)
            if v=='F':put(flag,x,y)
            if v.isdigit():
                update = j==3 and abs(dx)<=1 and t>=5
                for l,c in enumerate(digits[1 if update else int(v)]):
                    if c=='1':d.point((x-2+l%3,y-4+l//3-int(update and t<7)),P[45 if update and t<9 else 23])

def powder(f,t):
    rng = random.Random(120)
    # A forked black-powder train between green faces. Fire races back across it.
    for side in (-1,1):
        for i in range(36):
            j = 6 if i<12 else i-6 if i<20 else 14-(i-20)*.65 + 3*sin((i-20)*.39*side)
            y = 30-i if i<12 else 18 if i<20 else 18-(i-20)*.93
            x = side*j
            if f<i//4+(side==1)*2:continue
            hot = 36-i+7*t
            delay = 1-min(1,(f-i//4)/5)
            dx,dy = rng.uniform(-5,5),rng.uniform(-4,4)
            x+=dx*delay
            y+=dy*delay
            c = 45 if -3<=hot<=1 else 22 if -7<=hot<=2 else 23 if i%3==0 else 29 if hot<-7 else 36
            if hot>6:continue
            grit(X+x,Y+y,36,2)
            grit(X+x,Y+y,c if i%4 else 23 if hot<=2 else 20)
            if i%4==0:
                put(part(1 if hot<-3 else 2),X+x+1,Y+y-1,3)
            if -5<=hot<=3:
                grit(X+x+dx,Y+y+dy-3,23)
        for i in range(13):
            u=(f-i-1)/7
            if 0<=u<=1:
                x = side*(22-17*u+2*sin(i))
                y = 18+(i%3-1)*11*(1-u)-u*10
                put(part(1 if i%2 else 3),X+x,Y+y,3,4,angle=side*45)

def breath(f,t):
    for j in range(5):
        dx,dy = order[j]
        u=(f-times[1][j])/12
        if not 0<=u<1:continue
        side = 1 if j%2==0 else -1
        for ribbon in range(2):
            for i in range(24):
                v=u-i*.021-ribbon*.15
                if not 0<v<1:continue
                phase=2*pi*v
                x = dx*12*(1-v)+side*sin(phase)*(5+ribbon*4)
                y = (dy+1)*12*(1-v)+5-15*v-3*cos(phase)
                grit(X+x,Y+y,[45,5,43,41,40][i//5] if not ribbon else [44,43,41,40,39][i//5])
            if not ribbon:
                a = part(5+int(f/3+j)%3,1)
                put(a,X+dx*12*(1-u)+side*sin(u*2*pi)*5,Y+(dy+1)*12*(1-u)+4-15*u,6,10)
    if -7<t<0:
        for side in [-1,1]:
            put(part(6,1),X+side*(-t),Y+2*t,7,9,angle=side*45)

def chase(f,t):
    for j in range(6):
        age = f+7-j*2
        if not 0<=age<10:continue
        x,y = X-30+5*j,Y+48-3*j+(-1)**j*2
        put(part(8,2 if age<5 else 3),x,y,8-age//3,6-age//3,angle=-38)
    for i in range(4):
        u=(f-times[2][i])/(times[2][i+1]-times[2][i])
        if not 0<=u<=1:continue
        dx,dy = order[i]
        a,b = order[i+1]
        for j in range(7):
            v=max(0,u-j*.08)
            x=(dx+(a-dx)*v)*12
            y=(dy+1+(b-dy)*v)*12-7*sin(v*pi)
            grit(X+x,Y+y, [45,23,29,28,28,27,26][j],2 if j<2 else 1)

def rake(f,t):
    for j,(dx,dy) in enumerate(order):
        n = f-times[3][j]
        if not 0<=n<4:continue
        for i in range(-1,2):
            x = X+12*dx+5*i+2-n*2
            y = Y+12*(dy+1)-9+n*5
            put(part(9,1),x,y,5,10)
            put(part(15),x+3,y+n,3,5,angle=-38)

def catch(t):
    if -5<=t<0:
        highlight = Image.new("RGBA",mine.size,P[22])
        highlight.putalpha(mine.getchannel("A"))
        put(highlight,X,Y-1)
        put(mine,X,Y)
        put(part(4),X+3,Y-5,4,-t+1)
        x,y = X+3,Y-3+t
        put(part(2),x,y)
        for j in range(4):
            a = sin(t+j*3)*4
            grit(x+a,y+cos(j+t)*4,[45,23,29,28][j])

def blast(k,t):
    if 0<=t<6:
        for theta in [45,105,155,250,315]:
            r = theta*pi/180
            put(jet[t],X+11*cos(r),Y-11*sin(r),28,16,angle=theta)
    if 0<=t<8:put(sparks[t],X,Y-3,41,25)
    if 1<=t<=8:
        put(puff[t-1],X,Y-t*1.25,22,18)
        put(embers[t],X,Y-7,35,26)
    rng = random.Random(47)
    if 0<=t<11:
        for i in range(14):
            angle = i*2.4
            v = rng.uniform(.7,2.4)
            x = X+cos(angle)*v*t
            y = Y+(sin(angle)*v-2)*t+.19*t*t
            if t>7+i%4:continue
            if i%3:grit(x,y,23 if t<4 else 28)
            else:put(part(13),x,y,4-t//4,angle=36*t)

for k,(folder,end) in enumerate(zip(['A_powder','B_breath','C_cinders','D_rake'],[18,19,21,17])):
    path = Path(folder)
    path.mkdir(exist_ok=True)
    for f in range(38):
        im = Image.new('RGBA',(156,132),P[24])
        d = ImageDraw.Draw(im)
        t = f-end
        board(k,f,t)
        if t<0:
            [powder,breath,chase,rake][k](f,t)
            catch(t)
        else:blast(k,t)
        im.crop((12,12,144,120)).convert('RGB').save(path/f'{f:02}.png')

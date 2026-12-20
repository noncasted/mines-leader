# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render the four Trebuchet studies from PixelLab sheets and game tiles."""
from math import sin, cos, pi, atan2, degrees
from pathlib import Path
import os
import random
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)
common = Path('../chain_reaction/parts')
P = [ImageColor.getrgb(c) for c in (common/'apollo.txt').read_text().split()]
fire = [36, 26, 27, 28, 29, 22, 23, 45]
dust = [36, 13, 15, 17]
steel = [36, 1, 2, 3, 4, 5, 44, 45]
brass = [36, 12, 20, 21, 22, 23, 17, 45]

def frames(name, w, h, count, colors, root=Path('parts')):
    src = Image.open(root/(name+'.png')).convert('RGB')
    cols = (src.width-6)//(2*w+6)
    result = []
    for i in range(count):
        x, y = 6+i%cols*(2*w+6), 20+i//cols*(2*h+20)
        result.append(src.crop((x,y,x+2*w,y+2*h)).resize((w,h),0))
    bg = {(30,30,40),(40,40,54),(14,14,18)}
    ramp = sorted(set(c for a in result for c in a.get_flattened_data())-bg,key=sum)
    mapping = {c:P[colors[round(i*(len(colors)-1)/(len(ramp)-1))]]+(255,) for i,c in enumerate(ramp)}
    for a in result:
        out = Image.new('RGBA', a.size)
        out.putdata([mapping.get(c,(0,0,0,0)) for c in a.get_flattened_data()])
        yield out

rocks = Image.open('parts/shot.png').convert('RGB').crop((0,18,160,50)).resize((80,16),0)
atlas = Image.new('RGBA',rocks.size)
atlas.putdata([c+(255,) if c in P else (0,0,0,0) for c in rocks.get_flattened_data()])
stone, coal, seal, geode, shade = [atlas.crop((i,0,i+16,16)) for i in range(0,80,16)]
shade = shade.crop(shade.getbbox())
cloud = list(frames('slam_dust',73,52,10,dust))
chips = list(frames('debris_burst',53,43,12,[36,39,41,43,45]))
bolt = list(frames('fire_bolt',74,28,12,fire))
cracks = list(frames('ground_cracks',91,37,10,fire))
sigil = list(frames('square_sigil',74,36,16,brass))
shatter = list(frames('ice_shatter',60,78,10,steel))
star = list(frames('hit_star',45,43,6,fire,common))
sparks = list(frames('spark_burst',64,35,8,brass,common))
wave = list(frames('shockwave_ring',116,50,8,brass,common))
blaze = list(frames('fire_ring',70,48,8,fire,common))

tiles = Image.open(common/'tiles.png').convert('RGBA')
closed, opened, flag = [tiles.crop(box) for box in [(67,3,79,15),(51,3,63,15),(2,19,14,31)]]
digits = ['', '010110010010010010111','111001001111100100111','111001001111001001111',
          '101101101111001001001','111100100111001001111','111100100111101101111',
          '111001001010010010010','111101101111101101111']
flags = {(2,3),(10,6),(7,1),(3,8)}
initial = flags | {(1,1),(5,2),(11,3),(8,9),(12,7),(9,4),(2,6),(13,2),(13,5)}
area = {(x,y) for y in range(4,8) for x in range(4,8) if abs(x-5.5)+abs(y-5.5)<=2}
final = initial | {p for p in area if abs(p[0]-5.5)+abs(p[1]-5.5)==2}
field = {(x,y) for y,(a,b) in enumerate([(6,8),(3,11),(2,12),(1,12),(1,13),
                                         (2,12),(1,13),(2,11),(3,9),(5,7)])
         for x in range(a,b+1)} - initial - {(3,2),(8,3),(12,4),(11,7),(9,7)}
assert area <= field and len(area)==12
X,Y = 72,72

def put(sprite,x,y,w=None,h=None,angle=0):
    if w:
        sprite = sprite.resize((w,h or w),0)
    if angle:
        sprite = sprite.rotate(angle,expand=True)
    im.alpha_composite(sprite,(round(x)-sprite.width//2,round(y)-sprite.height//2))

def count(p,mines):
    return sum(max(abs(p[0]-i),abs(p[1]-j))==1 for i,j in mines)

def board(kind,t):
    delay = [2,3,0,4][kind]
    rim = [brass,fire,brass,steel][kind]
    for j in range(10):
        for i in range(15):
            p = (i,j)
            x,y = 12*i,12*j
            if p not in field:
                im.alpha_composite(closed,(x,y))
                if p in flags: im.alpha_composite(flag,(x,y))
                continue
            if p in area:
                age = t - delay*(p in final)
                if age>=0:
                    # Recess into the board, then spring back as a closed tile.
                    h = [9,5,2,6,11,12][min(5,age)]
                    im.alpha_composite((opened if age<3 else closed).resize((12,h),0),(x,y+12-h))
                    if age<5: d.line((x,y+12-h,x+10,y+12-h),P[rim[-1]])
                    if age>=5 and t<delay+11:
                        d.rectangle((x,y,x+11,y+11),outline=P[rim[max(2,7-max(0,t-delay-5))]])
                    continue
            im.alpha_composite(opened,(x,y))
            a,b = count(p,initial),count(p,final)
            n = t-delay-7
            digit = b if n>=0 else a
            color = P[45] if a!=b and 0<=n<=3 else P[23]
            for k,bit in enumerate(digits[digit]):
                if bit=='1':d.point((x+4+k%3,y+2+k//3-int(a!=b and n in (0,1))),color)

def flight(k,u):
    q = 1-u
    dx = 122*q**[1,1,1.9,1.15][k]
    ground = Y+18*q
    height = 4*u*q*[56,39,59,52][k]
    return X+dx,ground-height,ground

def shot(k,f,end):
    u = f/end
    x,y,floor = flight(k,u)
    width = round([21,17,26,17][k]+5*sin(pi*u))
    put(shade,x,floor,round(width*(1-.48*sin(pi*u))),round(10-4*sin(pi*u)))
    if k==1:
        a,b,_ = flight(k,u-.015)
        tail = bolt[f%12].resize((63,26),0)
        scope = Image.new('RGBA',(107,32))
        scope.alpha_composite(tail,(0,3))
        put(scope,x,y,angle=degrees(atan2(b-y,x-a)))
    if k==2 and f>end-10:
        w = min(58,18+(f-end+10)*6)
        put(sigil[f%16],X,Y-2,w,w)
    if k==0 or k==3:
        for i in range(1,8):
            v = u-i*.035
            if v<=0:break
            a,b,_ = flight(k,v)
            size = max(3,width//3-i//2)
            put([stone,geode][k==3],a,b+sin(i*4)*i+i,size,angle=f*18+i*24)
    if k==3:
        for j in range(3):
            omega = f*.52+j*2*pi/3
            put(geode,x+cos(omega)*14,y+sin(omega)*9,8,angle=f*20)
    put([stone,coal,seal,geode][k],x,y,width,angle=[f*19,f*23,90*(1-u)**2,f*12][k])

def scatter(t,ice):
    rng = random.Random(29)
    for i in range(16 if ice else 9):
        theta = i*2.4
        reach = rng.uniform(27,52)
        duration = rng.randrange(8,15)
        u = t/duration
        peak = rng.uniform(9,27)
        if u>1.45:continue
        z = u if u<1 else (u-1)/.45
        h = 4*z*(1-z)*peak*(1 if u<1 else .24)
        x = X+cos(theta)*reach*u
        floor = Y+sin(theta)*reach*.55*u
        w = max(2,round((12 if ice else 8)*(1-u*.58)))
        put(shade,x,floor,w,2)
        put(geode if ice else stone,x,floor-h,w,angle=i*51+t*20)

def impact(k,t):
    if k==0:
        if t<8:put(wave[t],X,Y,98,56)
        if t<5:put(star[t],X,Y,58)
        if t<4:
            for j in (-1,1):
                half = stone.crop((8+min(j,0)*8,0,8+max(j,0)*8,16))
                put(half,X+j*(6+t*3),Y-t*2,12,20,angle=-j*t*19)
        if 1<=t<12:put(cloud[(t-1)*9//10],X,Y-6,91,62)
        if t<12:put(chips[t],X+10,Y+9,86,66)
        scatter(t,False)
    elif k==1:
        if t<11:put(cracks[t*10//11],X,Y,95,69)
        if t<6:put(star[t],X,Y,56)
        if t<10:
            w = [29,51,65,73,71,68,60,54,46,28][t]
            put(blaze[t*8//10],X,Y-6-max(0,t-4)*3,w,round(w*.8))
        if t<8:put(sparks[t],X,Y-9,94,64)
        if 4<=t<12:put(sparks[t-4],X,Y-19,74,49)
    elif k==2:
        if t<8:put(wave[t],X,Y,103,71)
        if t<6:put(sigil[t],X,Y-2,56+3*t,56+3*t)
        if t<10:
            w = [32,34,32,28,25,22,18,13,9,4][t]
            put(seal,X,Y-[0,0,1,5,11,18,24,29,33,36][t],w,round(w*.72) if t<3 else w)
        if 2<=t<10:put(sparks[t-2],X,Y,80,55)
        if 7<=t<13:put(star[t-7],X,Y-36,24)
    else:
        if t<10:put(shatter[t],X+1,Y+12,82,106)
        if t<5:put(star[t],X,Y,35)
        scatter(t,True)

for k,(name,end) in enumerate(zip(['A_quarry','B_inferno','C_stamp','D_geode'],[17,13,21,16])):
    folder = Path(name)
    folder.mkdir(exist_ok=True)
    for f in range(47):
        im = Image.new('RGBA',(180,120),P[24])
        d = ImageDraw.Draw(im)
        t = f-end
        board(k,t-[6,5,0,1][k])
        if t<0: shot(k,f,end)
        else: impact(k,t)
        im.convert('RGB').save(folder/f'{f:02}.png')

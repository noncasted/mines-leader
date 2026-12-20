# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render the four Bloodhound studies from PixelLab sheets and game tiles."""
from math import sin, cos, pi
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

star = list(frames('hit_star',45,43,6,fire,common))
sparks = list(frames('spark_burst',64,35,8,brass,common))
wave = list(frames('shockwave_ring',116,50,8,brass,common))

tiles = Image.open(common/'tiles.png').convert('RGBA')
closed, opened, flag = [tiles.crop(box) for box in [(67,19,79,31),(51,19,63,31),(2,19,14,31)]]
digits = ['', '010110010010010010111','111001001111100100111','111001001111001001111',
          '101101101111001001001','111100100111001001111','111100100111101101111',
          '111001001010010010010','111101101111101101111']

kick = list(frames('dust_kick',52,28,8,dust))
flash = list(frames('flash_burst',48,51,7,fire))
smoke = list(frames('smoke_puff',47,48,10,[36,39,41,43,44,45]))
chips = list(frames('debris_burst',53,43,12,dust,Path('../trebuchet/parts')))
preview = Image.open('parts/hound.png').convert('RGB').crop((0,18,160,58))
sheet = Image.new('RGBA',preview.size)
sheet.putdata([c+(255,) if c in P else (0,0,0,0) for c in preview.get_flattened_data()])

def part(i):
    x,y = i%8*20,i//8*20
    a = sheet.crop((x,y,x+20,y+20))
    return a.crop(a.getbbox())

head, bay, body, ear, rear, front, tail, paw, alert, bark, shade, glint, scent, rim, curl, flap = map(part,range(16))

@lru_cache(None)
def tint(name,c):
    a = globals()[name]
    out = Image.new('RGBA',a.size,P[c])
    out.putalpha(a.getchannel('A'))
    return out

def palette(a,src,dst):
    conv = dict(zip([P[c] for c in src],[P[c] for c in dst]))
    out = a.copy()
    out.putdata([conv.get(c[:3],c[:3])+(c[3],) for c in a.get_flattened_data()])
    return out

def place(target,a,x,y,angle=0,pivot=None):
    if pivot:
        dx,dy = a.width/2-pivot[0],a.height/2-pivot[1]
        r = angle*pi/180
        x,y = x+dx*cos(r)+dy*sin(r), y+dy*cos(r)-dx*sin(r)
    if angle:a = a.rotate(angle,expand=True)
    target.alpha_composite(a,(round(x-a.width/2),round(y-a.height/2)))

def dog(pose,f,k=0):
    a = Image.new('RGBA',(60,48))
    run = pose in ('run','jump')
    leap = pose=='jump'
    howling = pose=='howl'
    digging = pose=='dig'
    sit = pose in ('sit','howl')
    talk = pose in ('bark','howl')
    phase = f*pi/3
    stride = 1 if leap else cos(phase)
    bounce = round(3*abs(stride)) if run else 0
    x,y = 28,30-bounce
    if digging:y+=1
    if sit:y+=2
    tail_angle = (20 if run else -13)+round(19*sin(phase))
    place(a,tail,x-6,y-2,tail_angle,(8,8))
    for far in [True,False]:
        for back,leg in [(True,rear),(False,front)]:
            if sit and back:continue
            base = x+(-5 if back else 5)+(2 if far else -1)
            angle = 0
            if run:
                angle = round((stride*52+(12 if far else 0))*(-1 if back else 1))
            elif digging and not back:
                angle = (25,62,38,-8)[(f+2*far)%4]
            elif pose=='point' and not back and not far:
                angle = 55
            elif not far:angle = -9
            limb = palette(leg,[21,17,15],[20,15,13]) if far else leg
            place(a,limb,base,y+1-far-int(sit)*2-int(run),angle,(3,1))
        if far:
            if sit:
                place(a,body,x,y-2,35)
                place(a,rear,x-5,y+5,35)
            else:
                place(a,body,x,y,-10 if digging else 0)
    drop,tilt = {'run':(0,-12),'jump':(-4,9),'howl':(-10,43),'bark':(-7,17),
                 'dig':(4,-27),'point':(-3,0),'sit':(-8,8),'sniff':(3,-22)}[pose]
    if pose=='sniff' or digging:
        drop+=round(1.5*sin(f*pi/2))
        tilt+=round(6*sin(f*pi/2))
    hx,hy=x+7,y+drop
    face = bay if talk else head
    place(a,face,hx,hy,tilt,(4,9))
    if run and (leap or stride>.2):place(a,flap,hx,hy-5,10*sin(phase),(9,2))
    else:place(a,ear,hx-2,hy-5,-24 if run else 9*sin(phase),(4,1))
    if k==2:
        a = palette(a,[36,12,20,21,29,15,17,27,28,22,23],[0,1,2,3,4,5,45,4,5,4,45])
    return a

# Cropped from the same before/after board used for the Unity recording.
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
accents = [23,29,5,11]

def put(a,x,y,w=None,h=None,angle=0):
    if w:a = a.resize((w,h or w),0)
    place(im,a,x,y,angle)

def board(k,f,t):
    for j,row in enumerate(initial):
        for i,v in enumerate(row):
            x,y = i*12+6,j*12+6
            dx,dy = i-6,j-5
            if abs(dx)<=1 and abs(dy)<=1:
                core = (dx,dy) in dirs
                age = t-(2 if core else 6)
                put(opened if age>=0 else closed,x,y)
                if core and 4<=f and age<0:
                    idx = dirs.index((dx,dy))
                    if f>=4+idx:
                        put(tint('rim',accents[k] if f>=8+idx else 45),x,y)
                if 0<=age<5:
                    if age<3:put(closed,x,y,12,10-age*4)
                    put(tint('rim',45 if age<=2 else accents[k]),x,y)
                continue
            put(closed if v in '#F' else opened,x,y)
            if v=='F':put(flag,x,y)
            if v.isdigit():
                update = j==3 and abs(dx)<=1 and t>=5
                for l,c in enumerate(digits[1 if update else int(v)]):
                    if c=='1':d.point((x-2+l%3,y-4+l//3-int(update and t<7)),P[45 if update and t<9 else 23])

def track(k,u):
    x = X+[1,-1,1,1][k]*(-98+78*u)
    y = Y+[9+5*sin(2*pi*u),12+45*(1-u)**2,9-32*(1-u)+8*sin(2*pi*u),11+30*(1-u)][k]
    return x,y

def scent_trail(k,f,stop):
    for j in range(10):
        age = f-round(stop*j/10)+6
        if not 0<=age<=14:continue
        x,y = track(k,j/10)
        side = -1 if k==1 else 1
        x+=15*side
        y+=6*(-1)**j
        if k==2:
            for i in range(4):
                put(tint('glint',5 if i%2 else 4),x+i*2,y+sin(i*.7+f*.4)*3,3+i%2)
        elif k==3:put(tint('curl',11),x,y+sin(f+j)*3,7,9,angle=age*13)
        size = min(8,15-age)
        put(tint('paw',36),x,y+1,size,size,angle=-70*side)
        put(tint('paw',45 if age<2 else accents[k]),x,y,size,size,angle=-70*side)

def sprite(k,key,f,x,y,side,alpha=False):
    a = dog(key,f,k)
    if alpha:
        a = palette(a,list(range(46)),[1]*46)
    if side<0:a=a.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if k==3:a=a.resize((74,59),0)
    if not alpha:
        outline = Image.new("RGBA",a.size,P[4 if k==2 else 36])
        outline.putalpha(a.getchannel("A"))
        for dx,dy in [(-1,0),(1,0),(0,1),(0,-1)]:
            put(outline,x+side*2+dx,y-(21 if k==3 else 17)+dy)
    put(a,x+side*2,y-(21 if k==3 else 17))

def motion(k,f,stop,leap,t):
    side = -1 if k==1 else 1
    run = f<stop
    u = min(f/stop,1)
    x,y = track(k,u)
    z = 0
    key = 'run'
    s = f-stop
    if not run and f<leap:
        if s<4:
            key='sniff'
        elif k==0:
            key = 'point' if s<8 else 'bark'
            if s>=5:put(alert,x+3,y-36,10,16)
            if s>=8:put(bark,x+25,y-22,9,13)
        elif k==1:
            key = 'dig'
            x-=3+round(2*sin(s*1.6))
            y-=5
            z = (0,1,3,1)[s%4]
            put(chips[(s-4)%8],x+14,y-6,64,43)
            put(kick[s%8],x+3,y+1,36,17)
        elif k==2:
            key='point'
            if s>=4:put(tint("glint",5),X,Y-10,13+round(sin(s)*4))
        else:
            key='sit' if s<7 else 'howl'
            if 7<=s<15:
                put(wave[s-7],x+29,y-44,42,22)
                put(bark,x+22,y-33,11,12,angle=45)
    if f>=leap:
        # Break contact and leave the blast radius before the detonation.
        n = f-leap
        if n<8:put(kick[n],x,y,34,17)
        if k==1 or k==3:
            side*=-1
            x+=side*n*6
        else:x+=n*(9 if k==2 else 8)
        y+=n*[.6,2.4,-1.7,1.3][k]
        z=max(0,n*(11-n))*[.97,.8,.71,1][k]
        key = 'jump' if n<10 else 'run'
    if key=='run':
        put(kick[f%6],x-9*side,y,28,14)
    if key in ['sniff','dig']:
        put(tint('scent',accents[k]),x+25*side,y-7-f%3,6+f%3)
    put(shade,x,y,27-round(z*.5),5)
    if k==2 and key in ('run','jump'):
        sprite(k,key,f-1,x-10,y-z+3,side,True)
        for j in range(5):put(tint('glint',4),x-20-j*4,y-z-15+sin(j+f)*8,4)
    sprite(k,key,f,x,y-z,side)

def signal(k,t):
    if -7<=t<0:
        put(tint('rim',45 if t%2 else 28),X,Y)
        put(tint("mine",45),X,Y-1)
        put(mine,X,Y)
        put(tint('glint',23 if t%2 else 28),X+3,Y-4,6)
    if 0<=t<8:
        put(wave[t],X,Y,50,31)
        put(sparks[t],X,Y-3,53,35)
        if t<6:put(star[t],X,Y,38)
        if t<4:put(flash[t],X,Y,26)
    if 2<=t<12:
        put(smoke[t-2],X,Y-t*1.6,24)
        if t<10:put(sparks[t-2],X,Y-4,42,30)

for k,(name,stop,leap,end) in enumerate([
    ('A_bark',14,25,30),('B_dig',13,28,32),('C_wisp',11,21,26),('D_howl',14,29,33)]):
    folder = Path(name)
    folder.mkdir(exist_ok=True)
    for f in range(56):
        im = Image.new('RGBA',(156,132),P[24])
        d = ImageDraw.Draw(im)
        t = f-end
        board(k,f,t)
        scent_trail(k,f,stop)
        if f<leap+19:motion(k,f,stop,leap,t)
        signal(k,t)
        im.convert('RGB').save(folder/f'{f:02}.png')

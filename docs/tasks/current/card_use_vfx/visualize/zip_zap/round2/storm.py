# /// script
# dependencies = ["pillow"]
# ///
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render as base
from render import Image,ImageDraw,P,center,route,point,flag,flags,stamp,flash,star,static,white,ink,blue,deep,mint,cyan,sun,gold,zap,navy,pink
from math import sin,cos,pi
import random
bolt=base.extract('bolt_strike',99,144,12,4,base.cool)
ring=base.extract('flash_burst',48,51,7,7,base.cool)
coords=list(map(center,route))
def path(a,b,phase,amplitude=1):
    hs=[[0,1,-1,-5,2,1,-1,4,2,0],[0,-3,-1,1,6,2,-2,-3,1,0],[0,-2,-5,0,2,0,-1,4,3,0]][phase%3]
    return [point(a,b,j/9,h*amplitude) for j,h in enumerate(hs)]
def channel(pts,weight=1,color=blue,branches=0):
    if len(pts)<2:return
    if weight<1:
        d.line(pts,cyan if weight>.5 else deep)
        return
    if branches:
        for i,k in [(3,1),(6,-1)]:
            if len(pts)<=i:break
            x,y=pts[i]
            twig=[(x,y),(x+3*k,y+4*k),(x+2*k,y+6*k),(x+6*k,y+11*k)]
            d.line(twig,deep,3)
            d.line(twig,cyan if weight==1 else white)
    for c,w in [(navy,weight+4),(color,weight+2),(mint,weight+1),(white,weight)]:
        d.line(pts,c,w,joint='curve')
def corona(a,t):
    x,y=a
    for i in range(4):
        k=pi*i/2+t*.27
        r=9-t*.7
        u,v=round(x+r*cos(k)),round(y+r*sin(k))
        d.line([(u,v),(u+round(3*sin(k)),v-round(3*cos(k)))],mint,1)
    stamp(static[t],x,y,20,22)
def hit(a,t,final=False):
    x,y=a
    if t<0:return
    if t<=2:
        size=[24,32,20][t]+(6 if final else 0)
        stamp(star[1],x,y,size)
    if 1<=t<=5:
        r=[0,12,18,24,29,34][t]
        stamp(ring[t],x,y,r,round(r*.65))
    if 1<=t<=9:
        rng=random.Random(x*73+y)
        for i in range(15 if final else 9):
            angle=2*pi*rng.random()
            v=rng.uniform(1.7,3.8)
            if t>v*2.7:continue
            u,w=cos(angle)*v,sin(angle)*v
            X,Y=round(x+u*t),round(y+w*t+.12*t*t)
            d.line([(X,Y),(X-round(u*.7),Y-round(w*.7))],(sun if i%3==0 else white) if t<4 else cyan)
    if t>=3 and f<end:
        d.rectangle((x-5,y-5,x+4,y+4),outline=cyan if t<6 else blue)
        d.polygon([(x+1,y-4),(x-3,y+1),(x,y+1),(x-1,y+4),(x+3,y-1),(x,y-1)],white if t<5 else mint)
def crown(a,t,full):
    if not -4<=t<=7:return
    x,y=a
    h=y+4 if full else min(39,y)
    stamp(bolt[t+4],x,y,round(h*.70),h,.495,.958)
def transfer(a,b,t):
    if mode=='A':
        ps=path(a,b,t//2,1.3)
        if t<4:
            for q in (ps,ps[::-1]):
                channel(q[:t+2],1,blue,1)
                flash(q[t+1],2,white)
        else:
            channel(ps,[3,2,.75,1,.4][t-4],blue,1)
            if t<7:stamp(star[t-3],*ps[5],21)
    if mode=='B':
        # A crawling branch on the ground guides the descending bolt.
        ps=path(a,b,0,.7)
        n=min(10,t*2+2)
        channel(ps[:n],1 if t<6 else .7,blue)
        if t<5:flash(ps[n-1],3,mint)
        if t in (6,7):stamp(static[t],*b,25,25)
    if mode=='C':
        # An ascending leader breaks open overhead and the falling fork meets the next cell.
        x,y=a; X,Y=b
        top=((x+X)//2,min(y,Y)-27)
        p=[a,(x-3,y-8),(x+3,y-7),(x-3,y-15),(x+4,y-15),top,(X+5,Y-19),(X-4,Y-20),(X+1,Y-12),(X-3,Y-11),b]
        if t<5:
            channel(p[:t+2],1,P[32]);channel(p[::-1][:t+2],1,blue)
        else:
            channel(p,[3,2,1,.7][t-5],P[32] if t%2 else blue,1)
            stamp(star[t-4],*top,25)
        if t in (5,6,7):channel(path(a,b,t,.5),.7)
    if mode=='D':
        # Hold a charge in the route until the last cell completes the circuit.
        ps=path(a,b,2,1.2)
        n=min(10,2+t)
        channel(ps[:n],2 if t<5 else 1,blue,1)
        flash(ps[n-1],4,sun)
        if t<6:stamp(static[t],*ps[n-1],24)
def main():
    global d,f,mode,end
    for mode,slug in zip('ABCD',['fork','sky','vault','overload']):
        folder=Path('round2')/(mode+'_'+slug)
        folder.mkdir(exist_ok=True)
        times=[7,16,25] if mode!='D' else [7,14,21]
        end=31
        for f in range(48):
            im=Image.new('RGBA',(132,108),ink)
            d=ImageDraw.Draw(im);base.d=d;base.im=im
            base.board(f-end+30)
            if 1<=f<7:corona(coords[0],f-1)
            for i,(a,start) in enumerate(zip(coords,times)):
                t=f-start
                if mode=='B':crown(a,t,True)
                if mode=='A' and i==0:crown(a,t,False)
                if mode=='C' and i==2:crown(a,t,False)
                if mode=='D' and i<2 and 7<=t and f<27:
                    channel(path(a,coords[i+1],f//2,1.1),1 if f<23 else 2,blue,1)
                if i<2 and 0<=t<times[i+1]-start:transfer(a,coords[i+1],t)
                hit(a,t,i==2)
            if mode=='D':
                crown(coords[1],f-25,True)
                if 24<=f<=29:
                    for i,a in enumerate(coords):
                        stamp(zap[f-24],*a,34,26,.4,.42)
            if f in (30,31,32):
                for a in coords:stamp(star[f-28],*a,17)
            for x,y in flags:im.alpha_composite(flag,(x*12,y*12))
            im.convert('RGB').save(folder/f'{f:02}.png')
if __name__=='__main__':main()

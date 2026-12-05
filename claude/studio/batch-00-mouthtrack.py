import numpy as np, glob, json, sys
from PIL import Image
R='/home/claude/adventures-of-tom/art/raw/stage'
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(float)
anc=L(R+'/studio-tom-idle-grey.png'); B=L(R+'/studio-tom-ffs2-B-t1.png')
Y0,Y1,X0,X1=515,570,285,370   # mouth and chin box around (325,542)
T={'anc':anc[Y0:Y1,X0:X1],'B':B[Y0:Y1,X0:X1]}
def track(a):
    best=(1e9,None,0,0)
    for name,t in T.items():
        for dy in range(-40,41,2):
            for dx in range(-40,41,2):
                c=a[Y0+dy:Y1+dy,X0+dx:X1+dx]; e=np.abs(c-t).mean()
                if e<best[0]: best=(e,name,dx,dy)
    e,name,dx,dy=best
    for ddy in (-1,0,1):
        for ddx in (-1,0,1):
            c=a[Y0+dy+ddy:Y1+dy+ddy,X0+dx+ddx:X1+dx+ddx]; e2=np.abs(c-T[name]).mean()
            if e2<best[0]: best=(e2,name,dx+ddx,dy+ddy)
    return best
out={}
for clip,d,lo,hi in [('brace','c1',7,25),('shove','c2',6,24)]:
    for i in range(lo,hi+1):
        e,name,dx,dy=track(L(f'{d}/f_{clip}/{i:03d}.png')); out[f'{clip}{i}']=[round(e,1),name,dx,dy]
        print(clip,i,round(e,1),name,dx,dy)
json.dump(out,open('mouthtrack.json','w'))

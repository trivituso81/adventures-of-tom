#!/usr/bin/env python3
"""Pastry-Torch Creme Brulee keyframe prep (kfptb1, 2026-12-10). Free, no fal spend.

  python3 -I tools/polish/ptb_prep.py <dir with ptb-A/ptb-B/ptb-Bopen/ptb-prop-flame .jpeg> <out dir>

Resizes the 1530x2720 pictures to 720x1280 PNG (box filter), snaps the border-connected grey (within 14 levels) to exactly #808080,
aligns ptb-A and ptb-B to sb-idle (feet row, feet x-center, at most 6 px), pastes the mouth and lower jaw of ptb-Bopen onto ptb-B
(hard outer edge, 4 px inward feather, every pixel outside the mask identical to ptb-B), resizes ptb-prop-flame only. Prints a JSON report."""
import sys, os, json
import numpy as np, cv2, sys
from PIL import Image
IDLE='art/raw/keyframes/star-baker/sb-idle.png'; Z=sys.argv[1].rstrip('/')+'/'
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(720,1280): im=im.resize((720,1280), Image.BOX)
    return np.asarray(im).copy()
def snap(a, tol=14):
    # flood fill from border over pixels within tol of 128 (any channel), snap to 128
    near=(np.abs(a.astype(int)-128).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(near,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    m=np.isin(lab,list(border))
    out=a.copy(); out[m]=128
    return out,m
def feet(a, band=40):
    fg=(np.abs(a.astype(int)-128).max(axis=2)>14)
    rows=np.where(fg.sum(1)>3)[0]; t,b=rows.min(),rows.max()
    sub=fg[b-band:b+1]; cols=np.where(sub.sum(0)>0)[0]
    return t,b,(cols.min()+cols.max())/2

OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
rep={}
idle,_=snap(load(IDLE)); it,ib,ix=feet(idle); rep['sb-idle']=dict(top=int(it),feet=int(ib),h=int(ib-it+1),fx=float(ix))
def shift(a,dx,dy):
    out=np.full_like(a,128); h,w=a.shape[:2]
    ys=slice(max(0,dy),min(h,h+dy)); yd=slice(max(0,-dy),min(h,h-dy))
    xs=slice(max(0,dx),min(w,w+dx)); xd=slice(max(0,-dx),min(w,w-dx))
    out[ys,xs]=a[yd,xd]; return out
imgs={}
for f in ['ptb-A','ptb-B']:
    a,_=snap(load(Z+f+'.jpeg')); t,b,x=feet(a)
    dy=int(ib-b); dx=int(round(ix-x))
    if f=='ptb-B': dx=0  # braced wide stance: the feet x-center is not comparable to the standing pose, so only the feet row is aligned
    assert abs(dy)<=6 and abs(dx)<=6,(f,dy,dx)
    if dx or dy: a=shift(a,dx,dy)
    t2,b2,x2=feet(a); imgs[f]=a
    rep[f]=dict(before=dict(top=int(t),feet=int(b),h=int(b-t+1),fx=float(x)),shift=dict(dx=dx,dy=dy),after=dict(top=int(t2),feet=int(b2),h=int(b2-t2+1),fx=float(x2)))
B=imgs['ptb-B']; O,_=snap(load(Z+'ptb-Bopen.jpeg'))
# register Bopen to B with the same search used on body rows
best=None
for dy in range(-3,4):
    for dx in range(-3,4):
        S=shift(O,dx,dy); d=np.abs(S[650:1150].astype(int)-B[650:1150].astype(int)).mean()
        if best is None or d<best[0]: best=(d,dx,dy)
_,odx,ody=best; O=shift(O,odx,ody); rep['ptb-Bopen-registration']=dict(dx=odx,dy=ody)
D=np.abs(O.astype(int)-B.astype(int)).max(axis=2).astype(np.float32)
Dm=cv2.GaussianBlur(D,(0,0),2.0)
roi=np.zeros(D.shape,bool); roi[488:610,262:430]=True
m0=((Dm>18)&roi).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m0,connectivity=8)
# component holding the mouth centre
cy,cx=530,345
k=lab[cy,cx]
if k==0: k=1+np.argmax(st[1:,cv2.CC_STAT_AREA])
M=(lab==k).astype(np.uint8)
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
cnts,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); M2=np.zeros_like(M); cv2.drawContours(M2,cnts,-1,1,-1); M=M2
ys,xs=np.where(M>0); rep['mouth_mask']=dict(px=int(M.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())])
# inward feather: alpha ramps 0 at mask edge to 1 four pixels inside; outside mask alpha is 0 so pixels equal B exactly
dist=cv2.distanceTransform(M,cv2.DIST_L2,3); alpha=np.clip(dist/4.0,0,1)[...,None]
comp=(B*(1-alpha)+O*alpha).round().astype(np.uint8)
outside=M==0
assert (comp[outside]==B[outside]).all(); rep['outside_mask_identical_to_B']=True
rep['outside_px']=int(outside.sum())
for name,arr in [('ptb-A',imgs['ptb-A']),('ptb-B',B),('ptb-Bopen',comp)]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
# prop pan: resize + snap only
P,_=snap(load(Z+'ptb-prop-flame.jpeg')); Image.fromarray(P).save(f'{OUT}/ptb-prop-flame.png')
pt,pb,_=feet(P); fg=(np.abs(P.astype(int)-128).max(axis=2)>14); cols=np.where(fg.sum(0)>3)[0]
rep['ptb-prop-flame']=dict(top=int(pt),bottom=int(pb),x=[int(cols.min()),int(cols.max())])
json.dump(rep,open('/tmp/ptb-report.json','w'),indent=1); print(json.dumps(rep,indent=1))

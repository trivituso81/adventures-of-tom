#!/usr/bin/env python3
"""Crunchy Sugar-Cube Pop keyframe prep (gracekf1t, 2026-12-10). A copy of the Bao-Bun prep with the names changed. Free, no fal spend.

  python3 -I tools/polish/csp_prep.py <dir with csp-A csp-B csp-C csp-Copen [csp-prop-crunch] .jpeg/.png.jpeg> <out dir>

Resizes 1530x2720 JPEGs to 720x1280 PNG (box filter), snaps border grey to #808080, aligns csp-A, csp-B, csp-C to
studio-grace-idle-grey (at most 6 px; csp-A and csp-C feet row and feet x-centre, the wide lunge csp-B feet row only), registers csp-Copen on the
upper face and pastes only its mouth and jaw onto csp-C, resizes the prop when the zip has it. Prints a JSON report."""
import sys, os, json
import numpy as np, cv2, sys
from PIL import Image
import glob
IDLE='art/raw/stage/studio-grace-idle-grey.png'; Z=sys.argv[1].rstrip('/')+'/'
def src(name):
    # the zip names vary (csp-A.png.jpeg, csp-B.jpeg): take the one file whose name before the first dot is the name
    hit=[p for p in glob.glob(Z+'*') if os.path.basename(p).split('.')[0]==name]
    return hit[0] if len(hit)==1 else None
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
idle,_=snap(load(IDLE)); it,ib,ix=feet(idle); rep['studio-grace-idle-grey']=dict(top=int(it),feet=int(ib),h=int(ib-it+1),fx=float(ix))
def shift(a,dx,dy):
    out=np.full_like(a,128); h,w=a.shape[:2]
    ys=slice(max(0,dy),min(h,h+dy)); yd=slice(max(0,-dy),min(h,h-dy))
    xs=slice(max(0,dx),min(w,w+dx)); xd=slice(max(0,-dx),min(w,w-dx))
    out[ys,xs]=a[yd,xd]; return out
imgs={}
def span(a,band=40):
    fg=(np.abs(a.astype(int)-128).max(axis=2)>14); rows=np.where(fg.sum(1)>3)[0]; b=rows.max()
    cols=np.where(fg[b-band:b+1].sum(0)>0)[0]; return int(cols.max()-cols.min())
iw=span(idle)
for f in ['csp-A','csp-B','csp-C']:
    a,_=snap(load(src(f))); t,b,x=feet(a)
    dy=int(ib-b); dx=int(round(ix-x))
    if f=='csp-B': dx=0  # the wide lunge: feet row only (Tom's instruction)
    assert abs(dy)<=6 and abs(dx)<=6,(f,dy,dx)
    if dx or dy: a=shift(a,dx,dy)
    t2,b2,x2=feet(a); imgs[f]=a
    rep[f]=dict(before=dict(top=int(t),feet=int(b),h=int(b-t+1),fx=float(x)),shift=dict(dx=dx,dy=dy),after=dict(top=int(t2),feet=int(b2),h=int(b2-t2+1),fx=float(x2)))
B=imgs['csp-C']; O,_=snap(load(src('csp-Copen')))
# register Copen to C on the upper face (forehead and eyes), above the mouth
best=None
for dy in range(-3,4):
    for dx in range(-3,4):
        S=shift(O,dx,dy); d=np.abs(S[360:500].astype(int)-B[360:500].astype(int)).mean()
        if best is None or d<best[0]: best=(d,dx,dy)
_,odx,ody=best; O=shift(O,odx,ody); rep['csp-Copen-registration']=dict(dx=odx,dy=ody)
D=np.abs(O.astype(int)-B.astype(int)).max(axis=2).astype(np.float32)
Dm=cv2.GaussianBlur(D,(0,0),2.0)
roi=np.zeros(D.shape,bool); roi[515:630,260:410]=True
m0=((Dm>18)&roi).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m0,connectivity=8)
# mouth AND jaw: every change in the face box of 20 px or more (the lips and the lowered chin line), joined by its convex outline
keep=[k for k in range(1,n) if st[k,cv2.CC_STAT_AREA]>=20]
pts=np.column_stack(np.where(np.isin(lab,keep)))[:,::-1].astype(np.int32)
M=np.zeros(D.shape,np.uint8); cv2.fillConvexPoly(M,cv2.convexHull(pts),1)
M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
cnts,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); M2=np.zeros_like(M); cv2.drawContours(M2,cnts,-1,1,-1); M=M2
ys,xs=np.where(M>0); rep['mouth_mask']=dict(px=int(M.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())])
# inward feather: alpha ramps 0 at mask edge to 1 four pixels inside; outside mask alpha is 0 so pixels equal B exactly
dist=cv2.distanceTransform(M,cv2.DIST_L2,3); alpha=np.clip(dist/4.0,0,1)[...,None]
comp=(B*(1-alpha)+O*alpha).round().astype(np.uint8)
outside=M==0
assert (comp[outside]==B[outside]).all(); rep['outside_mask_identical_to_C']=True
rep['outside_px']=int(outside.sum())
for name,arr in [('csp-A',imgs['csp-A']),('csp-B',imgs['csp-B']),('csp-C',imgs['csp-C']),('csp-Copen',comp)]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
for pn in ['csp-prop-crunch']:
    if not src(pn): rep[pn]='missing from the zip'; continue
    P,_=snap(load(src(pn))); Image.fromarray(P).save(f'{OUT}/{pn}.png')
    fg=(np.abs(P.astype(int)-128).max(axis=2)>14); rows=np.where(fg.sum(1)>3)[0]; cols=np.where(fg.sum(0)>3)[0]
    rep[pn]=dict(top=int(rows.min()),bottom=int(rows.max()),x=[int(cols.min()),int(cols.max())])

json.dump(rep,open('/tmp/csp-report.json','w'),indent=1); print(json.dumps(rep,indent=1))

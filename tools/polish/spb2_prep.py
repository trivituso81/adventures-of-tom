#!/usr/bin/env python3
"""Sheet-Pan Bribe fix batch prep (kfspb4, 2026-12-10). Free, no fal spend.
  python3 -I tools/polish/spb2_prep.py <dir with spb-A2 / spb_prop-bun / spb-prop-emptypan .jpeg> <out dir>
Resizes 1530x2720 to 720x1280 PNG (box). spb-A2 gets the border grey snapped to #808080 and is aligned to sb-idle (feet row and x, at most 6 px).
The two props are resized only (grey snapped, no shift)."""
import sys, os, json, numpy as np, cv2
from PIL import Image
IDLE='art/raw/keyframes/star-baker/sb-idle.png'; Z=sys.argv[1].rstrip('/')+'/'; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
def load(p):
    im=Image.open(p).convert('RGB')
    return np.asarray(im.resize((720,1280),Image.BOX) if im.size!=(720,1280) else im).copy()
def snap(a,tol=14):
    near=(np.abs(a.astype(int)-128).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(near,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    out=a.copy(); out[np.isin(lab,list(border))]=128; return out
def feet(a,band=40):
    fg=np.abs(a.astype(int)-128).max(axis=2)>14; rows=np.where(fg.sum(1)>3)[0]; t,b=rows.min(),rows.max()
    cols=np.where(fg[b-band:b+1].sum(0)>0)[0]; return int(t),int(b),(cols.min()+cols.max())/2
def shift(a,dx,dy):
    out=np.full_like(a,128); h,w=a.shape[:2]
    out[max(0,dy):min(h,h+dy),max(0,dx):min(w,w+dx)]=a[max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]; return out
rep={}; it,ib,ix=feet(snap(load(IDLE))); rep['sb-idle']=dict(top=it,feet=ib,fx=ix)
a=snap(load(Z+'spb-A2.jpeg')); t,b,x=feet(a); dy=int(ib-b); dx=int(round(ix-x)); assert abs(dy)<=6 and abs(dx)<=6,(dy,dx)
a2=shift(a,dx,dy) if (dx or dy) else a; rep['spb-A2']=dict(before=dict(top=t,feet=b,fx=x),shift=dict(dx=dx,dy=dy),after=dict(zip(('top','feet','fx'),feet(a2))))
Image.fromarray(a2).save(OUT+'/spb-A2.png')
for src,dst in (('spb_prop-bun','spb-prop-bun'),('spb-prop-emptypan','spb-prop-emptypan')):
    p=snap(load(Z+src+'.jpeg')); Image.fromarray(p).save(OUT+'/'+dst+'.png')
    fg=np.abs(p.astype(int)-128).max(axis=2)>14; ys,xs=np.where(fg); rep[dst]=dict(bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())])
print(json.dumps(rep,indent=1))

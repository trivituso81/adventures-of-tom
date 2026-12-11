#!/usr/bin/env python3
"""smb-A0 keyframe prep (gracekf1m, 2026-12-10). Free. Resize 1530x2720 to 720x1280 (box), snap border grey to #808080,
align to studio-grace-idle-grey by feet row and feet x-centre (at most 6 px).
  python3 -I tools/polish/smb_a0_prep.py <input image> <out png>"""
import sys, json, numpy as np, cv2
from PIL import Image
IDLE='art/raw/stage/studio-grace-idle-grey.png'
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(720,1280): im=im.resize((720,1280), Image.BOX)
    return np.asarray(im).copy()
def snap(a, tol=14):
    near=(np.abs(a.astype(int)-128).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(near,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    m=np.isin(lab,list(border)); out=a.copy(); out[m]=128; return out
def feet(a, band=40):
    fg=(np.abs(a.astype(int)-128).max(axis=2)>14); rows=np.where(fg.sum(1)>3)[0]; t,b=rows.min(),rows.max()
    cols=np.where(fg[b-band:b+1].sum(0)>0)[0]; return int(t),int(b),(cols.min()+cols.max())/2,int(cols.max()-cols.min())
def shift(a,dx,dy):
    out=np.full_like(a,128); h,w=a.shape[:2]
    ys=slice(max(0,dy),min(h,h+dy)); yd=slice(max(0,-dy),min(h,h-dy)); xs=slice(max(0,dx),min(w,w+dx)); xd=slice(max(0,-dx),min(w,w-dx))
    out[ys,xs]=a[yd,xd]; return out
idle=snap(load(IDLE)); it,ib,ix,iw=feet(idle)
a=snap(load(sys.argv[1])); t,b,x,w=feet(a)
dy=ib-b; dx=int(round(ix-x))
rep=dict(anchor=dict(top=it,feet=ib,h=ib-it+1,fx=ix,span=iw),before=dict(top=t,feet=b,h=b-t+1,fx=x,span=w),shift=dict(dx=dx,dy=dy))
if abs(w-iw)>6: dx=0; rep['note']='stance spread differs; feet row only'; rep['shift']=dict(dx=0,dy=dy)
assert abs(dy)<=6 and abs(dx)<=6, rep
if dx or dy: a=shift(a,dx,dy)
t2,b2,x2,w2=feet(a); rep['after']=dict(top=t2,feet=b2,h=b2-t2+1,fx=x2,span=w2)
Image.fromarray(a).save(sys.argv[2]); print(json.dumps(rep,indent=1))

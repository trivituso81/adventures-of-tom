#!/usr/bin/env python3
"""Ice Cream Fling keyframe prep (rosekf1i, 2026-12-10). Free, no fal spend. Same method as bbp_prep.py (Grace; made from phc_prep.py).

  python3 -I tools/polish/icf_prep.py <dir with icf-A icf-B icf-Bopen .jpeg|.png> <out dir> [--measure]

Resizes every image to 720x1280 PNG (box filter), snaps border-connected grey within 14 levels of #808080 to exactly #808080,
aligns icf-A (feet row and x) and icf-B (feet row only) to studio-rose-candy-idle-grey by up to 6 px (stops and reports when more), registers icf-Bopen on the
upper face and pastes only its mouth and jaw onto icf-B (hard outer edge, 4 px inner feather, every other pixel asserted
byte-identical). Prints a JSON report. --measure prints measurements and writes nothing."""
import sys, os, json, glob
import numpy as np, cv2
from PIL import Image
ANCHOR='art/raw/stage/studio-rose-candy-idle-grey.png'
args=[a for a in sys.argv[1:] if not a.startswith('--')]; MEASURE='--measure' in sys.argv
Z=args[0].rstrip('/')+'/'; OUT=args[1]
def path(n):
    for e in ('.png','.jpeg','.jpg','.png.jpeg'):
        if os.path.exists(Z+n+e): return Z+n+e
    raise SystemExit('missing '+n)
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(720,1280): im=im.resize((720,1280), Image.BOX)
    return np.asarray(im).copy()
ENCLOSED=[0]
def snap(a, tol=14):
    near=(np.abs(a.astype(int)-128).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(near,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    m=np.isin(lab,list(border)); out=a.copy(); out[m]=128
    # an enclosed gap of background (between the legs of a pose) is the same flat grey but not border-connected: snap it too when it is
    # a flat neutral blob of 300 px or more within the same 14 levels (piccheck calls a left-over one a ghost). Reported as enclosed_snapped.
    for k in range(1,n):
        if k in border: continue
        blob=lab==k
        if blob.sum()>=300 and a[blob].std(0).max()<6: out[blob]=128; ENCLOSED[0]+=int(blob.sum())
    return out,m
SPECK=[0]
def clean_specks(a):
    """rosekf1b method (gbp-B): every pixel 1 to 45 levels off grey outside the figure's silhouette (the strong-colour core, off grey by more than 45,
    grown 6 px, holes filled) goes to exactly 128. Nothing inside the silhouette changes."""
    d=np.abs(a.astype(int)-128).max(axis=2)
    core=(d>45).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(core,connectivity=8)
    keep=np.zeros_like(core)
    for k in range(1,n):
        if st[k,cv2.CC_STAT_AREA]>=150: keep[lab==k]=1     # drop isolated strong specks too (they are noise, not figure)
    sil=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    cnts,_=cv2.findContours(sil,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); fill=np.zeros_like(sil); cv2.drawContours(fill,cnts,-1,1,-1)
    out=a.copy(); m=(fill==0)&(d>0); SPECK[0]+=int(m.sum()); out[fill==0]=128
    return out
def fgmask(a): return np.abs(a.astype(int)-128).max(axis=2)>14
def feet(a, band=40):
    fg=fgmask(a); rows=np.where(fg.sum(1)>3)[0]; t,b=rows.min(),rows.max()
    cols=np.where(fg[b-band:b+1].sum(0)>0)[0]
    return int(t),int(b),(cols.min()+cols.max())/2,int(cols.min()),int(cols.max())
def feet30(a):
    # piccheck's feet row: rows with more than 3 pixels more than 30 levels off grey. icf-B's soles are soft, so its faint tail (what feet() sees)
    # is 2 px lower than the hard edge piccheck sees; B is aligned so its hard edge sits on the anchor's hard edge (both within 1 px of the tail row too).
    return int(np.where((np.abs(a.astype(int)-128).max(axis=2)>30).sum(1)>3)[0].max())
def shift(a,dx,dy):
    out=np.full_like(a,128); h,w=a.shape[:2]
    ys=slice(max(0,dy),min(h,h+dy)); yd=slice(max(0,-dy),min(h,h-dy))
    xs=slice(max(0,dx),min(w,w+dx)); xd=slice(max(0,-dx),min(w,w-dx))
    out[ys,xs]=a[yd,xd]; return out
rep={}; imgs={}
idle,_=snap(load(ANCHOR)); it,ib,ix,il,ir=feet(idle)
rep['anchor']=dict(top=it,feet=ib,h=ib-it+1,fx=ix,shoe_span=[il,ir])
for f in ['icf-A','icf-B']:
    a,m=snap(load(path(f))); SPECK[0]=0; a=clean_specks(a); spk=SPECK[0]; t,b,x,l,r=feet(a)
    corners=[tuple(a[y,x_]) for y,x_ in ((0,0),(0,719),(1279,0),(1279,719))]
    dy=int(ib-b); dx=int(round(ix-x))
    if f=='icf-B': dy=int(feet30(idle)-feet30(a))
    # a pose whose shoe span differs from the anchor's by more than 6 px has moved its stance (a lean, a wide stance): feet row only,
    # as the brief says; the head's x is then checked against the other poses instead (see head_x below)
    stance_moved=abs((r-l)-(ir-il))>6
    if stance_moved or f=='icf-B': dx=0   # feet row only (work order)
    ys,xs=np.where(fgmask(a)[t:t+220]); head_x=float(xs.mean())
    rep[f]=dict(before=dict(top=t,feet=b,h=b-t+1,fx=x,shoe_span=[l,r]),need=dict(dx=dx,dy=dy),stance_moved=bool(stance_moved),head_x_before=round(head_x,1),corners=[list(map(int,c)) for c in corners])
    rep[f]['enclosed_snapped_px']=ENCLOSED[0]; ENCLOSED[0]=0; rep[f]['speck_px_snapped']=spk
    imgs[f]=a
if MEASURE: print(json.dumps(rep,indent=1)); sys.exit(0)
bad=[f for f in imgs if abs(rep[f]['need']['dx'])>6 or abs(rep[f]['need']['dy'])>6]
if bad: print(json.dumps(rep,indent=1)); raise SystemExit('STOP: drift beyond 6 px: '+', '.join(bad))
os.makedirs(OUT,exist_ok=True)
for f in list(imgs):
    dx,dy=rep[f]['need']['dx'],rep[f]['need']['dy']
    if dx or dy: imgs[f]=shift(imgs[f],dx,dy)
    t2,b2,x2,l2,r2=feet(imgs[f]); ys_,xs_=np.where(fgmask(imgs[f])[t2:t2+220]); rep[f]['head_x_after']=round(float(xs_.mean()),1); rep[f]['shift']=dict(dx=dx,dy=dy); rep[f]['after']=dict(top=t2,feet=b2,h=b2-t2+1,fx=x2,shoe_span=[l2,r2])
B=imgs['icf-B']; O,_=snap(load(path('icf-Bopen'))); SPECK[0]=0; O=clean_specks(O); rep['icf-Bopen-speck_px_snapped']=SPECK[0]
# registration of Copen to C on the upper face (forehead and eyes). Rows come from the head: top of hair to about 40 percent of head height below
ht=rep['icf-B']['after']['top']; FACE=(ht+20,ht+110)
best=None
for dy in range(-6,7):
    for dx in range(-6,7):
        S=shift(O,dx,dy); d=np.abs(S[FACE[0]:FACE[1]].astype(int)-B[FACE[0]:FACE[1]].astype(int)).mean()
        if best is None or d<best[0]: best=(d,dx,dy)
d0,odx,ody=best; O=shift(O,odx,ody); rep['icf-Bopen-registration']=dict(dx=odx,dy=ody,mean_diff_upper_face=round(float(d0),3))
D=np.abs(O.astype(int)-B.astype(int)).max(axis=2).astype(np.float32); Dm=cv2.GaussianBlur(D,(0,0),2.0)
# face box: between 35 and 62 percent of the way down the head to the chin, centred on the head
fg=fgmask(B); rows=np.where(fg.sum(1)>3)[0]; cols=np.where(fg[ht:ht+260].sum(0)>0)[0]
# lower face only: the mouth, the lips' glow and the chin line (x 240 to 370, y 565 to 635 on the 720 x 1280 canvas). The open picture is
# a separate generation, so hair, eyes and brows differ a little too; none of those is pasted.
roi=np.zeros(D.shape,bool); roi[565:635,240:370]=True
if os.environ.get('GBP_ROI'):
    y0,y1,x0,x1=map(int,os.environ['GBP_ROI'].split(',')); roi[:]=False; roi[y0:y1,x0:x1]=True
m0=((Dm>18)&roi).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m0,connectivity=8)
keep=[k for k in range(1,n) if st[k,cv2.CC_STAT_AREA]>=20]
pts=np.column_stack(np.where(np.isin(lab,keep)))[:,::-1].astype(np.int32)
M=np.zeros(D.shape,np.uint8); cv2.fillConvexPoly(M,cv2.convexHull(pts),1)
M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
cnts,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); M2=np.zeros_like(M); cv2.drawContours(M2,cnts,-1,1,-1); M=M2
ys,xs=np.where(M>0); rep['mouth_mask']=dict(px=int(M.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())])
dist=cv2.distanceTransform(M,cv2.DIST_L2,3); alpha=np.clip(dist/4.0,0,1)[...,None]
comp=(B*(1-alpha)+O*alpha).round().astype(np.uint8)
outside=M==0
assert (comp[outside]==B[outside]).all(); rep['outside_mask_identical_to_B']=True; rep['outside_px']=int(outside.sum())
rep['changes_outside_mask_between_C_and_Copen_px']=int(((D>25)&outside).sum())
for name,arr in [('icf-A',imgs['icf-A']),('icf-B',imgs['icf-B']),('icf-Bopen',comp)]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
json.dump(rep,open('/tmp/icf-report.json','w'),indent=1); print(json.dumps(rep,indent=1))

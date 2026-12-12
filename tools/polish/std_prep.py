#!/usr/bin/env python3
"""Standard battle keyframe prep for one person (stdanim2, 2026-12-11). Free, no fal spend. Same method as chs_prep.py.

  python3 -I tools/polish/std_prep.py <zip folder> <out dir> --who rose [--measure]

Resizes every keyframe to 720x1280 PNG (box filter), snaps border-connected grey within 14 levels of #808080 to exactly #808080
(and enclosed flat grey gaps of 300 px or more), aligns standing and wide-stance frames to the person's grey idle anchor by up to
6 px (feet row and feet x-centre; a wide stance or a one-foot pose shifts the feet row only), and leaves kneeling and sitting
frames (koa, kob) where they are (the body is lower by design). A frame more than 6 px off is NOT shifted and is reported.
MAP names each zip file by what it shows (matched by eye, the zip has Gemini file names). Prints a JSON report."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image
ap=argparse.ArgumentParser(); ap.add_argument('zdir'); ap.add_argument('out'); ap.add_argument('--who',default='rose'); ap.add_argument('--measure',action='store_true')
ap.add_argument('--report',default=None); ap.add_argument('--force-shift',default='',help='comma list of codes to shift even when over 6 px (Tom said go, 2026-12-11)'); ap.add_argument('--anchor',default=None,help='the grey idle anchor to align to (default: by --who)'); ap.add_argument('--xalign',default='',help='comma list of codes to also align on the feet x-centre (upright poses)'); ap.add_argument('--fit',action='store_true',help='scale every frame by ONE factor (anchor height / median standing height) so the figure matches the anchor size (clip rule 6), then align; koa and kob rest their lowest point on the feet row'); ap.add_argument('--map',default=None,help='json file {code: zip file name} (default: the Rose candy zip)'); a=ap.parse_args()
ANCHOR=a.anchor or (f'art/raw/stage/studio-{a.who}-candy-idle-grey.png' if a.who=='rose' else f'art/raw/stage/studio-{a.who}-idle-grey.png')
MAP={'koa':'Gemini_Generated_Image_2rtrf32rtrf32rtr.jpeg','giv':'Gemini_Generated_Image_5zqwvd5zqwvd5zqw(1).jpeg','cst':'Gemini_Generated_Image_5zqwvd5zqwvd5zqw(2).jpeg',
 'lvl':'Gemini_Generated_Image_d4hu8od4hu8od4hu(1).jpeg','vic':'Gemini_Generated_Image_d4hu8od4hu8od4hu.jpeg','kob':'Gemini_Generated_Image_modmz3modmz3modm(1).jpeg',
 'trd':'Gemini_Generated_Image_modmz3modmz3modm.jpeg','grd':'Gemini_Generated_Image_q8wbv2q8wbv2q8wb(3).jpeg','hit':'Gemini_Generated_Image_q8wbv2q8wbv2q8wb(4).jpeg',
 'ddg':'Gemini_Generated_Image_q8wbv2q8wbv2q8wb(5).jpeg','runb':'Gemini_Generated_Image_qn354iqn354iqn35(1).jpeg','runa':'Gemini_Generated_Image_qn354iqn354iqn35.jpeg'}
if a.map: MAP=json.load(open(a.map))
ROWONLY_DROP=set(x for x in a.xalign.split(',') if x)
LOWER={'kob'}            # sit: no shift (the lowest point is the seat and hands, 37 px above the ground line, by design)
ROWONLY={'cst','ddg','hit','runa','runb','trd','grd','vic','koa'}   # wide stance, lean or one lifted foot: feet row only
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(720,1280): im=im.resize((720,1280),Image.BOX)
    return np.asarray(im).copy()
ENC=[0]
def snap(x,tol=14):
    # the Gemini JPEGs sit near 119, not 128: measure from the picture's own border median, then set the snapped pixels to exactly 128
    ref=np.median(np.concatenate([x[0],x[-1],x[:,0],x[:,-1]]).astype(int),0)
    near=(np.abs(x.astype(int)-ref).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(near,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    out=x.copy(); out[np.isin(lab,list(border))]=128
    for k in range(1,n):
        if k in border: continue
        b=lab==k
        if b.sum()>=300 and x[b].std(0).max()<6: out[b]=128; ENC[0]+=int(b.sum())
    return out
def fg(x): return np.abs(x.astype(int)-128).max(axis=2)>14
def feet(x,band=40):
    f=fg(x); rows=np.where(f.sum(1)>3)[0]; t,b=rows.min(),rows.max()
    cols=np.where(f[b-band:b+1].sum(0)>0)[0]; return int(t),int(b),(cols.min()+cols.max())/2,int(cols.min()),int(cols.max())
def shift(x,dx,dy):
    o=np.full_like(x,128); h,w=x.shape[:2]
    o[max(0,dy):min(h,h+dy),max(0,dx):min(w,w+dx)]=x[max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]; return o
idle=snap(load(ANCHOR)); it,ib,ix,il,ir=feet(idle)
rep={'anchor':dict(top=it,feet=ib,h=ib-it+1,fx=ix,shoe_span=[il,ir])}; imgs={}
SC=1.0
if a.fit:
    # one scale for the whole set: anchor height over the median height of the upright frames (never per frame, so the poses keep their relative size)
    up=[feet(snap(load(os.path.join(a.zdir,MAP[c]))))[:2] for c in ('vic','giv','cst','trd','lvl') if c in MAP]
    SC=(ib-it+1)/float(np.median([b-t+1 for t,b in up])); rep['fit_scale']=round(SC,4)
def fit_scale(x):
    # scale about the picture's centre column, then place so that column stays at x=360 (the feet row is set by the alignment step)
    if abs(SC-1)<1e-6: return x
    h,w=x.shape[:2]; y=cv2.resize(x,(round(w*SC),round(h*SC)),interpolation=cv2.INTER_AREA)
    o=np.full_like(x,128); ox=int(round(w/2-y.shape[1]/2)); oy=int(round(h-y.shape[0]))
    o[oy:oy+y.shape[0],ox:ox+y.shape[1]]=y; return o
for c,fn in MAP.items():
    x=fit_scale(snap(load(os.path.join(a.zdir,fn)))); t,b,fx,l,r=feet(x)
    corners=[list(map(int,x[y,xx])) for y,xx in((0,0),(0,719),(1279,0),(1279,719))]
    dy=int(ib-b); dx=int(round(ix-fx))
    mode='row' if (a.fit and c in LOWER) else 'none' if c in LOWER else ('row' if (c in ROWONLY and c not in ROWONLY_DROP) else 'row+x')
    if mode!='row+x': dx=0
    if mode=='none': dx=dy=0
    rep[c]=dict(file=fn,before=dict(top=t,feet=b,h=b-t+1,fx=fx,shoe_span=[l,r]),mode=mode,need=dict(dx=dx,dy=dy),corners=corners,enclosed_snapped_px=ENC[0]); ENC[0]=0
    imgs[c]=x
FORCE=set(x for x in a.force_shift.split(',') if x)
bad=[c for c in imgs if (abs(rep[c]['need']['dx'])>6 or abs(rep[c]['need']['dy'])>6) and c not in FORCE]
rep['over_6px_not_shifted']=bad; rep['forced']=sorted(FORCE)
if not a.measure:
    os.makedirs(a.out,exist_ok=True)
    for c,x in imgs.items():
        dx,dy=rep[c]['need']['dx'],rep[c]['need']['dy']
        if c not in bad and (dx or dy): x=shift(x,dx,dy)
        elif c in bad: rep[c]['shift']='NOT applied (over 6 px)'
        t,b,fx,l,r=feet(x); rep[c]['after']=dict(top=t,feet=b,h=b-t+1,fx=fx,shoe_span=[l,r])
        Image.fromarray(x).save(f'{a.out}/{c}.png')
if a.report: json.dump(rep,open(a.report,'w'),indent=1)
print(json.dumps(rep,indent=1))

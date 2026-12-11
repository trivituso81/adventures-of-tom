#!/usr/bin/env python3
"""Standard battle keyframe prep for Tom's Frequent Flier and Star Baker (stdanim2e, 2026-12-11). Free, no fal spend.

  python3 -I tools/polish/std_prep2.py <ff zip folder> <sb zip folder> <ff anchor> <sb anchor> <out folder>

Resizes each keyframe to 720x1280 PNG, snaps the picture's own border grey (about 119 in the Gemini JPEGs) to exactly #808080,
paints out the faint pencil ground shading under the soles and knees (Frequent Flier hit, koa, kob, trd: below the lowest solid outline per column,
or a flood fill from the border that cannot cross the dark outline for koa and kob) and the skin-toned far-elbow sliver behind the near shoulder
(Star Baker runb), then shifts upright frames up to 6 px to the idle anchor (feet row; giv also x) and koa and kob horizontally only (torso-band x).
A frame more than 6 px off is NOT shifted and is reported. The file names of the zips (Gemini names) are matched by eye in FF and SB below."""
import argparse
import os, json
import numpy as np, cv2
from PIL import Image
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(720,1280): im=im.resize((720,1280),Image.BOX)
    return np.asarray(im).copy()
def border_ref(x): return np.median(np.concatenate([x[0],x[-1],x[:,0],x[:,-1]]).astype(int),0)
def snap(x,tol=14):
    ref=border_ref(x)
    near=(np.abs(x.astype(int)-ref).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(near,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    out=x.copy(); out[np.isin(lab,list(border))]=128
    for k in range(1,n):
        if k in border: continue
        b=lab==k
        if b.sum()>=300 and x[b].std(0).max()<6: out[b]=128
    return out
def fg(x): return np.abs(x.astype(int)-128).max(axis=2)>14
def feet(x,band=40):
    f=fg(x); rows=np.where(f.sum(1)>3)[0]; t,b=rows.min(),rows.max()
    cols=np.where(f[b-band:b+1].sum(0)>0)[0]; return int(t),int(b),(cols.min()+cols.max())/2,int(cols.min()),int(cols.max())
def shift(x,dx,dy):
    o=np.full_like(x,128); h,w=x.shape[:2]
    o[max(0,dy):min(h,h+dy),max(0,dx):min(w,w+dx)]=x[max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]; return o

def paint_ground(x,band=110,thr=18,open_k=9,grow=3):
    """Set faint pencil ground shading below the figure to flat 128. Keeps only the solid figure (opening drops thin strokes and soft smears)."""
    d=np.abs(x.astype(int)-128).max(axis=2)
    M=(d>thr).astype(np.uint8)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(open_k,open_k))
    core=cv2.morphologyEx(M,cv2.MORPH_OPEN,k)
    keep=cv2.dilate(core,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*grow+1,2*grow+1)))
    t,b,_,_,_=feet(x)
    out=x.copy(); reg=np.zeros(M.shape,bool); reg[max(0,b-band):,:]=True
    kill=reg&(keep==0)&(d>0)
    out[kill]=128
    return out,int(kill.sum())

def lum(x): return 0.299*x[...,0]+0.587*x[...,1]+0.114*x[...,2]
def paint_ground2(x,thr=70,min_area=250,W=1):
    """Per column, everything below the lowest solid dark outline pixel is ground: set to flat 128.
    Solid = dark pixels (outline, shoe black) that survive a 3x3 opening and belong to a component of min_area or more."""
    E=(lum(x)<thr).astype(np.uint8)
    Eo=cv2.morphologyEx(E,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(Eo,connectivity=8)
    keep=np.zeros(E.shape,bool)
    for k in range(1,n):
        if st[k,cv2.CC_STAT_AREA]>=min_area: keep|=(lab==k)
    L=lum(x); light=(L>=138)&(np.abs(x.astype(int)-128).max(axis=2)>0)   # fabric, skin, midsole: lighter than the ground, never shadow
    out=x.copy(); n_painted=0
    prof=np.zeros(x.shape[1],int)
    for c in range(x.shape[1]):
        rows=np.where(keep[:,c])[0]; lr=np.where(light[:,c])[0]
        lo=max(rows.max() if len(rows) else -1, (lr.max()+3) if len(lr) else -1)
        prof[c]=(lo+2) if lo>=0 else 0
    if W>1: prof=cv2.dilate(prof.astype(np.uint16).reshape(1,-1),np.ones((1,W),np.uint8)).ravel().astype(int)   # a narrow dip in the profile is a gap in the outline, not ground
    for c in range(x.shape[1]):
        y0=prof[c]
        seg=out[y0:,c]; ch=(np.abs(seg.astype(int)-128).max(axis=1)>0); n_painted+=int(ch.sum()); out[y0:,c]=128
    return out,n_painted

def paint_ground3(x,bar=62,pas=134):
    """Flat-grey every ground-like pixel (bg or darker-than-ground shading) that is connected to the image border without crossing the dark outline.
    Fabric and skin are lighter than the ground, so a gap in the outline cannot let the fill into the figure."""
    L=lum(x); sat=x.max(axis=2).astype(int)-x.min(axis=2).astype(int)
    barrier=cv2.dilate((L<bar).astype(np.uint8),np.ones((3,3),np.uint8))>0
    passable=(~barrier)&(L<=pas)&(sat<40)
    n,lab=cv2.connectedComponents(passable.astype(np.uint8),connectivity=4)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    flood=np.isin(lab,list(edge))
    out=x.copy(); chg=flood&(np.abs(x.astype(int)-128).max(axis=2)>0); out[flood]=128
    # dark specks of shading that are not part of the figure: small dark components that touch the flooded ground
    dark=(L<bar).astype(np.uint8); nd,ld,st,_=cv2.connectedComponentsWithStats(dark,connectivity=8)
    big=max(range(1,nd),key=lambda k:st[k,cv2.CC_STAT_AREA]) if nd>1 else 0
    spk=np.zeros(dark.shape,bool)
    for k in range(1,nd):
        if st[k,cv2.CC_STAT_AREA]<250: spk|=(ld==k)
    spk&=cv2.dilate(flood.astype(np.uint8),np.ones((5,5),np.uint8))>0
    out[spk]=128
    return out,int(chg.sum()+spk.sum())


def solid_feet(x,thr=70,min_area=250,band=40):
    """Lowest solid dark outline row (sole bottoms) and x-centre of the dark pixels in the band above it; ignores pencil ground shading."""
    E=(lum(x)<thr).astype(np.uint8); Eo=cv2.morphologyEx(E,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(Eo,connectivity=8)
    keep=np.zeros(E.shape,bool)
    for k in range(1,n):
        if st[k,cv2.CC_STAT_AREA]>=min_area: keep|=(lab==k)
    rows=np.where(keep.any(1))[0]; b=int(rows.max())
    cols=np.where(keep[b-band:b+1].any(0))[0]
    return b,(cols.min()+cols.max())/2,int(cols.min()),int(cols.max())
def head_x(x,top,span=110):
    f=fg(x)[top:top+span]; cols=np.where(f.sum(0)>0)[0]; return (cols.min()+cols.max())/2
def drop_specks(x,area=120):
    f=(np.abs(x.astype(int)-128).max(axis=2)>0).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(f,connectivity=8); o=x.copy(); c=0
    for k in range(1,n):
        if st[k,cv2.CC_STAT_AREA]<area: o[lab==k]=128; c+=st[k,cv2.CC_STAT_AREA]
    return o,int(c)

def plain_feet(x,band=40):
    t,b,fx,l,r=feet(x); return b,fx,l,r
def torso_x(x,top,H,f0=0.30,f1=0.45):
    f=fg(x)[int(top+f0*H):int(top+f1*H)]; cols=np.where(f.sum(0)>0)[0]; return (cols.min()+cols.max())/2
def run(zdir,files,anchor_path,outdir,prefix,ground=(),ground_mode={},extra=None,feetfn=None,force=()):
    feetfn=feetfn or solid_feet
    os.makedirs(outdir,exist_ok=True)
    anc=snap(load(anchor_path)); ab,ax,al,ar=feetfn(anc); at=feet(anc)[0]; ahx=torso_x(anc,at,ab-at+1)
    rep={'anchor':dict(top=at,feet_solid=ab,feet_x=ax,head_x=ahx,height=ab-at+1)}; imgs={}   # head_x is the torso-band x-centre
    for c,fn in files.items():
        x=snap(load(os.path.join(zdir,fn))); note=[]
        if c in ground:
            if ground_mode.get(c)=='flood':
                x,n=paint_ground3(x); x,m=drop_specks(x); note.append(f'ground shading painted out ({n+m} px, flood)')
            else:
                x,n=paint_ground2(x); note.append(f'ground shading painted out ({n} px)')
        if extra and c in extra: x,msg=extra[c](x); note.append(msg)
        imgs[c]=(x,note)
    ROW1={'giv'}      # standing: feet row and x
    HORIZ={'koa','kob'}
    for c,(x,note) in imgs.items():
        t=feet(x)[0]; b,fx,l,r=feetfn(x); hx=torso_x(x,t,b-t+1)
        if c in HORIZ: mode='x only'; dx=int(round(ahx-hx)); dy=0
        elif c in ROW1: mode='row+x'; dx=int(round(ax-fx)); dy=ab-b
        else: mode='row'; dx=0; dy=ab-b
        over=(abs(dx)>6 or abs(dy)>6) and c not in force   # force: Tom said go on a measured shift over 6 px (2026-12-11 08:13)
        rep[c]=dict(file=files[c],before=dict(top=t,feet_solid=b,feet_x=fx,head_x=hx,height=b-t+1),mode=mode,need=dict(dx=dx,dy=dy),applied=(not over) and bool(dx or dy),over_6px=over,notes=note)
        y=x
        if not over and (dx or dy): y=shift(x,dx,dy)
        t2=feet(y)[0]; b2,fx2,_,_=feetfn(y)
        rep[c]['after']=dict(top=t2,feet_solid=b2,feet_x=fx2,head_x=torso_x(y,t2,b2-t2+1))
        Image.fromarray(y).save(f'{outdir}/{prefix}-{c}.png')
    Image.fromarray(anc).save(f'{outdir}/studio-{prefix}-idle-grey.png')
    return rep

P='Gemini_Generated_Image_'
ap=argparse.ArgumentParser()
for k in ('ffzip','sbzip','ffanchor','sbanchor','out'): ap.add_argument(k)
A=ap.parse_args()
def elbow(x):
    x=x.copy(); x0,x1,y0,y1=440,490,620,725
    sub=x[y0:y1,x0:x1].astype(int); r,g,b=sub[...,0],sub[...,1],sub[...,2]
    skin=((r-b)>45)&(r>=g)&(lum(sub)>105)
    n,lab,st,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8),connectivity=8)
    k=max(range(1,n),key=lambda i:st[i,cv2.CC_STAT_AREA]); comp=(lab==k).astype(np.uint8)
    grow=cv2.dilate(comp,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0
    kill=grow&~(lum(sub)<60)
    s2=x[y0:y1,x0:x1]; s2[kill]=128; x[y0:y1,x0:x1]=s2
    return x,f'far-elbow sliver painted out ({int(kill.sum())} px)'
SB={'grd':'bj6umzbj6umzbj6u.jpeg','hit':'bj6umzbj6umzbj6u(1).jpeg','ddg':'bj6umzbj6umzbj6u(2).jpeg','koa':'9302ep9302ep9302.jpeg','kob':'9302ep9302ep9302(1).jpeg','trd':'9302ep9302ep9302(2).jpeg','runa':'6qbbaw6qbbaw6qbb.jpeg','runb':'6qbbaw6qbbaw6qbb(1).jpeg','giv':'6qbbaw6qbbaw6qbb(2).jpeg','cst':'4irozt4irozt4iro.jpeg'}
FF={'grd':'d0r7qwd0r7qwd0r7.jpeg','hit':'d0r7qwd0r7qwd0r7(1).jpeg','ddg':'d0r7qwd0r7qwd0r7(2).jpeg','runa':'hkemr7hkemr7hkem.jpeg','runb':'hkemr7hkemr7hkem(1).jpeg','giv':'hkemr7hkemr7hkem(2).jpeg','koa':'rmha2nrmha2nrmha.jpeg','kob':'rmha2nrmha2nrmha(1).jpeg','trd':'sfcv09sfcv09sfcv.jpeg','cst':'swil4pswil4pswil.jpeg'}   # trd: the softer, on-model tired picture (Tom 08:13), not the deeper bend
rs=run(A.sbzip,{k:P+v for k,v in SB.items()},A.sbanchor,A.out+'/sb','tom-baker',extra={'runb':elbow},feetfn=plain_feet,force=('runa','runb','koa'))
rf=run(A.ffzip,{k:P+v for k,v in FF.items()},A.ffanchor,A.out+'/ff','tom-ff',
       ground=('hit','koa','kob','trd'),ground_mode={'koa':'flood','kob':'flood'},force=('runb','koa'))
json.dump({'star_baker':rs,'frequent_flier':rf},open(A.out+'/report.json','w'),indent=1,default=float)
for nm,r in (('SB',rs),('FF',rf)):
    a=r['anchor']; print(nm,'anchor',a)
    for c,v in r.items():
        if c=='anchor': continue
        print(nm,c,v['mode'],'need',v['need'],'applied',v['applied'],'OVER' if v['over_6px'] else '','| before feet',v['before']['feet_solid'],'h',v['before']['height'],'hx',round(v['before']['head_x'],1),'| after feet',v['after']['feet_solid'],'hx',round(v['after']['head_x'],1),v['notes'])

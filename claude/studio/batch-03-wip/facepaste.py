import sys, numpy as np
from PIL import Image
from scipy import ndimage
# usage: facepaste.py base.png raw_norm.png out.png x0 y0 x1 y1 [cartx carty]
base,raw,out=sys.argv[1:4]; x0,y0,x1,y1=map(int,sys.argv[4:8])
B=np.asarray(Image.open(base).convert('RGB')).astype(float)
R=np.asarray(Image.open(raw).convert('RGB').resize((720,1280),Image.LANCZOS)).astype(float)
dx,dy=np.load("shift.npy")
R=np.roll(np.roll(R,int(dy),0),int(dx),1)
d=np.abs(R-B).max(2); d=ndimage.gaussian_filter(d,1.5)
m=np.zeros(d.shape); m[y0:y1,x0:x1]=(d[y0:y1,x0:x1]>8)
m=ndimage.binary_closing(m,iterations=4); m=ndimage.binary_fill_holes(m)
# keep the biggest component(s)
lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1)); m=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>400])
if len(sys.argv)>=11:  # protect the cartridge: its box
    cl,ct,cr,cb=map(int,sys.argv[9:13]) if len(sys.argv)>=13 else (225,553,358,700)
    m[ct:cb,cl:cr]=False
m=ndimage.binary_dilation(m,iterations=3)
a=ndimage.gaussian_filter(m.astype(float),2.0)[...,None]
o=B*(1-a)+R*a
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out)
print('mask px',int(m.sum()),'bbox',np.where(m.any(0))[0][[0,-1]],np.where(m.any(1))[0][[0,-1]])

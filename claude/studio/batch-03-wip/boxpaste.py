import sys, numpy as np
from PIL import Image
from scipy import ndimage
# boxpaste.py base.png fitted.png out.png x0 y0 x1 y1 : take the changed pixels of fitted inside the box, feathered
base,fit,out=sys.argv[1:4]; x0,y0,x1,y1=map(int,sys.argv[4:8])
B=np.asarray(Image.open(base).convert('RGB')).astype(float)
F=np.asarray(Image.open(fit).convert('RGB')).astype(float)
d=ndimage.gaussian_filter(np.abs(F-B).max(2),1.5)>10
m=np.zeros(d.shape,bool); m[y0:y1,x0:x1]=d[y0:y1,x0:x1]
m=ndimage.binary_closing(m,iterations=5); m=ndimage.binary_fill_holes(m); m=ndimage.binary_dilation(m,iterations=4)
box=np.zeros(d.shape,bool); box[y0:y1,x0:x1]=True; m&=box
a=ndimage.gaussian_filter(m.astype(float),2.5)
inner=np.zeros(d.shape); inner[y0+3:y1-3,x0+3:x1-3]=1; a*=ndimage.gaussian_filter(inner,1.5)
a=a[...,None]; o=B*(1-a)+F*a
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out); print('mask px',int(m.sum()))

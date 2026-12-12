import sys, numpy as np
from PIL import Image
from scipy import ndimage
# defringe.py in.png out.png x0 y0 x1 y1 : thin green or magenta lines inside the box are neutralised
src,out=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7])
S=np.asarray(Image.open(src).convert('RGB')).astype(float)
r,g,b=S[...,0],S[...,1],S[...,2]
box=np.zeros(r.shape,bool); box[y0:y1,x0:x1]=True
gr=(g>r+4)&(g>b+4)&box; thin_g=gr&~ndimage.binary_dilation(ndimage.binary_opening(gr,iterations=2),iterations=1)
pk=(np.minimum(r,b)>g+4)&box; thin_p=pk&~ndimage.binary_dilation(ndimage.binary_opening(pk,iterations=2),iterations=1)
thin_p|=pk  # no magenta belongs here at all
o=S.copy()
o[...,1]=np.where(thin_g,(r+b)/2,o[...,1])
m=np.minimum(r,b)-g
o[...,0]=np.where(thin_p,r-np.clip(m,0,None),o[...,0]); o[...,2]=np.where(thin_p,b-np.clip(m,0,None),o[...,2])
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out)
print('green',int(thin_g.sum()),'pink',int(thin_p.sum()))

import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage
# magkey.py in.png prop_rgba.png x y out.png : put the prop where the magenta is, fingers kept, de-spilled
src,prop,x,y,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
A=np.asarray(Image.open(src).convert('RGB')).astype(float); H,W=A.shape[:2]
P=np.asarray(Image.open(prop).convert('RGBA')).astype(float); ph,pw=P.shape[:2]
lay=np.zeros((H,W,3)); al=np.zeros((H,W)); lay[y:y+ph,x:x+pw]=P[...,:3]; al[y:y+ph,x:x+pw]=P[...,3]/255
r,g,b=A[...,0],A[...,1],A[...,2]
k=np.clip((np.minimum(r,b)-g-40)/110,0,1)
k=np.where(ndimage.binary_dilation(k>0.9,iterations=3),k,0)
mag=np.array([255,0,255.])
fg=(A-k[...,None]*mag)/np.maximum(1-k[...,None],0.15)
fg=np.clip(fg,0,255)
# where prop exists: blend fg over prop by (1-k); where no prop: fg over inpainted bg
o=A.copy()
inprop=al>0.5
o=np.where(inprop[...,None], fg*(1-k[...,None])+lay*k[...,None], o)
hole=(k>0.05)&~inprop
o8=o.clip(0,255).astype(np.uint8)
# fill the holes from outside the prop: mask the prop too, inpaint, then put the prop back
cartzone=inprop&(k>0.05)
msk=(ndimage.binary_dilation(hole,iterations=2)|ndimage.binary_dilation(cartzone,iterations=1))
fill=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(o8,cv2.COLOR_RGB2BGR),msk.astype(np.uint8)*255,7,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
hz=ndimage.binary_dilation(hole,iterations=2)&~cartzone
import os
if os.environ.get('HOLEFROM'):
    F=np.asarray(Image.open(os.environ['HOLEFROM']).convert('RGB'))
    o8[hz]=F[hz]
else:
    o8[hz]=fill[hz]
# despill pink fringe on fingers next to the magenta
near=ndimage.binary_dilation(k>0.05,iterations=4)&(k<0.6)&~inprop | (ndimage.binary_dilation(k>0.05,iterations=4)&(k<0.6))
box=np.zeros((H,W),bool); box[max(0,y-12):y+ph+12,max(0,x-12):x+pw+12]=True
f=o8.astype(int); ex=np.clip(np.minimum(f[...,0],f[...,2])-f[...,1]-10,0,None)*(near|box)*16//10
f[...,0]-=ex; f[...,2]-=ex
o8=np.clip(f,0,255).astype(np.uint8)
# soften prop edge where it meets non-magenta (a 1px warm rim)
Image.fromarray(o8).save(out)
print('magenta px',int((k>0.5).sum()),'hole px',int(hole.sum()))

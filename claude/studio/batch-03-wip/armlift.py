import sys, numpy as np
from PIL import Image
from scipy import ndimage
src,out=sys.argv[1],sys.argv[2]; D=int(sys.argv[3])
A=np.asarray(Image.open(src).convert('RGB')).astype(float); H,W=A.shape[:2]
r,g,b=A[...,0],A[...,1],A[...,2]
box=np.zeros((H,W),bool); box[505:660,135:280]=True
skin=(r>b+30)&box
skin=ndimage.binary_closing(skin,iterations=2); skin=ndimage.binary_fill_holes(skin)
outline=ndimage.binary_dilation(skin,iterations=3)&(np.abs(A-128).max(2)>14)&box&((r>b+8)|(A.max(2)<110))
arm=(skin|outline)
arm=ndimage.binary_fill_holes(arm)
YY,XX=np.mgrid[0:H,0:W]
arm&=~((XX>=170)&(YY>=572))
lab,n=ndimage.label(arm); sz=ndimage.sum(arm,lab,range(1,n+1)); arm=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>300])
# device occluder: the light grey body
dev=(A.max(2)>150)&((A.max(2)-A.min(2))<40)&~arm
o=A.copy(); o[arm]=128
# map rows
Y,X=np.mgrid[0:H,0:W]
srcY=Y.astype(float)+D            # default: shift up by D
split=540
lo=split-D
m=(X<170)&(Y>=lo)&(Y<650); srcY[m]=split+(Y[m]-lo)*(650-split)/(650-lo)
m=(X>=170)&(X<206)&(Y>=lo)&(Y<572); srcY[m]=split+(Y[m]-lo)*(571-split)/(572-lo)
sy=np.clip(np.round(srcY).astype(int),0,H-1)
mov=arm[sy,X]; lay=A[sy,X]
# don't draw over the device front
put=mov&~(dev&(Y>=570))
o[put]=lay[put]
# soften the arm edge
a=ndimage.gaussian_filter(put.astype(float),0.7)[...,None]
o2=o.copy()
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out)
print('arm px',int(arm.sum()),'put',int(put.sum()))

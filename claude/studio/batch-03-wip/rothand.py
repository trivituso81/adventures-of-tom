import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage
src,out,ang=sys.argv[1],sys.argv[2],float(sys.argv[3])
im=np.asarray(Image.open(src).convert('RGB')).copy()
H,W=im.shape[:2]
x0,y0,x1,y1=238,668,352,765   # hand left of the watch
px,py=350,712                  # wrist pivot
reg=im[y0:y1,x0:x1].astype(int)
r,g,b=reg[...,0],reg[...,1],reg[...,2]
skin=((r-b)>60)|(((r+g+b)<330)&((r-b)>25))        # warm skin, not the grey plastic
m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=skin
m=ndimage.binary_closing(m,iterations=3); m=ndimage.binary_fill_holes(m); m=ndimage.binary_dilation(m,iterations=2)
M=cv2.getRotationMatrix2D((px,py),ang,1.0)   # positive = counter-clockwise; thumb on the left drops with negative? test
rot=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC)
mr=cv2.warpAffine(m.astype(np.uint8)*255,M,(W,H),flags=cv2.INTER_LINEAR)>127
# hole: old hand not covered by the new one -> inpaint from the plastic around it
hole=(m&~mr).astype(np.uint8)*255
base=cv2.inpaint(im,cv2.dilate(hole,np.ones((3,3)),1),5,cv2.INPAINT_TELEA) if hole.any() else im
a=cv2.GaussianBlur(mr.astype(np.float32),(0,0),0.8)[...,None]
o=base*(1-a)+rot*a
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out); print('hand px',int(m.sum()),'hole',int((hole>0).sum()))

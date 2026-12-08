import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
M=np.asarray(Image.open('mgf.png').convert('RGB')).astype(float)
F=np.asarray(Image.open('p12f.png').convert('RGB')).astype(float)
H,W=M.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
# 1. magenta block mask (with its soft fringe)
r,g,b=M[...,0],M[...,1],M[...,2]
mag=(r>170)&(b>170)&(g<110)
mag=ndimage.binary_opening(mag,iterations=1)
lab,n=ndimage.label(mag); sz=ndimage.sum(mag,lab,range(1,n+1)); mag=lab==(np.argmax(sz)+1)
ys,xs=np.where(mag); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); print('block',x0,y0,x1,y1)
fringe=ndimage.binary_dilation(mag,iterations=2)&~mag&(r>g+40)&(b>g+40)
area=ndimage.binary_dilation(mag|fringe,iterations=1)
# 2. the true cartridge, squashed a little to the block's shape, centred on it
c=Image.open('cart_cut3.png')
w=x1-x0+1+8; h=104
c=c.resize((w,h),Image.LANCZOS); C=np.asarray(c).astype(float)
cy=(y0+y1)//2; top=cy-h//2
layer=np.zeros((H,W,4)); layer[top:top+h,x0-4:x0-4+w]=C
alpha=layer[...,3:]/255
out=M.copy()
paint=area[...,None]*1.0
cart_rgb=layer[...,:3]
# where the block is but the cartridge does not reach, use the cartridge's own edge colour (should be none)
out=out*(1-paint*alpha)+cart_rgb*paint*alpha
miss=area&(alpha[...,0]<0.5); print('block px not covered',int(miss.sum()))
# 3. the blowing face from cb-P12, never over the cartridge
face=(((xx-335)/88)**2+((yy-492)/78)**2<=1)&(yy<=566)&~((xx<=x1+1)&(yy>=y0-2))
fm=ndimage.gaussian_filter(face.astype(float),2.5)[...,None]
out=out*(1-fm)+F*fm
import cv2
o8=out.clip(0,255).astype(np.uint8)
rr,gg,bb=[o8[...,i].astype(int) for i in range(3)]
tint=(rr>gg+35)&(bb>gg+35)&(xx>=x0-8)&(xx<=x1+8)&(yy>=y0-8)&(yy<=y1+8)
tint=ndimage.binary_dilation(tint,iterations=1)
print('magenta left',int(tint.sum()))
o8=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(o8,cv2.COLOR_RGB2BGR),tint.astype(np.uint8)*255,4,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
out=o8.astype(float)
Image.fromarray(out.clip(0,255).astype(np.uint8)).save('p20.png')
Image.fromarray(out.clip(0,255).astype(np.uint8)).crop((150,440,360,660)).resize((840,880)).save('z20.png')

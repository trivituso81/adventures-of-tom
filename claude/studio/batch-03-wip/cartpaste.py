import sys, numpy as np
from PIL import Image
from scipy import ndimage
# usage: cartpaste.py fitted.png out.png x y [width=133]
src,out,x,y=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); w=int(sys.argv[5]) if len(sys.argv)>5 else 133
M=np.asarray(Image.open(src).convert('RGB')).astype(float); H,W=M.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
c=Image.open('/home/claude/adventures-of-tom/claude/studio/batch-03-wip/cart_up_lifted_133.png'); hc=int(round(c.height*w/c.width))
c=c.resize((w,hc),Image.LANCZOS) if c.width!=w else c; A=ndimage.gaussian_filter(np.asarray(c)[...,3]/255.0,0.8)
al=np.zeros((H,W)); lay=np.zeros((H,W,3)); al[y:y+hc,x:x+w]=A; lay[y:y+hc,x:x+w]=np.asarray(c)[...,:3]
sil=al>0.5
mx=M.max(2); mn=M.min(2); sat=(mx-mn)/np.maximum(mx,1)
skin=(M[...,0]>M[...,2]+40)&(sat>0.3)&(yy>y+30)&(yy<y+hc+40)&(xx>x-40)&(xx<x+w+60)
skin=ndimage.binary_opening(skin,iterations=1)
lab,n=ndimage.label(skin); sz=ndimage.sum(skin,lab,range(1,n+1)); skin=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>250])
skin=ndimage.binary_closing(skin,iterations=2)
hand=skin|(ndimage.binary_dilation(skin,iterations=2)&~skin&(mx<120))
# the model's own cartridge: anything cart-coloured just outside our silhouette gets painted over by a 3px wider grey rim of the paint's edge colour
a=(al*(~hand))[...,None]
o=M*(1-a)+lay*a
rim=sil&~ndimage.binary_erosion(sil,iterations=1)&~hand
o[rim]=o[rim]*0.78+np.array([90,70,55])*0.22
import cv2
o8=o.clip(0,255).astype(np.uint8)
ring=ndimage.binary_dilation(sil,iterations=6)&~ndimage.binary_dilation(sil,iterations=1)&~hand
g=o8.astype(int); sat2=(g.max(2)-g.min(2))
grey=(abs(g[...,0]-128)<14)&(abs(g[...,1]-128)<14)&(abs(g[...,2]-128)<14)
cartlike=ring&~grey&(sat2<45)&(g.max(2)>60)&(g.max(2)<190)&(yy>y+hc-30)
cartlike=ndimage.binary_dilation(cartlike,iterations=1)&~sil&~hand
bgn=ring&grey
fill=np.zeros(o8.shape[:2],bool)
o8c=cv2.inpaint(cv2.cvtColor(o8,cv2.COLOR_RGB2BGR),cartlike.astype(np.uint8)*255,4,cv2.INPAINT_TELEA)
o8=cv2.cvtColor(o8c,cv2.COLOR_BGR2RGB)
print('remnant px',int(cartlike.sum()))
Image.fromarray(o8).save(out)
print('hand px',int(hand.sum()),'cart box',x,y,w,hc)

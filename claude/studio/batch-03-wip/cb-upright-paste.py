import numpy as np, cv2
from PIL import Image, ImageFilter
from scipy import ndimage
M=np.asarray(Image.open('mgu3f.png').convert('RGB')).astype(float)
H,W=M.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
l,t,r_,b_=np.load('cartbox_up.npy')
full=Image.open('cart_up_cut.png'); w=r_-l; h=b_-t
c=Image.open('cart_up_paint.png'); hc=int(round(c.height*h/full.height))
c=c.resize((w,hc),Image.LANCZOS)
al=np.zeros((H,W)); lay=np.zeros((H,W,3))
A=np.asarray(c)[...,3]/255.0
A=ndimage.gaussian_filter(A,0.8)          # soft painted edge
al[t:t+hc,l:l+w]=A; lay[t:t+hc,l:l+w]=np.asarray(c)[...,:3]
sil=al>0.5
def skinof(X):
    mx=X.max(2); mn=X.min(2); sat=(mx-mn)/np.maximum(mx,1)
    return (X[...,0]>X[...,2]+40)&(sat>0.3)&~((X[...,0]>X[...,1]+30)&(X[...,2]>X[...,1]+30))
sM=skinof(M)&(yy>t+40)&(yy<760); sM=ndimage.binary_opening(sM,iterations=1)
lab,n=ndimage.label(sM); sz=ndimage.sum(sM,lab,range(1,n+1)); sM=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>300])
sM=ndimage.binary_closing(sM,iterations=2)
hand=sM|(ndimage.binary_dilation(sM,iterations=2)&~sM&(M.max(2)<120))
out=M.copy()
a=(al*(~hand))[...,None]
out=out*(1-a)+lay*a
# warm painted rim instead of a black outline
rim=sil&~ndimage.binary_erosion(sil,iterations=1)&~hand
out[rim]=out[rim]*0.78+np.array([90,70,55])*0.22
# magenta left anywhere: shirt copied from 40 px below, then pink fringe painted out
o=out
magL=(o[...,0]>o[...,1]+30)&(o[...,2]>o[...,1]+30)&~sil
magL=ndimage.binary_dilation(magL,iterations=2)&~sil&~hand
src=np.roll(o,-40,axis=0); low=magL&(yy>t+12); o[low]=src[low]; top_=magL&~low

o8=o.clip(0,255).astype(np.uint8)
r,g,b=[o8[...,i].astype(int) for i in range(3)]
pink=(r>g+25)&(b>g+15)&(xx>150)&(xx<420)&(yy>520)&(yy<760)
pink=ndimage.binary_dilation(pink,iterations=1)|top_
o8=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(o8,cv2.COLOR_RGB2BGR),pink.astype(np.uint8)*255,3,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
e=ndimage.binary_dilation(magL,iterations=1)&~ndimage.binary_erosion(magL,iterations=1)
bl=cv2.GaussianBlur(o8,(0,0),1.0); o8[e]=bl[e]
Image.fromarray(o8).save('pu11.png')
Image.fromarray(o8).crop((170,380,440,760)).resize((540,760)).save('zpu11.png')
print('magenta filled',int(magL.sum()),'pink',int(pink.sum()))

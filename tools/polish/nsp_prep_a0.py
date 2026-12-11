"""Prep nsp-A0 (Grace standing, hands tucked behind her waist, no ball). Same steps as nsp_prep.py for a figure
keyframe: resize 720x1280 box, snap border grey, shift up to 6 px onto the idle anchor.
  python3 -I tools/polish/nsp_prep_a0.py <input image> <out png>"""
import sys,json,numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
L=open('tools/polish/nsp_prep.py').read().split('\n')
sys.argv=['x','/nonexistent','/tmp/nsp-a0-unused']
exec('import cv2,os\n'+'\n'.join(L[11:43]))  # helpers: IDLE,load,snap,feet,shift,span and the idle measurements
IDLE_=idle
im=Image.open(src).convert('RGB'); im=im.resize((720,1280),Image.BOX); a=np.asarray(im).copy()
a,_=snap(a); t,b,x=feet(a); dy=int(ib-b); dx=int(round(ix-x))
assert abs(dy)<=6 and abs(dx)<=6,(dy,dx)
if dx or dy: a=shift(a,dx,dy)
t2,b2,x2=feet(a)
Image.fromarray(a).save(dst)
cols=np.where((np.abs(a.astype(int)-128).max(axis=2)>14).any(0))[0]
print(json.dumps(dict(before=dict(top=int(t),feet=int(b),fx=float(x)),shift=dict(dx=dx,dy=dy),after=dict(top=int(t2),feet=int(b2),h=int(b2-t2+1),fx=float(x2)),span_x=[int(cols.min()),int(cols.max())],corners=[list(map(int,a[y,x_])) for y,x_ in [(0,0),(0,719),(1279,0),(1279,719)]],anchor=dict(top=int(it),feet=int(ib),h=int(ib-it+1),fx=float(ix)))))

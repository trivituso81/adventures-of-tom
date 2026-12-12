"""Set a raw picture's background (border-connected, within 14 of its median border grey) to flat 128. usage: bgnorm.py in out"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
b=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]);med=np.median(b,0)
m=np.abs(a-med).max(2)<=14
lab,_=ndimage.label(m);edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(edge));a[bg]=128
Image.fromarray(a.astype(np.uint8)).save(sys.argv[2]);print('bg px',int(bg.sum()),'median',med)

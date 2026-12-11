#!/usr/bin/env python3
"""kfspb5: trim the flat icing puddles and the detached drop off spb-prop-bun.png (Tom 12-10 17:05) so the roll reads cleanly flying through the air.
Writes art/raw/stage/spb-prop-bun-trim.png (original stays). Coordinates are in a 2x zoom of the crop (80,460)-(640,820) of the 720x1280 picture."""
import numpy as np
from PIL import Image
im=np.array(Image.open('art/raw/keyframes/star-baker/spb-prop-bun.png').convert('RGB')); H,W=im.shape[:2]
yy,xx=np.mgrid[0:H,0:W]; zx=(xx-80)*2.0; zy=(yy-460)*2.0
cut=((zy>=405)&(zx<150+0.5*(zy-410)))                      # left puddle
cut|=((zy>=410)&(zx>1002-0.25*(zy-410)))                  # right puddle
cut|=((zx>900)&(zy>548))                                  # detached drop
cut|=((zx>=655)&(zy>=600+0.0*(zx))&(zy> 652-0.42*(zx-655)))   # bottom puddle below the roll's base
out=im.copy(); out[cut]=128
from scipy import ndimage as ndi
fg=np.abs(out.astype(int)-128).max(axis=2)>14; lab,n=ndi.label(fg); sz=ndi.sum(fg,lab,range(1,n+1))
for l in range(1,n+1):
    if sz[l-1]<600: out[lab==l]=128   # stray bits left by the cuts
Image.fromarray(out).save('art/raw/stage/spb-prop-bun-trim.png')
Image.fromarray(out).crop((80,460,640,820)).resize((1120,720)).save('/home/claude/spb-work/bun-trim-zoom.png')

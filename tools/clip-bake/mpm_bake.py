#!/usr/bin/env python3
"""tools/clip-bake/mpm_bake.py (mpmkf4, card c-mpmkf4, 2026-12-11): bake Grace's Masterpiece Portrait Makeover (mpm, live id masterpiece_portrait_makeover, Craft Artist Capstone, 10.0 s after the 1.5 s banner)
from Tom's Gemini keyframes and the three passed H3 Max bridges (mpm1, mpm3, mpm4; the t1 passes). Bridge 2 (every try, mpm-bridge2*) failed four times the same way and is retired: the painting window uses no video.
Bria cut-outs: video mattes of the three bridges (studio_matte.py repairs and keys them) and static cut-outs (<name>-cut.png, 720 x 1280) of every still, mapped into the 768 x 1344 clip frame the way ovs_bake.py does.
  reach  mpm1-stand-A 0 to 21        (standing to A, the brush comes up, 0.0 to 0.6 s)
  holda  mpm-A (closed), mpm-Aopen    (A held, 0.6 to 2.9 s; the line "Hold that pose. Perfect. Don't move." on the mouth swap)
  paint  mpm-mid2 / mpm-B x4 dabs     (8 pictures at 4 fps, 2.9 to 5.0 s, ends on B)
  close  mpm3-B-C 0 to 21             (B to C, 5.0 to 5.5 s)
  heldc  mpm-C                        (C held, two identical pictures; the part holds 3.1 s on the engine's lipsync hold, mouth open as drawn, 5.5 to 8.6 s)
  lower  mpm4-C-stand 0 to 38         (C to standing, 8.6 to 10.0 s)
Props: grace/mpm_easel (the blank easel), grace/mpm_easel_done (the same easel with mpm-prop-portrait fitted over its canvas, so the swap is clean), grace/mpm_glitter (the glitter blast).
Usage (repo root): python3 -I tools/clip-bake/mpm_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-craft-artist'); BR = os.path.join(KF, 'bridges')
TAG = 'mpmkf4'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what, fps=24):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/mpm_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def stage_prop(png, key):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), png, key, '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)

def easel_done(path):
    """The blank easel with the portrait fitted over its canvas: the canvas is the biggest near-white block of the easel cut-out."""
    e = Image.open(f'{BR}/mpm-prop-easel-cut.png').convert('RGBA'); p = Image.open(f'{BR}/mpm-prop-portrait-cut.png').convert('RGBA')
    ea = np.array(e); white = (ea[..., 3] > 127) & (ea[..., :3].min(2) > 215)
    from scipy import ndimage
    lab, n = ndimage.label(white); sz = ndimage.sum(white, lab, range(1, n + 1)); big = lab == (1 + int(np.argmax(sz)))
    ys, xs = np.where(big); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    print('canvas box', x0, y0, x1, y1)
    pb = p.crop(p.getbbox()); pb = pb.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    e.alpha_composite(pb, (int(x0), int(y0))); out = os.path.join(KF, 'mpm-prop-easel-done.png'); e.save(out)
    return out, (x0, y0, x1, y1), e.getbbox()

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'mpm')
    d1, d3, d4 = (decode(work, n) for n in ('mpm1-stand-A', 'mpm3-B-C', 'mpm4-C-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(22)]; close = [fr(d3, i) for i in range(22)]; lower = [fr(d4, i) for i in range(39)]
    a, ma = cut_frame('mpm-A'); ao, mao = cut_frame('mpm-Aopen'); md, mmd = cut_frame('mpm-mid2'); b, mb = cut_frame('mpm-B'); c, mc = cut_frame('mpm-C')
    print('holda: A alpha %d px, Aopen alpha %d px, differ %d px' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    K = lambda a_, m_: keyed(a_, m_)
    paint = []
    for _ in range(4): paint += [K(md, mmd), K(b, mb)]    # four dabs of one mid2 and one B picture each, 250 ms a picture (fps 4); the last ends on B
    put(out, 'reach', reach); put(out, 'holda', [K(a, ma), K(ao, ma)]); put(out, 'paint', paint); put(out, 'close', close); put(out, 'heldc', [K(c, mc)] * 2); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_mpm_reach', 'mpm1-stand-A video frames 0 to 21: standing to A, the brush comes up'),
                            ('holda', 'grace_mpm_holda', 'mpm-A and mpm-Aopen cut-outs (mouth closed, mouth open): the pose she asks the monster to hold'),
                            ('paint', 'grace_mpm_paint', 'mpm-mid2 and mpm-B cut-outs, four dabs of twelve pictures, ending on B (no video: bridge 2 retired)'),
                            ('close', 'grace_mpm_close', 'mpm3-B-C video frames 0 to 21: B to C, arms out for the reveal'),
                            ('heldc', 'grace_mpm_heldc', 'mpm-C cut-out: the Ta-da pose held'),
                            ('lower', 'grace_mpm_lower', 'mpm4-C-stand video frames 0 to 38: C to standing')):
        bake(out, part, cid, stand, what, 4 if part == 'paint' else 24)
    stage_prop(f'{BR}/mpm-prop-easel-cut.png', 'grace/mpm_easel')
    done, cbox, ebox = easel_done(work); stage_prop(done, 'grace/mpm_easel_done')
    stage_prop(f'{BR}/mpm-prop-glitterblast-cut.png', 'grace/mpm_glitter')
    import json; json.dump({'canvas': [int(v) for v in cbox], 'easel_bbox': [int(v) for v in ebox]}, open(os.path.join(work, 'mpm_canvas.json'), 'w'))

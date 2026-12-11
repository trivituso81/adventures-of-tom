#!/usr/bin/env python3
"""tools/clip-bake/gss_bake.py (gracekf2d, card c-gracekf2, 2026-12-10): bake Grace's Ultra-Rare Golden Squishy Share (gss, live id colossal_diamond_gold_dumpling, Capstone, 10.0 s after the 1.5 s banner)
body clips from Tom's own keyframe bridges (sibling of csp_bake.py). Source: art/raw/keyframes/grace-squishy-collector/bridges/gss<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips,
trimmed for free to the pictures Tom named 12-10 21:44 before the Bria matte; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills gss-A and gss-Aopen (gss-<name>-cut.png, 720 x 1280,
mapped into the clip frame the way studio_matte.py maps a talk picture: scaled to 768 wide, centre-cropped to 1344 high). Parts (24 pictures a second):
  lift     gss1 pictures 0 to 9    (10, 0.417 s: the golden dumpling comes up from her hip to her chest; Tom's trim, the still tail after 0.42 s is gone)
  held     gss-A cut-out and gss-Aopen cut-out (mouth closed, mouth open; two pictures for the lip sync; the open picture takes A's outline)
  squeeze  gss2 pictures 0 to 21   (22, 0.917 s: both thumbs press the dumpling)
  hold     gss2 picture 21 repeated 18 times (the squeeze held 4.1 to 6.3 s at 8 pictures a second)
  cheek    gss3 pictures 0 to 8    (9, 0.375 s: the dumpling goes to her far cheek, her head tilts onto it; Tom's trim)
  hug      gss3 picture 8 repeated 13 times (the cheek hug held 7.0 to 8.6 s at 8 pictures a second)
  lower    gss4 pictures 0 to 33   (34, 1.417 s: the dumpling goes down behind her hip, the arms come down, she stands; Tom's trim, 1.0x in its 1.4 s window)
Also writes anchors.json (the dumpling's squeeze point in rows) and bakes the golden light-copy prop grace/gss_dumpling from the Bria cut-out of gss-prop-dumpling.png.
Usage (repo root): python3 -I tools/clip-bake/gss_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-squishy-collector'); BR = os.path.join(KF, 'bridges')
TAG = 'gracekf2d'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))
fig = lambda a: (a != MAG).any(2)

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    """A Bria cut-out of a 720 x 1280 still, mapped into the clip frame (768 x 1344). Returns (rgba, alpha mask)."""
    a = Image.open(f'{BR}/gss-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/gss_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def gold(a):
    m = (a[..., 0] > 200) & (a[..., 1] > 150) & (a[..., 2] < 95) & fig(a); lab, k = nd.label(m)
    sz = nd.sum(m, lab, range(1, k + 1)); mm = lab == 1 + int(np.argmax(sz)); ys, xs = np.where(mm); return xs.mean(), ys.mean()

PROP = os.path.join(BR, 'gss-prop-dumpling-cut.png')

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'gss')
    d1, d2, d3, d4 = (decode(work, n) for n in ('gss1-idle-A', 'gss2-A-B', 'gss3-B-C', 'gss4-C-idle')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    lift = [fr(d1, i) for i in range(10)]; squeeze = [fr(d2, i) for i in range(22)]; cheek = [fr(d3, i) for i in range(9)]; lower = [fr(d4, i) for i in range(34)]
    a, ma = cut_frame('A'); ao, mao = cut_frame('Aopen')
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    iou = lambda x, y: (x & y).sum() / (x | y).sum()
    print('seams (outline overlap): lift end to held A %.3f, held A to squeeze start %.3f, squeeze end to cheek start %.3f, cheek end to lower start %.3f, lower end to lift start %.3f' % (
        iou(fig(lift[-1]), ma), iou(ma, fig(squeeze[0])), iou(fig(squeeze[-1]), fig(cheek[0])), iou(fig(cheek[-1]), fig(lower[0])), iou(fig(lower[-1]), fig(lift[0]))))
    put(out, 'lift', lift); put(out, 'held', [keyed(a, ma), keyed(ao, ma)]); put(out, 'squeeze', squeeze); put(out, 'hold', [squeeze[-1]] * 18)
    put(out, 'cheek', cheek); put(out, 'hug', [cheek[-1]] * 13); put(out, 'lower', lower)
    stand = f'{out}/lift/k%04d.png:0'
    for part, cid, what in (('lift', 'grace_gss_lift', 'gss1 video pictures 0 to 9: the golden dumpling comes up from her hip to her chest in both hands (the still tail after 0.42 s is cut)'),
                            ('held', 'grace_gss_held', 'gss-A cut-out and gss-Aopen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('squeeze', 'grace_gss_squeeze', 'gss2 video pictures 0 to 21: both thumbs press the golden dumpling at her chest'),
                            ('hold', 'grace_gss_hold', 'gss2 picture 21 (the squeeze, thumbs pressed in) repeated 18 times'),
                            ('cheek', 'grace_gss_cheek', 'gss3 video pictures 0 to 8: the dumpling goes up to her far cheek and her head tilts onto it (the still tail after 0.38 s is cut)'),
                            ('hug', 'grace_gss_hug', 'gss3 picture 8 (the cheek hug) repeated 13 times'),
                            ('lower', 'grace_gss_lower', 'gss4 video pictures 0 to 33: the dumpling goes down behind her hip, the arms come down and she stands (the idle tail is cut)')):
        bake(out, part, cid, stand, what)
    # anchors the way bake_clip.py sets height, feet line and middle: the standing outline (first picture of lift); the squeeze point is the dumpling's centre over the squeeze pictures
    ref = lift[0]; ys, xs = np.where(fig(ref)); top, feet, mid = ys.min(), ys.max() + 1, (xs.min() + xs.max() + 1) / 2; ppr = (feet - top) / 90.0
    pts = [gold(squeeze[i]) for i in (1, 6, 10)]; x = float(np.mean([p[0] for p in pts])); y = float(np.mean([p[1] for p in pts]))
    anc = {'squeeze': [round((mid - x) / ppr, 1), round((feet - y) / ppr, 1)]}; print('squeeze anchor', anc, 'standing rows', round(feet - top), 'per row', round(ppr, 2))
    json.dump(anc, open(os.path.join(work, 'gss_anchors.json'), 'w'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), PROP, 'grace/gss_dumpling', '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)

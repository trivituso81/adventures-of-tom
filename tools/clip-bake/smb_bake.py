#!/usr/bin/env python3
"""tools/clip-bake/smb_bake.py (gracekf1q, card c-gracekf1, 2026-12-10): bake Grace's Sparkle-Gel Mochi Bounce (smb, live id sparkle_gel_mochi_bounce, Squishy Collector Skill 2, 5.0 s)
body clips from Tom's keyframe bridges (sibling of bbp_bake.py). Free.
Source: art/raw/keyframes/grace-squishy-collector/bridges/smb<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria cut-outs; studio_matte.py repairs and keys them).
smb1a is the raw 1a cut to its 12 moving frames (0 to 11) before the matte was run. Every clip is cut with --key exact, Grace's 90 figure rows, --stand from the first clip, frame 0.
Frame picks (frames count from 0):
  reach    smb1a-idle-A0 0 to 11   (the far hand goes behind her back; Tom's trim, 12 pictures)
  a0       smb1a-idle-A0 11        (A0 held, the one picture twice: the game's squishy comes out from behind her while this shows)
  a        smb2-A-B 0              (A, the one picture twice: she holds the squishy beside her shoulder; the body changes to this behind the 0.35 s flash)
  windup   smb2-A-B 0 to 5         (the far arm swings down; the squishy rests on her open palm in picture 5, the last picture the video's squishy is shown)
  follow   smb2-A-B 5 to 21        (the release: picture 5 again with the squishy cleared by a disc (it hides her palm, the game's squishy is drawn over the same place), then 6 to 21 with every loose piece (the squishy and matte specks) cleared)
  held     smb2-A-B 21 (B, mouth closed) and the same picture with smb-Bopen's mouth pasted (two pictures for the lip sync)
  lower    smb3-B-idle 0 to 21     (both arms come down and she stands)
The squishy (grace/smb_mochi) is smb-prop-mochi.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Prints the anchors (rows left of the middle, rows above the feet) of the squishy at A, at the release and at the floor, measured on the raw clip.
Usage (repo root): python3 -I tools/clip-bake/smb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-squishy-collector'); BR = os.path.join(KF, 'bridges')
TAG = 'gracekf1q'; MAG = np.array([255, 0, 255]); RELEASE = 5   # Tom 12-10: the video squishy is erased from picture 5 on. In picture 5 it still covers her palm (one piece with her hand), so that one picture is cleared by a disc and the game's squishy is drawn over the same place from the 0.85 s release; from 6 on it is a piece of its own
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/smb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def fig(a): return ~np.all(a == MAG, axis=2)

def only_grace(a):
    """Keep Grace's own piece (the largest); clear every other piece (the squishy and matte specks). Returns the new frame and the pixels cleared. A cleared piece never touches her own."""
    f = fig(a); lab, n = ndi.label(f)
    if n <= 1: return a, 0
    sizes = ndi.sum(f, lab, range(1, n + 1)); keep = 1 + int(np.argmax(sizes))
    gone = (lab > 0) & (lab != keep)
    assert not (ndi.binary_dilation(lab == keep, iterations=1) & gone).any(), 'a cleared piece touches her own piece'
    b = a.copy(); b[gone] = MAG; return b, int(gone.sum())

def ball_raw(path):
    """The squishy's centre and width on a raw frame (violet, saturated): returns (x, y, w) in the clip's pixels."""
    a = cv2.imread(path); h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); H, S, V = h[..., 0].astype(int) * 2, h[..., 1] / 255, h[..., 2] / 255
    m = ndi.binary_opening((H > 255) & (H < 315) & (S > .30) & (V > .35), iterations=2); lab, n = ndi.label(m)
    if n == 0: return None
    k = 1 + int(np.argmax(ndi.sum(m, lab, range(1, n + 1)))); ys, xs = np.where(lab == k); return float(xs.mean()), float(ys.mean()), float(xs.max() - xs.min() + 1)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'smb')
    d1, d2, d3 = (decode(work, n) for n in ('smb1a-idle-A0', 'smb2-A-B', 'smb3-B-idle')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(0, 12)]; a0 = [fr(d1, 11)] * 2; a = [fr(d2, 0)] * 2; windup = [fr(d2, i) for i in range(0, RELEASE + 1)]
    follow = []; cleared = []
    rawdir = os.path.join(work, 'raw2'); os.makedirs(rawdir, exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{BR}/smb2-A-B.mp4', f'{rawdir}/%02d.png'], check=True)
    bx, by, bw = ball_raw(f'{rawdir}/{RELEASE + 1:02d}.png'); f5 = fr(d2, RELEASE).copy(); yy, xx = np.ogrid[:f5.shape[0], :f5.shape[1]]
    disc = (xx - bx) ** 2 + (yy - by) ** 2 <= (bw / 2 + 4) ** 2; n5 = int((disc & fig(f5)).sum()); f5[disc] = MAG; follow.append(f5); cleared.append((RELEASE, n5))
    for i in range(RELEASE + 1, 22):
        f, c = only_grace(fr(d2, i)); follow.append(f); cleared.append((i, c))
    print('squishy cleared (frame, pixels):', cleared)
    closed = fr(d2, 21); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/smb-Bopen.png', f'{KF}/smb-B.png'); print('smb held: face at scale %.3f, score %.3f' % (s, mv))
    lower = [fr(d3, i) for i in range(0, 22)]
    put(out, 'reach', reach); put(out, 'a0', a0); put(out, 'a', a); put(out, 'windup', windup); put(out, 'follow', follow); put(out, 'held', [closed, op]); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_smb_reach', 'smb1a-idle-A0 video frames 0 to 11: the far hand goes behind her back (Tom: 1a trimmed to its moving frames)'),
                            ('a0', 'grace_smb_a0', 'smb1a-idle-A0 frame 11 (A0, far hand behind her back), twice (a held part needs two pictures to stay over 8 a second)'),
                            ('a', 'grace_smb_a', 'smb2-A-B frame 0 (A, the squishy held beside her shoulder), twice'),
                            ('windup', 'grace_smb_windup', 'smb2-A-B video frames 0 to 5: the far arm swings down, the squishy rests on her open palm (last picture it is shown)'),
                            ('follow', 'grace_smb_follow', 'smb2-A-B video frames 5 to 21: the follow-through to B; picture 5 again with the video squishy cleared by a disc, then 6 on cleared as loose pieces (Tom 12-10); the game draws it'),
                            ('held', 'grace_smb_held', "smb2-A-B frame 21 (B, mouth closed) and smb-Bopen's mouth pasted (two pictures for the lip sync)"),
                            ('lower', 'grace_smb_lower', 'smb3-B-idle video frames 0 to 21: both arms come down and she stands')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/smb-prop-mochi.png', 'grace/smb_mochi', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
    # anchors: from the standing outline (the first picture of reach) the way bake_clip.py sets height, feet line and middle
    ref = fr(d1, 0); ys, xs = np.where(fig(ref)); top, feet, mid = ys.min(), ys.max() + 1, (xs.min() + xs.max() + 1) / 2; ppr = (feet - top) / 90.0
    anc = {}
    for name, i in (('balla', 0), ('release', RELEASE), ('floor', 7)):
        x, y, w = ball_raw(f'{rawdir}/{i + 1:02d}.png'); anc[name] = [round((mid - x) / ppr, 1), round((feet - y) / ppr, 1)]
        print(name, 'frame', i, 'centre', round(x, 1), round(y, 1), 'width', round(w, 1), '-> anchor', anc[name], ' ball width as share of standing height', round(w / (feet - top), 3))
    hip = fig(reach[0]); rr = int(feet - 0.40 * (feet - top)); cols = np.where(hip[rr])[0]
    anc['backhand'] = [round((mid - (cols.min() + cols.max()) / 2) / ppr, 1), round((feet - rr) / ppr, 1)]
    print('backhand (the middle of her body at the hip, 40 percent up) ->', anc['backhand'], ' standing rows', round(feet - top), 'per row', round(ppr, 2))
    json.dump(anc, open(os.path.join(work, 'smb_anchors.json'), 'w'))

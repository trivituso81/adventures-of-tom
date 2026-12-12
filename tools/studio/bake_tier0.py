#!/usr/bin/env python3
"""tools/studio/bake_tier0.py (tier0std1, card c-tier0std1; narrowed by tier0fix1, Tom 2026-12-12 00:55): bake the Tier 0 dodge picture of ONE Vibe's standard kit. $0.00, no network.

Tier 0 after Tom's watch (claude/studio/standard-animations-brief.md v2.0; CLAUDE.md "No painted poses in battle"): "Keep ONLY guard_out (reversed guard),
runstop (reversed runstart), and ddg (dodge) in Tier 0." The two reversed states need no picture. For the dodge the game shows the person's own dodge
keyframe (an edit of the studio grey idle anchor on #808080), cut out, cut in and out whole and moved sideways by Canvas (engine/b3-tier0.js). No
video is bought for it. This tool makes the ONE clip that holds it:

  picture 0  the grey idle anchor (the standing pose: it sets the figure's size, feet line and middle, exactly as a video clip's first picture does;
             the game never draws it)
  picture 1  ddg.png

Each picture is brought to the clip frame the way the video model follows its first picture (preexec_gate_v2.fit_key: 768 x 1344), cut out by the free
Stage 0 of tools/studio/local_matte_v2.py, keyed hard onto 255,0,255 and handed to tools/clip-bake/bake_clip.py --key exact with the same --fig-rows as
the Vibe's video clips, so the still is the same size and stands on the same spot as the videos it sits between.
Writes art/clips/<clip id>.webp and data/clips/<clip id>.js (kind state, 2 pictures). Then: add the script tag to index.html and the Vibe's row to
B3C_TIER0 (data/b3-clips.js).

Usage (repo root):
  python3 -I tools/studio/bake_tier0.py <owner> <clip id> --idle <grey idle anchor.png> --keys <folder with ddg.png>
        [--fig-rows 99] [--tag tier0fix1] [--work <dir>]
Test: python3 -I tools/tier0_test.py"""
import argparse, os, subprocess, sys, tempfile
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import local_matte_v2 as LM, preexec_gate_v2 as G

ORDER = ('stand', 'ddg')                         # picture 0 and 1; engine/b3-tier0.js B3T0_PIC reads them in this order
W, H = 768, 1344
MAGENTA = (255, 0, 255)                           # BGR and RGB alike


def low(k):
    m = ~((k[..., 0] == 255) & (k[..., 1] == 0) & (k[..., 2] == 255)); r = np.nonzero(m.any(1))[0]; return int(r.max()) + 1 if len(r) else 0


def keyed(path):
    """One keyframe: fit to the clip frame, Stage 0 cut-out, hard key onto magenta."""
    a = G.fit_key(path, W, H); _, rg, use, _, _ = LM.matte_frames([a], False, tempfile.mkdtemp(prefix='t0m_'), refine='none', quiet=True); c = rg[use[0]]
    out = np.empty((H, W, 3), np.uint8); out[...] = MAGENTA; m = c[..., 3] > 127; out[m] = c[..., :3][m]
    out[m & (out[..., 0] == 255) & (out[..., 1] == 0) & (out[..., 2] == 255)] = (254, 1, 254)     # a figure pixel that is exactly the key colour stays figure
    return out, int(m.sum())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('owner'); ap.add_argument('clip_id'); ap.add_argument('--idle', required=True); ap.add_argument('--keys', required=True)
    ap.add_argument('--fig-rows', type=int, default=99); ap.add_argument('--tag', default='tier0fix1'); ap.add_argument('--work', default=None)
    A = ap.parse_args(); work = A.work or tempfile.mkdtemp(prefix='t0bake_'); os.makedirs(work, exist_ok=True)
    src = {'stand': A.idle}; src.update({c: os.path.join(A.keys, c + '.png') for c in ORDER[1:]})
    miss = [p for p in src.values() if not os.path.isfile(p)]
    if miss: sys.exit('missing picture(s): ' + ', '.join(miss))
    pics = {}
    for c in ORDER:
        pics[c], n = keyed(src[c]); print('%-5s %s: %d figure pixels, lowest row %d' % (c, os.path.relpath(src[c], ROOT), n, low(pics[c])))
    for i, c in enumerate(ORDER): cv2.imwrite(os.path.join(work, 'k%04d.png' % (i + 1)), pics[c])
    pat = os.path.join(work, 'k%04d.png')
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools/clip-bake/bake_clip.py'), pat, A.clip_id, A.owner, '--first', '0', '--last', str(len(ORDER) - 1), '--step', '1', '--fps', '24', '--kind', 'state',
                    '--fig-rows', str(A.fig_rows), '--key', 'exact', '--stand', pat + ':0', '--tag', A.tag,
                    '--stamp', '%s: Tier 0 dodge picture (stand, ddg) cut from the keyframes by tools/studio/bake_tier0.py, Stage 0, $0.00' % A.tag], check=True, cwd=ROOT)
    print('baked %s: art/clips/%s.webp, data/clips/%s.js' % (A.clip_id, A.clip_id, A.clip_id))

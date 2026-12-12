#!/usr/bin/env python3
"""tools/clip-bake/bake_clip.py: turn one AI video clip (a character on flat magenta) into a battle clip.

  python3 tools/clip-bake/bake_clip.py <clip.mp4> <id> <owner> --first 27 --last 123 --step 3 --impact 75 --fig-rows 83 --speed 1.5

Writes art/clips/<id>.webp (every kept frame, magenta removed, each trimmed to its own painted pixels and packed
tightly: clippack1) and data/clips/<id>.js (a bclipDefine call read by engine/clips.js, with each frame's place in the
picture). Frame numbers count the video's own frames from 0.
  --first/--last  the part of the video that is kept (drop the still frames before and after the move)
  --step          keep every Nth frame (video models repeat frames; 3 of 30 fps gives 10 pictures a second)
  --impact        the video frame where the hit lands (must be one of the kept frames); the game lands damage there
                  (kind strike only)
  --pace          F:STEP:SPEED[,F:STEP:SPEED...]  from video frame F on, keep every STEP-th picture and play at SPEED
                  instead of --step and --speed. For a part that must run at its own pace: a blink that stays quick
                  inside a body sway that is slowed right down (clippace1).
  --seq           FILE.json (idlerate1; kind loop only) the loop is a list of pictures in play order, each with its own time: {"frames":[video frame, ...], "ms":[how long each stays up, ...]}.
                  --pace for a loop that shows the same pictures again and again (breathing cycles, with a blink put in between at its own speed). Every
                  distinct video frame is keyed and packed once; an entry that shows it again points at the same place in the picture, so the sheet is
                  no bigger than for the frames used once. --first is the standing frame (its outline sets the figure's size and feet line); --last,
                  --step, --pace, --speed and --wrap are not used (the list is the loop, and it is played forward only: D.wrap). tools/idle_loop.py writes it.
  --stamp         TEXT: written into data/clips/<id>.js as "// Baked from: TEXT" (art_bake.py: the approved file and its marks; a later run
                  cuts the clip again when the approval no longer matches, art_bake.stale_clips)
  --calm          SECONDS (kind loop only): inside --first..--last, keep only the stretch of about that many seconds in which the
                  body moves least (picked from the frames themselves), so a monster's idle needs no hand-picked part (clipfoes1).
                  --first and --last then give the room to search in; the game's pace and speed apply to the chosen stretch.
  --wrap          (kind loop only, clipch1fix) the game plays the loop forward only instead of forward then backward: for a loop in
                  which something falls or turns (drops, pupils), which would go back up or turn back in the backward half. END becomes
                  the picture of the last 40% nearest the first one, so the jump back to the start is small.
  --kind          strike (default): a one-shot move with an impact frame.
                  loop: an idle that repeats (a monster waiting). No impact. The game plays it forward, then backward
                        (engine/clips.js bclipLoopFrame), so the repeat has no jump: a video model is only given the
                        first picture, so its last picture never matches the first.
                  state: a one-shot that ends in a pose the game holds (out of the fight: asleep). No impact.
                  guard: (wanproof) a stance held as long as the fighter guards: --rise-end and --lower-start split it into the rise
                        (played once), the held stretch (looped forward and back while guarding) and the lowering (played once back
                        to the standing stance). Written as D.rise and D.lower: the first picture of the hold and of the lowering.
  --fig-rows      how many sprite rows tall the STANDING figure is in the owner's battle idle frame (Rose 83), so the
                  clip is drawn exactly as tall as the painted battle sprite and follows BATTLE_SIZE with it
  --speed         playback speed (1.5 = one and a half times faster than the video)
  --erase         lime:F: (throwstage1) from video frame F on, a lime green thing is painted out of every kept picture before the cut. For a
                  thing the person throws or passes: the video shows it until it leaves the hand (frame F), and from there the game draws
                  it as a stage object that flies to whoever it is for (claude/move-staging-plan.md section 2: anything that leaves the
                  hand is not in the video). lime, white (prankster2b: Backup Lamby, bright white wool; not yet run on a video), pink (wctmatte2: Rose's pink rubber whoopee cushion) and lamby (cozyrosie2: Rose's worn plush Lamby) are known; a new colour is a new rule in erase_thing.
  --detach        F0:F1: (ownclips1) in video frames F0 to F1 anything that is not the person and touches the left or right edge of the picture
                  is painted out before the cut (a stray object a video model drifted in from the side).
  --blend         F:STILL.png:ALPHA[,F:STILL.png:ALPHA...] (zoneone1) after keying, video frame F is cross-faded with the keyed STILL (the same exact key; both are cut-outs,
                  so the fade is made on picture and outline together, in premultiplied colour): the result is ALPHA of the still and 1-ALPHA of the frame. A fade
                  that hides the join between a clip's last pictures and a still that follows it (Zone One Blockade: the palm block into its hold), baked into
                  the pictures so no engine step is needed. Frame numbers are the video's own, as for --first and --last.
  --key           exact (reservecard1): the video is lossless with a flat background of exactly 255,0,255 and hard edges (Tom's own videos from the
                  bundle: .mov or .mkv, never H.264). A pixel is background only when it is exactly that colour, so nothing of the person can be taken
                  for background: soft is the default (a colour key with a tolerance and a rule for floor shadows, which also took the dark purple of
                  a held card for a shadow and left pinholes in it). tools/movebench/pinhole_test.py checks the result.
  --unshadow      (stdposes11) paint the tan floor-shadow patch under the shoes the background colour before keying (Tom's own standard-pose videos carry one)
  --k             atlas pixels per sprite row (4: the standing figure is fig-rows x 4 pixels tall)
  --stand         VIDEO:F: (nerdstoss1) take the standing outline (height, feet line, middle) from video frame F of ANOTHER video of the same person
                  made from the same start picture, instead of from this clip's first kept frame. For a clip whose first picture is not the
                  standing pose (the toss starts holding the box out, so its own outline is wider and off to one side): the figure is then
                  the same size and in the same place as in the video that starts standing.
The first kept frame must be the standing pose: its outline sets the figure's height, feet line and middle (unless --stand names another).
"""
import sys, os, io, json, argparse, subprocess, tempfile, glob
from PIL import Image
import numpy as np
from scipy import ndimage as ndi

def key(a):
    """RGBA from an RGB frame on flat magenta: colour key from the corners, soft edge pulled in 1 px, despill, specks dropped."""
    a = a.astype(float)
    corners = np.concatenate([a[:30, :30].reshape(-1, 3), a[:30, -30:].reshape(-1, 3)])
    bg = np.median(corners, 0)
    d = np.sqrt(((a - bg) ** 2).sum(2))
    # A floor shadow the video model painted on the magenta is a DARKER magenta (same colour direction, less light):
    # count it as background too. Grok's first real clip had one under the lunge (2026-11-17).
    lum = np.linalg.norm(a, axis=2) + 1e-6
    shade = ((a @ bg) / (lum * np.linalg.norm(bg)) > .965) & (a[..., 1] < .4 * np.maximum(a[..., 0], a[..., 2])) & (lum > 40)
    d = np.where(shade, 0, d)
    hard = d > 95
    lab, n = ndi.label(hard)
    if n > 1:                                   # keep the big shapes only (loose specks and sparkles go)
        sizes = ndi.sum(hard, lab, range(1, n + 1))
        keep = np.isin(lab, 1 + np.where(sizes >= max(400, sizes.max() * .02))[0])
    else:
        keep = hard
    keep = ndi.binary_dilation(keep, iterations=3)
    alpha = np.clip((d - 60) / 60, 0, 1) * keep
    alpha = ndi.grey_erosion(alpha, size=(3, 3))   # pull the edge in 1 px: no magenta fringe
    alpha = ndi.gaussian_filter(alpha, .6)
    rgb = a.copy()
    edge = ndi.binary_dilation(alpha < .98, iterations=3)          # magenta only ever leaks in near the outline
    spill = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 12, 0, None) * edge
    rgb[..., 0] -= spill * .9; rgb[..., 2] -= spill * .9
    return np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype('uint8')

def unshadow(a):
    """stdposes11: --unshadow. Tom's own standard-pose videos carry a flat floor-shadow patch (tan, pink or grey-beige, it differs per person) on the ground between the shoes and a faint
    trace along their soles. Colour cannot tell it from the shoes (Boppy's and Olivia's soles are the same beige), so it is found by where it is: every shoe is bounded below by a dark
    outline, and the shadow lies below that line or in the columns between the feet. In the bottom 9 percent of the figure, in each column: the painted pixels more than 2 px below the lowest dark
    outline pixel (up to 18 px) go; a column that has no dark pixel and is open background above (the gap between the feet) loses its painted pixels in the lowest half of the band. A column
    with neither is left alone. The removed pixels are painted the background colour so key() takes them away."""
    a = np.asarray(a).astype(float)
    corners = np.concatenate([a[:30, :30].reshape(-1, 3), a[:30, -30:].reshape(-1, 3)]); bg = np.median(corners, 0)
    far = np.abs(a - bg).sum(2) > 120
    ys, xs = np.where(far)
    if not len(ys): return a.astype('uint8')
    y0, y1 = ys.min(), ys.max(); h = y1 - y0; H, W = far.shape
    top, mid = int(y1 - .09 * h), int(y1 - .045 * h)
    lum = a.mean(2); dark = far & (lum < 135)
    dark = ndi.binary_opening(dark, structure=np.ones((1, 3)))        # a drawn line, not a speck
    rem = np.zeros(far.shape, bool)
    for x in range(int(xs.min()), int(xs.max()) + 1):
        d = np.where(dark[top:y1 + 1, x])[0]
        if len(d):
            lo = top + d.max()
            rem[lo + 3: min(H, lo + 19), x] = True
        elif not far[top:mid, x].any():
            rem[mid:, x] = True
    rem &= far
    rem = ndi.binary_opening(rem, structure=np.ones((2, 1))) | (rem & ~ndi.binary_opening(rem))   # keep it as it is; thin one-pixel rows are part of the trace
    near = ndi.binary_dilation(rem, iterations=1) & far & (a[..., 0] > 170) & (a[..., 2] > a[..., 1]) & ~dark
    left = far & ~(rem | near)
    lab, n = ndi.label(left)                       # a loose bit of shadow that is no longer joined to the person (in the foot band, small) goes too
    if n > 1:
        sizes = ndi.sum(left, lab, range(1, n + 1)); big = sizes.max()
        for k, (sl, sz) in enumerate(zip(ndi.find_objects(lab), sizes), 1):
            if sz < .05 * big and sl[0].start >= top: rem[lab == k] = True
    out = a.copy(); out[rem | near] = bg
    return out.astype('uint8')

def key_exact(a):
    """reservecard1: RGBA from an RGB frame whose background is exactly 255,0,255 (lossless source, hard edges). Alpha is 255 for every pixel that is not
    that colour and 0 for every pixel that is; nothing is eroded, softened or taken for a shadow, so the person has no pinholes. The colour under the
    transparent pixels is copied from the nearest pixel of the person, so the cut-out's edge does not pick up magenta when the picture is scaled."""
    a = a.astype(np.uint8)
    solid = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    lab, n = ndi.label(solid)
    if n > 1:                                   # loose specks go (none in the bundle's videos)
        sizes = ndi.sum(solid, lab, range(1, n + 1))
        solid = np.isin(lab, 1 + np.where(sizes >= max(400, sizes.max() * .02))[0])
    idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = a[idx[0], idx[1]]
    return np.dstack([rgb, solid.astype(np.uint8) * 255])

def erase_thing(a, colour='lime'):
    """throwstage1: an RGB picture with one thrown thing of a known colour painted flat magenta (so key() removes it). The thing is found by its
    colour; its dark eyes, glints and outline are whatever else lies inside its outline (the hull of the coloured part, grown a little) that is
    not the person: her browns, oranges and skin and her lilac clothes are kept, so hair that hangs in front of the thing stays."""
    if colour == 'lamby': return erase_lamby(a)
    if colour not in ('lime', 'white', 'pink'): sys.exit('--erase knows lime, white, pink and lamby only: %s' % colour)
    from PIL import ImageDraw
    from scipy.spatial import ConvexHull
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    if colour == 'white':   # prankster2b: Backup Lamby, bright white wool (every channel over 222, the three within 26 of each other); her cream skirt and pink clothes are never that white
        thing = ndi.binary_opening((np.minimum(np.minimum(r, g), b) > 222) & (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b) < 26), iterations=1)
    elif colour == 'pink':   # wctmatte2: Rose's pink rubber whoopee cushion (red well over green, blue within 30 of green; her skin and hair have green over blue, her shirt blue, her trousers tan; her pink laces are tiny)
        thing = ndi.binary_opening((r > 170) & (r - g > 55) & (np.abs(g - b) < 30) & (np.maximum(r, np.maximum(g, b)) > 150), iterations=1)
    else: thing = (g > 110) & (g > r * 1.18) & (g > b * 1.5)
    lab, n = ndi.label(thing)
    if not n: return a
    sizes = ndi.sum(thing, lab, range(1, n + 1)); big = np.isin(lab, 1 + np.where(sizes >= (150 if colour == 'pink' else 300))[0])
    if not big.any(): return a
    ys, xs = np.where(ndi.binary_dilation(big, iterations=2) ^ ndi.binary_erosion(big)); pts = np.c_[xs, ys]
    try: hv = pts[ConvexHull(pts).vertices]
    except Exception: hv = pts
    im = Image.new('L', (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(im).polygon([tuple(map(int, q)) for q in hv], fill=1)
    hull = ndi.binary_dilation(np.asarray(im) > 0, iterations=9)
    mx = np.maximum(np.maximum(r, g), b)
    magenta = (r > 200) & (b > 200) & (g < 90)
    person = (((r > g + 14) & (g >= b - 4) & (mx > 70)) | ((b > g + 6) & (r > g + 6) & ~magenta & (mx > 95))) & ~thing
    person = ndi.binary_opening(person, iterations=2)      # a few warm pixels on the thing itself do not save it
    m = (hull & ~person) | ndi.binary_dilation(big, iterations=3)
    out = a.copy(); out[m] = (255, 0, 255)
    if colour == 'pink':   # wctmatte2: the cushion's own dark outline and shading are not pink: once it has left her hands it is a piece of its own, so only the biggest piece (Rose) stays
        solid = ~((out[..., 0] > 200) & (out[..., 2] > 200) & (out[..., 1] < 90)); lab2, n2 = ndi.label(ndi.binary_dilation(solid, iterations=3))
        if n2 > 1:
            sz = ndi.sum(solid, lab2, range(1, n2 + 1)); keep = lab2 == (1 + int(np.argmax(sz))); out[~keep] = (255, 0, 255)
    return out

def lamby_mask(a):
    """cozyrosie2: the pixels of Rose's worn plush Lamby (dull grey-beige wool, outline, button eyes) in an RGB picture, or None when he is not there.
    His wool is darker and less orange than her skin, hair and hoodie (red minus green 15 to 32 against 42 and up, brightest channel under 200); Backup
    Lamby is bright white and stays. The pieces of that colour that are big are Lamby; his outline is whatever lies inside the hull of those pieces,
    grown a little, that is not her one big warm piece (skin, hair, bow, hoodie) and not Backup's white."""
    from PIL import ImageDraw
    from scipy.spatial import ConvexHull
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    mx = np.maximum(np.maximum(r, g), b)
    magenta = (r > 200) & (b > 200) & (g < 90)
    thing = ndi.binary_opening((r - g <= 36) & (r - g >= -12) & (g - b >= 18) & (mx >= 70) & (mx <= 198) & ~magenta, iterations=2)
    lab, n = ndi.label(thing)
    if not n: return None
    sizes = ndi.sum(thing, lab, range(1, n + 1)); big = np.isin(lab, 1 + np.where(sizes >= 600)[0])
    if not big.any(): return None
    core = ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_dilation(big, iterations=3), iterations=6))
    ys, xs = np.where(big); pts = np.c_[xs, ys]
    try: hv = pts[ConvexHull(pts).vertices]
    except Exception: hv = pts
    im = Image.new('L', (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(im).polygon([tuple(map(int, q)) for q in hv], fill=1)
    hull = ndi.binary_dilation(np.asarray(im) > 0, iterations=28)
    warm = ndi.binary_opening((r - g >= 42) & (mx > 110) & ~magenta, iterations=6)
    wl, wn = ndi.label(warm)
    person = wl == (1 + int(np.argmax(ndi.sum(warm, wl, range(1, wn + 1))))) if wn else warm
    white = ndi.binary_opening((g - b <= 14) & (mx >= 200), iterations=1)
    return (core | (hull & ~person & ~white)) & ~magenta

def erase_lamby(a):
    """cozyrosie2: --erase lamby:<video frame>: Lamby painted flat magenta (so key() removes him) from the frame he leaves her hand; any speck of him
    left apart from the person (a piece under 1500 px that is not her, not Backup) is painted out as well."""
    m = lamby_mask(a)
    if m is None: return a
    out = a.copy(); out[m] = (255, 0, 255)
    r, g, b = [out[..., i].astype(int) for i in range(3)]
    solid = ~((r > 200) & (b > 200) & (g < 90))
    lab, n = ndi.label(ndi.binary_dilation(solid, iterations=2))
    if n > 1:
        sz = ndi.sum(solid, lab, range(1, n + 1))
        small = np.isin(lab, 1 + np.where(sz < 1500)[0]) & solid
        out[ndi.binary_dilation(small, iterations=2)] = (255, 0, 255)
    return out

def detach_edge_specks(a):
    """ownclips1: an RGB picture with anything that is not the person and touches the picture's left or right edge painted out
    (a video model sometimes drifts a stray object in from the side). The person is the largest painted piece; a piece
    is removed with a 4 px margin for its outline, painted the picture's own background colour so key() takes it away."""
    f = a.astype(float)
    bg = np.median(np.concatenate([f[:30, :30].reshape(-1, 3), f[:30, -30:].reshape(-1, 3)]), 0)
    m = np.sqrt(((f - bg) ** 2).sum(2)) > 60
    lab, n = ndi.label(m)
    if n < 2: return a
    sizes = ndi.sum(m, lab, range(1, n + 1)); big = int(np.argmax(sizes)) + 1
    edge = set(np.unique(np.r_[lab[:, 0], lab[:, -1]])) - {0, big}
    if not edge: return a
    kill = ndi.binary_dilation(np.isin(lab, list(edge)), iterations=4)
    out = a.copy(); out[kill] = bg.round().astype('uint8')
    return out

def pack(sizes, pad=2, max_w=2560):
    """Shelf-pack boxes (w, h), tallest first, at the sheet width that gives the smallest picture. Returns (W, H, [(x, y), ...]).
    A clip frame is mostly empty (the room an outstretched arm needs in a few pictures), so packing the trimmed
    pictures more than halves what the phone holds in memory for a clip (Rose's Boop: 26 MB as a grid, 11 MB packed)."""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0], i))
    best = None
    for W in range(max(w for w, h in sizes) + pad, max_w + 1, 32):
        x = y = shelf = 0; at = [None] * len(sizes)
        for i in order:
            w, h = sizes[i]
            if x + w + pad > W: x = 0; y += shelf; shelf = 0
            at[i] = (x, y); x += w + pad; shelf = max(shelf, h + pad)
        H = y + shelf
        score = (H > max_w, H if H > max_w else 0, W * H)   # never taller than max_w if any width allows it (phones shrink very long pictures); if none does, the shortest (a one-column sheet of big pictures passes WebP's 16383 pixel limit, idlerate1)
        if best is None or score < best[0]: best = (score, (W, H, at))
    return best[1]

def calm_window(files, first, last, fps, secs):
    """The stretch of about `secs` seconds between video frames first and last with the least body motion: for every pair of
    neighbouring frames the mean brightness change inside the figure (magenta removed, grown a little), then the window of
    frames with the lowest mean. Returns (first, last) of that window."""
    n = max(3, round(secs * fps)); idx = list(range(first, last + 1))
    if len(idx) <= n: return first, last
    g, m = [], []
    for i in idx:
        im = np.asarray(Image.open(files[i]).convert('RGB'))
        a = ndi.binary_dilation(key(im)[..., 3] > 128, iterations=3)
        g.append(np.asarray(Image.fromarray(im).convert('L'), float)[::2, ::2]); m.append(a[::2, ::2])
    d = [float(np.abs(g[j + 1] - g[j])[m[j] | m[j + 1]].mean()) for j in range(len(idx) - 1)]
    best = min(range(len(idx) - n + 1), key=lambda s: sum(d[s:s + n - 1]))
    return idx[best], idx[best + n - 1]
def wrap_end(files, first, last):
    """clipch1fix: END of a loop the game plays forward only (--wrap): of the last 40% of first..last, the picture nearest the first one
    (mean brightness change inside the figure), so the jump back to the start is as small as the video allows."""
    g0 = np.asarray(Image.open(files[first]).convert('L'), float); m0 = key(np.asarray(Image.open(files[first]).convert('RGB')))[..., 3] > 128
    def far(i):
        im = np.asarray(Image.open(files[i]).convert('RGB'))
        m = ndi.binary_dilation(key(im)[..., 3] > 128, iterations=3) | m0
        return float(np.abs(np.asarray(Image.fromarray(im).convert('L'), float) - g0)[m].mean())
    span = range(first + max(3, int((last - first) * .6)), last + 1)
    return min(span, key=lambda i: (far(i), -i)) if len(span) else last
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('clip'); ap.add_argument('id'); ap.add_argument('owner')
    ap.add_argument('--first', type=int, required=True); ap.add_argument('--last', type=int, required=True)
    ap.add_argument('--step', type=int, default=3); ap.add_argument('--impact', type=int, default=-1)
    ap.add_argument('--kind', default='strike', choices=['strike', 'loop', 'state', 'guard']); ap.add_argument('--pace', default=''); ap.add_argument('--calm', type=float, default=0)
    ap.add_argument('--wrap', action='store_true')
    ap.add_argument('--rise-end', type=int, default=-1); ap.add_argument('--lower-start', type=int, default=-1)
    ap.add_argument('--fig-rows', type=float, required=True); ap.add_argument('--speed', type=float, default=1)
    ap.add_argument('--k', type=int, default=4); ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--stamp', default=''); ap.add_argument('--tag', default='clip0'); ap.add_argument('--quality', type=int, default=86); ap.add_argument('--sheet', default='')
    ap.add_argument('--key', default='soft', choices=['soft', 'exact']); ap.add_argument('--erase', default=''); ap.add_argument('--detach', default=''); ap.add_argument('--stand', default=''); ap.add_argument('--blend', default='')
    ap.add_argument('--unshadow', action='store_true'); ap.add_argument('--seq', default='')
    A = ap.parse_args()
    KEY = key_exact if A.key == 'exact' else key
    if A.unshadow: KEY0 = KEY; KEY = lambda a: KEY0(unshadow(a))
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    tmp = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A.clip, f'{tmp}/r%04d.png'], check=True)
    files = sorted(glob.glob(f'{tmp}/r*.png'))
    if A.wrap and A.kind != 'loop': sys.exit('--wrap is for kind loop only')
    if A.calm:
        if A.kind != 'loop': sys.exit('--calm is for kind loop only')
        A.first, A.last = calm_window(files, A.first, A.last, A.fps, A.calm); print(f'calm stretch: video frames {A.first} to {A.last}')
    if A.seq and (A.kind != 'loop' or A.wrap or A.calm or A.pace): sys.exit('--seq is for kind loop only and replaces --wrap, --calm and --pace')
    if A.wrap:
        A.last = wrap_end(files, A.first, A.last); print(f'forward-only loop ends at video frame {A.last} (nearest the start picture)')
    segs = [(A.first, A.step, A.speed)] + sorted((int(a), int(b), float(c)) for a, b, c in (x.split(':') for x in A.pace.split(',') if x))
    if any(not (A.first < f <= A.last) or st < 1 or sp <= 0 for f, st, sp in segs[1:]): sys.exit(f'--pace must start inside the clip, with a step of 1 or more and a speed above 0: {A.pace}')
    picks, durs = [], []                         # each kept picture and how long it stays up, by the pace of its own part
    for j, (f0, st, sp) in enumerate(segs):
        for p in range(f0, (segs[j + 1][0] - 1 if j + 1 < len(segs) else A.last) + 1, st): picks.append(p); durs.append(st / A.fps * 1000 / sp)
    if A.seq:                                    # idlerate1: the loop is the list in the file, repeated pictures included
        sq = json.load(open(A.seq)); picks = [int(f) for f in sq['frames']]; durs = [float(m) for m in sq['ms']]
        if not picks or len(picks) != len(durs) or min(picks) < 0 or max(picks) >= len(files) or min(durs) <= 0: sys.exit(f'--seq: frames and ms must be equal lists of real frames and positive times: {A.seq}')
    if A.kind == 'strike' and A.impact not in picks: sys.exit(f'impact frame {A.impact} is not one of the kept frames {picks}')
    if A.kind == 'guard':
        if A.rise_end not in picks or A.lower_start not in picks or not A.rise_end < A.lower_start: sys.exit(f'--rise-end and --lower-start must be kept frames, rise first: {picks}')
        rise_i, lower_i = picks.index(A.rise_end), picks.index(A.lower_start)
    er_col, er_from = (A.erase.split(':')[0], int(A.erase.split(':')[1])) if A.erase else ('', 1 << 30)   # --erase: a thrown thing is painted out from that video frame on
    if A.erase and not (A.first < er_from <= A.last): sys.exit(f'--erase must start inside the clip: {A.erase}')
    dt = tuple(int(x) for x in A.detach.split(':')) if A.detach else (1 << 30, -1)
    blends = {}
    for part in (x for x in A.blend.split(',') if x):
        bf, bp, ba = part.split(':'); blends[int(bf)] = (bp, float(ba))
    def prep(i):
        a = np.asarray(Image.open(files[i]).convert('RGB'))
        if i >= er_from: a = erase_thing(a, er_col)
        if dt[0] <= i <= dt[1]: a = detach_edge_specks(a)
        k = KEY(a)
        if i in blends:                          # --blend: cross-fade with a still, on the cut-outs (premultiplied, so the outline fades with the picture)
            st = KEY(np.asarray(Image.open(blends[i][0]).convert('RGB'))); w = blends[i][1]
            if st.shape != k.shape: sys.exit('--blend: the still is not the size of the video')
            fa, fb = k[..., 3:4].astype(float) / 255 * (1 - w), st[..., 3:4].astype(float) / 255 * w
            al = fa + fb; rgb = (k[..., :3] * fa + st[..., :3] * fb) / np.maximum(al, 1e-6)
            k = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), np.clip(al * 255, 0, 255).astype(np.uint8)])
        return k
    uniq = sorted(set(picks)) if A.seq else picks        # --seq: each distinct frame is keyed and cut once
    uid = [uniq.index(f) for f in picks] if A.seq else list(range(len(picks)))
    keyed = [prep(i) for i in uniq]
    # The standing pose (first kept frame) sets height, feet line and middle.
    ref = prep(A.first) if A.seq else keyed[0]
    if A.stand:                                  # --stand VIDEO:F: the standing outline comes from a frame of another video
        sv, sf = A.stand.rsplit(':', 1)
        rt = tempfile.mkdtemp()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sv, '-vf', 'select=eq(n\\,%d)' % int(sf), '-frames:v', '1', f'{rt}/s.png'], check=True)
        ref = KEY(np.asarray(Image.open(f'{rt}/s.png').convert('RGB')))
        if ref.shape != keyed[0].shape: sys.exit('--stand: the two videos are not the same size')
    ys, xs = np.where(ref[..., 3] > 128)
    top, feet, mid = ys.min(), ys.max() + 1, (xs.min() + xs.max() + 1) / 2
    px_per_row = (feet - top) / A.fig_rows
    u = np.zeros(keyed[0].shape[:2], bool)
    for k in keyed: u |= k[..., 3] > 40
    ys, xs = np.where(u)
    if ys.max() + 1 > feet + 2 * px_per_row: print('note: something reaches below the standing feet line; it is cut off')
    half = max(mid - xs.min(), xs.max() + 1 - mid) + px_per_row      # same room left and right of the middle
    W = int(np.ceil(2 * half / px_per_row)); W += W % 2
    H = int(np.ceil((feet - ys.min()) / px_per_row)) + 1
    fw, fh = W * A.k, H * A.k
    x0 = mid - W * px_per_row / 2; y0 = feet - H * px_per_row
    cells, feet_info = [], []
    for i, k in enumerate(keyed):
        im = Image.fromarray(k, 'RGBA').transform((fw, fh), Image.AFFINE,
            (W * px_per_row / fw, 0, x0, 0, H * px_per_row / fh, y0), Image.BICUBIC)
        cells.append(im)
        al = np.asarray(im)[..., 3] > 100
        rr = np.where(al.any(1))[0]; low = rr.max() + 1 if len(rr) else fh     # the figure's own lowest rows (she may be in the air)
        band = al[max(0, low - max(3, round(fh * .07))):low]
        cs = np.where(band.any(0))[0]
        feet_info.append([0, W * .5] if not len(cs) else [float(round(((cs.min() + cs.max()) / 2 - fw / 2) / A.k, 1)), float(round((cs.max() - cs.min() + 1) / A.k, 1))])
    ii = picks.index(A.impact) if A.kind == 'strike' else 0   # (for a strike uid is the identity)
    al = np.asarray(cells[ii])[..., 3] > 100
    cs = np.where(al.any(0))[0]; lx = cs.min(); ly = np.where(al[:, lx:lx + 3 * A.k].any(1))[0]
    reach = [float(round((fw / 2 - lx) / A.k, 1)), float(round((fh - (ly.min() + ly.max()) / 2) / A.k, 1))]   # the leading point (fist) at the hit: rows left of the middle, rows above the feet
    # Each frame keeps only the box its painted pixels fill; rects says where that box is in the picture (x, y, w, h)
    # and where it sits inside the full fw x fh frame (ox, oy). The game puts it back (paintedCanvas, engine/painted.js).
    boxes = [c.getchannel('A').getbbox() or (0, 0, 1, 1) for c in cells]
    sw, sh, at = pack([(b[2] - b[0], b[3] - b[1]) for b in boxes])
    sheet = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    for c, b, (x, y) in zip(cells, boxes, at): sheet.paste(c.crop(b), (x, y))
    rects = [[x, y, b[2] - b[0], b[3] - b[1], b[0], b[1]] for b, (x, y) in zip(boxes, at)]
    rects = [rects[u] for u in uid]; feet_info = [feet_info[u] for u in uid]; n = len(picks)    # one entry for every showing of a picture
    os.makedirs(f'{root}/art/clips', exist_ok=True); os.makedirs(f'{root}/data/clips', exist_ok=True)
    out = f'{root}/art/clips/{A.id}.webp'
    sheet.save(out, 'WEBP', quality=A.quality, method=6)
    ms = [round(sum(durs[:i])) for i in range(len(picks))]
    D = dict(owner=A.owner, src=f'art/clips/{A.id}.webp?v={A.tag}', k=A.k, w=W, h=H, n=n, rects=rects, ms=ms,
             dur=round(sum(durs)), kind=A.kind, impact=ii, reach=reach, feet=feet_info)
    if A.kind != 'strike': del D['impact'], D['reach']
    if A.kind == 'guard': D['rise'], D['lower'] = rise_i, lower_i   # the hold is pictures rise..lower-1 (engine/b3-clips.js b3cGuardFrame)
    if A.wrap or A.seq: D['wrap'] = 1            # the game plays this loop forward only (engine/clips.js bclipLoopFrame): something falls or turns in it
    # src carries its own cache tag: tools/tag_check.py reads it and bump_tags.py moves it when the picture changes
    key_id = A.id.replace('-', '_')
    with open(f'{root}/data/clips/{A.id}.js', 'w') as f:
        f.write("'use strict';\n// data/clips/%s.js: GENERATED by tools/clip-bake/bake_clip.py; do not hand-edit. Read by engine/clips.js.\n" % A.id)
        f.write(('// Source frames %d to %d of the video, in the order of the --seq list (each picture with its own time), kind loop.\n' % (A.first, A.last) if A.seq else '// Source frames %d to %d of the video, every %d, %s, played at %sx.\n' % (A.first, A.last, A.step, 'impact at video frame %d' % A.impact if A.kind == 'strike' else 'kind guard: hold from video frame %d, lowering from %d' % (A.rise_end, A.lower_start) if A.kind == 'guard' else 'kind ' + A.kind, A.speed)) + ('// Pace changes (video frame:step:speed): %s\n' % A.pace if A.pace else '') + ('// Loop plays forward only.\n' if A.wrap or A.seq else '') + ('// Loop built from %d distinct video frames shown %d times (--seq).\n' % (len(set(picks)), len(picks)) if A.seq else '') + ('// Erased: a %s thing from video frame %d on (the game draws it as a stage object).\n' % (er_col, er_from) if A.erase else '') + ('// Baked from: %s\n' % A.stamp.replace('\n', ' ') if A.stamp else ''))
        f.write('bclipDefine(%s,%s);\n' % (json.dumps(key_id), json.dumps(D, separators=(',', ':'))))
    print(key_id, 'frames', n, 'frame px', fw, fh, 'rows', W, H, 'sheet', sheet.size, 'in memory mb', round(sw * sh * 4 / 1e6, 1), '(as a grid %s)' % round(n * fw * fh * 4 / 1e6, 1), 'kb', os.path.getsize(out) // 1024, 'dur ms', D['dur'], 'kind', A.kind, 'impact ms', ms[ii], 'reach', reach)
    if A.sheet:                                  # a contact sheet on grey, for looking at the cutout: every full frame in a grid
        nc = len(cells); cols = min(nc, max(1, 2400 // fw)); bgc = Image.new('RGBA', (cols * fw, -(-nc // cols) * fh), (96, 120, 96, 255))
        for i, c in enumerate(cells): bgc.alpha_composite(c, ((i % cols) * fw, (i // cols) * fh))
        bgc.convert('RGB').save(A.sheet)

if __name__ == '__main__':
    main()

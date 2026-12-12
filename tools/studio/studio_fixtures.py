#!/usr/bin/env python3
"""pipev2: drawn stand-in frames for the tests of tools/studio (no repo art, no network). A small painted-looking figure on flat #808080 with video noise:
skin face with eyes and a mouth, orange hair, a blue body, an arm that forms an ENCLOSED backdrop gap walled by blue, tan legs, dark shoes. Options add the
things the matte must not get wrong: a shaded grey patch and an exact-#808080 flat patch surrounded by more grey (Tom's sweatpants), a gap walled by grey,
and (pipev2fix1) a wide grey fringe along the body and one leg, the fault the free Stage 0 cut-out cannot solve from colour and the Stage 1 mask can."""
import numpy as np
import cv2

W, H = 384, 672
GREY = (128, 128, 128)
SKIN, HAIR, BODY, LEG, SHOE = (150, 185, 235), (40, 110, 200), (180, 90, 40), (110, 160, 200), (40, 40, 45)   # BGR
FACE_BOX = (150, 150, 234, 232)      # eye-nose-mouth box of the figure at dx = dy = 0
GAP_AT = (262, 330)                  # a pixel well inside the enclosed arm gap (x, y) at pose 0
BODY_AT = (192, 330)
FLAT_AT = (192, 392)                 # centre of the exact-#808080 flat patch (grey=True)
SHADED_AT = (180, 300)               # centre of the shaded grey patch (grey=True); it lies wholly inside the body
GREYGAP_AT = (110, 330)              # centre of the gap walled by grey (grey_gap=True)


FRINGE = (154, 154, 154)             # the fringe colour: neutral, Delta-E 10 from the backdrop (over the flood's 8, so the flood stops at it)
FRINGE_AT = (147, 400)               # a pixel inside the fringe along the body's side (fringe=True)


DARK_BODY, DARK_LEG = (66, 60, 62), (58, 54, 56)   # dark, nearly neutral clothes (halofix1): their soft edge reads mid-grey over a light background


def figure(pose=0.0, dx=0, dy=0, scale=1.0, grey=False, grey_gap=False, noise=0.8, seed=0, wipe=False, blob=None, fringe=False, dark=False):
    """One frame, BGR uint8. pose 0..1 lifts the arm. wipe paints a sleeve across the face. blob=(x, y, r) adds a strong floating red dot.
    fringe draws a 5 px neutral grey rim along the outer side of the body and one leg (a wide backdrop-grey halo baked into the video).
    dark dresses the figure in dark, nearly neutral clothes."""
    BODY, LEG = (DARK_BODY, DARK_LEG) if dark else (globals()['BODY'], globals()['LEG'])
    S = 3; im = np.empty((H * S, W * S, 3), np.uint8); im[...] = GREY
    def P(x, y): return (int(round((192 + (x - 192) * scale + dx) * S)), int(round((640 + (y - 640) * scale + dy) * S)))   # scale about the feet
    def rect(x0, y0, x1, y1, c): cv2.rectangle(im, P(x0, y0), P(x1, y1), c, -1, cv2.LINE_AA)
    r = lambda v: int(round(v * scale * S))
    if fringe: rect(145, 250, 150, 610, FRINGE)                             # along the body's and the leg's outer side
    rect(150, 250, 234, 440, BODY)                                         # body
    rect(152, 440, 186, 610, LEG); rect(198, 440, 232, 610, LEG)           # legs
    rect(140, 610, 190, 640, SHOE); rect(194, 610, 244, 640, SHOE)         # shoes
    ay = 300 - int(40 * pose)                                              # the arm: a blue frame round a backdrop gap
    rect(234, ay, 292, ay + 62, BODY); rect(246, ay + 12, 280, ay + 50, GREY)
    cv2.ellipse(im, P(192, 185), (r(62), r(72)), 0, 0, 360, SKIN, -1, cv2.LINE_AA)          # head
    cv2.ellipse(im, P(192, 150), (r(66), r(52)), 0, 180, 360, HAIR, -1, cv2.LINE_AA)        # hair
    for ex in (170, 214): cv2.circle(im, P(ex, 178), r(7), (30, 30, 40), -1, cv2.LINE_AA)   # eyes
    cv2.ellipse(im, P(192, 196), (r(4), r(6)), 0, 0, 360, (120, 150, 210), -1, cv2.LINE_AA)  # nose
    cv2.ellipse(im, P(192, 218), (r(16), r(5)), 0, 0, 180, (60, 60, 160), -1, cv2.LINE_AA)   # mouth
    if grey:
        for i in range(40):                                                 # a shaded grey patch: grey, but painted (a gradient)
            v = 108 + i; cv2.rectangle(im, P(160 + i, 280), P(161 + i, 320), (v, v, v), -1)
        rect(160, 360, 224, 424, (150, 150, 150)); rect(176, 376, 208, 408, GREY)   # sweatpants grey round an exact backdrop-grey flat patch
    if grey_gap:
        rect(80, 300, 150, 362, (150, 150, 150)); rect(94, 312, 126, 350, GREY)     # a real gap, but walled by grey
    if wipe: rect(120, 160, 264, 236, BODY)
    if blob: cv2.circle(im, (blob[0] * S, blob[1] * S), blob[2] * S, (40, 40, 220), -1, cv2.LINE_AA)
    out = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    if noise: out += np.random.default_rng(seed).normal(0, noise, out.shape).astype(np.float32)
    return np.clip(out, 0, 255).round().astype(np.uint8)


def clip(n=8, **kw):
    """n frames, the arm rising from pose 0 to 1."""
    return [figure(pose=i / (n - 1), seed=i, **kw) for i in range(n)]

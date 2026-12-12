#!/usr/bin/env python3
"""pipev2 and pipev2fix1 test of tools/studio/preexec_gate_v2.py: every check must pass a clean drawn clip and fail the one fault made for it, with the
right verdict and fault layer; then the three-stage matting ladder (Stage 0 local, Stage 1 hosted fal-ai/birefnet/v2/video, Stage 2 Bria v3) with a MOCKED
send, so nothing reaches fal. Drawn frames only (tools/studio/studio_fixtures.py), then check f against the real game with clips that are already on main.
No network, $0.00.
Run (repo root): python3 -I tools/studio/preexec_gate_test.py [--no-smoke]     prints FAILS: [] when all pass"""
import json, os, subprocess, sys, tempfile
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import local_matte_v2 as LM, preexec_gate_v2 as G, studio_fixtures as FX

fails = []
def check(name, ok, extra=''):
    print(('ok   ' if ok else 'FAIL ') + name + ((' ' + str(extra)[:400]) if (extra != '' and not ok) else ''), flush=True)
    if not ok: fails.append(name)
T = tempfile.mkdtemp(prefix='gt_')
def matte(frames, name): return [r for r in (lambda rep, rg, use, *_: [rg[j].copy() for j in use])(*LM.matte_frames(frames, False, os.path.join(T, name), quiet=True))]
def run(frames, rgbas=None, start=None, end=None, stage=G.STAGE0, code='guard', **kw):
    rgbas = rgbas if rgbas is not None else matte(frames, 'm%d' % len(os.listdir(T)))
    R, f = G.run_checks(frames, rgbas, start if start is not None else frames[0], end if end is not None else frames[-1], stage, code=code, **kw); return R, f, G.verdict_of(f, stage)
codes = lambda f: sorted(c for c, _ in f)

check('the limits are Tom\'s numbers (2026-12-11)', (G.LIMITS['endpoint_rmse'], G.LIMITS['foot_drift_px'], G.LIMITS['mass_lo'], G.LIMITS['mass_hi'], G.LIMITS['mass_jump'], G.LIMITS['island_lo'], G.LIMITS['island_hi'], G.LIMITS['webbing_alpha'], G.LIMITS['halo_pct'],
       G.LIMITS['erosion_pct'], G.LIMITS['chatter_pct'], G.LIMITS['flicker_px'], G.LIMITS['smoke_s']) == (9.0, 4, 0.82, 1.18, 0.04, 20, 400, 0.15, 1.5, 3.5, 2.2, 64, 0.15))
check('Stage 1 is the hosted fal-ai/birefnet/v2/video at $0.002 a clip, Stage 2 bria/video/background-removal/v3 at $0.05 a second', G.BIREFNET_V2 == ('fal-ai/birefnet/v2/video', 0.002) and G.BRIA_V3 == ('bria/video/background-removal/v3', 0.05))
check('the stage names: stage0_local, stage1_birefnet_v2, stage2_bria_v3', (G.STAGE0, G.STAGE1, G.STAGE2) == ('stage0_local', 'stage1_birefnet_v2', 'stage2_bria_v3'))

# ---- the clean clip
good = FX.clip(8); base = matte(good, 'good'); R, f, v = run(good, [x.copy() for x in base])
check('a clean clip passes all five frame checks and the matte measures: PASS', not f and v == ('PASS', '', ''), (f, {k: R[k] for k in R if not R[k].get('pass', True)}))
check('face corridor: the box was found from the start picture and followed (match stays high)', R['e_face_corridor']['box_from'] == 'skin' and R['e_face_corridor']['min_face_match'] > 0.6, R['e_face_corridor'])
check('measures for the telemetry row are numbers', isinstance(R['measures']['max_joint_delta_px'], float) and R['measures']['midline_crossover'] == 0 and R['measures']['endpoint_rmse'] <= 9.0, R['measures'])

# ---- a) endpoint lock
R, f, v = run(good, [x.copy() for x in base], end=FX.figure(pose=1.0, dy=10, seed=7))
check('a) the last frame 10 px off its end picture: endpoint_lock, a fault of the video (bridge), FAIL', 'endpoint_lock' in codes(f) and v[0] == 'FAIL' and v[1] == 'bridge' and R['a_endpoint_lock']['end']['foot_drift_px'] >= 9, (f, R['a_endpoint_lock']))
R, f, v = run(good, [x.copy() for x in base], end=FX.figure(pose=0.0, seed=7))
check('a) the last frame in another pose than its end picture (arm down): RMSE over 9.0', 'endpoint_lock' in codes(f) and R['a_endpoint_lock']['end']['rmse'] > 9.0, R['a_endpoint_lock'])

# ---- b) mass
pop = list(good); pop[4] = FX.figure(pose=4 / 7, scale=1.12, seed=4); R, f, v = run(pop)
check('b) one frame 12% bigger (a zoom pop): mass fails on the jump and the band, bridge', 'mass' in codes(f) and v[1] == 'bridge' and R['b_mass']['max_jump_pct'] > 4.0, R['b_mass'])
R, f, v = run(pop, code='runab')
check('b) the same pop still fails for a fast code (12% limit is for limbs, a 25% area pop is over it)', 'mass' in codes(f), R['b_mass'])
check('b) fast codes are named with their limit; every other code keeps 4.0%', G.MASS_JUMP_FAST.get('runab') == 0.12 and 'guard' not in G.MASS_JUMP_FAST and 'idle' not in G.MASS_JUMP_FAST and 'cast' not in G.MASS_JUMP_FAST)

# ---- c) debris and webbing
deb = [FX.figure(pose=i / 7, seed=i, blob=(60, 200, 5) if 2 <= i <= 5 else None) for i in range(8)]; R, f, v = run(deb)
check('c) a strong dot floating for four frames: debris, bridge, FAIL', codes(f) == ['debris'] and v == ('FAIL', 'bridge', 'debris') and R['c_debris_webbing']['island_count'] == 4, (f, R['c_debris_webbing']))
R, f, v = run(deb, prop_zones=[(40, 180, 80, 220)])
check('c) the same dot inside a named prop zone is allowed', not f, f)
web = [x.copy() for x in base]
for i, x in enumerate(web):
    gx, gy = FX.GAP_AT[0], FX.GAP_AT[1] - int(40 * i / 7); x[gy - 12:gy + 12, gx - 10:gx + 10, 3] = 255; x[gy - 12:gy + 12, gx - 10:gx + 10, :3] = 128
R, f, v = run(good, web)
check('c) the enclosed gap left opaque by a Stage 0 cut-out: webbing, a matte fault: up the ladder to the hosted BiRefNet, NOT to Bria v3, never a re-roll', 'webbing' in codes(f) and v[0] == 'ESCALATE_BIREFNET_V2' and v[1] == 'matte' and R['c_debris_webbing']['webbing_alpha_max'] > 0.15, (f, v, R['c_debris_webbing']))
R, f, v = run(good, web, stage=G.STAGE1)
check('c) the same fault in a Stage 1 cut-out: only now Bria v3', v == ('ESCALATE_BRIA_V3', 'matte', 'webbing'), v)
R, f, v = run(good, web, stage=G.STAGE2)
check('c) the same fault in a Stage 2 matte is a FAIL (there is no Stage 3)', v[0] == 'FAIL' and v[1] == 'matte')

# ---- d) halo
halo = [x.copy() for x in base]
for x in halo:
    op = x[..., 3] > 127; ring = op & (cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5) <= 2.0); x[ring, :3] = 128
R, f, v = run(good, halo)
check('d) a 2 px backdrop-grey fringe: halo over 1.5% on the swatches, up the ladder to Stage 1', 'halo' in codes(f) and v[0] == 'ESCALATE_BIREFNET_V2' and R['d_halo']['max_pct'] > 1.5, (v, R['d_halo']))

check('d) a solid ring of residual #808080 reads the same on the dark swatch, the light swatch and on both: it FAILS on the both-swatches count that decides', R['d_halo']['max_pct'] == R['d_halo']['both_swatches_max_pct'] > 1.5
      and abs(R['d_halo']['dark_swatch_max_pct'] - R['d_halo']['light_swatch_max_pct']) < 2.0 and G.halo_dual(halo[0]) == G.halo_swatches(halo[0])['both'], R['d_halo'])
# halofix1 (Tom 2026-12-11, card t-halofix-go): a border pixel is residual grey ONLY when it reads neutral grey on BOTH swatches
sq = np.zeros((200, 200, 4), np.uint8); sq[40:160, 40:160] = (60, 56, 58, 255); rim = np.zeros((200, 200), bool); rim[40:160, 40:160] = True; rim[42:158, 42:158] = False
soft = sq.copy(); soft[rim, 3] = 160; grey = sq.copy(); grey[rim, :3] = 128; hs, hg = G.halo_swatches(soft), G.halo_swatches(grey)
check('halofix1: a soft (63%% alpha) edge of dark clothing turns mid-grey over #f5f0e6 alone (light %.0f%%, dark 0%%): the halo that decides is 0%%' % hs['light'], hs['light'] > 50 and hs['dark'] == 0 and hs['both'] == 0 and G.halo_dual(soft) == 0, hs)
check('halofix1: the same edge painted residual #808080 is grey on the dark AND the light swatch: the halo that decides is over 50%', hg['both'] > 50 and hg['dark'] == hg['light'] == hg['both'] == G.halo_dual(grey), hg)
lite = sq.copy(); lite[..., :3][lite[..., 3] > 0] = (236, 232, 234); lite[rim, 3] = 150; hl = G.halo_swatches(lite)
check('halofix1: the mirror case, a soft edge of light clothing, turns mid-grey over #0a0a12 alone and is not a halo either', hl['dark'] > 50 and hl['light'] == 0 and hl['both'] == 0, hl)
dk = FX.clip(8, dark=True); dkm = matte(dk, 'dark'); softm = [x.copy() for x in dkm]
for x in softm:
    op = x[..., 3] > 127; edge = op & (cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5) <= 1.5); x[edge, 3] = 150     # a matte with a soft outer edge, as a neural matte gives
R, f, v = run(dk, softm)
check('halofix1: a drawn figure in dark clothes with a soft-edged matte reads %.1f%% over the light swatch (the old count, over the 1.5%% limit) and %.2f%% on both: PASS' % (R['d_halo']['light_swatch_max_pct'], R['d_halo']['max_pct']),
      R['d_halo']['light_swatch_max_pct'] > 1.5 and R['d_halo']['either_swatch_max_pct'] > 1.5 and R['d_halo']['max_pct'] <= 1.5 and R['d_halo']['pass'] and 'halo' not in codes(f) and v == ('PASS', '', ''), (v, R['d_halo']))
gdk = [x.copy() for x in dkm]
for x in gdk:
    op = x[..., 3] > 127; edge = op & (cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5) <= 2.0); x[edge, :3] = 128
R, f, v = run(dk, gdk)
check('halofix1: the same dark figure with a genuine 2 px residual #808080 rim still FAILS the halo check (up the ladder)', 'halo' in codes(f) and R['d_halo']['max_pct'] > 1.5 and v[0] == 'ESCALATE_BIREFNET_V2', (v, R['d_halo']))
DRN = os.path.join(ROOT, 'art/raw/clips/std-deedee-nurse-guard-t2.mp4')
if os.path.exists(DRN):
    fr_, fps_, lossy_ = LM.read_frames(DRN); rep_, rg_, use_, _, _ = LM.matte_frames(fr_, lossy_, os.path.join(T, 'drn'), fps_, refine='none', quiet=True); hh = [G.halo_swatches(rg_[j]) for j in use_]
    drn_both, drn_light = max(x['both'] for x in hh), max(x['light'] for x in hh)
    check('halofix1: the stored Deedee Registered Nut guard clip (Stage 0 cut-out) reads %.2f%% halo, 0.15%% or less; the old count read %.2f%%' % (drn_both, drn_light), drn_both <= 0.15 and drn_light > 1.5 and max(G.halo_dual(rg_[j]) for j in use_) == drn_both, (drn_both, drn_light))
else: print('skip halofix1 real clip: art/raw/clips/std-deedee-nurse-guard-t2.mp4 is not in this checkout')

# ---- e) face corridor
wipe = [FX.figure(pose=i / 7, seed=i, wipe=(3 <= i <= 5)) for i in range(8)]; R, f, v = run(wipe)
check('e) a sleeve across the face for three frames: face_wipe, bridge, FAIL, first covered frame 4', 'face_wipe' in codes(f) and v[1] == 'bridge' and R['e_face_corridor']['covered_run_frames'] >= 2 and R['e_face_corridor']['first_covered_frame'] == 4, R['e_face_corridor'])
one = [FX.figure(pose=i / 7, seed=i, wipe=(i == 4)) for i in range(8)]; R, f, v = run(one)
check('e) one covered frame alone is not a wipe (2 frames or more)', 'face_wipe' not in codes(f), R['e_face_corridor'])

# ---- the matte measures that decide Stage 2
ero = [x.copy() for x in base]
for x in ero: x[440:560, 150:236, 3] = 0
R, f, v = run(good, ero)
check('matte: a chunk of the legs cut away: silhouette erosion over 3.5%, up the ladder to Stage 1', 'silhouette_erosion' in codes(f) and v[0] == 'ESCALATE_BIREFNET_V2' and R['matte']['erosion_pct'] > 3.5, (v, R['matte']))
chat = [x.copy() for x in base]
for i, x in enumerate(chat):
    if i % 2: x[480:600, 152:186, 3] = 0
R, f, v = run(good, chat)
check('matte: a leg that blinks off every other frame while the figure stands: chatter over 2.2%', 'chatter' in codes(f) and R['matte']['chatter_pct'] > 2.2, R['matte'])
fl = [x.copy() for x in base]; cv2.circle(fl[4], (60, 200), 3, (40, 40, 220, 255), -1)
R, f, v = run(good, fl)
check('matte: a 30 px island in one frame of the matte only: a flicker island (under 64 px), up the ladder to Stage 1', 'chatter' in codes(f) and R['matte']['flicker_islands'] == 1 and v[0] == 'ESCALATE_BIREFNET_V2', (v, R['matte']))

# ---- routing and the whole command, with files
check('routing: bridge beats matte at every stage (a fault of the video is never sent up the ladder)', all(G.verdict_of([('halo', 'matte'), ('mass', 'bridge')], st)[:2] == ('FAIL', 'bridge') for st in (G.STAGE0, G.STAGE1, G.STAGE2, 'local')))
check('routing: the order is fixed: a matte fault goes Stage 0 to BiRefNet, Stage 1 to Bria v3, Stage 2 to FAIL', [G.verdict_of([('halo', 'matte')], st)[0] for st in (G.STAGE0, G.STAGE1, G.STAGE2)] == ['ESCALATE_BIREFNET_V2', 'ESCALATE_BRIA_V3', 'FAIL'])
check('routing: neural edge refinement asked for by name sends a PASSING Stage 0 cut-out to Stage 1, and only Stage 0', G.verdict_of([], G.STAGE0, True) == ('ESCALATE_BIREFNET_V2', '', 'neural_requested') and G.verdict_of([], G.STAGE1, True)[0] == 'PASS' and G.verdict_of([('mass', 'bridge')], G.STAGE0, True)[0] == 'FAIL')
d = os.path.join(T, 'clipdir'); os.makedirs(d)
for i, a in enumerate(good): cv2.imwrite(os.path.join(d, 'f%04d.png' % (i + 1)), a)
sp, ep = os.path.join(T, 's.png'), os.path.join(T, 'e.png'); cv2.imwrite(sp, good[0]); cv2.imwrite(ep, good[-1]); td = os.path.join(T, 'tel')
rep = G.check(d, sp, ep, 'guard', batch='bt1', tier=2, cost=0.0736, out=os.path.join(T, 'rep.json'), telemetry_dir=td, quiet=True)
row = json.loads(open(os.path.join(td, 'bt1.jsonl')).read().strip())
check('check(): PASS, the report is written, one telemetry row with the 14 fields', rep['verdict'] == 'PASS' and os.path.exists(os.path.join(T, 'rep.json')) and sorted(row) == sorted(['batch_id', 'clip_code', 'tier', 'duration_s', 'cost_usd', 'max_joint_delta_px', 'midline_crossover', 'min_hand_face_px', 'endpoint_rmse', 'matte_stage_used', 'verdict', 'fault_layer', 'failure_code', 'resolution']), (rep['verdict'], rep['failure_code'], sorted(row)))
check('telemetry: stage0_local, cost as given, resolution of the frames', row['matte_stage_used'] == 'stage0_local' and row['cost_usd'] == 0.0736 and row['resolution'] == '%dx%d' % (FX.W, FX.H) and row['tier'] == 2)
md = os.path.join(T, 'badmatte'); os.makedirs(md)
for i, x in enumerate(halo): cv2.imwrite(os.path.join(md, 'a%04d.png' % (i + 1)), x)
json.dump({'map': list(range(1, 9)), 'stage': 'local', 'refine': 'none', 'unique': 8}, open(os.path.join(md, 'frames.json'), 'w'))
rep = G.check(d, sp, ep, 'guard', matte=md, quiet=True)
check('check(): a Stage 0 cut-out that fails carries the Stage 1 quote ($0.002, hosted BiRefNet), marked not sent, and no Bria quote', rep['verdict'] == 'ESCALATE_BIREFNET_V2' and rep['stage1_quote']['usd'] == 0.002 and rep['stage1_quote']['endpoint'] == 'fal-ai/birefnet/v2/video'
      and rep['stage1_quote']['sent'] is False and 'escalate --stage 1' in rep['stage1_quote']['clear_with'] and 'stage2_quote' not in rep, rep.get('stage1_quote'))
json.dump({'map': list(range(1, 9)), 'stage': 'stage1', 'refine': 'frames', 'unique': 8}, open(os.path.join(md, 'frames.json'), 'w'))
rep = G.check(d, sp, ep, 'guard', matte=md, quiet=True)
check('check(): the same failure of a Stage 1 cut-out carries the Stage 2 quote (frames / fps x $0.05), marked not sent', rep['verdict'] == 'ESCALATE_BRIA_V3' and rep['stage2_quote']['usd'] == round(8 / 24 * 0.05, 4) and rep['stage2_quote']['sent'] is False
      and rep['telemetry']['matte_stage_used'] == 'stage1_birefnet_v2' and len(rep['clip_sha256']) == 64, rep.get('stage2_quote'))

# ---- THE THREE-STAGE LADDER with a mocked send (pipev2fix1). Nothing here reaches fal: `send` is a function of this test.
fr = FX.clip(8, fringe=True)                                   # the fault Stage 0 cannot solve: a 5 px neutral grey fringe along the body and a leg
fd = os.path.join(T, 'fringedir'); os.makedirs(fd)
for i, a in enumerate(fr): cv2.imwrite(os.path.join(fd, 'f%04d.png' % (i + 1)), a)
fsp, fep = os.path.join(T, 'fs.png'), os.path.join(T, 'fe.png'); cv2.imwrite(fsp, fr[0]); cv2.imwrite(fep, fr[-1])
def maskdir(name, masks):
    m = os.path.join(T, name); os.makedirs(m)
    for i, x in enumerate(masks): cv2.imwrite(os.path.join(m, 'm%04d.png' % (i + 1)), (np.clip(x, 0, 1) * 255).astype(np.uint8))
    return m
GOODMASK = maskdir('mask_good', [cv2.GaussianBlur((~LM.flood(a)[0]).astype(np.float32), (0, 0), 1.2) for a in good])    # what a good hosted BiRefNet returns: the figure, soft-edged, without the fringe
BADMASK = maskdir('mask_bad', [(~LM.flood(a)[0]).astype(np.float32) for a in fr])                                        # a mask that calls the fringe figure
def webm(name, rgbas):
    dd = os.path.join(T, name + '_png'); os.makedirs(dd); out = os.path.join(T, name + '.webm')
    for i, x in enumerate(rgbas): cv2.imwrite(os.path.join(dd, 'w%05d.png' % (i + 1)), x)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', os.path.join(dd, 'w%05d.png'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '12', '-an', out], check=True); return out
GOODBRIA = webm('bria_good', base)                                                                                         # a finished matte of the figure without the fringe
BADBRIA = webm('bria_bad', matte(fr, 'fr0'))                                                                               # a finished matte that still has the fringe
def sender(mask=GOODMASK, bria=GOODBRIA, refuse=()):
    log = []
    def send(job):
        log.append((job['stage'], job['endpoint'], job['quote_usd'], job['why']))
        if job['stage'] in refuse: return None
        return {'path': mask, 'cost_usd': 0.002} if job['stage'] == 1 else {'path': bria, 'cost_usd': job['quote_usd']}
    return send, log
stages = lambda rep: [(x['stage'], x['verdict']) for x in rep['ladder']]
BIREF, BRIA = 'fal-ai/birefnet/v2/video', 'bria/video/background-removal/v3'

send, log = sender(); td2 = os.path.join(T, 'tel2')
rep = G.ladder(d, sp, ep, 'guard', send=send, batch='lad1', cost=0.0736, telemetry_dir=td2, quiet=True)
check('(a) LADDER: a clean clip PASSES at Stage 0 for $0.00: nothing is sent, not to BiRefNet and not to Bria', rep['verdict'] == 'PASS' and log == [] and stages(rep) == [('stage0_local', 'PASS')] and rep['matte_cost_usd'] == 0.0
      and rep['telemetry']['matte_stage_used'] == 'stage0_local' and rep['telemetry']['cost_usd'] == 0.0736, (rep['verdict'], log, rep['ladder']))

send, log = sender()
rep = G.ladder(fd, fsp, fep, 'guard', send=send, batch='lad1', cost=0.0736, telemetry_dir=td2, quiet=True)
check('(b) LADDER: a Stage 0 HALO failure goes to the hosted fal-ai/birefnet/v2/video FIRST, and Bria v3 is never asked', log == [(1, BIREF, 0.002, 'halo')] and not any(e == BRIA for _, e, _, _ in log)
      and stages(rep)[0] == ('stage0_local', 'ESCALATE_BIREFNET_V2') and rep['ladder'][0]['failure_code'] == 'halo', (log, rep['ladder']))
check('(b) LADDER: with the mask, Stage 0\'s protections and the gate run again and the clip PASSES at Stage 1 for $0.002', rep['verdict'] == 'PASS' and stages(rep) == [('stage0_local', 'ESCALATE_BIREFNET_V2'), ('stage1_birefnet_v2', 'PASS')]
      and rep['matte_cost_usd'] == 0.002 and rep['telemetry']['matte_stage_used'] == 'stage1_birefnet_v2' and rep['telemetry']['cost_usd'] == 0.0756 and rep['checks']['d_halo']['max_pct'] <= 1.5
      and json.load(open(os.path.join(rep['matte_dir'], 'frames.json')))['stage'] == 'stage1', (rep['verdict'], rep['ladder'], rep['checks']['d_halo']))

send, log = sender(mask=BADMASK)
rep = G.ladder(fd, fsp, fep, 'guard', send=send, batch='lad1', cost=0.0736, telemetry_dir=td2, quiet=True)
check('(c) LADDER: Bria v3 fires ONLY after the Stage 1 cut-out ALSO failed the alpha QA: the order is BiRefNet, then Bria, one request each', [(st, e) for st, e, _, _ in log] == [(1, BIREF), (2, BRIA)] and log[1][3] == 'halo' and log[1][2] == round(8 / 24 * 0.05, 4)
      and stages(rep)[:2] == [('stage0_local', 'ESCALATE_BIREFNET_V2'), ('stage1_birefnet_v2', 'ESCALATE_BRIA_V3')], (log, rep['ladder']))
check('(c) LADDER: the Bria v3 matte passes the same gate: PASS at Stage 2, matte cost $0.002 + $0.0167', rep['verdict'] == 'PASS' and stages(rep)[2] == ('stage2_bria_v3', 'PASS') and rep['telemetry']['matte_stage_used'] == 'stage2_bria_v3'
      and rep['matte_cost_usd'] == 0.0187 and rep['telemetry']['cost_usd'] == 0.0923, (rep['verdict'], rep['ladder'], rep['matte_cost_usd']))
tel = [json.loads(l) for l in open(os.path.join(td2, 'lad1.jsonl'))]
check('LADDER: one telemetry row per clip, naming the stage it ended on', [t['matte_stage_used'] for t in tel] == ['stage0_local', 'stage1_birefnet_v2', 'stage2_bria_v3'] and all(t['verdict'] == 'PASS' for t in tel), tel)

send, log = sender(mask=BADMASK, bria=BADBRIA)
rep = G.ladder(fd, fsp, fep, 'guard', send=send, quiet=True)
check('LADDER: a Bria v3 matte that fails too is a FAIL of the matte (there is no Stage 3), after exactly two requests', rep['verdict'] == 'FAIL' and rep['fault_layer'] == 'matte' and len(log) == 2 and stages(rep)[2] == ('stage2_bria_v3', 'FAIL'), (rep['verdict'], rep['ladder']))
rep = G.ladder(fd, fsp, fep, 'guard', send=None, out=os.path.join(T, 'lad_rep.json'), quiet=True)
check('LADDER: with nothing to send through, it stops at Stage 0 with the Stage 1 quote, marked not sent, and the dispatcher command that clears it', rep['verdict'] == 'ESCALATE_BIREFNET_V2' and rep['stage1_quote']['sent'] is False and rep['stage1_quote']['usd'] == 0.002
      and 'fal_dispatch.py escalate --stage 1' in rep['stage1_quote']['clear_with'] and 'lad_rep.json' in rep['stage1_quote']['clear_with'] and 'stage2_quote' not in rep and rep['matte_cost_usd'] == 0.0, rep.get('stage1_quote'))
send, log = sender(mask=BADMASK, refuse=(2,))
rep = G.ladder(fd, fsp, fep, 'guard', send=send, quiet=True)
check('LADDER: when the dispatcher refuses Stage 2 the ladder stops there with the Bria quote; nothing is sent around the refusal', rep['verdict'] == 'ESCALATE_BRIA_V3' and rep['stage2_quote']['sent'] is False and [x[0] for x in log] == [1, 2] and rep['matte_cost_usd'] == 0.002, (rep['verdict'], log))
dd = os.path.join(T, 'debdir'); os.makedirs(dd)
for i, a in enumerate(deb): cv2.imwrite(os.path.join(dd, 'f%04d.png' % (i + 1)), a)
send, log = sender(); rep = G.ladder(dd, sp, ep, 'guard', send=send, quiet=True)
check('LADDER: a fault of the video (debris) is a FAIL at Stage 0 and is never sent up the ladder', rep['verdict'] == 'FAIL' and rep['fault_layer'] == 'bridge' and log == [], (rep['verdict'], log))
send, log = sender(); rep = G.ladder(d, sp, ep, 'guard', send=send, want_neural=True, quiet=True)
check('LADDER: neural edge refinement asked for by name sends a clean clip to Stage 1 (why: neural_requested), where it passes; Bria is not asked', [(x[0], x[3]) for x in log] == [(1, 'neural_requested')] and rep['verdict'] == 'PASS'
      and rep['telemetry']['matte_stage_used'] == 'stage1_birefnet_v2', (log, rep['ladder']))
real_judge = G.judge
def stage1_fails(*a, **k):                                      # a stand-in judge: the Stage 1 cut-out of this run fails the halo check
    r = real_judge(*a, **k)
    if a[3] == G.STAGE1: r['verdict'], r['fault_layer'], r['failure_code'] = 'ESCALATE_BRIA_V3', 'matte', 'halo'; r['telemetry'].update(verdict='ESCALATE_BRIA_V3', fault_layer='matte', failure_code='halo')
    return r
G.judge = stage1_fails; send, log = sender(); rep = G.ladder(d, sp, ep, 'guard', send=send, want_neural=True, quiet=True); G.judge = real_judge
check('LADDER: when the mask was only asked for and its cut-out fails, the passing Stage 0 cut-out stands: Bria v3 is for a clip BOTH stages failed', rep['verdict'] == 'PASS' and rep['telemetry']['matte_stage_used'] == 'stage0_local' and [x[0] for x in log] == [1]
      and 'kept' in rep.get('ladder_note', ''), (rep['verdict'], log, rep.get('ladder_note')))
# ---- the ladder THROUGH the dispatcher: `send` is fal_dispatch.py's escalate on a folder standing in for main, then a stand-in for the one fal request
FD = G.FD; LS4 = FD.DirStore(os.path.join(T, 'ledger')); mp4 = os.path.join(T, 'fringe.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', os.path.join(fd, 'f%04d.png'), '-c:v', 'libx264', '-qp', '0', '-pix_fmt', 'yuv444p', mp4], check=True)
pa, pb = os.path.join(T, 'ka.png'), os.path.join(T, 'kb.png'); open(pa, 'wb').write(b'key-a'); open(pb, 'wb').write(b'key-b'); bj = os.path.join(T, 'e2e.json')
json.dump({'batch_id': 'e2e', 'kind': 'standard', 'char': 'tom', 'jobs': [{'clip_code': 'grd', 'move': 'std_tom', 'endpoint': 'minimax/h3-max/image-to-video', 'start': pa, 'end': pb, 'duration_s': 0.92, 'resolution': '768P', 'seed': 1, 'prompt': 'p'}]}, open(bj, 'w'))
import contextlib, io
def hush(fn, *a, **k):
    buf = io.StringIO(); code = None; val = None
    with contextlib.redirect_stdout(buf):
        try: val = fn(*a, **k)
        except SystemExit as e: code = e.code
    return val, code, buf.getvalue()
EB = FD.load_batch(bj); hush(FD.cmd_reserve, LS4, EB, 'e2e-A', 5.0); kb = EB['jobs'][0]['job_key']; hush(FD.cmd_sent, LS4, kb, 'e2e-A', 'req-bridge'); hush(FD.cmd_complete, LS4, kb, 'e2e-A', 0.0736, mp4)
def through_dispatcher(mask, bria):
    calls = []
    def send(job):
        val, code, out = hush(FD.cmd_escalate, LS4, job['stage'], job['clip'], 'e2e-A', 'e2e', 'grd', 'std_tom', job['gate_report'])
        calls.append((job['stage'], job['endpoint'], 'REFUSED' if code else val[0]))
        if code: return None
        act, key, q = val; path = mask if job['stage'] == 1 else bria
        if act == 'SEND': hush(FD.cmd_sent, LS4, key, 'e2e-A', 'req-m%d' % job['stage']); hush(FD.cmd_complete, LS4, key, 'e2e-A', q, path, 'req-m%d' % job['stage'])
        return {'path': path, 'cost_usd': q}
    return send, calls
send, calls = through_dispatcher(BADMASK, GOODBRIA)
rep = G.ladder(mp4, fsp, fep, 'guard', send=send, batch='e2e', cost=0.0736, quiet=True)
csha = FD.sha_file(mp4); j1 = FD.jload(LS4, 'art/ledger/jobs/%s.json' % FD.job_key(csha, '', FD.STAGE1)); j2 = FD.jload(LS4, 'art/ledger/jobs/%s.json' % FD.job_key(csha, '', FD.STAGE2))
check('END TO END: the gate\'s own reports clear each step at the dispatcher: BiRefNet SEND first, then Bria v3 SEND, and the clip passes at Stage 2', calls == [(1, BIREF, 'SEND'), (2, BRIA, 'SEND')] and rep['verdict'] == 'PASS' and rep['telemetry']['matte_stage_used'] == 'stage2_bria_v3'
      and G.sha_file(mp4) == csha, (calls, rep['verdict'], rep['ladder']))
shard = [json.loads(l) for l in LS4.read(LS4.ls('art/ledger/spend')[0]).decode().strip().split('\n')]; lease = FD.jload(LS4, 'art/ledger/leases/e2e-A.json')
check('END TO END: the ledger holds it all in order: both matte jobs COMPLETED with one run each, Stage 1 carrying the verdict that opened Stage 2, three rows in ONE spend shard, the lease counting both steps',
      j1['state'] == j2['state'] == 'COMPLETED' and j1['runs'] == j2['runs'] == 1 and j1['verdict'].startswith('ESCALATE_BRIA_V3') and len(LS4.ls('art/ledger/spend')) == 1 and [r['endpoint'] for r in shard] == ['minimax/h3-max/image-to-video', BIREF, BRIA]
      and len(lease['matte_used']['stage1']) == 1 and len(lease['matte_used']['stage2']) == 1 and FD.spent_on(LS4, 'std_tom') == FD.money(0.0736 + 0.002 + shard[2]['usd']) <= FD.CAP_CLIP_USD, (j1.get('verdict'), shard, lease))
send, calls = through_dispatcher(BADMASK, GOODBRIA); rep = G.ladder(mp4, fsp, fep, 'guard', send=send, quiet=True)
check('END TO END: the same clip again costs nothing: both steps are REUSED from the ledger, nothing is sent twice', calls == [(1, BIREF, 'REUSE'), (2, BRIA, 'REUSE')] and rep['matte_cost_usd'] == 0.0 and len(shard) == len(LS4.read(LS4.ls('art/ledger/spend')[0]).decode().strip().split('\n')), (calls, rep['matte_cost_usd']))

cli = lambda *a: subprocess.run([sys.executable, '-I', os.path.join(HERE, 'preexec_gate_v2.py'), 'ladder', fd, '--start', fsp, '--end', fep, '--code', 'guard'] + list(a), capture_output=True, text=True)
r = cli()
check('command line: `ladder` on the fringe clip exits 3 and prints the Stage 1 quote, NOT sent', r.returncode == 3 and 'Stage 1 quote (NOT sent): fal-ai/birefnet/v2/video $0.0020' in r.stdout and 'Stage 2 quote' not in r.stdout, (r.returncode, r.stdout[-400:], r.stderr[-300:]))
r = cli('--mask', GOODMASK)
check('command line: with the Stage 1 mask on hand it exits 0 (PASS at stage1_birefnet_v2)', r.returncode == 0 and 'ladder stage1_birefnet_v2  PASS' in r.stdout, (r.returncode, r.stdout[-400:], r.stderr[-300:]))
r = cli('--mask', BADMASK)
check('command line: with a Stage 1 mask whose cut-out fails it exits 4 and prints the Stage 2 quote, NOT sent', r.returncode == 4 and 'Stage 2 quote (NOT sent): bria/video/background-removal/v3' in r.stdout, (r.returncode, r.stdout[-400:]))
r = cli('--bria', GOODBRIA)
check('command line: a Bria matte without a Stage 1 mask is refused (no stage is skipped)', r.returncode not in (0, 3, 4) and 'Stage 2 (Bria v3) comes only after the Stage 1' in r.stderr, (r.returncode, r.stderr[-300:]))
r = cli('--mask', BADMASK, '--bria', GOODBRIA)
check('command line: Stage 1 failed and the Bria matte on hand: exit 0 (PASS at stage2_bria_v3)', r.returncode == 0 and 'ladder stage2_bria_v3      PASS' in r.stdout, (r.returncode, r.stdout[-500:]))

# ---- f) the real game, headless
if '--no-smoke' not in sys.argv and G.find_chrome():
    def dur(cid):
        import re
        m = re.search(r'"dur":(\d+)', open(os.path.join(ROOT, 'data/clips/%s.js' % cid)).read()); return int(m.group(1)) / 1000.0
    lip = {'line': 'tom|1989 dust...', 'sec': 1.6, 'hold': 1.2, 'toggle': 0.1, 'skip': 0, 'trim': True}
    r = G.smoke({'clips': [{'id': 'rose_prank_std_guard', 'expect_s': dur('rose_prank_std_guard')}, {'id': 'tom_cb_cough', 'expect_s': 1.2, 'lipsync': lip}]}, quiet=True)
    check('f) the game loads headless with 0 console errors and 0 missing files', not r.get('console_errors') and not r.get('missing_files'), r)
    check('f) a baked standard clip is defined, loaded, and as long as its file says: pass', r['pass'] and r['clips'][0]['ready'] and r['clips'][0]['pass'], r['clips'][0])
    check('f) a talking-mouth part really swaps to its open picture and ends closed', r['clips'][1]['pass'] and r['clips'][1]['lip']['opens'] > 0 and r['clips'][1]['lip']['ends_closed'] and r['clips'][1]['lip']['frames_differ'], r['clips'][1])
    r = G.smoke({'clips': [{'id': 'rose_prank_std_guard', 'expect_s': dur('rose_prank_std_guard') + 0.4}, {'id': 'pipev2_no_such_clip', 'expect_s': 1.0}]}, quiet=True)
    check('f) a clip 0.4 s off its planned length fails (limit 0.15 s); a clip the game does not have fails', not r['pass'] and not r['clips'][0]['pass'] and not r['clips'][1]['pass'], r['clips'])
else: print('skip f) no Chromium found or --no-smoke (set PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers)')

print('FAILS:', fails)
sys.exit(1 if fails else 0)

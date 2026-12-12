#!/usr/bin/env python3
"""pipev2 test of tools/studio/preexec_gate_v2.py: every check must pass a clean drawn clip and fail the one fault made for it, with the right verdict and
fault layer. Drawn frames only (tools/studio/studio_fixtures.py), then check f against the real game with clips that are already on main. No network, $0.00.
Run (repo root): python3 -I tools/studio/preexec_gate_test.py [--no-smoke]     prints FAILS: [] when all pass"""
import json, os, sys, tempfile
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
def run(frames, rgbas=None, start=None, end=None, stage='local', code='guard', **kw):
    rgbas = rgbas if rgbas is not None else matte(frames, 'm%d' % len(os.listdir(T)))
    R, f = G.run_checks(frames, rgbas, start if start is not None else frames[0], end if end is not None else frames[-1], stage, code=code, **kw); return R, f, G.verdict_of(f, stage)
codes = lambda f: sorted(c for c, _ in f)

check('the limits are Tom\'s numbers (2026-12-11)', (G.LIMITS['endpoint_rmse'], G.LIMITS['foot_drift_px'], G.LIMITS['mass_lo'], G.LIMITS['mass_hi'], G.LIMITS['mass_jump'], G.LIMITS['island_lo'], G.LIMITS['island_hi'], G.LIMITS['webbing_alpha'], G.LIMITS['halo_pct'],
       G.LIMITS['erosion_pct'], G.LIMITS['chatter_pct'], G.LIMITS['flicker_px'], G.LIMITS['smoke_s']) == (9.0, 4, 0.82, 1.18, 0.04, 20, 400, 0.15, 1.5, 3.5, 2.2, 64, 0.15))
check('Stage 2 is bria/video/background-removal/v3 at $0.05 a second', G.BRIA_V3 == ('bria/video/background-removal/v3', 0.05))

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
check('c) the enclosed gap left opaque by a Stage 1 matte: webbing, a matte fault: ESCALATE to Bria v3, never a re-roll', 'webbing' in codes(f) and v[0] == 'ESCALATE_BRIA_V3' and v[1] == 'matte' and R['c_debris_webbing']['webbing_alpha_max'] > 0.15, (f, R['c_debris_webbing']))
R, f, v = run(good, web, stage='bria_v3')
check('c) the same fault in a Stage 2 matte is a FAIL (there is no Stage 3)', v[0] == 'FAIL' and v[1] == 'matte')

# ---- d) halo
halo = [x.copy() for x in base]
for x in halo:
    op = x[..., 3] > 127; ring = op & (cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5) <= 2.0); x[ring, :3] = 128
R, f, v = run(good, halo)
check('d) a 2 px backdrop-grey fringe: halo over 1.5% on the swatches, ESCALATE', 'halo' in codes(f) and v[0] == 'ESCALATE_BRIA_V3' and R['d_halo']['max_pct'] > 1.5, R['d_halo'])

# ---- e) face corridor
wipe = [FX.figure(pose=i / 7, seed=i, wipe=(3 <= i <= 5)) for i in range(8)]; R, f, v = run(wipe)
check('e) a sleeve across the face for three frames: face_wipe, bridge, FAIL, first covered frame 4', 'face_wipe' in codes(f) and v[1] == 'bridge' and R['e_face_corridor']['covered_run_frames'] >= 2 and R['e_face_corridor']['first_covered_frame'] == 4, R['e_face_corridor'])
one = [FX.figure(pose=i / 7, seed=i, wipe=(i == 4)) for i in range(8)]; R, f, v = run(one)
check('e) one covered frame alone is not a wipe (2 frames or more)', 'face_wipe' not in codes(f), R['e_face_corridor'])

# ---- the matte measures that decide Stage 2
ero = [x.copy() for x in base]
for x in ero: x[440:560, 150:236, 3] = 0
R, f, v = run(good, ero)
check('matte: a chunk of the legs cut away: silhouette erosion over 3.5%, ESCALATE', 'silhouette_erosion' in codes(f) and v[0] == 'ESCALATE_BRIA_V3' and R['matte']['erosion_pct'] > 3.5, R['matte'])
chat = [x.copy() for x in base]
for i, x in enumerate(chat):
    if i % 2: x[480:600, 152:186, 3] = 0
R, f, v = run(good, chat)
check('matte: a leg that blinks off every other frame while the figure stands: chatter over 2.2%', 'chatter' in codes(f) and R['matte']['chatter_pct'] > 2.2, R['matte'])
fl = [x.copy() for x in base]; cv2.circle(fl[4], (60, 200), 3, (40, 40, 220, 255), -1)
R, f, v = run(good, fl)
check('matte: a 30 px island in one frame of the matte only: a flicker island (under 64 px), ESCALATE', 'chatter' in codes(f) and R['matte']['flicker_islands'] == 1 and v[0] == 'ESCALATE_BRIA_V3', R['matte'])

# ---- routing and the whole command, with files
check('routing: bridge beats matte (a video fault is never sent to Bria)', G.verdict_of([('halo', 'matte'), ('mass', 'bridge')], 'local')[:2] == ('FAIL', 'bridge'))
d = os.path.join(T, 'clipdir'); os.makedirs(d)
for i, a in enumerate(good): cv2.imwrite(os.path.join(d, 'f%04d.png' % (i + 1)), a)
sp, ep = os.path.join(T, 's.png'), os.path.join(T, 'e.png'); cv2.imwrite(sp, good[0]); cv2.imwrite(ep, good[-1]); td = os.path.join(T, 'tel')
rep = G.check(d, sp, ep, 'guard', batch='bt1', tier=2, cost=0.0736, out=os.path.join(T, 'rep.json'), telemetry_dir=td, quiet=True)
row = json.loads(open(os.path.join(td, 'bt1.jsonl')).read().strip())
check('check(): PASS, the report is written, one telemetry row with the 14 fields', rep['verdict'] == 'PASS' and os.path.exists(os.path.join(T, 'rep.json')) and sorted(row) == sorted(['batch_id', 'clip_code', 'tier', 'duration_s', 'cost_usd', 'max_joint_delta_px', 'midline_crossover', 'min_hand_face_px', 'endpoint_rmse', 'matte_stage_used', 'verdict', 'fault_layer', 'failure_code', 'resolution']), (rep['verdict'], rep['failure_code'], sorted(row)))
check('telemetry: stage local, cost as given, resolution of the frames', row['matte_stage_used'] == 'local' and row['cost_usd'] == 0.0736 and row['resolution'] == '%dx%d' % (FX.W, FX.H) and row['tier'] == 2)
md = os.path.join(T, 'badmatte'); os.makedirs(md)
for i, x in enumerate(halo): cv2.imwrite(os.path.join(md, 'a%04d.png' % (i + 1)), x)
json.dump({'map': list(range(1, 9)), 'stage': 'local', 'refine': 'none', 'unique': 8}, open(os.path.join(md, 'frames.json'), 'w'))
rep = G.check(d, sp, ep, 'guard', matte=md, quiet=True)
check('check(): an ESCALATE carries the Stage 2 quote (frames / fps x $0.05), marked not sent', rep['verdict'] == 'ESCALATE_BRIA_V3' and rep['stage2_quote']['usd'] == round(8 / 24 * 0.05, 4) and rep['stage2_quote']['sent'] is False, rep.get('stage2_quote'))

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

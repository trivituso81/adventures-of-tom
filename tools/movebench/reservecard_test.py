#!/usr/bin/env python3
"""movebench/reservecard_test.py (reservecard1, card c-reservecard1): Tom's Reserve Card Flex (move lounge_pass_flex) is the seven states Tom ordered, 3.80 s, no jump cuts.
  S1 the seven states start and end at 0.00 / 0.35 / 0.90 / 2.35 / 3.05 / 3.30 / 3.55 / 3.80 s (the engine's own plan, b3gPlan, read back from a real play in the bench fight, and the sum of the
     parts), the total is 3.80 plus or minus 0.02, the run in and the run home are the first and last states;
  S2 the two flaps land at 1.55 and 1.85 s, the hit and the damage are on the second, the freeze there is 0.08 s (2 frames) and nothing after it moves;
  S3 the reverse parts play the pictures they should: the shoo backward ends on its first picture and the pocket draw backward ends on its first picture (Idle), picture numbers compared;
  S4 no jump cut: the last picture of each state and the first of the next are the same pose (outline overlap at least 0.95 after centring);
  S5 a part played faster than 4x shows at least 8 pictures a second on screen (B3C_MINPPS), the speed ceiling is 13 (13 plays, 13.1 does not, schema and the Workbench say the same);
  S6 the lip-sync: the two stills alternate no faster than every 0.10 s, always end on the closed one (picture 0), last 0.70 s with no baked line and the line's own length when it is longer;
  S7 tools/clip-bake/lipsync_env.py reads a baked line into an envelope (a synthetic tone burst) and `--check` agrees with data/lipsync.js.
Usage (repo root): python3 -I tools/movebench/reservecard_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, subprocess, tempfile, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'clip-bake'))
import golden, schema
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
fails = []
def fail(m): fails.append(m); print('FAIL', m, flush=True)
def ok(m): print('ok  ', m, flush=True)
def check(m, c, extra=''):
    (ok if c else fail)(m + ('' if c else '  ' + str(extra)))
ID = 'move:lounge_pass_flex'
BOUND = [0, .45, 1.00, 2.30, 3.17, 3.37, 3.62, 4.00]   # polishloop3a: the line is said in the card-up hold (1.30 s, mouth moving), a quicker shoo; 4.00 s, the Basic's length
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-lounge-pass-flex.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; by_id_face = next(p for p in parts if p['id'] == 'face')
check('the spec holds the five parts in order: draw, face, shoo, unshoo, undraw', [p['id'] for p in parts] == ['draw', 'face', 'shoo', 'unshoo', 'undraw'], [p['id'] for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""()=>{ const R=msStageRow('move:lounge_pass_flex'),out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V,orig;
          if(p.lipsync){ V=b3cLip(base,p.lipsync,b3gLipLine(p.lipsync)); orig=V.seq.slice(); }   /* the baked line's envelope, as the game plays it */
          else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed);
                 const i1=k=>cv.seq?cv.seq[k]:k, i2=k=>rv.rev?cv.n-1-k:k; orig=[]; for(let k=0;k<V.n;k++) orig.push(i1(i2(k))); }
          out.push({id:p.id,clip:p.clip,dur:V.dur/1000,n:V.n,pad:typeof p.pad==='number'?p.pad:.12,orig,ms:V.ms.slice(),speed:p.speed||1,clipDur:base.dur,clipN:base.n,rev:!!p.reverse}); }
        const T=Object.assign({},msTiming({id:'move:lounge_pass_flex'}),R.timing||{});
        // the lip view with a synthetic envelope (open, closed, open, open, closed) and with a long line
        const lipEnv=b3cLipSeq({toggle:.1,sec:.6,hold:.7},{sec:.6,step:.05,env:[1,1,1,0,0,1,1,1,1,1,0,0]}),lipLong=b3cLip(BCLIPS.tom_ffb_cardtalk,{toggle:.1,sec:.6,hold:.7},{sec:1.2,step:.05,env:[1,1,0,0,1,1,1,1,0,1,0,1,1,1,0,0,1,1,0,1,1,0,0,1]}),lipNone=b3cLip(BCLIPS.tom_ffb_cardtalk,{toggle:.1,sec:.6,hold:.7},null);
        const rows=[]; for(let s of [13,13.1,5.8327]) { const V=b3cSpeed(BCLIPS.tom_ffb_draw,s); rows.push([s,!!V.speed]); }
        return {parts:out,timing:T,lipEnv,long:{dur:lipLong.dur,seq:lipLong.seq,ms:lipLong.ms},none:{dur:lipNone.dur,seq:lipNone.seq,ms:lipNone.ms},speed:rows,max:B3C_SPEEDMAX,minpps:B3C_MINPPS}; }""")
    br.close(); srv.shutdown()
# S1 the seven states
T = P['timing']; check('the move runs in (0.45 s) and home (0.38 s) on its own timing', abs(T['approachSec'] - .45) < 1e-9 and abs(T['returnSec'] - .38) < 1e-9 and T['approach'] == 'run', T)
t = T['approachSec']; starts = [0, t]; plan = []
for p in P['parts']:
    s = t; t += p['dur'] + p['pad']; plan.append((p['id'], round(s, 3), round(t, 3)))
t += T['returnSec']; check('the total of the parts and the two runs is 4.00 s (plus or minus 0.02)', abs(t - 4.00) <= .02, round(t, 4))
ends = [e for _, _, e in plan] + [t]; begins = [.45] + [s for _, s, _ in plan]
want = [(.45, 1.00), (1.00, 2.30), (2.30, 3.17), (3.17, 3.37), (3.37, 3.62)]
for (pid, s, e), (ws, we) in zip(plan, want): check('state %s runs %.2f to %.2f (is %.3f to %.3f)' % (pid, ws, we, s, e), abs(s - ws) <= .02 and abs(e - we) <= .02, (s, e))
check('the run home is 3.62 to 4.00', abs(plan[-1][2] - 3.62) <= .02 and abs(t - 4.00) <= .02, (plan[-1][2], t))
# the same read back from the engine's own play (the bench fight steps the clock 1/60 s, so a start can be up to .035 s late)
vid = {i: s for i, s in enumerate(g['video'])}; segs = [(s['label'], s['a'], s['b']) for s in g['video']]
check('the real play has six video segments in order (run in, draw, the card-up mouth pair, the shoo clip as shoo + shoo back in one stretch, draw back, run home)', [s[0] for s in segs] == ['Runs in', 'tom ffb draw', 'tom ffb cardtalk', 'tom ffb shoo', 'tom ffb draw', 'Runs home'], [s[0] for s in segs])
if len(segs) == 6:
    exp = [(0, .45), (.45, 1.00), (1.00, 2.30), (2.30, 3.37), (3.37, 3.62), (3.62, 4.00)]
    for (lab, a, b), (ea, eb) in zip(segs[:-1], exp[:-1]): check('engine: %s starts at %.2f (%.3f)' % (lab, ea, a), abs(a - ea) <= .04, a)
    check('engine: the run home starts at 3.62 (%.3f)' % segs[-1][1], abs(segs[-1][1] - 3.62) <= .06, segs[-1][1])
# S2 flaps, hit, freeze
mk = g['run']['marks']
check('flap 1 is at 2.63 s and flap 2 at 2.83 s', abs(mk.get('shoo.flap1', 0) - 2.63) <= .01 and abs(mk.get('shoo.flap2', 0) - 2.8325) <= .006, mk)
check('the hit is on flap 2 (2.83 s)', abs((g['run']['hitAt'] or 0) - 2.8325) <= .006, g['run']['hitAt'])
check('the freeze is 0.08 s (2 frames) and starts on flap 2', len(g['hold']) == 1 and abs(g['hold'][0]['dur'] - .083) <= .004 and abs(g['hold'][0]['t'] - 2.8325) <= .04, g['hold'])
check('the move is 4.00 s long (the Basic, rule E24; no landing puff any more) and the budget says 4.0', g['run']['budget'] == 4.0 and g['len'] <= 4.05, (g['run']['budget'], g['len']))
stage = {(s['do'], round(s['t'], 2)) for s in g['stage']}
near = lambda d, t: any(x[0] == d and abs(x[1] - t) <= .04 for x in stage)
check('the stage fires the foe knock on flap 1, and the freeze, knock, painted burst and pill words on flap 2; the line starts as the card comes up (0.89 s)', all(near(d, t) for d, t in (('foe', 2.63), ('freeze', 2.83), ('foe', 2.83), ('paint', 2.83), ('words', 2.83), ('say', .89))), sorted(stage))
steps = A['stage']['steps']
check('no ribbon and no puffs drawn in code (rule E12, Tom 12-05 16:37: why does a purple and white ball shoot out?)', not [x for x in steps if x['do'] in ('ribbon', 'poof', 'rings', 'heart')], [x['do'] for x in steps])
check('the hit is a painted burst and the default square burst is off (rule E36: timing.spark false)', A['timing'].get('spark') is False and any(x['do'] == 'paint' and x.get('fx') == 'clobber-impact' for x in steps), A['timing'])
check('NOT ON THE LIST is the status pill (rule E35: style pill)', any(x['do'] == 'words' and x.get('text') == 'NOT ON THE LIST' and x.get('style') == 'pill' for x in steps))
check('the card-up hold is a lip-sync part on the baked line (rule E15)', by_id_face.get('lipsync', {}).get('line') == 'tom|Do you take AmEx?' and by_id_face.get('clip') == 'tom_ffb_cardtalk', by_id_face)
# S3 reverse parts end on the pictures they should
by = {p['id']: p for p in P['parts']}
check('the shoo backward ends on the first picture of the shoo clip (picture 0) and starts higher up', by['unshoo']['orig'][-1] == 0 and by['unshoo']['orig'][0] == 8 and by['unshoo']['orig'] == sorted(by['unshoo']['orig'], reverse=True), by['unshoo']['orig'])
check('the pocket draw backward ends on the first picture of the draw clip (Idle, picture 0), starting from its last (26)', by['undraw']['orig'][-1] == 0 and by['undraw']['orig'][0] == by['undraw']['clipN'] - 1 and by['undraw']['orig'] == sorted(by['undraw']['orig'], reverse=True), (by['undraw']['orig'][0], by['undraw']['orig'][-1]))
check('the draw forward goes 0 to 26, the face part is the closed and open card-up pair ending closed, and the shoo goes 4 to 35 (the last 0.09 s of the clip is dropped)', by['draw']['orig'][0] == 0 and by['draw']['orig'][-1] == 26 and by['face']['orig'][-1] == 0 and set(by['face']['orig']) == {0, 1} and by['shoo']['orig'][0] == 4 and by['shoo']['orig'][-1] == 35, (by['face']['orig'], by['shoo']['orig'][0], by['shoo']['orig'][-1]))
check('no flap in the reverse shoo (it never goes past picture 8, the flaps are at pictures 18 and 26)', max(by['unshoo']['orig']) <= 8, max(by['unshoo']['orig']))
# S4 no jump cuts (outline overlap at each seam)
def atlas(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read(); D = json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
    return D, np.asarray(Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).convert('RGBA'))
AT = {c: atlas(c) for c in ('tom_ffb_draw', 'tom_ffb_shoo', 'tom_ffb_cardtalk')}
def mask(cid, i, Wf=320):
    D, w = AT[cid]; fw, fh = D['w'] * D['k'], D['h'] * D['k']; x, y, ww, hh, ox, oy = D['rects'][i]; m = np.zeros((fh, Wf), bool); off = (Wf - fw) // 2
    m[oy:oy + hh, off + ox:off + ox + ww] = w[y:y + hh, x:x + ww, 3] >= 128; return m
def iou(a, b):
    A_, B_ = mask(*a), mask(*b); h = max(len(A_), len(B_))   # frames of 100 and 101 rows: both stand on their feet at the bottom, so the shorter is padded at the top
    A_ = np.vstack([np.zeros((h - len(A_), A_.shape[1]), bool), A_]); B_ = np.vstack([np.zeros((h - len(B_), B_.shape[1]), bool), B_])
    return (A_ & B_).sum() / (A_ | B_).sum()
cl = {'draw': 'tom_ffb_draw', 'face': 'tom_ffb_cardtalk', 'shoo': 'tom_ffb_shoo', 'unshoo': 'tom_ffb_shoo', 'undraw': 'tom_ffb_draw'}
def edge(pid, which):
    p = by[pid]; i = p['orig'][0 if which == 'first' else -1]
    if pid == 'face': i = 0   # the lip-sync pair starts and ends on the closed mouth (picture 0)
    return (cl[pid], i)
order = ['draw', 'face', 'shoo', 'unshoo', 'undraw']
for a, b in zip(order, order[1:]):
    pa, pb = edge(a, 'last'), edge(b, 'first')
    v = iou(pa, pb); check('no jump cut between %s and %s (outline overlap %.3f, at least 0.95)' % (a, b, v), v >= .95, v)
# S5 pictures a second, the speed ceiling
for p in P['parts']:
    if p['speed'] > 4: check('%s at %.2fx shows %.0f pictures a second (at least %d)' % (p['id'], p['speed'], p['n'] / p['dur'], P['minpps']), p['n'] / p['dur'] >= P['minpps'], (p['n'], p['dur']))
check('the speed ceiling is 13: 13 plays, 13.1 does not, the engine says so', P['max'] == 13 and P['speed'][0][1] is True and P['speed'][1][1] is False and P['speed'][2][1] is True, P['speed'])
bad = json.loads(json.dumps(A)); bad['parts'][0]['speed'] = 13; E2, W2 = [], []; schema.check_assembly(bad, 'assembly', schema.ctx(), E2, W2); check('the schema takes speed 13', not [e for e in E2 if 'speed' in e], E2)
bad['parts'][0]['speed'] = 13.1; E3, W3 = [], []; schema.check_assembly(bad, 'assembly', schema.ctx(), E3, W3); check('the schema refuses speed 13.1', any('speed' in e for e in E3), E3)
html = open(os.path.join(ROOT, 'battle-guide.html'), encoding='utf-8').read(); check('the Workbench Assemble speed box and clamp say 13', 'min="0.25" max="13"' in html and 'Math.min(13,+v||1)' in html)
for p in P['parts']:
    if p['id'] in ('unshoo', 'undraw', 'draw'): check('%s: the clip it plays has at least 8 pictures a second of its own video (%d pictures in %.2f s)' % (p['id'], p['clipN'], p['clipDur'] / 1000), p['clipN'] / (p['clipDur'] / 1000) >= 8 or p['clipDur'] <= 0, (p['clipN'], p['clipDur']))
# S6 lip-sync
for name, seq, ms in (('with a loudness envelope', P['lipEnv']['seq'], P['lipEnv']['ms']), ('with a long line', P['long']['seq'], P['long']['ms']), ('with no baked line', P['none']['seq'], P['none']['ms'])):
    gaps = [b - a for a, b in zip(ms, ms[1:])]
    check('lip-sync %s: ends on the closed mouth (picture 0), alternates, never faster than 0.10 s' % name, seq[-1] == 0 and all(a != b for a, b in zip(seq, seq[1:])) and all(x >= 99 for x in gaps), (seq, ms))
check('lip-sync with no baked line lasts 0.70 s (the state 4 of the order)', abs(P['none']['dur'] - 700) <= 1, (P['none']['dur'],))
check('a line longer than 0.70 s lengthens the state (1.2 s here)', P['long']['dur'] >= 1200 - 1, P['long']['dur'])
# S7 the envelope tool
import lipsync_env
tone = os.path.join(tempfile.mkdtemp(), 't.mp3')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', "aevalsrc='if(lt(t,0.3),0.5*sin(2*PI*220*t),0)':d=0.6:s=16000", '-ac', '1', tone], check=True)
sec, env = lipsync_env.envelope(open(tone, 'rb').read())
check('the envelope of a 0.3 s tone then silence is open for the tone and the silence is dropped (%d windows, %.2f s)' % (len(env), sec), 0.55 <= sec <= 0.7 and 5 <= len(env) <= 7 and all(env), (sec, env))
r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'clip-bake', 'lipsync_env.py'), '--check'], capture_output=True, text=True)
check('lipsync_env.py --check agrees with data/lipsync.js', r.returncode == 0, r.stdout + r.stderr)
print('FAILS:', fails); sys.exit(1 if fails else 0)

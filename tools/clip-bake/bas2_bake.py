#!/usr/bin/env python3
"""tools/clip-bake/bas2_bake.py (bas2kf4, card c-bas2kf4, 2026-12-11): bake Rose's Backup-Lamby Bait & Switch, turn 2 (the leap-out, assembly.later of backup_lamby_bait_and_switch) from Tom's keyframes.
Source: art/raw/keyframes/rose-prankster/bridges/ (bas5-C-D, bas6-D-E, bas7-E-stand: the raw bridges and their Bria v3 mattes, keyed by studio_matte.py) and the Bria cut-outs bas-D-cut.png, bas-Dopen-cut.png, bas-E-cut.png.
Turn 1's bas-C hold (rose_bas_holdc), C-to-standing bridge (rose_bas_b4, played backward by the game for free) and standing (rose_bas_stand) are reused as they are.
Picks (frames count from 0 at 24 a second): a bridge's still tail is cut where its outline overlaps the held picture it ends on by 0.975 or more (the table is printed):
  b5     bas5-C-D, C to D (up on her toes, claws beside her face)     b6   bas6-D-E, D to E (flat feet, hands over her mouth)     b7   bas7-E-stand, E to standing (hands clasped at the waist)
  holdd  bas-D cut-out and bas-Dopen cut-out (mouth closed, mouth open: the lip sync of BOOOOO!)     holde  bas-E cut-out x 13     stand2  the last kept picture of b7 held x 13 (turn 2's own standing: it joins b7 exactly; turn 1's rose_bas_stand overlaps it by only 0.93)
Usage (repo root): python3 -I tools/clip-bake/bas2_bake.py <work dir>"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bas_bake as B
B.TAG = 'rosesize1'
ismag, put, keyed, cut_frame, bake, decode, biggest, load = B.ismag, B.put, B.keyed, B.cut_frame, B.bake, B.decode, B.biggest, B.load

def iou(a, b):
    m, n = ~ismag(a), ~ismag(b); return float((m & n).sum() / max(1, (m | n).sum()))

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bas2')
    N = {5: 'bas5-C-D', 6: 'bas6-D-E', 7: 'bas7-E-stand', 1: 'bas1-stand-A', 4: 'bas4-C-stand'}
    K = {i: decode(work, n) for i, n in N.items()}
    kf = lambda i, j: biggest(load(f'{K[i]}/k{j + 1:04d}.png'))
    s = {n: cut_frame(n) for n in ('D', 'Dopen', 'E')}
    held = {5: keyed(*s['D']), 6: keyed(*s['E']), 7: kf(4, 12)}
    keep = {}
    for i in (5, 6, 7):
        ov = [iou(kf(i, j), held[i]) for j in range(22)]
        j = next((j for j in range(22) if ov[j] >= 0.975), 21); keep[i] = j + 1
        print('bridge', i, 'overlap with its held picture per picture:', ' '.join('%.3f' % o for o in ov), '-> keeps pictures 0 to', j)
    for i in (5, 6, 7): put(out, 'b%d' % i, [kf(i, j) for j in range(keep[i])])
    put(out, 'holdD', [keyed(*s['D']), keyed(s['Dopen'][0], s['D'][1])]); put(out, 'holdE', [keyed(*s['E'])] * 13)
    put(out, 'stand2', [kf(7, keep[7] - 1)] * 13)
    put(out, 'b1', [kf(1, 0)]); stand = f'{out}/b1/k%04d.png:0'
    print('held: D %d px, Dopen %d, differ %d; E %d' % (s['D'][1].sum(), s['Dopen'][1].sum(), (s['D'][1] ^ s['Dopen'][1]).sum(), s['E'][1].sum()))
    for part, cid, what in (('b5', 'rose_bas_b5', 'bas5-C-D video: C to D, she springs up onto her toes, claws beside her face'),
                            ('b6', 'rose_bas_b6', 'bas6-D-E video: D to E, flat feet, eyes shut, both hands over her mouth'),
                            ('b7', 'rose_bas_b7', 'bas7-E-stand video: E to standing, hands clasped at her waist'),
                            ('stand2', 'rose_bas_stand2', 'bas7-E-stand last kept picture held (13 copies): standing, turn 2'),
                            ('holdD', 'rose_bas_holdd', 'bas-D cut-out and bas-Dopen cut-out (mouth closed, mouth open; two pictures for the lip sync of BOOOOO!)'),
                            ('holdE', 'rose_bas_holde', 'bas-E cut-out held (13 copies): hands over her mouth, eyes shut')):
        bake(out, part, cid, stand, what)
    open(os.path.join(work, 'keep.txt'), 'w').write(' '.join('%d:%d' % (i, keep[i]) for i in keep))

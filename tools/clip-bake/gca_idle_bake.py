#!/usr/bin/env python3
"""tools/clip-bake/gca_idle_bake.py (gbfopenc, card c-gbfopen, 2026-12-11): bake Grace's Craft Artist apron idle (clip id grace_ca_idle) from Tom's own two keyframes.
Source: art/raw/clips/grace-craft-artist-idle-t1.mp4 (H3 Max, first gca-idle, last gca-idle-breath) and its Bria matte (-matte.webm). The loop is ONE breath: picture 0 (the standing frame, so the
Glitter-Brush Flick's first and last pictures meet it exactly) forward to picture 26 (the chest peak, arms 92 percent of their float), back to 1, then a rest on picture 0; 4.0 s a cycle, five
cycles a 20 s loop played forward only. The video's last 29 pictures (the arms still widening, then a settle) are not used: a loop that ends there shows the chest twice a cycle (a double bob).
Usage (repo root): python3 -I tools/clip-bake/gca_idle_bake.py"""
import json, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HERE = os.path.join(ROOT, 'tools', 'clip-bake')
MP4 = os.path.join(ROOT, 'art/raw/clips/grace-craft-artist-idle-t1.mp4'); WEBM = os.path.join(ROOT, 'art/raw/clips/grace-craft-artist-idle-t1-matte.webm')
TAG = 'gbfopenc'; PEAK = 26; MS = 50; REST = 1400; CYCLES = 5
d = tempfile.mkdtemp(); os.makedirs(d + '/f')
subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', WEBM, MP4, d + '/f'], check=True)
fr = list(range(0, PEAK + 1)) + list(range(PEAK - 1, 0, -1)); ms = [MS] * len(fr); ms[0] = REST + MS
json.dump({'frames': fr * CYCLES, 'ms': ms * CYCLES}, open(d + '/seq.json', 'w'))
subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), d + '/f/k%04d.png', 'grace_ca_idle', 'grace', '--first', '0', '--last', '55', '--fps', '24', '--kind', 'loop',
                '--seq', d + '/seq.json', '--fig-rows', '90', '--key', 'exact', '--stand', d + '/f/k0001.png:0', '--tag', TAG,
                '--stamp', f"{TAG}: Craft Artist apron idle (tools/clip-bake/gca_idle_bake.py; Tom's keyframes, Bria matte)"], check=True, cwd=ROOT)

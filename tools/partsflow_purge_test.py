#!/usr/bin/env python3
"""partsflow1 (card c-partsflow1, Tom 2026-12-01 08:52: "I'm fine with you replacing the pipeline"): the art factory pipeline is gone and stays gone.
Fails when a file of it is back (scripts/, its five workflows, anything in art-factory/ but refs/) or when a name of it appears in the repo outside docs/CHANGES.md,
claude/, data/board*.json, data/clips/ (a baked clip's first line names the source it was cut from; generated data, never hand-edited) and this file. Run: python3 -I tools/partsflow_purge_test.py"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ['.github/workflows/' + n for n in ('art-factory.yml', 'qa-videos.yml', 'reroll-pass1-drafts.yml', 'sandbox-justin-canon.yml', 'sandbox-justin-test.yml')]
SCRIPTS = ['art_director_agent', 'auto_trim', 'battle_move_gate', 'benchmark_run', 'encode_safari_alpha', 'matte_winner', 'qa_gate_v2', 'qa_judge_agent', 'qa_video_audit', 'qa_videos',
           'reroll_failed_videos', 'run_stage', 'single_clip_run', 'verify_lock', 'video_metrics']
NAMES = [s + '.py' for s in SCRIPTS] + ['PIPELINE_LOCK', 'art-factory/queue.json', 'art-factory/characters.json', 'art-factory/prompt_log.json', 'art-factory/staging', 'art-factory/benchmark',
         'art-factory/sandbox', 'start-frame-queue-pass1', 'single-clip-trigger', 'benchmark-trigger', 'aot-stage2-pass', 'aot-stage2c-vfx', 'move-packets-slice']
bad = []
for f in FILES:
    if os.path.exists(os.path.join(ROOT, f)): bad.append('file still there: ' + f)
if os.path.isdir(os.path.join(ROOT, 'scripts')): bad.append('scripts/ is back')
af = os.path.join(ROOT, 'art-factory')
if os.path.isdir(af):
    for n in os.listdir(af):
        if n != 'refs': bad.append('art-factory/%s is back (only refs/ stays)' % n)
for n in NAMES:
    p = subprocess.run(['git', 'grep', '-l', '-F', n, '--', '.', ':!docs/CHANGES.md', ':!claude', ':!data/board*.json', ':!data/clips', ':!tools/partsflow_purge_test.py'], cwd=ROOT, stdout=subprocess.PIPE, universal_newlines=True)
    for f in p.stdout.split(): bad.append('%s in %s' % (n, f))
for b in bad: print('FAIL ' + b)
print('partsflow purge test: ' + ('FAILED' if bad else 'all passed')); sys.exit(1 if bad else 0)

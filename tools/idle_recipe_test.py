#!/usr/bin/env python3
"""idlewan1: the Art Factory battle_idle stage uses the approved Tom idle recipe (job tom-idle in tools/art-library/wangen-jobs.json).
Checks: the prompt equals wan-tom-idle-v1.txt word for word except the backdrop, the facing and he/his; no style_lock appended; no negative prompt;
Wan 3.0 with the job's fields (5 s, 720p, same picture as start and end, prompt expansion, seed 81); models.video_idle; the lock still passes.
Run from the repo root: python3 -I tools/idle_recipe_test.py"""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import art_director_agent as A
fails = []
def check(ok, msg):
    if not ok: fails.append(msg)
man = A.load_manifest(str(ROOT / "art-factory" / "characters.json")); cfg = man["config"]
job = json.load(open(ROOT / "tools/art-library/wangen-jobs.json"))["tom-idle"]
src = (ROOT / job["prompt_file"]).read_text(encoding="utf-8").strip()
tom = A.get_character(man, "tom")
p = A.build_prompt("battle_idle", tom, cfg)
exp = src.replace("pure magenta", cfg["bg_hex"] + " mid-grey")
check(p == exp, "Tom's idle prompt is not the approved text with only the backdrop changed")
check("magenta" not in p and "#808080 mid-grey" in p and "facing left" in p, "backdrop or facing words wrong")
check(cfg["style_lock"][:40] not in p and "Director notes" not in p, "style_lock or notes appended")
check(len(p.split()) == len(src.split()), "word count differs from the approved prompt beyond the backdrop words")
g = A.build_prompt("battle_idle", A.get_character(man, "grace"), cfg)
check(" her " in g and not re.search(r"\b(his|he|He|His)\b", g), "she/her swap failed")
check("Director notes: x" in A.build_prompt("battle_idle", tom, cfg, feedback="x"), "feedback not kept")
check(not hasattr(A, "IDLE_NEG"), "IDLE_NEG is still defined")
rs = (ROOT / "scripts/run_stage.py").read_text(encoding="utf-8")
check("IDLE_NEG" not in rs and "kling" not in rs.lower(), "run_stage still names IDLE_NEG or kling")
m = re.search(r"idle_args = (\{.*?\})  # lock-allow: idle", rs)
check(bool(m), "idle_args line missing")
if m:
    a = eval(m.group(1), {"img_url": "U", "prompt": "P"})
    want = dict(job["input"]); want.update({"prompt": "P", "start_image_url": "U", "end_image_url": "U"})
    want["audio"] = want.get("audio", False)
    check(a == want, "idle args differ from the job's: %s vs %s" % (a, want))
    check("negative_prompt" not in a, "a negative prompt is sent")
check(man["config"]["models"]["video_idle"] == job["endpoint"] == "alibaba/wan-3.0/image-to-video", "models.video_idle is not Wan 3.0")
r = subprocess.run([sys.executable, "scripts/verify_lock.py"], cwd=ROOT, capture_output=True, text=True)
check(r.returncode == 0, "verify_lock failed: " + r.stdout)
print("FAILS:", fails); sys.exit(1 if fails else 0)

#!/usr/bin/env python3
"""idlereplay1: prove that a wan-gen job sends the same request as an earlier run, field for field, before anything is paid.

  python3 -I tools/art-library/replay_check.py --log RUN.log --logged tom-idle --job tom-idle-r1replay [--dryrun DRY.log] [--frame-ref wangen:tom-idle-r1-frame.png]

RUN.log is the log of the earlier wan-gen run (gh run view <id> --log). From it the script takes the endpoint line ("[<logged>] job rev N on <endpoint>")
and the request line ("[<logged>] request: {...}"). It then builds the replay job's request with the same code the Action uses (wangen.build) and compares:
  1. the endpoint;
  2. every field of the request, by name, the logged value against the built value (the prompt character for character);
  3. each picture field: the size wangen logs ("<data uri, N KB>") and, with --frame-ref, the sha256 of the bytes against a file kept on a branch
     (wangen keeps the frame each run sent as <job>-r<rev>-frame.png on branch wangen).
With --dryrun DRY.log (the output of `wangen.py --bulk --card <card> --dry-run` or `--what <job> --dry-run`) the request the dry run printed is compared too.
Exit 0 when everything matches, 1 otherwise. Free: sends nothing."""
import os, sys, re, json, hashlib, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wangen
from falq import shown


def logged_request(text, job):
    """The request JSON and the endpoint of `job` in a wan-gen log (GitHub's prefix columns are ignored)."""
    req = end = None
    for line in text.splitlines():
        m = re.search(r'\[%s\] request: (\{.*\})\s*$' % re.escape(job), line)
        if m: req = json.loads(m.group(1))
        m = re.search(r'\[%s\] job rev (\d+) on (\S+),' % re.escape(job), line)
        if m: end = (int(m.group(1)), m.group(2))
    return req, end


def dry_request(text):
    for line in text.splitlines():
        m = re.search(r'request: (\{.*\})\s*$', line)
        if m: return json.loads(m.group(1))
    return None


def compare(a, b):
    """Rows (field, logged, built, same) over the union of both field lists, in the logged order first."""
    keys = list(a) + [k for k in b if k not in a]
    return [(k, a.get(k, '<missing>'), b.get(k, '<missing>'), k in a and k in b and a[k] == b[k]) for k in keys]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--log', required=True); ap.add_argument('--logged', required=True); ap.add_argument('--job', required=True)
    ap.add_argument('--dryrun', default=''); ap.add_argument('--frame-ref', default=''); ap.add_argument('--repo', default=os.path.abspath(os.path.join(HERE, '..', '..')))
    a = ap.parse_args()
    req, end = logged_request(open(a.log, encoding='utf-8', errors='replace').read(), a.logged)
    if not req: print('no request line for %s in %s' % (a.logged, a.log)); return 1
    jobs = wangen.load_jobs(a.repo); job = jobs[a.job]
    body, frame = wangen.build(job, a.repo)
    built = shown(body)
    good = True
    print('field                     same  logged (run)  /  built (job %s)' % a.job)
    ok = bool(end) and end[1] == job['endpoint']
    good &= ok; print('%-25s %-5s %s  /  %s' % ('endpoint', 'yes' if ok else 'NO', end and end[1], job['endpoint']))
    for k, x, y, same in compare(req, built):
        good &= same
        sx, sy = json.dumps(x), json.dumps(y)
        print('%-25s %-5s %s  /  %s' % (k, 'yes' if same else 'NO', sx if len(sx) < 70 else sx[:40] + '...(%d chars)' % len(x), sy if len(sy) < 70 else sy[:40] + '...(%d chars)' % len(y)))
    if frame is not None:
        h = hashlib.sha256(frame).hexdigest()
        print('frame bytes sent           %d bytes, sha256 %s' % (len(frame), h))
        for k in job.get('frame_fields') or ['start_image_url']:
            if body[k] != body[(job.get('frame_fields') or ['start_image_url'])[0]]: good = False; print('%s is not the same picture as the first frame field' % k)
        if a.frame_ref:
            ref, path = a.frame_ref.split(':', 1)
            kept = subprocess.run(['git', '-C', a.repo, 'show', '%s:%s' % (ref, path)], stdout=subprocess.PIPE, check=True).stdout
            kh = hashlib.sha256(kept).hexdigest(); same = kept == frame; good &= same
            print('%-25s %-5s %s (%s, %d bytes)  /  %s' % ('frame = kept frame', 'yes' if same else 'NO', kh, a.frame_ref, len(kept), h))
    if a.dryrun:
        d = dry_request(open(a.dryrun, encoding='utf-8', errors='replace').read())
        same = d == req; good &= same
        print('%-25s %-5s the request the dry run printed equals the logged request' % ('dry run request', 'yes' if same else 'NO'))
        if not same and d:
            for k, x, y, s in compare(req, d):
                if not s: print('   differs: %s  %r  /  %r' % (k, x, y))
    print('MATCH' if good else 'DIFFERENT')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())

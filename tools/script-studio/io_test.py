"""Import / Export of Script Studio: an old project JSON file loads with every line, the script exports (Workshop, Markdown,
TSV, project JSON), the project file round trip, pasting a Workshop packet, and the API Settings overlay.
Run from the repo root: python3 -I tools/script-studio/io_test.py (needs playwright + chromium)."""
import http.server, threading, functools, os, sys, json, tempfile
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
KEY = 'aot_script_studio_state_v2'
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

def line(i, sp, tx, t='dialogue', mood='none'): return {'id': 'l%s' % i, 'type': t, 'speaker': sp, 'mood': mood, 'text': tx, 'locked': False, 'flags': [], 'customNote': ''}
def old_scene(i, sid, lines):
    # exactly what the older Script Studio saved: no pipeline, no ledger, a blueprint check and a qa record
    return {'id': 's%d' % i, 'sceneId': sid, 'title': 'Old scene %d' % i, 'mapId': 'town', 'location': 'The Square', 'comicPremise': 'A premise.',
            'requiredSpeakers': ['Deedee', 'Tom'], 'mandatoryBeats': ['Deedee hands Tom a muffin'], 'knowledgeGate': 'Nobody knows about the coin.', 'physicalSegue': 'Walk to the pond',
            'triggers': {'combatEncounter': '', 'textMessageBeat': '', 'closeupScreen': ''},
            'sliders': {'humorDensity': 7, 'banterSpeed': 8, 'groundedVsGoofy': 6, 'sentimentWarmth': 3, 'minLines': 2, 'maxLines': 4, 'directorNotes': ''},
            'lines': lines, 'history': [], 'turningPoint': False,
            'blueprintCheck': {'approved': True, 'at': 'x', 'triggers': [{'id': 't1', 'title': 'Muffin', 'location': 'Porch', 'who_is_present_and_why': 'Deedee', 'already_known_from_prior_scene': 'nothing yet', 'single_new_beat': 'Muffin', 'wayfinding_target': 'Pond', 'drafted': True}]},
            'qa': {'passed': True, 'score': None, 'mode': 'checker', 'retries': 0, 'notes': [], 'issues': [], 'at': 'x'}}
OLD = {'exportedAt': '2026-12-01T00:00:00Z', 'activeChapterId': 'ch1', 'activeSceneId': 's1',
       'vaultDocs': [{'id': 'canon-and-characters.md', 'name': 'canon-and-characters.md', 'core': True, 'content': '', 'uploadedContent': '', 'inject': True}],
       'settings': {'apiKey': '', 'genModelPreset': 'gemini-4-neon', 'auditModelPreset': 'gemini-4-carbon', 'bannedWords': ['amber', 'camera']},
       'auditReports': {'trajectory': {}, 'storyline': {}},
       'chapters': [{'id': 'ch%d' % n, 'number': n, 'label': 'Chapter %d' % n, 'title': 'Muffin to See Here' if n == 1 else 'Chapter %d' % n, 'purpose': 'Tom comes home.' if n == 1 else '', 'disabledBannedWords': [],
                     'scenes': [old_scene(1, 'ch1_s1', [line(1, 'Deedee', 'My favorite son! You must be starving!', mood='loving'), line(2, 'Tom', "I ate on the plane, Mom."), line(3, 'Deedee', "That wasn't food. Sit.")]),
                                old_scene(2, 'ch1_s2', [line(4, 'Tom', "It's a dragonfly in a cube."), line(5, 'Grace', "It's a marble with a bug in it.")])] if n == 1 else []} for n in range(1, 22)]}

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.getItem('__s')){localStorage.setItem('%s', JSON.stringify({settings:{apiKey:'my-key'}}));sessionStorage.setItem('__s','1')}" % KEY)
    pg.goto(URL); pg.wait_for_timeout(1200)
    T = pg.get_by_test_id
    T('nav-io').click(); pg.wait_for_timeout(200)
    check(T('io-view').count() == 1 and T('stage-break').count() == 0, 'Import / Export opens as a full view')

    # an old project file
    tmp = os.path.join(tempfile.mkdtemp(), 'old-project.json'); json.dump(OLD, open(tmp, 'w'))
    T('project-import-input').set_input_files(tmp); pg.wait_for_timeout(600)
    st = json.loads(pg.evaluate("localStorage.getItem('%s')" % KEY)); ch = st['chapters'][0]
    check('5 lines kept' in T('toast').inner_text(), 'importing an old project file reports the lines kept: %s' % T('toast').inner_text())
    check([len(s['lines']) for s in ch['scenes']] == [3, 2] and ch['scenes'][0]['lines'][2]['text'] == "That wasn't food. Sit.", 'every old scene and line is there')
    check(len(ch['pipeline']['beats']) == 2 and ch['scenes'][0]['beatId'] == ch['pipeline']['beats'][0]['id'] and ch['pipeline']['beats'][0].get('bullets') == ['Deedee hands Tom a muffin'] and ch['pipeline']['beats'][0].get('header') and 'text' not in ch['pipeline']['beats'][0], 'each old scene became one beat card and one scene row')
    check(ch['scenes'][0]['ledger']['wayfinding'] == 'Walk to the pond' and [w['name'] for w in ch['scenes'][0]['ledger']['who']] == ['Deedee', 'Tom'], 'old speakers and segue fill the row')
    check(st['settings']['apiKey'] == 'my-key' and st['settings']['bannedWords'] == ['amber', 'camera', 'little brother', 'homeroom', 'Robert', 'McKinsey', 'monsters', 'monster'], 'the browser keeps its API key; the file\'s settings load, and an older word list gets the new global banned words once')
    check(sum(1 for d in st['vaultDocs'] if d['content'].strip()) == 9, 'the file had an empty Reference Library: the 9 hosted docs fill it at once')

    # script exports
    T('nav-io').click(); T('nav-io').click(); pg.wait_for_timeout(200)
    pre = lambda: T('export-preview').inner_text()
    check(pre().startswith('W ch1_s1 3\nL1: Deedee (loving): My favorite son! You must be starving!') and 'W ch1_s2 2' in pre(), 'Workshop export (the game script format)')
    T('export-markdown').click(); pg.wait_for_timeout(100)
    check('# Chapter 1: Muffin to See Here' in pre() and '**L2. Tom**: I ate on the plane, Mom.' in pre(), 'Markdown export')
    T('export-tsv').click(); pg.wait_for_timeout(100)
    rows = pre().split('\n')
    check(rows[0].split('\t') == ['scene_id', 'map', 'line', 'type', 'speaker', 'mood', 'text', 'chars'] and rows[1].split('\t')[:6] == ['ch1_s1', 'town', '1', 'dialogue', 'Deedee', 'loving'] and len(rows) == 6, 'TSV export: one row per line')
    with pg.expect_download() as dl: pg.get_by_role('button', name='Download').click()
    check(dl.value.suggested_filename == 'ch1-tsv.tsv' and open(dl.value.path()).read().count('\n') == 5, 'TSV downloads as a file')
    T('export-json').click(); pg.wait_for_timeout(100)
    check('"apiKey": ""' in pre() and '"pipeline"' in pre(), 'project JSON preview leaves the API key out')

    # project file round trip
    with pg.expect_download() as dl: T('export-project').click()
    out = json.load(open(dl.value.path()))
    check(out['settings']['apiKey'] == '' and out['chapters'][0]['pipeline']['v'] == 1 and len(out['chapters'][0]['scenes'][0]['lines']) == 3, 'Export Project JSON writes the whole project without the key')
    pg.evaluate("localStorage.removeItem('%s')" % KEY); pg.reload(); pg.wait_for_timeout(1000)
    T('nav-io').click(); T('project-import-input').set_input_files(dl.value.path()); pg.wait_for_timeout(600)
    st2 = json.loads(pg.evaluate("localStorage.getItem('%s')" % KEY))
    check(st2['chapters'][0]['pipeline']['beats'] == ch['pipeline']['beats'] and st2['chapters'][0]['scenes'][0]['draftSig'] == ch['scenes'][0]['draftSig'], 'a current project file imports unchanged')

    # paste a Workshop packet
    T('paste-script').click(); pg.wait_for_timeout(150)
    pg.locator('textarea').last.fill("W ch1_pasted 2\nL1: BOPPY (unimpressed): That's a small one. Mine was double.\nL2: TOM: Of course it was.")
    pg.get_by_role('button', name='Import Lines').click(); pg.wait_for_timeout(400)
    st3 = json.loads(pg.evaluate("localStorage.getItem('%s')" % KEY)); c3 = st3['chapters'][0]
    check(len(c3['scenes']) == 3 and c3['scenes'][2]['sceneId'] == 'ch1_pasted' and len(c3['scenes'][2]['lines']) == 2 and len(c3['pipeline']['beats']) == 3, 'a pasted Workshop packet becomes a new scene with its own beat card')
    check(T('stage-draft').count() == 1 and T('line-card').count() == 2 and 'Mine was double' in T('line-text').first.input_value(), 'the pasted lines open in Stage 4 for manual editing')

    # API settings overlay
    T('nav-settings').click(); pg.wait_for_timeout(200)
    check(pg.get_by_text('API Settings', exact=True).count() >= 1 and pg.locator('input[placeholder="AIzaSy..."]').count() == 1 and T('dials').count() == 1, 'API Settings opens as an overlay with the key, the model selectors and the comedy dials')
    check(T('stage-draft').count() == 1, 'the overlay does not replace the workspace')
    check(not errs, 'no page errors %s' % errs)
    b.close()
srv.shutdown()
print('FAILED %d' % len(fails) if fails else 'ALL PASS'); sys.exit(1 if fails else 0)

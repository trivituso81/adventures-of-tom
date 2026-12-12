# tools/movebench/schema.py (movebench3): the shape of a move spec file, data/moves/<slug>.json (claude/movebench-plan.md section b).
# validate(doc, ctx) returns (errors, warnings). An error is a file the game or the page must not read; a warning names something a spec mentions that does not exist yet
# (a clip not baked, an effect the library drops), which the engine skips while it plays the rest.
# ctx() builds the lists a file is checked against: the 37 library effects and their params, the sounds of engine/audio.js, the baked clips, the animations of the Guide.
import json, os, re
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB=os.path.join(ROOT,'data','stage2','vfx-library-v11.json')
EXTRA_FX=['vfx_red_stud_led_ping']
MOTIONS=['strike','cast','throw','give']
STAGE_DO=['bodyclip','fly','hover','drop','cross','rain','surround','place','pop','words','foe','shake','flash','dim','glow','sfx','freeze','pause','cutin','say','status','guest','spot','sprinkles','music','cam','stepout','hop','wash','launch','shadow','scoop','conehat','detonate','heart','hug','whoopee','ribbon','rings','poof','roll','punch','impact','beat','slow','takeover','paint','sway','ghost','fx']   # whoopee1: whoopee (Mega Whoopee-Cushion Trap's beats, engine/b3-whoopee.js: cutin, launch, callout, sit, blast, exit);   # lambyhug1: hug (Lamby Group Hug's beats, engine/b3-hug.js: cutin, widen, care, lambs, callout, brace, smash, exit); sundaestack1: the drawn show of Ice Cream Fling (engine/b3-sundae.js): cam (a zoom about the mover, a tug), streak, shadow, scoop (a drawn scoop that stacks on its monster), conehat, detonate; candystageb: spot (a spotlight on the mover), sprinkles (a rain of them over the whole screen), music (a Music Library track plays as a jingle); candystagea: status (the move shows its held status beat now) and guest (another person stands beside the mover and plays her own videos); movefile1; nerdstoss1: say (the mover speaks one of their lines): freeze (a hold on one hit) and cutin (the close-up banner)
ON_WORDS=['auto','target','each_target','self','each_ally','field','most_hurt','family']
APPROACH=['auto','stay','run']
SECTIONS=['start','body','timing','stage','effects','answer','note','assembly']
WHO_PARAMS={'chainTargets','dualFlavor','targetIds','targetId','allyIds','targetAllyIds','targetAllyId','startPos','endPos','targetEnemyId','rewindAllyId','offenderEnemyId'}
# the ranges of plan section b.2 for a stage step's numbers
STEP_RANGE={'dur':(0.03,6),
  'hold':(0.1,8),'ms':(20,500),'in':(0.05,4),'out':(0.05,4),'arc':(0,200),'amp':(0,16),'amount':(0,0.95),'size':(1,4),'px':(0,200),'n':(1,120)}
LASTING_DO=['place','hover','surround','glow']
EM_DASH=chr(0x2014)
# animpace1: the stage steps the game draws in code instead of from a painted sheet (rule E12)
def CODE_DRAWN(s): return s.get('do') in ('rings','poof','ribbon','heart') or (s.get('do')=='words' and s.get('style') not in ('story','pill'))

def split_top(s):
    out=[];cur='';d=0;q=False
    for ch in s:
        if ch=='"': q=not q
        if not q:
            if ch in '[{': d+=1
            if ch in ']}': d-=1
            if ch==',' and d==0: out.append(cur); cur=''; continue
        cur+=ch
    if cur.strip(): out.append(cur)
    return [x.strip() for x in out]
def parse_params(txt):
    """The library's params line -> {name: {'kind':..., ...}} with kinds range, choice, bool, number, color, list, text, who, sprite, effect."""
    t=txt.strip()
    if t.startswith('{'): t=t[1:]
    if t.endswith('}'): t=t[:-1]
    out={}
    for item in split_top(t):
        if ':' not in item:
            out[item]={'kind':'who' if item in WHO_PARAMS else 'sprite' if item=='spriteId' else 'effect' if item in ('impactVfxId','onCatchVfxId') else 'number'}; continue
        n,v=[x.strip() for x in item.split(':',1)]
        if n in WHO_PARAMS: out[n]={'kind':'who'}
        elif n=='spriteId': out[n]={'kind':'sprite'}
        elif n in ('impactVfxId','onCatchVfxId'): out[n]={'kind':'effect'}
        elif re.match(r'^-?\d+(\.\d+)?\.\.-?\d+(\.\d+)?$',v):
            a,b=v.split('..'); out[n]={'kind':'range','lo':float(a),'hi':float(b)}
        elif v.startswith('"') and '|' in v: out[n]={'kind':'choice','choices':[x.strip().strip('"') for x in v.split('|')]}
        elif v in ('bool','true','false'): out[n]={'kind':'bool','default':{'true':True,'false':False}.get(v)}
        elif v.startswith('['): out[n]={'kind':'list'}
        elif v.startswith('"#'): out[n]={'kind':'color','default':v.strip('"')}
        elif v.startswith('"'): out[n]={'kind':'text','default':v.strip('"')}
        else:
            try: out[n]={'kind':'number','default':float(v)}
            except ValueError: out[n]={'kind':'text'}
    return out
def sound_names():
    s=open(os.path.join(ROOT,'engine','audio.js'),encoding='utf8').read()
    i=s.index('const sfx={'); j=s.index('\n};',i)
    return sorted(set(re.findall(r'^  ([A-Za-z0-9_]+)\(',s[i:j],re.M)))
def ctx():
    lib=json.load(open(LIB,encoding='utf8'))
    fx={a['id']:parse_params(a['params']) for a in lib['assets']}
    for e in EXTRA_FX: fx[e]={}
    clips=sorted(f[:-3].replace('-','_') for f in os.listdir(os.path.join(ROOT,'data','clips')) if f.endswith('.js'))
    return {'fx':fx,'sounds':set(sound_names()),'clips':set(clips)}
def isnum(x): return isinstance(x,(int,float)) and not isinstance(x,bool)
def isint(x): return isinstance(x,int) and not isinstance(x,bool)
def _rng(v,lo,hi,path,E):
    if not isnum(v) or v<lo or v>hi: E.append('%s: %r is not a number from %s to %s'%(path,v,lo,hi))
def at_ok(a):
    if isnum(a): return a>=0
    if isinstance(a,str): return bool(a)
    if isinstance(a,dict): return any(k in a for k in ('pic','mark','step','sec','f','hit'))
    return False
def check_effects(lst,path,C,E,W):
    if not isinstance(lst,list): E.append(path+': must be a list'); return
    for i,e in enumerate(lst):
        p='%s[%d]'%(path,i)
        if not isinstance(e,dict): E.append(p+': must be an object'); continue
        for k in e:
            if k not in ('fx','at','on','params','sfx','off'): E.append('%s: unknown field %s'%(p,k))
        fx=e.get('fx')
        if fx not in C['fx']: E.append('%s: effect %r is not in the library'%(p,fx)); continue
        a=e.get('at','contact')
        if a!='contact':
            if not isinstance(a,dict) or sum(k in a for k in ('plus','mark','sec'))!=1: E.append(p+'.at: contact, {plus}, {mark} or {sec}')
            elif 'plus' in a: _rng(a['plus'],-2,6,p+'.at.plus',E)
            elif 'sec' in a: _rng(a['sec'],0,12,p+'.at.sec',E)
        if e.get('on','auto') not in ON_WORDS: E.append('%s.on: %r is not one of %s'%(p,e.get('on'),ON_WORDS))
        if e.get('sfx') is not None and e['sfx'] not in C['sounds']: E.append('%s.sfx: no sound named %r in engine/audio.js'%(p,e['sfx']))
        if 'off' in e and e['off'] is not True: E.append(p+'.off: true or absent')
        pr=e.get('params')
        if pr is not None:
            if not isinstance(pr,dict): E.append(p+'.params: must be an object'); continue
            spec=C['fx'][fx]
            for n,v in pr.items():
                d=spec.get(n)
                if d is None: E.append('%s.params.%s: effect %s has no such setting'%(p,n,fx)); continue
                k=d['kind']
                if k=='range':
                    if not isnum(v) or v<d['lo'] or v>d['hi']: E.append('%s.params.%s: %r is not from %s to %s'%(p,n,v,d['lo'],d['hi']))
                elif k=='choice':
                    if v not in d['choices']: E.append('%s.params.%s: %r is not one of %s'%(p,n,v,d['choices']))
                elif k=='bool':
                    if not isinstance(v,bool): E.append('%s.params.%s: must be true or false'%(p,n))
                elif k=='number':
                    if not isnum(v): E.append('%s.params.%s: must be a number'%(p,n))
                elif k=='color':
                    if not (isinstance(v,str) and re.match(r'^#[0-9a-fA-F]{6}$',v)): E.append('%s.params.%s: must be a colour like #d97706'%(p,n))
                elif k=='text':
                    if not isinstance(v,str): E.append('%s.params.%s: must be text'%(p,n))
def check_stage(st,path,C,E,W):
    if not isinstance(st,dict): E.append(path+': must be an object'); return
    for k in st:
        if k not in ('steps','lasting','setpiece','objects','anchors','guests'): E.append('%s: unknown field %s'%(path,k))
    an=st.get('anchors')   # nerdstoss1: named points on the body, [rows left of the middle, rows above the feet], that a step can name in `on` or `from` like `hand`
    if an is not None and not(isinstance(an,dict) and len(an)<=8 and all(isinstance(k,str) and re.match(r'^[a-z][a-z_]*$',k) and isinstance(v,list) and len(v)==2 and all(isnum(x) and -200<=x<=200 for x in v) for k,v in an.items())): E.append(path+".anchors: up to 8 names, each [rows left of the middle, rows above the feet], -20 to 200 (polishloop2: a set piece such as a wall of bags stands up to 200 rows away)")
    gs=st.get('guests')   # candystagea: a guest of the move (Ms. Cathy): where she stands beside the mover, how big her baked clips are, where her hand is, and the sparkle she comes and goes in
    if gs is not None:
        if not(isinstance(gs,dict) and len(gs)<=2): E.append(path+'.guests: up to 2 guests')
        else:
            for gid,g in gs.items():
                q='%s.guests.%s'%(path,gid)
                if not(isinstance(g,dict) and re.match(r'^[a-z][a-z_]*$',gid)): E.append(q+': must be an object named in lowercase letters'); continue
                for k in g:
                    if k not in ('name','dx','dy','rows','hand','sparkle','sparkle_scale','sparkle_blend','sparkle_dur','sparkle_grow','under','tint'): E.append('%s: unknown field %s'%(q,k))
                if not isinstance(g.get('name'),str) or not g['name']: E.append(q+'.name: needs words')
                for k,(lo,hi) in {'dx':(-300,300),'dy':(-40,40),'rows':(20,200),'sparkle_scale':(0.5,8),'sparkle_dur':(0.2,2),'under':(0,1)}.items():
                    if k in g: _rng(g[k],lo,hi,q+'.'+k,E) if isnum(g[k]) else E.append(q+'.'+k+': a number')
                if 'hand' in g and not(isinstance(g['hand'],list) and len(g['hand'])==2 and all(isnum(x) and -60<=x<=160 for x in g['hand'])): E.append(q+'.hand: [rows right of her middle, rows above her feet]')
                if 'sparkle_blend' in g and g['sparkle_blend'] not in ('add','normal'): E.append(q+'.sparkle_blend: add or normal')
                if 'sparkle_grow' in g and g['sparkle_grow'] is not True: E.append(q+'.sparkle_grow: true')
                if 'tint' in g and not(isinstance(g['tint'],str) and re.match(r'^#[0-9a-fA-F]{6}$',g['tint'])): E.append(q+'.tint: a colour like #ffe9a8')
    objs=st.get('objects') or {}
    if not isinstance(objs,dict): E.append(path+'.objects: must be an object'); objs={}
    refs=[]
    def steps(lst,p):
        if not isinstance(lst,list): E.append(p+': must be a list'); return
        ids=set(s.get('id') for s in lst if isinstance(s,dict) and s.get('id'))
        for i,s in enumerate(lst):
            q='%s[%d]'%(p,i)
            if not isinstance(s,dict): E.append(q+': must be an object'); continue
            if s.get('do') not in STAGE_DO: E.append('%s.do: %r is not one of the stage actions'%(q,s.get('do')))
            # animpace1 (eye rule E12, Tom's override O3 of 2026-12-11): effects are painted sheets (data/vfx-paint.js), words are storybook lettering. A ring, puff, ribbon, heart or pixel word drawn in code is flagged;
            # the one exception is a Gamer Geek retro step marked retro: true (Konami Code glyphs, CHEAT ACCEPTED, +30 LIVES, Cartridge Blow PFFFFT).
            if 'retro' in s and s['retro'] is not True: E.append(q+'.retro: true or absent (a Gamer Geek pixel-word step that stays drawn in code)')
            if s.get('do')=='words' and s.get('style') not in ('story','pill') and s.get('retro') is not True: E.append('%s: pixel words are drawn in code (rule E12, Tom 2026-12-11): use style story, or mark a Gamer Geek retro step retro: true'%q)
            elif CODE_DRAWN(s) and s.get('do')!='words': W.append('%s: %s is an old step name; the game draws it with painted cells now (engine/b3-fxkit.js). In a new move use an `fx` preset or `paint`'%(q,s.get('do')))
            # animpace1b: the painted effects kit (engine/b3-fxkit.js): a preset by tier, or one primitive
            if s.get('do')=='fx':
                if ('preset' in s)==('prim' in s): E.append(q+': an fx step names a preset (T1-tap, T2-strike, T3-slam, T4-burst, T5-limit) or a prim (aura, trail, light, cam, shockwave, emitter, hitstop, burst), not both')
                if 'preset' in s and s['preset'] not in ('T1-tap','T2-strike','T3-slam','T4-burst','T5-limit'): E.append(q+'.preset: T1-tap, T2-strike, T3-slam, T4-burst or T5-limit')
                if 'prim' in s and s['prim'] not in ('aura','trail','light','cam','shockwave','emitter','hitstop','burst'): E.append(q+'.prim: aura, trail, light, cam, shockwave, emitter, hitstop or burst')
                if 'only' in s and not(isinstance(s['only'],list) and 1<=len(s['only'])<=6 and all(x in ('burst','hitstop','shockwave','emitter','light','cam') for x in s['only'])): E.append(q+'.only: the layers of the preset to play: burst, hitstop, shockwave, emitter, light, cam')
                if 'flavor' in s and s['flavor'] not in ('clobber','racket','sizzle','drench','razzle','detonation','support','shield','clobber-impact','racket-rings','sizzle-wave','drench-splash','razzle-arc','detonation-pops','heal-cleanse','shield-ward'): E.append(q+'.flavor: clobber, racket, sizzle, drench, razzle, detonation, support or shield (or the painted sheet\'s own name)')
                if 'scale' in s and not(isnum(s['scale']) and .3<=s['scale']<=2): E.append(q+'.scale: 0.3 to 2')
                if 'zoom' in s and not(isnum(s['zoom']) and 1.01<=s['zoom']<=1.5): E.append(q+'.zoom: 1.01 to 1.5')
                if 'frames' in s and not(isint(s['frames']) and 1<=s['frames']<=8): E.append(q+'.frames: 1 to 8 pictures of hit-stop')
                if 'n' in s and not(isint(s['n']) and 1<=s['n']<=40): E.append(q+'.n: 1 to 40')
                for kk in ('under','reveal','impact'):
                    if kk in s and not isinstance(s[kk],bool): E.append('%s.%s: true or false'%(q,kk))
            if 'sit' in s and not (s['sit'] is True and s.get('do') in ('fly','pop')): E.append(q+'.sit: true on a fly or pop step stands the picture on its end point by its foot (bait2)')
            if 'while_ghost' in s and not (s['while_ghost'] is True and s.get('do')=='pop'): E.append(q+'.while_ghost: true on a pop step keeps it up while the mover is see-through (bait2)')
            if 'under' in s and not (s['under'] is True and s.get('do') in ('fly','drop','cross','pop','glow')): E.append(q+'.under: true on a fly, drop, cross, pop or glow step draws the thing behind the people (polishloop7c, filfix1)')
            if s.get('do')=='glow' and 'alpha' in s and not (s.get('under') is True and isnum(s['alpha']) and .05<=s['alpha']<=.55): E.append(q+'.alpha: 0.05 to 0.55, on a glow step with under: true (filfix1)')
            if s.get('do')=='pop' and 'tboost' in s and not (s.get('scale')=='target' and isnum(s['tboost']) and 1<=s['tboost']<=3): E.append(q+'.tboost: 1 to 3, on a pop step with scale target (filfix1)')
            if 'at' in s and not at_ok(s['at']): E.append(q+'.at: seconds, a mark name, {pic}, {mark, plus} or {step, plus}')
            for k,(lo,hi) in STEP_RANGE.items():
                if k=='ms' and s.get('do') in ('hug','whoopee'): continue   # whoopee1: the ms of a hug or whoopee callout is how long the pill stays (checked below)
                if k=='px' and s.get('do')=='stepout': continue   # milertransfer1: a stepout's px is checked below (it may be negative)
                if s.get('do') in ('punch','takeover','paint') and k in ('hold','in','out','dur'): continue   # polishloop1: the polish kit's own ranges are checked below
                if k=='hold' and s.get('while_ghost') is True and s.get('do')=='pop': hi=60   # bait2: a pop that waits for the see-through to end may stay up to a minute
                if k in s and isnum(s[k]): _rng(s[k],lo,hi,q+'.'+k,E)
            if s.get('do') in ('hug','whoopee') and 'ms' in s and not(isnum(s['ms']) and 200<=s['ms']<=2000): E.append(q+'.ms: how long the callout stays, 200 to 2000 ms')
            if s.get('do')=='bodyclip' and not(isinstance(s.get('clip'),str) and s['clip']): E.append(q+'.clip: the id of a video of the move (tomanswers1: bodyclip puts the mover on it)')
            if 'unless_react' in s and not(s.get('do')=='bodyclip' and s['unless_react'] is True): E.append(q+'.unless_react: true, on a bodyclip step')
            if 'as' in s and not(s.get('do')=='roll' and s['as']=='carrier'): E.append(q+'.as: carrier, on a roll step (tomanswers1)')
            if 'for_hit' in s and not(isint(s['for_hit']) and 1<=s['for_hit']<=12): E.append(q+'.for_hit: a whole number from 1 to 12 (the hit this step is aimed at)')
            # nerdstoss1: a step may be drawn in a colour (tint), at a share of its object's size (scale), and run only on a monster that has, or has not, one of some statuses
            if 'tint' in s and not(isinstance(s['tint'],str) and re.match(r'^#[0-9a-fA-F]{6}$',s['tint'])): E.append(q+'.tint: a colour like #9b5de5')
            if 'fade' in s and not(s.get('do')=='pop' and isnum(s['fade']) and .05<=s['fade']<=1): E.append(q+'.fade: seconds (0.05 to 1) a pop picture takes to fade out at the end of its stay (gracekf2e)')
            if 'squish' in s and not(s['squish'] is True and s.get('do')=='pop'): E.append(q+'.squish: true on a pop step squashes the picture flat on its foot, springs it tall and settles (nspfix1)')
            if 'squishAt' in s and not(s.get('do')=='pop' and isinstance(s['squishAt'],list) and 1<=len(s['squishAt'])<=8 and all(isnum(x) and 0<=x<=10 for x in s['squishAt'])): E.append(q+'.squishAt: a list of 1 to 8 moments (seconds after the picture appears) at which a pop picture squashes a little on its foot (filbig1)')
            if 'scale' in s and not((s['scale']=='target' and s.get('do')=='pop') or (isnum(s['scale']) and 0.1<=s['scale']<=4)): E.append(q+'.scale: a number from 0.1 to 4 (the share of the object size)')
            for kk in ('if_target_has','unless_target_has'):
                if kk in s and not(isinstance(s[kk],list) and s[kk] and all(isinstance(x,str) and x for x in s[kk])): E.append('%s.%s: a list of status ids'%(q,kk))
            # sundaestack1
            if s.get('do')=='scoop' and s.get('flavor') not in ('vanilla','strawberry','chocolate','mint','birthday'): E.append(q+'.flavor: vanilla, strawberry, chocolate, mint or birthday')
            if 'shout' in s and not(s.get('do') in ('scoop','detonate') and isinstance(s['shout'],str) and 0<len(s['shout'])<=18): E.append(q+'.shout: the words of a scoop or of the burst, up to 18 letters')
            if s.get('do')=='cam':
                if 'zoom' in s and not(isnum(s['zoom']) and 1<=s['zoom']<=1.5): E.append(q+'.zoom: 1 (the full field) to 1.5')
                if 'tug' in s and not(isnum(s['tug']) and 0<s['tug']<=48): E.append(q+'.tug: up to 48 pixels')
                if 'on' in s and s['on'] not in ('self','targets'): E.append(q+'.on: self or targets')
                if 'zoom' not in s and 'tug' not in s: E.append(q+': a cam step has a zoom, a tug or both')
            # polishloop1: the polish kit (engine/b3-stage.js, b3xDo; claude/studio/polish-loop.md section 6)
            if s.get('do')=='punch':
                if not(isnum(s.get('zoom')) and 1.02<=s['zoom']<=1.6): E.append(q+'.zoom: 1.02 to 1.6 (how far the camera punches in)')
                if 'on' in s and not(isinstance(s['on'],str) and s['on']): E.append(q+'.on: self, target, targets or an anchor name')
                for kk,lo,hi in (('in',.05,.5),('hold',0,1.5),('out',.05,1.5)):
                    if kk in s and not(isnum(s[kk]) and lo<=s[kk]<=hi): E.append('%s.%s: %s to %s seconds, on a punch'%(q,kk,lo,hi))
            if s.get('do')=='impact':
                if 'frames' in s and not(isint(s['frames']) and 1<=s['frames']<=4): E.append(q+'.frames: 1 to 4 pictures (24 a second)')
                if 'style' in s and s['style'] not in ('invert','white','black'): E.append(q+'.style: invert, white or black')
                if 'color' in s and not(isinstance(s['color'],str) and re.match(r'^#[0-9a-fA-F]{6}$',s['color'])): E.append(q+'.color: a colour like #ffffff')
            if s.get('do')=='beat' and not(isnum(s.get('sec')) and .04<=s['sec']<=1.2): E.append(q+'.sec: 0.04 to 1.2 real seconds (everything on screen holds still)')
            if s.get('do')=='slow' and not(isnum(s.get('rate')) and .1<=s['rate']<=.9 and isnum(s.get('sec')) and .1<=s['sec']<=1.5): E.append(q+': slow motion names rate (0.1 to 0.9) and sec (0.1 to 1.5 real seconds)')
            if s.get('do')=='takeover':
                if s.get('end') is True:
                    if 'out' in s and not(isnum(s['out']) and .05<=s['out']<=1): E.append(q+'.out: 0.05 to 1 second')
                else:
                    if 'end' in s: E.append(q+'.end: true, on the step that ends a takeover')
                    if 'bars' in s and not(isnum(s['bars']) and 0<=s['bars']<=.2): E.append(q+'.bars: 0 to 0.2 (each bar as a share of the field height)')
                    if 'in' in s and not(isnum(s['in']) and .05<=s['in']<=1): E.append(q+'.in: 0.05 to 1 second')
                    if 'sting' in s and not(isinstance(s['sting'],str) and re.match(r'^[a-z0-9_]{2,40}$',s['sting'])): E.append(q+'.sting: a Music Library track id')
            if s.get('do')=='paint':
                if not(isinstance(s.get('fx'),str) and re.match(r'^[a-z0-9-]{2,40}$',s['fx'])): E.append(q+'.fx: the id of a painted battle effect (data/vfx-paint.js), for example clobber-impact')
                if 'h' in s and not(isnum(s['h']) and .2<=s['h']<=6): E.append(q+'.h: 0.2 to 6 (its size as a share of the mover\'s standing height)')
                if 'dur' in s and not(isnum(s['dur']) and .1<=s['dur']<=4): E.append(q+'.dur: 0.1 to 4 seconds')
                if 'rot' in s and not(isnum(s['rot']) and -360<=s['rot']<=360): E.append(q+'.rot: degrees, -360 to 360')
                for kk in ('dx','dy'):
                    if kk in s and not(isnum(s[kk]) and -300<=s[kk]<=300): E.append('%s.%s: pixels off the point (-300 to 300)'%(q,kk))
                for kk in ('back','flip'):
                    if kk in s and not isinstance(s[kk],bool): E.append('%s.%s: true or false'%(q,kk))
            if 'curve' in s and not(s.get('do')=='shake' and s['curve'] in ('jolt','rumble','even')): E.append(q+'.curve: jolt, rumble or even, on a shake')
            if 'freq' in s and not(s.get('do')=='shake' and isnum(s['freq']) and 4<=s['freq']<=40): E.append(q+'.freq: 4 to 40 shakes a second, on a shake')
            if 'style' in s and s.get('do')=='words' and s['style'] not in ('story','pill'): E.append(q+'.style: story (storybook lettering) or pill (the status pill over a head, polishloop3a), on a words step')
            if 'hard' in s and not(s.get('do')=='ghost' and isinstance(s['hard'],bool)): E.append(q+'.hard: true or false, on a ghost step (bas2kf4: the see-through ends at dur even while the hiding status is on)')
            if s.get('do')=='ghost' and not((s.get('a') is None or (isnum(s['a']) and .1<=s['a']<=.9)) and (s.get('in') is None or (isnum(s['in']) and .05<=s['in']<=2)) and (s.get('dur') is None or (isnum(s['dur']) and .1<=s['dur']<=30))): E.append(q+': a ghost step takes a (0.1 to 0.9, how solid), in (0.05 to 2 s) and dur (0.1 to 30 s)')
            if s.get('do')=='sway':   # kfttsx4: a transform of the mover about his feet: bob (amp percent, hz) or pitch (deg toward the monsters)
                if s.get('kind') not in ('bob','pitch'): E.append(q+'.kind: bob or pitch')
                if 'hz' in s and not(isnum(s['hz']) and .2<=s['hz']<=3): E.append(q+'.hz: 0.2 to 3 times a second')
                if 'deg' in s and not(isnum(s['deg']) and 0<=s['deg']<=8): E.append(q+'.deg: 0 to 8 degrees')
            if s.get('do')=='hop' and not(s.get('on') in ('carrier','self','target') and isnum(s.get('px')) and 4<=s['px']<=24 and (s.get('dur') is None or (isnum(s['dur']) and .1<=s['dur']<=1))): E.append(q+': a hop names who (carrier, self or target), px (4 to 24) and dur (0.1 to 1 second)')
            if s.get('do')=='stepout' and not(isnum(s.get('px')) and -320<=s['px']<=200): E.append(q+'.px: -320 to 200 pixels out of the line (a negative px backs away, milertransfer1)')   # lambyhug3: a Capstone steps its mover well out (150), 60 was the old top
            if 'py' in s and not(s.get('do')=='stepout' and isnum(s['py']) and -60<=s['py']<=60): E.append(q+'.py: -60 to 60 pixels up (minus) or down (plus) the field, on a stepout step (polishloop6f)')
            if 'clear' in s and not(s.get('do')=='stepout' and isnum(s['clear']) and 0<s['clear']<=300): E.append(q+'.clear: up to 300 pixels, on a stepout step (the least space kept between the mover and each family member)')
            if s.get('do')=='wash' and 'rgb' in s and not(isinstance(s['rgb'],str) and re.match(r'^\d{1,3},\d{1,3},\d{1,3}$',s['rgb'])): E.append(q+'.rgb: the wash colour as r,g,b')
            if 'big' in s and not(s.get('do')=='shadow' and s['big'] is True): E.append(q+'.big: true, on a shadow step')
            if s.get('do')=='foe' and any(k in s for k in ('sy','sx','dy')) and not(s.get('react')=='squash' and isnum(s.get('sy')) and .4<=s['sy']<=1 and isnum(s.get('sx',1)) and 1<=s.get('sx',1)<=1.6 and isnum(s.get('dy',0)) and 0<=s.get('dy',0)<=24): E.append(q+': a squash names sy (0.4 to 1), sx (1 to 1.6) and dy (0 to 24 pixels)')
            if 'axis' in s and not(s.get('do')=='shake' and s['axis'] in ('x','y')): E.append(q+'.axis: x or y, on a shake')
            if 'story' in s and not(s.get('do')=='cutin' and s['story'] is True): E.append(q+'.story: true, on a cut-in (storybook lettering, the bust inside the band)')
            if 'grow' in s:   # cozyrosie3: on a fly or pop step grow is [from, to], the share of the picture's size at the start and at the end
                if s.get('do') in ('fly','pop'):
                    if not(isinstance(s['grow'],list) and len(s['grow'])==2 and all(isnum(x) and .05<=x<=12 for x in s['grow'])): E.append(q+'.grow: [from, to], each from 0.05 to 12, on a fly or pop step')
                elif not(s.get('do')=='shadow' and isnum(s['grow']) and .05<=s['grow']<=2): E.append(q+'.grow: seconds, on a shadow step')
            if 'turns' in s and not(s.get('do')=='fly' and isnum(s['turns']) and 1<=s['turns']<=12): E.append(q+'.turns: 1 to 12 half turns, on a fly step (a card flipping on its way, bbu1)')
            for kk in ('dx','dy','fdx','fdy'):
                if kk in s and s.get('do') in ('fly','pop') and not(isnum(s[kk]) and -300<=s[kk]<=300): E.append('%s.%s: pixels off the point, on a fly or pop step (-300 to 300)'%(q,kk))
            if 'solo' in s and not(s.get('do')=='dim' and s['solo'] is True): E.append(q+'.solo: true, on a dim step (the dim covers the other family members)')
            if 'rgb' in s and s.get('do')!='wash' and not(s.get('do')=='spot' and isinstance(s['rgb'],str) and re.match(r'^\d{1,3},\d{1,3},\d{1,3}$',s['rgb'])): E.append(q+'.rgb: the spotlight colour as r,g,b')
            if s.get('do')=='cutin' and not s.get('asset'): E.append(q+'.asset: a cut-in needs the object that is its close-up picture')
            if s.get('do')=='music' and not(s.get('stop') is True or (isinstance(s.get('track'),str) and re.match(r'^[a-z0-9_]+$',s['track']))): E.append(q+'.track: a music step names a Music Library track id, or has stop: true')
            if s.get('do')=='say' and not(isinstance(s.get('kind'),str) and s['kind']): E.append(q+'.kind: a say step names the line kind (a key of the mover in data/lines.js)')
            if 'all' in s and not(s.get('do')=='status' and s['all'] is True): E.append(q+'.all: true, on a status step (it also shows the shields, heals and cleanses of the move)')
            if 'pull' in s and not(s.get('do')=='status' and s['pull'] is True): E.append(q+'.pull: true, on a status step (it shows the turn-bar jump of the move at this step and the other status beats at no step)')
            if 'strip' in s and not(s.get('do')=='status' and s['strip'] is True): E.append(q+'.strip: true, on a status step (it also holds back the strip beat, the monster losing a shield or buff, until this step)')
            if 'who' in s and not(s.get('do') in ('hug','whoopee') and s.get('beat')=='cutin' and isinstance(s['who'],str)) and not(s.get('do')=='say' and isinstance(s['who'],str) and re.match(r'^[a-z][a-z_]*$',s['who'])): E.append(q+'.who: only a say step has it, the id of another speaker of data/lines.js')
            if 'if_carrier' in s and s['if_carrier'] is not True: E.append(q+'.if_carrier: true (the step runs only when a family member got the buff)')
            if s.get('do')=='guest':   # candystagea
                if s.get('op') not in ('arrive','play','sparkle','leave'): E.append(q+'.op: arrive, play, sparkle or leave')
                if not(isinstance(gs,dict) and s.get('guest') in gs): E.append(q+'.guest: the id of a guest in stage.guests')
                if s.get('op')=='play' and not(isinstance(s.get('clip'),str) and s['clip']): E.append(q+'.clip: a play step names her clip')
                if 'face' in s and not(isinstance(s['face'],str) and re.match(r'^[a-z][a-z_]*$',s['face'])): E.append(q+'.face: an anchor name')
                if 'speed' in s: _rng(s['speed'],0.25,4,q+'.speed',E) if isnum(s['speed']) else E.append(q+'.speed: a number')
                if 'cut' in s and not isinstance(s['cut'],dict): E.append(q+'.cut: a cut like a part has')
            if s.get('do')=='roll':   # zoneone1
                kk=s.get('keys'); rs=s.get('rest')
                if not(isinstance(kk,list) and 2<=len(kk)<=24 and all(isinstance(x,dict) and isnum(x.get('t')) and set(x)<={'t','x','y','rot','a','ease','sx','sy','cw','ms','xo','yo'} for x in kk) and all(kk[i]['t']<kk[i+1]['t'] for i in range(len(kk)-1))): E.append(q+'.keys: 2 to 24 moments {t, x, y, rot, a, ease} with t rising (seconds after this step)')
                elif not all((x.get('ease') in (None,'out','in','smooth','lin')) and all(isnum(x[f]) for f in ('rot','a','sx','sy','xo','yo') if f in x) and ('y' not in x or isnum(x['y']) or (x['y']=='face' and s.get('on')=='target_feet')) and ('x' not in x or isnum(x['x']) or (isinstance(x['x'],str) and re.match(r'^-?[0-9.]+%$',x['x'])) or (x['x']=='near' and s.get('on')=='target_feet')) and (not('a' in x) or 0<=x['a']<=1) and all(0.2<=x[f]<=3 for f in ('sx','sy') if f in x) and (not('cw' in x) or (isnum(x['cw']) and 0<=x['cw']<=1)) and (not('ms' in x) or (isnum(x['ms']) and x['ms']>=0)) for x in kk): E.append(q+'.keys: ease is out, in, smooth or lin; a is 0 to 1; y and rot are numbers; x is a number or a share of the slide like "100%" (studiowire1); sx and sy (a squash about the foot) are 0.2 to 3')
                if 'to' in s and not(isinstance(s['to'],str) and re.match(r'^[a-z][a-z_]*$',s['to'])): E.append(q+'.to: an anchor name (target_near: where the monster\'s body ends) that a key x in percent slides toward')
                if 'front' in s and not (isinstance(s['front'],bool) or s['front'] in ('mover','top')): E.append(q+'.front: true draws the thing over the people (studiowire1); top draws it over the lasting things too (tomanswers1); mover draws it right after the mover, so family standing in front of him cover it (polishloop3d)')
                if 'on' in s and not(isinstance(s['on'],str) and re.match(r'^[a-z][a-z_]*$',s['on'])): E.append(q+'.on: an anchor name the thing stands at (foes_back: the monsters\' back edge; milertransfer1)')
                if 'home' in s and not isinstance(s['home'],bool): E.append(q+'.home: true stands the thing at the mover\'s home spot even while he has stepped out (milertransfer1)')
                if 'pivot' in s and s['pivot']!='front': E.append(q+'.pivot: front turns the picture about its bottom front corner (studiowire1)')
                if 'flip' in s and s['flip'] is not True: E.append(q+'.flip: true draws the picture mirrored (polishloop5)')
                if any(isinstance(x.get('x'),str) and x.get('x')!='near' for x in (kk if isinstance(kk,list) else [])) and not s.get('to'): E.append(q+'.to: a key x in percent needs the anchor it is a share of')
                if not(isinstance(rs,list) and len(rs)==2 and all(isnum(x) and -60<=x<=120 for x in rs) or (s.get('on') or s.get('home')) and isinstance(rs,list) and len(rs)==2 and all(isnum(x) and -320<=x<=320 for x in rs)): E.append(q+'.rest: [rows left of the middle, rows above the feet] of where the thing stands (-60 to 120; -320 to 320 for a thing that stands at an anchor or the home spot, milertransfer1)')
                if not s.get('asset'): E.append(q+'.asset: a roll step needs the object that rolls')
            if s.get('do')=='sfx' and s.get('sfx') not in C['sounds']: E.append('%s.sfx: no sound named %r'%(q,s.get('sfx')))
            if s.get('asset'): refs.append((q,s['asset']))
    steps(st.get('steps',[]),path+'.steps')
    if 'setpiece' in st and st['setpiece'] is not None:
        sp=st['setpiece']
        if not isinstance(sp,dict): E.append(path+'.setpiece: must be an object')
        else:
            if 'dur' in sp: _rng(sp['dur'],3,10,path+'.setpiece.dur',E)
            if 'dim' in sp: _rng(sp['dim'],0,0.95,path+'.setpiece.dim',E)
            steps(sp.get('steps',[]),path+'.setpiece.steps')
    lasting=st.get('lasting',[])
    if not isinstance(lasting,list): E.append(path+'.lasting: must be a list'); lasting=[]
    for i,l in enumerate(lasting):
        q='%s.lasting[%d]'%(path,i)
        if not isinstance(l,dict) or not isinstance(l.get('while'),str): E.append(q+': needs a while'); continue
        if l.get('asset'): refs.append((q,l['asset']))
        # movebench11: the parts of a lasting thing (the page writes these; the engine reads them in engine/b3-stage.js)
        if l.get('on') not in (None,'self','carrier'): E.append(q+'.on: self or carrier')
        if 'layer' in l and l['layer']!='mover': E.append(q+'.layer: mover (drawn right after its unit, so family standing in front cover it; polishloop3d)')
        if l.get('do') not in LASTING_DO: E.append('%s.do: %r is not one of %s'%(q,l.get('do'),LASTING_DO))
        elif l['do']!='glow' and not l.get('asset'): E.append(q+'.asset: a thing that stands, floats or closes in needs an object')
        if 'offset' in l:   # zonewall1: where this thing of a wall stands, [pixels toward the monsters, pixels up]
            o=l['offset']
            if not (isinstance(o,list) and len(o)==2 and all(isnum(v) and -400<=v<=400 for v in o)): E.append(q+'.offset: [pixels toward the monsters, pixels up], each between -400 and 400')
        if 'color' in l and not (isinstance(l['color'],str) and re.match(r'^#[0-9a-fA-F]{6}$',l['color'])): E.append(q+'.color: a colour like #ffd27a')
        en=l.get('enter')
        if en is not None:
            if not isinstance(en,dict): E.append(q+'.enter: must be an object')
            else:
                if 'at' in en and not at_ok(en['at']): E.append(q+'.enter.at: seconds, a mark name, {mark, plus} or {step, plus}')
                if 'from' in en and en['from'] not in ('behind','above'): E.append(q+'.enter.from: behind or above')
                if 'dur' in en: _rng(en['dur'],0.05,2,q+'.enter.dur',E)
                if 'delay' in en: _rng(en['delay'],0,4,q+'.enter.delay',E)   # zoneone1
        th=l.get('then')
        if th is not None:
            if not isinstance(th,dict): E.append(q+'.then: must be an object')
            else:
                if th.get('beat') not in ('react','intercept'): E.append(q+'.then.beat: react or intercept')
                if 'do' in th and th['do'] not in STAGE_DO: E.append('%s.then.do: %r is not one of the stage actions'%(q,th['do']))
                for k,(lo,hi) in STEP_RANGE.items():
                    if k in th and isnum(th[k]): _rng(th[k],lo,hi,q+'.then.'+k,E)
                if th.get('asset'): refs.append((q+'.then',th['asset']))
                if 'also' in th: steps(th['also'],q+'.then.also')
        ex=l.get('exit')
        if ex is not None:
            if not isinstance(ex,dict): E.append(q+'.exit: must be an object')
            else:
                if ex.get('do') not in (None,'fade','cross','fly','surround'): E.append(q+'.exit.do: fade, cross, fly or surround')
                if 'dur' in ex: _rng(ex['dur'],0.05,2,q+'.exit.dur',E)
    for oid,o in objs.items():
        q='%s.objects.%s'%(path,oid)
        if not isinstance(o,dict): E.append(q+': must be an object'); continue
        for k in o:
            if k not in ('name','kind','bg','size','loop','entry','prompt','motion','words','video','studio','px','group','refs','ar'): E.append('%s: unknown field %s'%(q,k))
        if 'ar' in o and o['ar'] not in ('1:1','3:2','2:1','4:3','16:9'): E.append(q+'.ar: the Art Library picture shape, 1:1, 3:2, 2:1, 4:3 or 16:9 (milertransfer1)')
        if o.get('kind') not in ('prop','obj'): E.append(q+'.kind: prop or obj')
        if o.get('bg') not in ('magenta','magentafill','magentaholes','black','flat','flatkey','alpha'): E.append(q+'.bg: magenta, magentafill (magenta with enclosed holes filled, milertransfer1), magentaholes (only small enclosed holes filled, polishloop5), black, flat (a picture on another flat colour, icfinisher1), flatkey or alpha (a picture that is already a cut-out, studiowire1)')
        sz=o.get('size')
        if not (isinstance(sz,dict) and len([k for k in sz if k!='ar'])==1 and (isnum(sz.get('h')) or isnum(sz.get('sw'))) and set(sz)<={'h','sw','ar'}): E.append(q+'.size: {h} or {sw}')
        elif 'ar' in sz and not (isnum(sz['ar']) and 0.1<=sz['ar']<=10): E.append(q+'.size.ar: the planned picture\'s width over its height, 0.1 to 10; it shapes the pink stand-in box until the picture is baked (polishloop7c)')
        if not isinstance(o.get('name'),str) or not o['name']: E.append(q+'.name: needs words')
        if 'video' in o:   # candystagea: a thing cut from a frame of one of Tom's own videos (the thrown chocolate bar) has no Art Library entry; `video` says which
            if not(isinstance(o['video'],str) and o['video']): E.append(q+'.video: the video and frame it was cut from')
        elif 'studio' in o:   # polishloop4: a picture made by the Animation Studio (data/studio-requests.json) has no Art Library entry; `studio` names its batch and job
            if not(isinstance(o['studio'],str) and o['studio']): E.append(q+'.studio: the studio batch and job it was made by')
        elif not isinstance(o.get('entry'),str) or not o['entry']: E.append(q+'.entry: needs an Art Library entry id')
        if 'words' in o and not (isinstance(o['words'],str) and 1<=len(o['words'])<=140 and not re.search(r'[<>]',o['words'])): E.append(q+'.words: Tom\'s words about what it is, 1 to 140 letters')
    for q,a in refs:
        if a not in objs: E.append('%s: the object %r is not in objects'%(q,a))
def check_parts(parts,path,C,E,W):
    """movefile1: body.parts, the clips of a move in the order they play. Each is ONE action of one video."""
    if not isinstance(parts,list) or not 1<=len(parts)<=24: E.append(path+': a list of 1 to 24 parts'); return   # polishloop6e: 24 (was 6): Konami Code is 18 parts, ten of them one hop each
    seen=set(); lastAt='home'
    for i,p in enumerate(parts):
        q='%s[%d]'%(path,i)
        if not isinstance(p,dict): E.append(q+': must be an object'); continue
        for k in p:
            if k not in ('id','clip','until','marks','budget','at','plays','start','cut','reverse','action','first','last','make','reuse','edited','settings','join','speed','smooth','pad','lipsync','talk','dx','dx0','life'): E.append('%s: unknown field %s'%(q,k))
        if 'life' in p and p['life'] is not False: E.append(q+'.life: false or absent (animpace1: false keeps the engine\'s automatic life off this held part, for a still Tom approved)')
        if not(isinstance(p.get('id'),str) and re.match(r'^[a-z0-9]+$',p['id'])): E.append(q+'.id: letters and numbers, no dots (a mark is named part.mark)')
        elif p['id'] in seen: E.append(q+'.id: used twice')
        else: seen.add(p['id'])
        c=p.get('clip')
        if c is not None:
            if not isinstance(c,str): E.append(q+'.clip: a clip id or null')
            elif c not in C['clips']: W.append('%s.clip: %s is not baked in data/clips/ (the part plays as a stand-in)'%(q,c))
        if 'budget' in p: _rng(p['budget'],0.1,6,q+'.budget',E)   # kfhoh3: 0.1 to 6 (Hold On: a 0.15 s slam and a 4.45 s guard hold)
        else: E.append(q+'.budget: the seconds its stand-in lasts (0.1 to 6)')
        if p.get('at','home') not in ('home','target'): E.append(q+'.at: home or target')
        if 'reverse' in p and not isinstance(p['reverse'],bool): E.append(q+'.reverse: true or false (the clip played backward)')
        # partsflow4: how fast the part plays (1 is the clip as baked) and whether Tom asked for the free recut (every picture of the video kept: smoother when slowed)
        # reservecard1: the top is 13 (Tom's Reserve Card Flex plays its pocket draw at 5.8x and the same clip backward at 12.8x); pad is the hold on the part's last picture in seconds (the engine's .12 when left out);
        # lipsync turns a part of two still pictures (0 mouth closed, 1 open) into a mouth that follows a spoken line: {line: "<voice>|<text>", sec: seconds of the line by speech synthesis, hold: the least the part lasts, toggle: the least between two changes of the mouth}
        if 'speed' in p: _rng(p['speed'],0.25,13,q+'.speed',E)
        if 'pad' in p: _rng(p['pad'],0,0.5,q+'.pad',E)
        for dk in ('dx','dx0'):
            if dk in p:
                if isinstance(p[dk],str):   # gracefix1: a share of the way to the monster, "60%" (engine/b3-stage.js pctPx)
                    if not re.match(r'^-?[0-9.]+%$',p[dk]) or not(0<=float(p[dk][:-1])<=100): E.append(q+'.'+dk+': a percent from 0% to 100% of the way to the monster, or pixels')
                else: _rng(p[dk],-60,60,q+'.'+dk,E)   # lpspolish1: pixels the mover has stepped by the part's end (minus = toward the monsters)
        if 'lipsync' in p:
            lp=p['lipsync']
            if not(isinstance(lp,dict) and set(lp)<={'line','sec','hold','toggle','windows','skip','trim','force'} and isinstance(lp.get('line'),str) and re.match(r'^[a-z][a-z0-9_]*\|.+$',lp['line'])): E.append(q+'.lipsync: {line: "<voice>|<text>", sec, hold, toggle}')
            else:
                for k,lo,hi in (('sec',0.1,4),('hold',0.1,6),('toggle',0.04,0.5),('skip',0,4)):
                    if k in lp: _rng(lp[k],lo,hi,q+'.lipsync.'+k,E)
                # animpace1 (Tom 2026-12-11 21:45, eye rules E15 and E83): the line is spoken over action; a static lip-sync hold lasts 0.30 s at most. A longer one is flagged unless the part itself moves (dx) or carries a talk copy.
                said=min(lp['hold'],max(0,lp['sec']-(lp.get('skip') or 0))) if isnum(lp.get('hold')) and isnum(lp.get('sec')) and isnum(lp.get('skip') or 0) else lp.get('hold')   # animpace1d: the hold is talking only until its line ends
                if isnum(said) and said>0.30+1e-9 and 'talk' not in p and 'dx' not in p: W.append('%s.lipsync: a static talking hold of %.2f s (0.30 s at most): start the line on a bridge or a moving part with a `talk` copy and cut this hold (tools/clip-bake/mouthpaste.py paste_mouth_locked; python3 -I tools/movebench/pacing_test.py --report)'%(q,said))
                w=lp.get('windows')   # zoneone1: seconds from the part's start the mouth is open, for a line that is not baked yet
                if 'windows' in lp and not(isinstance(w,list) and 1<=len(w)<=12 and all(isinstance(x,list) and len(x)==2 and isnum(x[0]) and isnum(x[1]) and 0<=x[0]<x[1]<=4 for x in w) and all(w[i][1]<=w[i+1][0] for i in range(len(w)-1))): E.append(q+'.lipsync.windows: up to 12 [from, to] pairs in seconds, in order, not overlapping')
        # studiowire1: talk swaps each picture of the part for the same picture of a mouth-open copy while the line's mouth timeline says open: {clip: the copy's clip id (same number of pictures), line: "<voice>|<text>", at: the second the line starts, sec, toggle}
        if 'talk' in p:
            tk=p['talk']
            if not(isinstance(tk,dict) and set(tk)<={'clip','line','at','sec','toggle','windows'} and isinstance(tk.get('clip'),str) and re.match(r'^[a-z][a-z0-9_]*$',tk['clip']) and isinstance(tk.get('line'),str) and re.match(r'^[a-z][a-z0-9_]*\|.+$',tk['line']) and isnum(tk.get('at'))): E.append(q+'.talk: {clip, line: "<voice>|<text>", at: seconds the line starts, sec, toggle}')
            else:
                for k,lo,hi in (('at',0,10),('sec',0.1,10),('toggle',0.04,0.5)):
                    if k in tk: _rng(tk[k],lo,hi,q+'.talk.'+k,E)
                if 'windows' in tk:   # polishloop6e: a line not baked yet may name the windows the mouth is open, seconds from the line's start (b3cLipSeq; Konami Code: one per word)
                    w=tk['windows']
                    if not(isinstance(w,list) and 1<=len(w)<=12 and all(isinstance(x,list) and len(x)==2 and isnum(x[0]) and isnum(x[1]) and 0<=x[0]<x[1]<=6 for x in w) and all(w[i][1]<=w[i+1][0] for i in range(len(w)-1))): E.append(q+'.talk.windows: up to 12 [from, to] pairs in seconds from the line start, in order, not overlapping')
        if 'smooth' in p and not isinstance(p['smooth'],bool): E.append(q+'.smooth: true or false (a free recut of the part\'s clip at every picture)')
        # partsflow1 (claude/parts-flow-plan.md section 4): the plan's words for the part, the pictures it starts and ends on and what to ask the video model for
        if 'action' in p and not(isinstance(p['action'],str) and 3<=len(p['action'])<=200): E.append(q+'.action: ONE action in plain words, 3 to 200 letters')
        for k in ('first','last'):
            if k in p and not(isinstance(p[k],str) and re.match(r'^[a-z0-9_]+$',p[k])): E.append('%s.%s: a picture id of assembly.pictures (letters, numbers, underscores)'%(q,k))
        if 'settings' in p: _settings(p['settings'],'video',q+'.settings',E)   # partsflow2: this part's own video settings
        if 'join' in p:   # partsflow3: written by the tool from a take's checks (parts-flow-plan.md section 6)
            j=p['join']
            if not(isinstance(j,dict) and set(j)<= {'to_next','px','checked'} and j.get('to_next') in ('stand','hidden','jump') and (not 'px' in j or (isint(j['px']) and j['px']>=0)) and (not 'checked' in j or isinstance(j['checked'],bool))): E.append(q+'.join: {to_next: stand|hidden|jump, px: whole number, checked: true or false}')
        if 'reuse' in p and not(isinstance(p['reuse'],str) and p['reuse'] in seen and p['reuse']!=p.get('id')): E.append(q+'.reuse: the id of an EARLIER part whose video this part plays again')
        if 'edited' in p and not(isinstance(p['edited'],str) and re.match(r'^\d{4}-\d\d-\d\dT',p['edited'])): E.append(q+'.edited: an ISO time (the part was changed after the plan was approved)')
        if 'make' in p:
            mk=p['make']
            if not(isinstance(mk,dict) and set(mk)<= {'seconds','model'}): E.append(q+'.make: {seconds, model}')
            else:
                if 'seconds' in mk: _rng(mk['seconds'],1,5,q+'.make.seconds',E)
                if 'model' in mk and mk['model'] not in ('wan','grok'): E.append(q+'.make.model: wan or grok')
        lastAt=p.get('at','home')
        if 'plays' in p and not(isint(p['plays']) and 1<=p['plays']<=4): E.append(q+'.plays: 1 to 4 (one video played that many times in a row)')
        if 'start' in p: _rng(p['start'],0,10,q+'.start',E)
        m=p.get('marks',{})
        if not isinstance(m,dict) or len(m)>8: E.append(q+'.marks: up to 8')
        else:
            for n,v in m.items():
                if not re.match(r'^[a-z0-9_]+$',n): E.append('%s.marks.%s: letters, numbers and underscores'%(q,n))
                if not(isinstance(v,dict) and (isint(v.get('pic')) and v['pic']>=0 and len(v)==1 or isnum(v.get('f')) and 0<=v['f']<=1 and len(v)==1)): E.append('%s.marks.%s: {pic:n} or {f:0..1}'%(q,n))
def _settings(S,kind,path,E):
    """partsflow2 (claude/parts-flow-plan.md section 5a): a block of picture or video settings; every value must be one the model accepts (data/guide-defaults.json `allowed`)."""
    try:
        al=json.load(open(os.path.join(ROOT,'data','guide-defaults.json'),encoding='utf-8'))['allowed']
    except Exception:
        return   # the defaults file is checked by tools/guidegen/defaults.py; a missing file is not this check's error
    if not isinstance(S,dict): E.append(path+': must be an object'); return
    for k,v in S.items():
        a=(al.get(kind) or {}).get(k)
        if a is None: E.append('%s.%s: not a %s setting'%(path,k,kind)); continue
        if isinstance(a,dict):
            if isinstance(v,bool) or not isinstance(v,int) or not a['min']<=v<=a['max']: E.append('%s.%s: a whole number from %s to %s'%(path,k,a['min'],a['max']))
        elif v not in a or (isinstance(v,bool)!=any(isinstance(x,bool) for x in a)): E.append('%s.%s: one of %s'%(path,k,', '.join(str(x) for x in a)))
def check_move_settings(S,path,E):
    """partsflow2: assembly.settings is {picture:{...}, video:{...}}: this move's own values, the first lookup after a part's own (part, move, character, defaults)."""
    if not isinstance(S,dict): E.append(path+': must be an object'); return
    for k in S:
        if k not in ('picture','video'): E.append('%s: unknown block %s (picture or video)'%(path,k))
        else: _settings(S[k],k,path+'.'+k,E)
def check_assembly(A,path,C,E,W):
    """movefile1: the move made of parts (docs/MOVE_FILES.md). parts: one action of one video each, in play order. timing: approach, approachSec, returnSec, gap and hits (the moment of each hit).
    stage: steps, set piece and objects exactly as the move's own stage section. assembling: true plays stand-ins for the clips and pictures that are not made yet (Workbench and Battle Lab)."""
    if not isinstance(A,dict): E.append(path+': must be an object'); return
    for k in A:
        if k not in ('assembling','budget','parts','timing','stage','plan','pictures','settings','later','on','nobody','name','pacing','pacing_why','life'): E.append('%s: unknown field %s'%(path,k))
    # animpace1 (Tom's motion minimums, tools/movebench/pacing_test.py): pacing "target" = this move must meet them; "fix4" = it needs a paid bridge and waits for card Fix 4 (say what is missing in pacing_why); life false = no automatic life on its held parts
    if 'pacing' in A and A['pacing'] not in ('target','fix4'): E.append(path+'.pacing: "target" (must meet the pacing minimums) or "fix4" (waits for a paid bridge)')
    if A.get('pacing')=='fix4' and not(isinstance(A.get('pacing_why'),str) and len(A['pacing_why'])>=12): E.append(path+'.pacing_why: say in a few words which bridge or picture is missing (a move marked fix4 is not held to the minimums)')
    if 'pacing_why' in A and not isinstance(A['pacing_why'],str): E.append(path+'.pacing_why: words')
    if 'life' in A and A['life'] is not False: E.append(path+'.life: false or absent (false keeps the automatic life off every held part of the move, for stills Tom approved)')
    if 'assembling' in A and not isinstance(A['assembling'],bool): E.append(path+'.assembling: true or false')
    if 'budget' in A: _rng(A['budget'],1,12,path+'.budget',E)
    if 'nobody' in A and A['nobody'] is not True: E.append(path+'.nobody: true or absent (tomanswers1: a staged moment with no body video, only stage steps)')
    if 'name' in A and not(isinstance(A['name'],str) and 1<=len(A['name'])<=40): E.append(path+'.name: the name shown for the moment, 1 to 40 characters')
    if 'parts' not in A:
        if A.get('nobody') is not True: E.append(path+'.parts: the clips of the move, in the order they play')
    else: check_parts(A['parts'],path+'.parts',C,E,W)
    t=A.get('timing')
    if t is not None:
        p=path+'.timing'
        if not isinstance(t,dict): E.append(p+': must be an object')
        else:
            for k in t:
                if k not in ('approach','approachSec','returnSec','standoff','gap','hits','spark','popScale','stagger','wrap','pills','forward','tailSec','settle','blendSec','reachTall','plant','late'): E.append('%s: unknown field %s'%(p,k))
            if 'late' in t and not(isinstance(t['late'],str) and t['late']): E.append(p+'.late: the id of a step (deedeekf7): a move whose hit is not a swing (a Capstone wave) shows its effects at that step')
            if 'forward' in t and not(isnum(t['forward']) and 4<=t['forward']<=120 and t.get('approach') in ('run','slide')): E.append(p+'.forward: 4 to 120 pixels, only with approach run or slide (how far toward the monsters a move with no monster to run to goes)')   # zoneone1; polishloop3b slide
            if 'settle' in t and not(isnum(t['settle']) and 0<=t['settle']<=.15): E.append(p+'.settle: 0 to 0.15 seconds kept after the move before it hands over (zoneone1)')
            if 'blendSec' in t and not(isnum(t['blendSec']) and 0<=t['blendSec']<=.5): E.append(p+'.blendSec: 0 to 0.5 seconds: the last picture dissolves into the idle video over that long (bbfix1)')
            if 'tailSec' in t and not(isnum(t['tailSec']) and 0<=t['tailSec']<=.5): E.append(p+'.tailSec: 0 to 0.5 seconds on the idle video after the run home')
            # lambyhug1 and whoopee1: stagger (seconds between monsters' shows of a hit), wrap (seconds held after the move before the next turn), pills ([after, each]: the status pills after the damage)
            if 'stagger' in t and not(isnum(t['stagger']) and 0<=t['stagger']<=.5): E.append(p+'.stagger: 0 to 0.5 seconds')
            if 'wrap' in t and not(isnum(t['wrap']) and 0<=t['wrap']<=1): E.append(p+'.wrap: 0 to 1 second')
            if 'pills' in t and not(isinstance(t['pills'],list) and len(t['pills'])==2 and all(isnum(x) and 0<=x<=1 for x in t['pills'])): E.append(p+'.pills: [after, each], seconds from 0 to 1')
            if 'spark' in t and t['spark'] is not False: E.append(p+'.spark: false (the move draws its own splat: no orange damage burst, no white flash) or absent')   # sundaestack1
            if 'popScale' in t and not(isinstance(t['popScale'],list) and 2<=len(t['popScale'])<=12 and all(isnum(x) and .5<=x<=2 for x in t['popScale'])): E.append(p+'.popScale: [first, last], or one size per hit, the size of the damage number, 0.5 to 2')
            if 'standoff' in t and not(isnum(t['standoff']) and -60<=t['standoff']<=120 and t.get('approach') in ('run','slide')): E.append(p+'.standoff: -60 to 120 pixels (plus = away from the monsters), only with approach run or slide (bas2fix1: where she stops beside the monster)')
            if 'approach' in t and t['approach'] not in APPROACH+['slide']: E.append(p+'.approach: auto, stay, run or slide')   # polishloop3b (rule E37): slide glides on the part's first picture, no run video
            for k,lo,hi in (('approachSec',.15,1.2),('returnSec',.15,1.2),('gap',.15,.8)):
                if k in t: _rng(t[k],lo,hi,p+'.'+k,E)
            if 'hits' in t:
                h=t['hits']
                if not(isinstance(h,list) and 1<=len(h)<=12 and all(at_ok(x) for x in h)): E.append(p+'.hits: 1 to 12 moments, one per hit: seconds, a name like whack.hit#2, {step, plus} or {mark, plus}')
    if A.get('stage') is not None: check_stage(A['stage'],path+'.stage',C,E,W)
    if A.get('later') is not None:   # cozyrosie2: the part of a move that waits for the next turn (the `later` op) is an assembly of its own, one level deep
        if isinstance(A['later'],dict) and 'later' in A['later']: E.append(path+'.later: no later inside a later')
        else: check_assembly(A['later'],path+'.later',C,E,W)
    if A.get('on') is not None:   # tomanswers1: the moments a move's effects set off on their own, each an assembly of its own (docs/MOVE_FILES.md "assembly.on")
        if not isinstance(A['on'],dict): E.append(path+'.on: an object of moments')
        else:
            for k,v in A['on'].items():
                if not re.match(r'^(react|passive|via):[a-z0-9_]+$',k): E.append('%s.on.%s: the key is react:, passive: or via: and a status or Quirk id'%(path,k)); continue
                if isinstance(v,dict) and ('later' in v or 'on' in v): E.append('%s.on.%s: no later or on inside a moment'%(path,k))
                else: check_assembly(v,'%s.on.%s'%(path,k),C,E,W)
    if 'plan' in A: check_plan(A['plan'],path+'.plan',E)
    if 'pictures' in A: check_pictures(A['pictures'],path+'.pictures',E)
    if 'settings' in A: check_move_settings(A['settings'],path+'.settings',E)
    ids={x.get('id') for x in (A.get('pictures') or []) if isinstance(x,dict)}|{'hero'}
    for i,p in enumerate(A.get('parts') or []):
        if isinstance(p,dict):
            for k in ('first','last'):
                if isinstance(p.get(k),str) and p[k] not in ids and 'pictures' in A: E.append('%s.parts[%d].%s: %s is not in assembly.pictures'%(path,i,k,p[k]))
def check_plan(P,path,E):
    """partsflow1: the plan step. approved is the time Tom approved the plan (ISO) or null; by is tom. An edit to a part after approval clears it (the page does that)."""
    if not isinstance(P,dict): E.append(path+': must be an object'); return
    for k in P:
        if k not in ('approved','by','note','drafted','engine'): E.append('%s: unknown field %s'%(path,k))
    ap=P.get('approved')
    if ap is not None and not(isinstance(ap,str) and re.match(r'^\d{4}-\d\d-\d\dT',ap)): E.append(path+'.approved: an ISO time or null')
    if 'by' in P and P['by']!='tom': E.append(path+'.by: tom')
    if ap and P.get('by')!='tom': E.append(path+'.by: an approved plan says by tom')
    for k in ('note','drafted'):
        if k in P and not isinstance(P[k],str): E.append('%s.%s: a text'%(path,k))
    if 'engine' in P and not(isinstance(P['engine'],list) and len(P['engine'])<=6 and all(isinstance(x,str) and len(x)<=160 for x in P['engine'])): E.append(path+'.engine: up to 6 lines of what the game draws by itself')
def check_pictures(L,path,E):
    """partsflow1: the pictures a move needs. A picture belongs to the character (file art/clips/start/<who>-<id>.png); `hero` is the standard start picture and always exists."""
    if not isinstance(L,list) or len(L)>8: E.append(path+': a list of up to 8 pictures'); return
    seen=set()
    for i,x in enumerate(L):
        q='%s[%d]'%(path,i)
        if not isinstance(x,dict): E.append(q+': must be an object'); continue
        for k in x:
            if k not in ('id','who','holds','hand','other_hand','file','height'): E.append('%s: unknown field %s'%(q,k))
        if not(isinstance(x.get('id'),str) and re.match(r'^[a-z0-9_]+$',x['id'])): E.append(q+'.id: letters, numbers and underscores'); continue
        if x['id'] in seen: E.append(q+'.id: used twice')
        seen.add(x['id'])
        if not(isinstance(x.get('who'),str) and re.match(r'^[a-z0-9]+$',x['who'])): E.append(q+'.who: a character id')
        h=x.get('holds')
        if h is not None and not(isinstance(h,str) and len(h)<=60): E.append(q+'.holds: ONE held thing, at most 60 letters (CLAUDE.md, One held prop)')
        if x.get('hand','none') not in ('near','far','none'): E.append(q+'.hand: near, far or none (never left or right; the family faces left, CLAUDE.md Clip pictures rule 4)')
        if h and x.get('hand','none')=='none': E.append(q+'.hand: a held thing needs near or far')
        if x.get('hand','none')!='none' and 'other_hand' not in x: E.append(q+'.other_hand: say what the other hand does (rule 4)')
        if 'other_hand' in x and not(isinstance(x['other_hand'],str) and len(x['other_hand'])<=80): E.append(q+'.other_hand: a text of at most 80 letters')
        if 'height' in x and not(isinstance(x['height'],str) and 3<=len(x['height'])<=60): E.append(q+'.height: where the held thing sits, in plain words (3 to 60 letters), for example "at chest height, in front of the body"')
        f=x.get('file')
        if f is not None and not(isinstance(f,str) and f=='art/clips/start/%s-%s.png'%(x.get('who'),x['id'])): E.append(q+'.file: art/clips/start/<who>-<id>.png')
def check_section_set(S,path,C,E,W):
    if not isinstance(S,dict): E.append(path+': must be an object or null'); return
    for k in S:
        if k not in SECTIONS: E.append('%s: unknown section %s'%(path,k))
    s=S.get('start')
    if s is not None:
        p=path+'.start'
        if not isinstance(s,dict): E.append(p+': must be an object')
        else:
            if s.get('picture','standard') not in ('standard','own'): E.append(p+'.picture: standard or own')
            h=s.get('held')
            if h is not None and not (isinstance(h,str) and len(h)<=60): E.append(p+'.held: ONE thing, a text of at most 60 letters, never a list (CLAUDE.md, One held prop)')
            w=s.get('worn',[])
            if not isinstance(w,list) or len(w)>3 or any(not(isinstance(x,dict) and isinstance(x.get('what'),str) and isinstance(x.get('where'),str)) for x in w): E.append(p+'.worn: up to 3 of {what, where}')
            if 'entry' in s and not isinstance(s['entry'],str): E.append(p+'.entry: an Art Library entry id')
    b=S.get('body')
    if b is not None:
        p=path+'.body'
        if not isinstance(b,dict): E.append(p+': must be an object')
        else:
            for k in b:
                if k not in ('clip','until','motion','cut','marks','pair','hand','sound','frame','expand'): E.append('%s: unknown field %s'%(p,k))
            c=b.get('clip')
            if c is not None:
                if not isinstance(c,str): E.append(p+'.clip: a clip id or null')
                elif c not in C['clips']: W.append('%s.clip: %s is not baked in data/clips/'%(p,c))
            u=b.get('until')   # movebench12: a baked video that plays while `clip` is not baked yet
            if u is not None:
                if not isinstance(u,str): E.append(p+'.until: a clip id or absent')
                elif u not in C['clips']: E.append('%s.until: %s is not baked in data/clips/ (it is the video that plays until `clip` is made)'%(p,u))
            if 'motion' in b and b['motion'] not in MOTIONS: E.append('%s.motion: %r is not one of %s'%(p,b['motion'],MOTIONS))
            if 'frame' in b and b['frame'] not in ('tall','wide'): E.append(p+'.frame: tall or wide (wide is a square video frame with room for a reaching arm)')
            if 'expand' in b and b['expand'] is not False: E.append(p+'.expand: false or absent (false sends the prompt to the video model word for word, with its prompt expansion off)')
            if b.get('cut') is not None:   # cutdraft1: the Cut tab's recipe (engine/b3-spec.js msCutOf, engine/b3-clips.js b3cCut)
                k=b['cut']
                if not(isinstance(k,dict) and isint(k.get('n')) and isint(k.get('lo')) and isint(k.get('hi')) and 0<=k['lo']<=k['hi']<k['n'] and (k.get('hit') is None or isint(k['hit'])) and isinstance(k.get('parts'),list) and k['parts']): E.append(p+'.cut: {n, lo, hi, hit, parts} (the pictures of the video kept and the parts of it)')
                else:
                    nxt=0; okc=True
                    for q in k['parts']:
                        if not(isinstance(q,dict) and isint(q.get('from')) and isint(q.get('to')) and q['from']==nxt and q['from']<=q['to']<k['n'] and isnum(q.get('speed')) and .25<=q['speed']<=4 and isint(q.get('hold')) and 0<=q['hold']<=60): okc=False; break
                        nxt=q['to']+1
                    if not okc or nxt!=k['n']: E.append(p+'.cut.parts: parts that follow one another over every picture 0..n-1, each with a speed (0.25 to 4) and a hold (0 to 60 pictures)')
            m=b.get('marks',{})
            if not isinstance(m,dict) or len(m)>12: E.append(p+'.marks: up to 12')
            else:
                for n,v in m.items():
                    if not(isinstance(v,dict) and (isint(v.get('pic')) and v['pic']>=0 and len(v)==1 or isnum(v.get('f')) and 0<=v['f']<=1 and len(v)==1)): E.append('%s.marks.%s: {pic:n} or {f:0..1}'%(p,n))
            if b.get('pair') is not None:
                x=b['pair']
                if not(isinstance(x,dict) and isinstance(x.get('with'),str) and isinstance(x.get('clip'),str)): E.append(p+'.pair: {with, clip}')
            if b.get('hand') is not None:
                x=b['hand']
                if not(isinstance(x,list) and len(x)==2 and all(isnum(v) for v in x)): E.append(p+'.hand: [x, y]')
            if b.get('sound') is not None:
                x=b['sound']
                if not(isinstance(x,dict) and isint(x.get('at')) and x['at']>=0 and x.get('sfx') in C['sounds']): E.append(p+'.sound: {at: picture, sfx: a sound of engine/audio.js}')
    t=S.get('timing')
    if t is not None:
        p=path+'.timing'
        if not isinstance(t,dict): E.append(p+': must be an object')
        else:
            for k in t:
                if k not in ('contact','noHit','hitStop','shake','approach','approachSec','returnSec','gap','budget','impactMs'): E.append('%s: unknown field %s'%(p,k))
            c=t.get('contact','auto')
            if c!='auto':
                if not isinstance(c,dict) or len(c)!=1 or next(iter(c)) not in ('mark','step','sec','share'): E.append(p+'.contact: auto, {mark}, {step}, {sec} or {share}')
                else:
                    k,v=next(iter(c.items()))
                    if k=='sec': _rng(v,0,12,p+'.contact.sec',E)
                    elif k=='share': _rng(v,0,1,p+'.contact.share',E)
                    elif not isinstance(v,str) or not v: E.append('%s.contact.%s: a name'%(p,k))
            if 'noHit' in t and t['noHit'] is not True: E.append(p+'.noHit: true or absent')
            if 'hitStop' in t and not(isint(t['hitStop']) and 0<=t['hitStop']<=12): E.append(p+'.hitStop: a whole number of frames from 0 to 12')
            if 'shake' in t and not(isint(t['shake']) and 0<=t['shake']<=12): E.append(p+'.shake: a whole number of pixels from 0 to 12')
            if 'approach' in t and t['approach'] not in APPROACH: E.append(p+'.approach: auto, stay or run')
            for k,lo,hi in (('approachSec',.2,1.2),('returnSec',.2,1.2),('gap',.15,.8)):
                if k in t: _rng(t[k],lo,hi,p+'.'+k,E)
            if 'budget' in t and not(isnum(t['budget']) and t['budget']>0): E.append(p+'.budget: seconds')
            if 'impactMs' in t and not(isint(t['impactMs']) and t['impactMs']>=0): E.append(p+'.impactMs: whole milliseconds')
    if S.get('stage') is not None: check_stage(S['stage'],path+'.stage',C,E,W)
    if S.get('effects') is not None: check_effects(S['effects'],path+'.effects',C,E,W)
    a=S.get('answer')
    if a is not None:
        p=path+'.answer'
        if not isinstance(a,dict): E.append(p+': must be an object')
        else:
            for k in a:
                if k not in ('clip','effects','lipsync'): E.append('%s: unknown field %s'%(p,k))
            if 'lipsync' in a and not(isinstance(a['lipsync'],dict) and isinstance(a['lipsync'].get('line'),str) and isinstance(a.get('clip'),str)): E.append(p+'.lipsync: {line, sec, toggle} on an answer that has a clip of two stills (polishloop5)')
            if a.get('clip') is not None and not isinstance(a['clip'],str): E.append(p+'.clip: a clip id or null')
            elif isinstance(a.get('clip'),str) and a['clip'] not in C['clips']: W.append('%s.clip: %s is not baked'%(p,a['clip']))
            check_effects(a.get('effects',[]),p+'.effects',C,E,W)
    if S.get('assembly') is not None: check_assembly(S['assembly'],path+'.assembly',C,E,W)
    n=S.get('note')
    if n is not None and not(isinstance(n,str) and len(n)<=500): E.append(path+'.note: text of at most 500 letters')
def check_act(S,path,E):
    # movebench14: a monster's attack has Timing, Stage steps, Effects and Sound. It has no answer, no lasting thing, no set piece, no start picture of its own, and cannot "knock the monster back" (it is the monster).
    if not isinstance(S,dict): return
    if S.get('answer') is not None: E.append(path+'.answer: a monster attack has no answer')
    if S.get('start') is not None: E.append(path+'.start: a monster attack plays from the monster\'s standard picture')
    st=S.get('stage')
    if isinstance(st,dict):
        if st.get('lasting'): E.append(path+'.stage.lasting: a monster attack leaves nothing standing')
        if st.get('setpiece') is not None: E.append(path+'.stage.setpiece: only a Capstone has a set piece')
        for i,x in enumerate(st.get('steps') or []):
            if isinstance(x,dict) and x.get('do')=='foe': E.append('%s.stage.steps[%d].do: a monster attack cannot knock the monster back'%(path,i))
def check_ruckus(S,path,E):
    # movebench15: the Family Ruckus spend ('ruckus:double', 'ruckus:full') has Timing (the moment the link shows, the freeze, the shake), Stage steps, Effects and Sound. Each member plays their own move, so it has no body video,
    # no start picture, no answer, no lasting thing and no set piece of its own (the library set piece is an effect), and nothing to run in or hit.
    if not isinstance(S,dict): return
    for k,why in (('body','each member plays their own move: there is no video of the spend'),('start','there is no start picture'),('answer','the spend has no answer')):
        if S.get(k) is not None: E.append('%s.%s: %s'%(path,k,why))
    t=S.get('timing')
    if isinstance(t,dict):
        for k in ('approach','approachSec','returnSec','gap','noHit'):
            if k in t: E.append('%s.timing.%s: the spend runs nobody in and has no hit of its own'%(path,k))
    st=S.get('stage')
    if isinstance(st,dict):
        if st.get('lasting'): E.append(path+'.stage.lasting: the spend leaves nothing standing')
        if st.get('setpiece') is not None: E.append(path+'.stage.setpiece: the set piece is an effect of the spend')
        for i,x in enumerate(st.get('steps') or []):
            if isinstance(x,dict) and x.get('do')=='foe': E.append('%s.stage.steps[%d].do: the spend cannot knock the monster back'%(path,i))
def validate(doc,C):
    E=[];W=[]
    if not isinstance(doc,dict): return ['the file is not an object'],W
    for k in doc:
        if k not in ('v','id','rev','live','draft','finished','log'): E.append('unknown field '+k)
    if doc.get('v')!=1: E.append('v must be 1')
    if not(isinstance(doc.get('id'),str) and re.match(r'^(move|act|wind|body|ruckus):[a-z0-9_:]+$',doc['id'])): E.append('id: the Guide id of the animation')
    if not(isint(doc.get('rev')) and doc['rev']>=1): E.append('rev: a whole number from 1')
    for sec in ('live','draft'):
        if sec not in doc: E.append(sec+' is missing (use null)')
        elif doc[sec] is not None:
            check_section_set(doc[sec],sec,C,E,W)
            if isinstance(doc.get('id'),str) and doc['id'].startswith('act:'): check_act(doc[sec],sec,E)
            if isinstance(doc.get('id'),str) and doc['id'].startswith('ruckus:'): check_ruckus(doc[sec],sec,E)
    f=doc.get('finished')
    if f is not None:
        if not isinstance(f,dict): E.append('finished: must be an object or null')
        else:
            if f.get('by')!='tom': E.append('finished.by: only tom can finish a move')
            for k in ('rev','at','by','build'):
                if k not in f: E.append('finished.'+k+' is missing')
    lg=doc.get('log')
    if not isinstance(lg,list) or len(lg)>20: E.append('log: a list of at most 20 lines')
    else:
        for i,l in enumerate(lg):
            if not(isinstance(l,dict) and isint(l.get('rev')) and isinstance(l.get('at'),str) and l.get('by') in ('tom','claude','migration') and isinstance(l.get('what'),str)): E.append('log[%d]: {rev, at, by tom|claude|migration, what}'%i)
    if EM_DASH in json.dumps(doc,ensure_ascii=False): E.append('the file holds an em dash')
    return E,W

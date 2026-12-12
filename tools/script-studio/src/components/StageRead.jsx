// Edit | Read toggle and one-click Copy for Stages 0 to 5. Read mode is a plain document (no form boxes, no card chrome) that can be
// selected by mouse or touch and copied with the buttons. The words come from lib/readtext.js, so the screen and the clipboard match.
import React, { useState } from 'react';
import { Copy, Check, Lock } from 'lucide-react';
import { copyTextSafe } from '../lib/util.js';
import { linesSig } from '../lib/pipeline.js';
import { DIRECTIONS, emptyDirection } from '../lib/direction.js';
import { toText, stage0Doc, stage1Doc, stage2Doc, stage3Doc, stage5Doc, sceneScript, chapterScript, sceneContextDoc, STAGE5_TITLES } from '../lib/readtext.js';

const SEG = 'inline-flex bg-slate-900 p-0.5 rounded-lg border border-slate-800 text-xs';
const segBtn = (on) => `px-3 py-1 rounded-md font-medium transition ${on ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-slate-100'}`;

export function DocView({ blocks }) {
  return (
    <article className="max-w-[72ch] mx-auto select-text text-[16px] leading-relaxed text-slate-100" data-testid="read-doc">
      {blocks.map((b, i) => {
        if (b.k === 'gap') return <div key={i} className="h-3" />;
        if (b.k === 'title') return <h2 key={i} className="text-xl font-bold text-white mb-1">{b.text}</h2>;
        if (b.k === 'h') return <h3 key={i} className="mt-5 text-[17px] font-bold text-white border-b border-slate-800 pb-1 mb-1.5">{b.text}</h3>;
        if (b.k === 'label') return <p key={i} className="mt-2 text-[11px] font-bold uppercase tracking-widest text-slate-400">{b.text}</p>;
        if (b.k === 'meta') return <p key={i} className="text-sm text-slate-400">{b.text}</p>;
        if (b.k === 'b') return <p key={i} className="pl-5 -indent-3 text-slate-200">{'• '}{b.text}</p>;
        if (b.k === 'tag') return <p key={i} className="text-sm font-semibold text-emerald-300">{b.text}</p>;
        if (b.k === 'note') return <p key={i} className="text-sm italic text-slate-500">{b.text}</p>;
        if (b.k === 'd')
          return (
            <p key={i} className={`my-1 ${b.flagged ? 'border-l-2 border-rose-500/60 pl-2' : ''} ${b.unchanged ? 'text-slate-400' : ''}`} data-testid="read-doc-line">
              <span className="font-bold uppercase tracking-wide">{b.speaker || 'Speaker'}</span>
              {b.mood && <span className="text-slate-400"> ({b.mood})</span>}: {b.text}
              {b.lens && <span className="text-[12px] text-slate-500"> [Lens: {b.lens}]</span>}
              {b.locked && <Lock className="inline w-3 h-3 ml-1.5 -mt-0.5 text-slate-500" aria-label="Locked" />}
            </p>
          );
        if (b.k === 'n')
          return (
            <p key={i} className="my-1 italic text-slate-400">
              <span className="not-italic text-[12px] font-bold text-slate-500">[{b.tag}]</span> {b.speaker ? `${b.speaker} - ` : ''}{b.text}
              {b.locked && <Lock className="inline w-3 h-3 ml-1.5 -mt-0.5 text-slate-500" aria-label="Locked" />}
            </p>
          );
        return <p key={i} className="text-slate-200">{b.text}</p>;
      })}
    </article>
  );
}

export function CopyBtn({ label, text, ctx, testId = 'copy-text', primary = false, disabled = false }) {
  const [done, setDone] = useState(false);
  const go = async () => {
    const ok = await copyTextSafe(typeof text === 'function' ? text() : text);
    if (ok) {
      setDone(true);
      window.setTimeout(() => setDone(false), 2000);
    } else ctx?.setError?.('Could not copy automatically. Select the text by hand.');
  };
  return (
    <button
      type="button"
      onClick={go}
      disabled={disabled}
      data-testid={testId}
      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition disabled:opacity-40 ${
        done ? 'bg-emerald-600/20 border-emerald-500/50 text-emerald-200' : primary ? 'bg-indigo-600 border-indigo-500 text-white hover:bg-indigo-500' : 'bg-slate-900 border-slate-700 text-slate-200 hover:bg-slate-800'
      }`}
    >
      {done ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
      {done ? 'Copied!' : label}
    </button>
  );
}

// Wraps one stage's workspace. `mode` is 'edit' or 'read'; Edit renders the stage untouched.
export default function StageWorkspace({ stage, ctx, mode, setMode, children }) {
  const { chapter, chapters } = ctx;
  const [scope, setScope] = useState('scene');
  const [sub, setSub] = useState('a');
  const read = mode === 'read';
  const scenes = chapter.scenes;
  const scene = scenes.find((s) => s.id === ctx.activeSceneId) || scenes[0] || null;
  const sceneNo = scene ? scenes.indexOf(scene) + 1 : 0;

  let blocks = [];
  let bar = null;
  if (read) {
    if (stage === 'architect') blocks = stage0Doc(chapter);
    else if (stage === 'break') blocks = stage1Doc(chapters, chapter);
    else if (stage === 'outline') blocks = stage2Doc(chapter);
    else if (stage === 'functional') blocks = stage3Doc(chapter);
    else if (stage === 'polish') blocks = stage5Doc(chapter, sub, ctx.mech || [], linesSig);
    else blocks = scope === 'chapter' ? chapterScript(chapter) : scene ? [{ k: 'title', text: `${chapter.label}: ${chapter.title}` }, { k: 'gap' }, ...sceneScript(scene, sceneNo)] : [{ k: 'note', text: 'No scenes in this chapter yet.' }];
    const text = () => toText(blocks);
    if (stage === 'draft') {
      bar = (
        <>
          <div className={SEG} data-testid="read-scope">
            {[['scene', 'This Scene'], ['chapter', 'Full Chapter']].map(([id, label]) => (
              <button key={id} type="button" onClick={() => setScope(id)} className={segBtn(scope === id)} data-testid={`scope-${id}`}>{label}</button>
            ))}
          </div>
          {scope === 'scene' && scenes.length > 1 && (
            <select value={scene?.id || ''} onChange={(e) => ctx.setActiveSceneId(e.target.value)} data-testid="read-scene-pick" className="bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-xs text-slate-200 max-w-[14rem]">
              {scenes.map((s, i) => <option key={s.id} value={s.id}>{i + 1}. {s.title || s.sceneId}</option>)}
            </select>
          )}
          <CopyBtn label={scope === 'chapter' ? 'Copy Chapter' : 'Copy Scene'} testId="copy-scene" text={text} ctx={ctx} primary />
          <CopyBtn label="Copy Scene + Context" testId="copy-context" ctx={ctx} disabled={!scene} text={() => toText(sceneContextDoc(chapter, scene, DIRECTIONS.get(scene.id) || emptyDirection()))} />
        </>
      );
    } else if (stage === 'polish') {
      bar = (
        <>
          <div className={SEG} data-testid="read-sub">
            {Object.keys(STAGE5_TITLES).map((id) => (
              <button key={id} type="button" onClick={() => setSub(id)} className={segBtn(sub === id)} data-testid={`sub-${id}`}>{STAGE5_TITLES[id].split(' ')[0]}</button>
            ))}
          </div>
          <CopyBtn label="Copy Text" text={text} ctx={ctx} primary />
        </>
      );
    } else bar = <CopyBtn label="Copy Text" text={text} ctx={ctx} primary />;
  }

  return (
    <div data-testid="stage-workspace" data-mode={mode}>
      <div className="flex flex-wrap items-center justify-end gap-2 mb-3" data-testid="mode-bar">
        {bar}
        <div className={SEG} role="group" aria-label="View">
          <button type="button" onClick={() => setMode('edit')} className={segBtn(!read)} data-testid="mode-edit">Edit</button>
          <button type="button" onClick={() => setMode('read')} className={segBtn(read)} data-testid="mode-read">Read</button>
        </div>
      </div>
      {read ? <DocView blocks={blocks} /> : children}
    </div>
  );
}

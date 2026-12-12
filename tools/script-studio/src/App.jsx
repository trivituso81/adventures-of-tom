// AoT Script Studio: the app shell. The five pipeline stages live in src/components (one file each) and every rule
// they share lives in src/lib (pure code, tested by pipeline_test.mjs). This file keeps the saved state, the top bar,
// the stage stepper and the utilities that are not part of the pipeline: Reference Library (Vault), Read Mode,
// Import / Export, Chapter Audits and API Settings.
import React, { useState, useEffect, useMemo, useRef, useCallback } from 'react';
import {
  BookOpen,
  Clapperboard,
  ShieldCheck,
  Download,
  Upload,
  Settings,
  Plus,
  Trash2,
  Copy,
  Check,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  ArrowLeft,
  ArrowRight,
  RotateCcw,
  FileText,
  Eye,
  Edit3,
  X,
  Compass,
  Key,
  Loader2,
  ExternalLink,
  ClipboardPaste,
  ChevronRight,
  ArrowDownUp,
  Zap,
} from 'lucide-react';
import {
  CORE_VAULT_DOCS,
  MANDATORY_DOCS,
  MODEL_GROUPS,
  CUSTOM_MODEL_OPTION,
  QUICK_CAST,
  STAGES,
  DEFAULT_DIALS,
  DEFAULT_EFFORTS,
  EFFORT_LEVELS,
  DEFAULT_REFINEMENT_LOOPS,
  REFINEMENT_LOOPS_MIN,
  REFINEMENT_LOOPS_MAX,
} from './lib/constants.js';
import { asBlocked } from './lib/ux.js';
import { uid, approxTokens, copyTextSafe, downloadFile } from './lib/util.js';
import { fetchHostedDocs, mergeHostedDefaults, resetCoreToHosted, extractPlayableMaps } from './lib/vault.js';
import { getActiveModelId } from './lib/gemini.js';
import { callModelJSON, testConnections, missingKeys, PROVIDERS } from './lib/providers.js';
import { hydrateState, loadStateSafe, saveStateSafe } from './lib/storage.js';
import { parseWorkshopText, branchLabel, numberedScript, formatWorkshopScene, formatMarkdownScene, formatTsvRows } from './lib/formats.js';
import { mechanicalCheck, styleFlags as styleFlagsOf } from './lib/lint.js';
import {
  AUDIT_SCHEMA_VERSION,
  STORYLINE_AUDIT_SCHEMA,
  TRAJECTORY_AUDIT_SCHEMA,
  finalizeStorylineReport,
  finalizeTrajectoryReport,
} from './lib/audits.js';
import { stageStatus, syncReport, chainStates, priorOf, addBeat, applyRow, markDraftSynced, syncAutoPrior } from './lib/pipeline.js';
import { formatLedgerRow } from './lib/prompts.js';
import { SimpleMarkdownPreview, StatusBadge, Pill } from './components/ui.jsx';
import StoryBreak from './components/StoryBreak.jsx';
import StepOutline from './components/StepOutline.jsx';
import FunctionalPass from './components/FunctionalPass.jsx';
import ScriptDraft from './components/ScriptDraft.jsx';
import PolishQA from './components/PolishQA.jsx';
import ChapterArchitect from './components/ChapterArchitect.jsx';

import { PUSH_DELAY_MS, snapshotOf, hashOf, isFresh, loadCloud, saveCloud, deviceName, readRemote, writeRemote, decideOnOpen, statusText, readToken, writeToken } from './lib/cloudsync.js';
import { normalizeChaptersOnLoad } from './lib/storage.js';
import StageWorkspace, { CopyBtn } from './components/StageRead.jsx';
import { toText, chapterScript } from './lib/readtext.js';

const STAGE_VIEW = { architect: ChapterArchitect, break: StoryBreak, outline: StepOutline, functional: FunctionalPass, draft: ScriptDraft, polish: PolishQA };

export default function App() {
  // One source of truth. `stateRef` always holds the newest state, so a long run (Draft Next 3) reads what the
  // step before it just wrote instead of a stale render.
  const [state, setStateRaw] = useState(loadStateSafe);
  const stateRef = useRef(state);
  const setState = useCallback((u) => {
    const next = typeof u === 'function' ? u(stateRef.current) : u;
    stateRef.current = next;
    setStateRaw(next);
  }, []);

  const [view, setView] = useState('pipeline'); // pipeline | vault | read | io | audits
  const [stage, setStage] = useState('architect'); // architect | break | outline | functional | draft | polish
  const [selectedDocId, setSelectedDocId] = useState('canon-and-characters.md');
  const [docViewMode, setDocViewMode] = useState('preview'); // preview | edit
  const [showNewDocInput, setShowNewDocInput] = useState(false);
  const [newDocName, setNewDocName] = useState('');
  const [stageMode, setStageMode] = useState('edit'); // Edit | Read for Stages 1 to 5
  const [highlight, setHighlight] = useState(null); // { sceneId, idx }: the line Read Mode or an audit jumped to
  const [readScope, setReadScope] = useState('scene'); // scene | chapter
  const [readQaOpen, setReadQaOpen] = useState({});

  // Modals
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [showApiKey, setShowApiKey] = useState(false);
  const [newBannedWord, setNewBannedWord] = useState('');
  const [testConnState, setTestConnState] = useState({ status: 'idle', message: '', results: [] });
  const [pasteModalOpen, setPasteModalOpen] = useState(false);
  const [pasteText, setPasteText] = useState('');
  const [confirmModal, setConfirmModal] = useState(null);

  // Loading & feedback
  const [loadingStatus, setLoadingStatus] = useState('');
  const [errorBanner, setErrorBanner] = useState('');
  const [toast, setToast] = useState('');

  // Import / Export
  const [exportScope, setExportScope] = useState('chapter'); // scene | chapter | all
  const [exportFormat, setExportFormat] = useState('workshop'); // workshop | markdown | tsv | json
  const [copiedKey, setCopiedKey] = useState('');

  const vaultFileInputRef = useRef(null);
  const projectImportRef = useRef(null);

  useEffect(() => {
    saveStateSafe(state);
  }, [state]);

  // ==========================================================================
  // CLOUD COPY: pulled when the page opens, saved a few seconds after edits stop, never over progress this browser has not seen
  // ==========================================================================
  const [cloudStatus, setCloudStatus] = useState(() => (loadCloud().token ? 'checking' : 'off'));
  const [cloudWhen, setCloudWhen] = useState(() => loadCloud().base?.savedAt || '');
  const [cloudClash, setCloudClash] = useState(null);
  const cloudBusy = useRef(false);
  const cloudReady = useRef(false);
  const [cloudKick, setCloudKick] = useState(0);
  const [tokenDraft, setTokenDraft] = useState('');
  const [hasToken, setHasToken] = useState(() => !!readToken());
  const snapHash = useMemo(() => hashOf(JSON.stringify(snapshotOf(state))), [state.chapters, state.auditReports, state.activeChapterId]);

  const applyRemote = (remote) => {
    const cur = stateRef.current;
    const chapters = normalizeChaptersOnLoad(remote.project.chapters || cur.chapters);
    const next = { ...cur, chapters, auditReports: { trajectory: remote.project.auditReports?.trajectory || {}, storyline: remote.project.auditReports?.storyline || {} }, activeChapterId: chapters.some((c) => c.id === remote.project.activeChapterId) ? remote.project.activeChapterId : chapters[0]?.id || cur.activeChapterId };
    setState(() => next);
    saveCloud({ base: { sha: remote.sha, savedAt: remote.savedAt, device: remote.device }, syncedHash: hashOf(JSON.stringify(snapshotOf(next))), changedAt: '' });
    setCloudWhen(remote.savedAt);
    setCloudClash(null);
    setCloudStatus('saved');
  };

  const cloudPush = async (overSha = null) => {
    const c = loadCloud();
    if (!c.token || cloudBusy.current) return;
    cloudBusy.current = true;
    setCloudStatus('saving');
    try {
      const snap = snapshotOf(stateRef.current);
      const r = await writeRemote(c, snap, overSha !== null ? overSha : c.base?.sha || '', deviceName());
      if (r.conflict) {
        const remote = await readRemote(c);
        if (remote && (overSha === null ? remote.sha !== c.base?.sha : false)) {
          setCloudClash(remote);
          setCloudStatus('conflict');
        } else if (remote && overSha === null) {
          setCloudStatus('error');
        } else {
          setCloudStatus('error');
        }
      } else {
        saveCloud({ base: { sha: r.sha, savedAt: r.savedAt, device: deviceName() }, syncedHash: hashOf(JSON.stringify(snap)), changedAt: '' });
        setCloudWhen(r.savedAt);
        setCloudClash(null);
        setCloudStatus('saved');
      }
    } catch (e) {
      setCloudStatus('error');
    } finally {
      cloudBusy.current = false;
    }
  };

  // On open: compare with the cloud copy and pull, push or stop.
  useEffect(() => {
    const c = loadCloud();
    if (!c.token) return undefined;
    let cancelled = false;
    (async () => {
      try {
        const remote = await readRemote(c);
        if (cancelled) return;
        const fresh = isFresh(stateRef.current);
        const dirty = hashOf(JSON.stringify(snapshotOf(stateRef.current))) !== c.syncedHash;
        const act = decideOnOpen({ remote, base: c.base, dirty, fresh });
        if (act === 'pull') {
          applyRemote(remote);
          showToast(`Loaded the script from the cloud (saved ${new Date(remote.savedAt).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })} on ${remote.device}).`);
        } else if (act === 'conflict') {
          setCloudClash(remote);
          setCloudStatus('conflict');
        } else if (act === 'push') {
          cloudReady.current = true;
          await cloudPush(remote ? remote.sha : '');
        } else {
          setCloudStatus(remote ? 'saved' : 'idle');
        }
      } catch {
        if (!cancelled) setCloudStatus('error');
      } finally {
        cloudReady.current = true;
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [cloudKick]);

  // API Settings: keep the GitHub token on this device and start (or stop) the cloud copy at once.
  const saveGithubToken = () => {
    const v = tokenDraft.trim();
    if (!v) return;
    if (!writeToken(v)) {
      showToast('This browser would not keep the GitHub token (private or restricted storage).');
      return;
    }
    setTokenDraft('');
    setHasToken(true);
    cloudReady.current = false;
    setCloudClash(null);
    setCloudStatus('checking');
    setCloudKick((k) => k + 1);
    showToast('GitHub token saved on this device. Checking the cloud copy.');
  };
  const clearGithubToken = () => {
    writeToken('');
    setHasToken(false);
    setTokenDraft('');
    cloudReady.current = false;
    setCloudClash(null);
    setCloudStatus('off');
    setCloudKick((k) => k + 1);
    showToast('GitHub token removed from this device. The cloud copy is off here.');
  };

  // After edits stop for a few seconds, save. Paused while a clash waits for a choice.
  useEffect(() => {
    const c = loadCloud();
    if (!c.token || !cloudReady.current || cloudStatus === 'conflict' || cloudStatus === 'checking') return undefined;
    if (snapHash === c.syncedHash || isFresh(stateRef.current)) return undefined;
    saveCloud({ changedAt: c.changedAt || new Date().toISOString() });
    const t = window.setTimeout(() => cloudPush(), cloudStatus === 'error' ? 30000 : PUSH_DELAY_MS);
    return () => window.clearTimeout(t);
  }, [snapHash, cloudStatus]);

  const useCloudCopy = () => {
    downloadFile(`aot-script-studio-before-cloud-${new Date().toISOString().slice(0, 10)}.json`, JSON.stringify({ ...stateRef.current, settings: { ...stateRef.current.settings, apiKey: '', anthropicKey: '', openaiKey: '' } }, null, 2), 'application/json');
    applyRemote(cloudClash);
    showToast('Loaded the cloud copy. This browser\'s copy was downloaded first as a backup file.');
  };
  const keepMyCopy = () => cloudPush(cloudClash?.sha || '');

  // Load the seven hosted reference docs on startup (the merge keeps every local edit and upload).
  useEffect(() => {
    let cancelled = false;
    fetchHostedDocs().then(({ docs, failed }) => {
      if (cancelled) return;
      if (Object.keys(docs).length > 0) {
        setState((prev) => ({ ...prev, vaultDocs: mergeHostedDefaults(prev.vaultDocs, docs) }));
      }
      if (failed.length > 0) {
        setErrorBanner(`Could not load hosted reference file(s): ${failed.join(', ')}. Upload them in the Reference Library if needed.`);
      }
    });
    return () => {
      cancelled = true;
    };
  }, []);


  const handleSyncHostedDefaults = () => {
    setConfirmModal({
      title: 'Sync Hosted Defaults?',
      message:
        'This fetches the seven core reference docs from the website again and replaces your current text in those seven slots (edits and uploads included). Docs you added yourself are not touched.',
      confirmLabel: 'Sync Hosted Defaults',
      onConfirm: async () => {
        setConfirmModal(null);
        setErrorBanner('');
        setLoadingStatus('Fetching hosted reference docs...');
        try {
          const { docs, failed } = await fetchHostedDocs();
          if (failed.length === CORE_VAULT_DOCS.length) {
            throw new Error('Could not reach the hosted reference files. Nothing was changed.');
          }
          setState((prev) => ({ ...prev, vaultDocs: resetCoreToHosted(prev.vaultDocs, docs) }));
          const okCount = CORE_VAULT_DOCS.length - failed.length;
          showToast(
            failed.length
              ? `Synced ${okCount} of ${CORE_VAULT_DOCS.length}; failed: ${failed.join(', ')}.`
              : `Synced all ${CORE_VAULT_DOCS.length} hosted docs.`
          );
        } catch (err) {
          setErrorBanner(err.message || 'Sync failed.');
        } finally {
          setLoadingStatus('');
        }
      },
    });
  };

  const showToast = (msg) => {
    setToast(msg);
    window.clearTimeout(window.__aotToastTimer);
    window.__aotToastTimer = window.setTimeout(() => setToast(''), 3200);
  };

  // Derived: active chapter and scene
  const activeChapter = useMemo(() => {
    return state.chapters.find((c) => c.id === state.activeChapterId) || state.chapters[0];
  }, [state.chapters, state.activeChapterId]);

  const activeScene = useMemo(() => {
    if (!activeChapter || activeChapter.scenes.length === 0) return null;
    return activeChapter.scenes.find((s) => s.id === state.activeSceneId) || activeChapter.scenes[0];
  }, [activeChapter, state.activeSceneId]);

  const selectedDoc = useMemo(() => {
    return state.vaultDocs.find((d) => d.id === selectedDocId) || state.vaultDocs[0];
  }, [state.vaultDocs, selectedDocId]);

  const vaultStats = useMemo(() => {
    const loaded = state.vaultDocs.filter((d) => d.content.trim().length > 0);
    const injected = loaded.filter((d) => d.inject);
    const totalTokens = injected.reduce((acc, d) => acc + approxTokens(d.content), 0);
    const mandatoryMissing = MANDATORY_DOCS.filter((m) => !injected.some((d) => d.name.toLowerCase() === m.name)).map((m) => m.label);
    return { total: state.vaultDocs.length, loadedCount: loaded.length, injectedCount: injected.length, totalTokens, mandatoryMissing };
  }, [state.vaultDocs]);

  const activeBannedWords = useMemo(() => {
    const disabled = activeChapter?.disabledBannedWords || [];
    return (state.settings.bannedWords || []).filter((w) => !disabled.includes(w));
  }, [state.settings.bannedWords, activeChapter]);

  const genModelId = getActiveModelId(state.settings.genModelPreset, state.settings.genCustomModel);
  const auditModelId = getActiveModelId(state.settings.auditModelPreset, state.settings.auditCustomModel);
  const dials = state.settings.dials || DEFAULT_DIALS;
  const polishModelId = getActiveModelId(state.settings.polishModelPreset, state.settings.polishCustomModel);
  const gateCModelId = getActiveModelId(state.settings.gateCModelPreset, state.settings.gateCCustomModel);
  const api = {
    apiKey: state.settings.apiKey,
    anthropicKey: state.settings.anthropicKey,
    openaiKey: state.settings.openaiKey,
    genModelId,
    auditModelId,
    // stage4pipe1: the Auto-Polish Pass (clean-room Critic) and the reasoning effort of each role
    polishOn: state.settings.polishOn !== false,
    polishModelId,
    writerEffort: state.settings.writerEffort || DEFAULT_EFFORTS.writerEffort,
    plannerEffort: state.settings.plannerEffort || DEFAULT_EFFORTS.plannerEffort,
    polishEffort: state.settings.polishEffort || DEFAULT_EFFORTS.polishEffort,
    // ssarch1: Checkpoint C of the refinement loop and the loop cap.
    gateCModelId,
    gateCEffort: state.settings.gateCEffort || DEFAULT_EFFORTS.gateCEffort,
    maxRefinementLoops: state.settings.maxRefinementLoops || DEFAULT_REFINEMENT_LOOPS,
  };
  const keyGaps = missingKeys(api);

  // What the pipeline screens read on every render (all worked out in code, nothing stored).
  const playableMaps = useMemo(() => extractPlayableMaps(state.vaultDocs), [state.vaultDocs]);
  const mech = useMemo(() => (activeChapter ? mechanicalCheck(activeChapter, activeBannedWords) : []), [activeChapter, activeBannedWords]);
  const styleFlags = useMemo(() => (activeChapter ? styleFlagsOf(activeChapter, activeBannedWords) : []), [activeChapter, activeBannedWords]);
  const sync = useMemo(() => (activeChapter ? syncReport(activeChapter) : []), [activeChapter]);
  const status = useMemo(() => (activeChapter ? stageStatus(activeChapter, mech.length) : {}), [activeChapter, mech.length]);

  // The Prior Chapter Ending State follows the previous chapter's final locked scene until the user types their own.
  useEffect(() => {
    if (!activeChapter) return;
    const next = syncAutoPrior(state.chapters, activeChapter);
    if (next !== activeChapter) setState((prev) => ({ ...prev, chapters: prev.chapters.map((c) => (c.id === next.id ? syncAutoPrior(prev.chapters, c) : c)) }));
  }, [state.chapters, activeChapter]);

  // ==========================================================================
  // STATE UPDATERS
  // ==========================================================================

  const updateChapter = (chapterId, updater) => {
    setState((prev) => ({
      ...prev,
      chapters: prev.chapters.map((ch) => (ch.id === chapterId ? (typeof updater === 'function' ? updater(ch) : { ...ch, ...updater }) : ch)),
    }));
  };

  const setActiveSceneId = (id) => setState((prev) => (prev.activeSceneId === id ? prev : { ...prev, activeSceneId: id }));

  // One model run at a time: a status line while it works, and a named error when it stops.
  const run = async (label, fn) => {
    if (loadingStatus) return;
    setErrorBanner('');
    setLoadingStatus(label);
    try {
      await fn();
    } catch (err) {
      setErrorBanner(err?.message || 'Something went wrong.');
    } finally {
      setLoadingStatus('');
    }
  };

  const ctx = {
    chapter: activeChapter,
    chapters: state.chapters,
    vaultDocs: state.vaultDocs,
    maps: playableMaps,
    sync,
    mech,
    styleFlags,
    status,
    dials,
    bannedWords: activeBannedWords,
    api,
    busy: Boolean(loadingStatus),
    activeSceneId: activeScene?.id || '',
    highlight,
    setActiveSceneId: (id) => {
      setHighlight(null);
      setActiveSceneId(id);
    },
    getState: () => stateRef.current,
    getChapter: () => stateRef.current.chapters.find((c) => c.id === activeChapter.id),
    apply: (fn) => updateChapter(activeChapter.id, fn),
    updateChapterFields: (patch) => updateChapter(activeChapter.id, patch),
    run,
    setStage: (id) => goStage(id),
    setStatus: setLoadingStatus,
    toast: (m) => showToast(m),
    setError: setErrorBanner,
    confirm: (modal) =>
      setConfirmModal({
        ...modal,
        onConfirm: () => {
          setConfirmModal(null);
          modal.onConfirm();
        },
      }),
  };

  const goStage = (id) => {
    setStage(id);
    setView('pipeline');
  };

  // ==========================================================================
  // PROJECT IMPORT / EXPORT
  // ==========================================================================

  const handleExportProjectJSON = () => {
    const safeExport = { ...state, settings: { ...state.settings, apiKey: '', anthropicKey: '', openaiKey: '' }, exportedAt: new Date().toISOString() };
    downloadFile(`aot-script-studio-${new Date().toISOString().slice(0, 10)}.json`, JSON.stringify(safeExport, null, 2), 'application/json');
    showToast('Project JSON exported (API keys excluded).');
  };

  // Older project files load too: hydrateState gives every chapter a pipeline and keeps every scene and line.
  const handleImportProjectJSON = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || ''));
        if (!Array.isArray(parsed.chapters) || !Array.isArray(parsed.vaultDocs)) {
          throw new Error('Invalid AoT Script Studio project file.');
        }
        setState((prev) => hydrateState(parsed, { apiKey: prev.settings.apiKey, anthropicKey: prev.settings.anthropicKey, openaiKey: prev.settings.openaiKey }));
        // A file with empty or missing core docs gets the hosted ones, so the mandatory sources are never left blank.
        fetchHostedDocs().then(({ docs }) => {
          if (Object.keys(docs).length > 0) setState((prev) => ({ ...prev, vaultDocs: mergeHostedDefaults(prev.vaultDocs, docs) }));
        });
        setErrorBanner('');
        const lines = parsed.chapters.reduce((n, c) => n + (c.scenes || []).reduce((m, s) => m + (s.lines || []).length, 0), 0);
        showToast(`Imported "${file.name}" (${lines} lines kept).`);
      } catch (err) {
        setErrorBanner(`Import failed: ${err.message}`);
      }
    };
    reader.readAsText(file);
    e.target.value = '';
  };


  // ==========================================================================
  // VAULT HANDLERS
  // ==========================================================================

  const handleVaultUpload = async (e) => {
    const files = Array.from(e.target.files || []);
    if (files.length === 0) return;

    const readResults = await Promise.all(
      files.map(
        (file) =>
          new Promise((resolve) => {
            const r = new FileReader();
            r.onload = () => resolve({ name: file.name, text: String(r.result || '') });
            r.onerror = () => resolve({ name: file.name, text: '' });
            r.readAsText(file);
          })
      )
    );

    let lastDocId = selectedDocId;
    setState((prev) => {
      const nextDocs = [...prev.vaultDocs];
      for (const item of readResults) {
        const idx = nextDocs.findIndex(
          (d) => d.name.toLowerCase() === item.name.toLowerCase()
        );
        if (idx >= 0) {
          nextDocs[idx] = {
            ...nextDocs[idx],
            content: item.text,
            uploadedContent: item.text,
            inject: true,
            source: 'upload',
          };
          lastDocId = nextDocs[idx].id;
        } else {
          const newId = uid('doc');
          nextDocs.push({
            id: newId,
            name: item.name,
            core: false,
            content: item.text,
            uploadedContent: item.text,
            inject: true,
            source: 'upload',
          });
          lastDocId = newId;
        }
      }
      return { ...prev, vaultDocs: nextDocs };
    });

    setSelectedDocId(lastDocId);
    showToast(`Loaded ${readResults.length} file(s) into Reference Vault.`);
    e.target.value = '';
  };

  const handleAddNewDoc = () => {
    const trimmed = newDocName.trim();
    if (!trimmed) return;
    const finalName = /\.(md|txt)$/i.test(trimmed) ? trimmed : `${trimmed}.md`;
    const newId = uid('doc');
    setState((prev) => ({
      ...prev,
      vaultDocs: [
        ...prev.vaultDocs,
        {
          id: newId,
          name: finalName,
          core: false,
          content: '',
          uploadedContent: '',
          inject: true,
        },
      ],
    }));
    setSelectedDocId(newId);
    setDocViewMode('edit');
    setNewDocName('');
    setShowNewDocInput(false);
    showToast(`Created "${finalName}".`);
  };

  // ==========================================================================
  // CHAPTER SELECTION & PASTE IMPORT
  // ==========================================================================

  const handleSelectChapter = (chapterId) => {
    const ch = state.chapters.find((c) => c.id === chapterId);
    if (!ch) return;
    setState((prev) => ({ ...prev, activeChapterId: chapterId, activeSceneId: ch.scenes[0]?.id || '' }));
    setHighlight(null);
  };

  // Paste a Workshop packet or plain SPEAKER: text lines. An empty active scene takes the lines; otherwise a new
  // beat card and scene row are made for them (one beat is one scene).
  const handleImportPastedScript = () => {
    if (!pasteText.trim()) return;
    const { sceneId, lines } = parseWorkshopText(pasteText);
    if (lines.length === 0) {
      showToast('Could not find any lines to import.');
      return;
    }
    const speakers = Array.from(new Set(lines.map((l) => l.speaker.trim()).filter(Boolean)));
    const target = activeScene && activeScene.lines.length === 0 ? activeScene.id : null;
    let createdId = '';
    updateChapter(activeChapter.id, (ch) => {
      let next = ch;
      let key = target;
      if (!key) {
        const title = sceneId ? `Imported ${sceneId}` : `Imported scene ${ch.scenes.length + 1}`;
        next = addBeat(next, null, { header: title, bullets: [`${lines.length} pasted line${lines.length === 1 ? '' : 's'}: ${speakers.join(', ') || 'no speakers named'}.`] });
        const beat = next.pipeline.beats[next.pipeline.beats.length - 1];
        next = applyRow(next, beat.id, { title, who: speakers.map((n) => ({ name: n, why: '' })), wayfinding: 'Stay in current area' }, playableMaps);
        key = next.scenes.find((s) => s.beatId === beat.id).id;
      }
      createdId = key;
      next = { ...next, scenes: next.scenes.map((s) => (s.id === key ? { ...s, sceneId: sceneId && !next.scenes.some((x) => x.id !== key && x.sceneId === sceneId) ? sceneId : s.sceneId, lines } : s)) };
      return markDraftSynced(next, key);
    });
    if (createdId) setActiveSceneId(createdId);
    showToast(`Imported ${lines.length} lines${sceneId ? ` into ${sceneId}` : ''}.`);
    setPasteText('');
    setPasteModalOpen(false);
    goStage('draft');
  };


  // ==========================================================================
  // API TEST CONNECTION
  // ==========================================================================

  const handleTestConnection = async () => {
    setTestConnState({ status: 'loading', message: 'Testing connection...', results: [] });
    const results = await testConnections(api);
    const bad = results.filter((r) => !r.ok).length;
    setTestConnState({ status: bad ? 'error' : 'success', message: bad ? `${bad} of ${results.length} failed.` : 'All active providers connected.', results });
  };

  // ==========================================================================
  // CHAPTER AUDITS (whole-chapter and cross-chapter story checks)
  // ==========================================================================

  const serializeChapterForAudit = (chapter) => {
    const states = chainStates(chapter, priorOf(chapter));
    const scenesText = chapter.scenes
      .map((sc, idx) => {
        const script = sc.lines.length > 0 ? numberedScript(sc.lines).split('\n').map((x) => `  ${x}`).join('\n') : '  (No lines written yet; judge from the scene row)';
        return `--- SCENE ${idx + 1}: ${sc.sceneId} ---\n${formatLedgerRow(sc, states[idx], { knownMax: 600 })}${sc.summary ? `\nFUNCTIONAL SUMMARY: ${sc.summary}` : ''}\nSCRIPT:\n${script}`;
      })
      .join('\n\n');
    return `CHAPTER ${chapter.number}: ${chapter.label} | ${chapter.title}\nARC GOAL: ${chapter.purpose || '(None)'}\n\n${scenesText}`;
  };


  const auditDocs = () => {
    const get = (n) => state.vaultDocs.find((d) => d.name.toLowerCase() === n)?.content?.trim() || '';
    return { thread: get('story-thread.md'), canon: get('canon-and-characters.md') };
  };

  // CROSS-CHAPTER TIE-IN AUDIT (auditReports.trajectory.all)
  const handleRunTrajectoryAudit = async () => {
    const populated = state.chapters.filter((c) => c.scenes.length > 0);
    if (populated.length === 0) {
      setErrorBanner('No chapter has scenes yet. Build at least one Step Outline (Stage 2) before running the Cross-Chapter Tie-In Audit.');
      return;
    }
    const { thread, canon } = auditDocs();
    if (!thread) {
      setErrorBanner('Stopped. story-thread.md is not loaded. Open Reference Library and press Sync Hosted Defaults.');
      return;
    }
    setErrorBanner('');
    setLoadingStatus('Compiling every populated chapter...');
    try {
      const unbuilt = state.chapters.filter((c) => c.scenes.length === 0 && c.number <= 20).map((c) => c.number);
      const prompt = [
        'You are the Lead Story Editor of the family comedy JRPG "The Adventures of Tom" (20 chapters + 1 bonus). Run a strict CROSS-CHAPTER TIE-IN AUDIT.',
        'Sources: the BUILT CHAPTERS below are what exists. For chapters with no scenes yet, story-thread.md is the plan. canon-and-characters.md is canon. Treat story-thread.md as the authority on the mystery, the frozen object and the camera rules.',
        '',
        'CHECK 1, ESCALATION CURVE: Does the frozen object get physically bigger in every chapter through Chapter 11? Give one entry per chapter 1 to 11 with the object size in that chapter, whether it is bigger than the previous chapter, and the source (built or story-thread). Flag any chapter where it stays the same, shrinks or is not stated.',
        'CHECK 2, SETUP AND PAYOFF LEDGER: track every planted clue (at minimum: flashbulbs, gold teeth, Clara at school, Penny\'s roof hole, Tom\'s foil beats, plus any other plant you find). For each: where it is planted, where it pays off, and a status. PAID_OFF = planted and resolved. OPEN = planted, payoff is in a later chapter per the story thread. DANGLING = planted with no payoff anywhere in the plan. UNEARNED = a payoff with no plant. Give a concrete fix for DANGLING and UNEARNED.',
        'CHECK 3, CONTRADICTIONS: flag cross-chapter mismatches: wrong coast (Long Island vs Los Angeles), wrong party roster for a chapter, contradictory boss or block rules, or anything else that contradicts another chapter or canon. Use the exact scene id when you can, else an empty string.',
        'Be specific and unsentimental. Do not invent problems; an empty list is correct when there are none.',
        '',
        `=== story-thread.md ===\n${thread}\n=== END story-thread.md ===`,
        '',
        `=== canon-and-characters.md ===\n${canon || '(not loaded)'}\n=== END canon-and-characters.md ===`,
        '',
        `=== BUILT CHAPTERS (${populated.map((c) => c.number).join(', ')}) ===`,
        populated.map((c) => serializeChapterForAudit(c)).join('\n\n=========\n\n'),
        '=== END BUILT CHAPTERS ===',
        '',
        `UNBUILT CHAPTERS (use story-thread.md only): ${unbuilt.length ? unbuilt.join(', ') : 'none'}`,
        '',
        'Return strict JSON only.',
      ].join('\n');

      setLoadingStatus(`Running Cross-Chapter Tie-In Audit with ${auditModelId}...`);
      const raw = await callModelJSON({
        api,
        modelId: auditModelId,
        prompt,
        schema: TRAJECTORY_AUDIT_SCHEMA,
        temperature: 0.2,
      });
      const report = finalizeTrajectoryReport(raw);
      setState((prev) => ({
        ...prev,
        auditReports: {
          ...prev.auditReports,
          trajectory: {
            ...prev.auditReports.trajectory,
            all: {
              ...report,
              ranAt: new Date().toLocaleTimeString(),
              model: auditModelId,
              chaptersAudited: populated.map((c) => c.number),
            },
          },
        },
      }));
      showToast(`Cross-Chapter Tie-In Audit complete (${report.overallStatus}).`);
    } catch (err) {
      setErrorBanner(err.message || 'Cross-Chapter Tie-In Audit failed.');
    } finally {
      setLoadingStatus('');
    }
  };

  // SINGLE-CHAPTER COHERENCE AUDIT (auditReports.storyline[chapterId])
  const handleRunStorylineAudit = async () => {
    if (!activeChapter || activeChapter.scenes.length === 0) {
      setErrorBanner('This chapter has no scenes yet. Build its Step Outline (Stage 2) before auditing.');
      return;
    }
    const { thread, canon } = auditDocs();
    if (!thread) {
      setErrorBanner('Stopped. story-thread.md is not loaded. Open Reference Library and press Sync Hosted Defaults.');
      return;
    }
    setErrorBanner('');
    setLoadingStatus('Compiling chapter, story thread and canon...');
    try {
      const prompt = [
        `You are a harsh, precise story editor grading ONE chapter (${activeChapter.label}) of the family comedy JRPG "The Adventures of Tom" for coherence. Grade on 4 strict checks. Do not be generous; a chapter that merely avoids contradictions is not a 10.`,
        '',
        'CHECK 1, MYTHOLOGY ALIGNMENT: Does every monster, boss, orange cube, grey patch, flashbulb and coin follow the camera\'s physical rules in story-thread.md? Flag anything random or unexplained.',
        'CHECK 2, INTERNAL CAUSE AND EFFECT: Do scene transitions, character decisions and stakes make sense on their own, without outside knowledge?',
        'CHECK 3, TIE-IN VALUE: How specifically does this chapter advance the main mystery (camera, Julian, Clara) or Tom\'s foil arc? Flag filler scenes that do not earn their keep.',
        'CHECK 4, KNOWLEDGE GATE: Does anyone know too much too early, or ignore something they should already know at this point?',
        '',
        'For each check give status (PASS, WARN, FAIL), a 1 to 10 score and a short analysis. Give an overall status, a 1 to 10 coherenceScore and a summary. Then list issues using the exact Scene IDs from the chapter: whatFeelsBroken (what feels random or broken), concreteFix (a specific change), which check it belongs to, severity, and lineNumber (1-based, or 0 when it is about the whole scene). Return an empty issues list only if there is truly nothing to fix.',
        '',
        `=== story-thread.md ===\n${thread}\n=== END story-thread.md ===`,
        '',
        `=== canon-and-characters.md ===\n${canon || '(not loaded)'}\n=== END canon-and-characters.md ===`,
        '',
        '=== CHAPTER TO GRADE (scene rows, state carried in, summaries, scripts) ===',
        serializeChapterForAudit(activeChapter),
        '=== END CHAPTER ===',
        '',
        'Return strict JSON only.',
      ].join('\n');

      setLoadingStatus(`Running Chapter Coherence Audit with ${auditModelId}...`);
      const raw = await callModelJSON({
        api,
        modelId: auditModelId,
        prompt,
        schema: STORYLINE_AUDIT_SCHEMA,
        temperature: 0.2,
      });
      const report = finalizeStorylineReport(raw);
      setState((prev) => ({
        ...prev,
        auditReports: {
          ...prev.auditReports,
          storyline: {
            ...prev.auditReports.storyline,
            [activeChapter.id]: {
              ...report,
              ranAt: new Date().toLocaleTimeString(),
              model: auditModelId,
            },
          },
        },
      }));
      showToast(`Chapter Coherence Audit complete (${report.overallStatus}, ${report.coherenceScore}/10).`);
    } catch (err) {
      setErrorBanner(err.message || 'Chapter Coherence Audit failed.');
    } finally {
      setLoadingStatus('');
    }
  };

  // Jump from a cross-chapter finding to a scene in any chapter (it opens in Stage 4).
  const handleJumpToChapterScene = (chapterNumber, sceneIdStr) => {
    const ch =
      state.chapters.find((c) => c.scenes.some((s) => s.sceneId.toLowerCase() === (sceneIdStr || '').toLowerCase())) ||
      state.chapters.find((c) => c.number === chapterNumber);
    if (!ch) return;
    const sc = ch.scenes.find((s) => s.sceneId.toLowerCase() === (sceneIdStr || '').toLowerCase()) || ch.scenes[0];
    setState((prev) => ({ ...prev, activeChapterId: ch.id, activeSceneId: sc?.id || '' }));
    setHighlight(null);
    goStage('draft');
  };

  const scrollToLine = (idx) => {
    window.setTimeout(() => {
      const el = document.getElementById(`line-card-${idx}`);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 200);
  };

  // Read Mode: click a line to open it in Stage 4 for editing.
  const handleEditFromRead = (sceneInternalId, idx) => {
    setState((prev) => ({ ...prev, activeSceneId: sceneInternalId }));
    setHighlight({ sceneId: sceneInternalId, idx });
    goStage('draft');
    scrollToLine(idx);
  };

  const handleJumpToIssue = (sceneIdStr, lineNumber) => {
    if (!activeChapter) return;
    const match = activeChapter.scenes.find((s) => s.sceneId.toLowerCase() === (sceneIdStr || '').toLowerCase());
    if (match) setState((prev) => ({ ...prev, activeSceneId: match.id }));
    goStage('draft');
    if (match && lineNumber && lineNumber > 0) {
      setHighlight({ sceneId: match.id, idx: lineNumber - 1 });
      scrollToLine(lineNumber - 1);
    } else {
      setHighlight(null);
    }
  };

  // ==========================================================================
  // EXPORT OUTPUT
  // ==========================================================================

  const exportOutput = useMemo(() => {
    if (exportFormat === 'json') {
      return JSON.stringify({ ...state, settings: { ...state.settings, apiKey: '', anthropicKey: '', openaiKey: '' } }, null, 2);
    }

    const targetScenes =
      exportScope === 'scene'
        ? activeScene
          ? [{ chapter: activeChapter, scene: activeScene }]
          : []
        : exportScope === 'chapter'
        ? (activeChapter?.scenes || []).map((scene) => ({ chapter: activeChapter, scene }))
        : state.chapters.flatMap((ch) => ch.scenes.filter((sc) => sc.lines.length > 0).map((scene) => ({ chapter: ch, scene })));

    if (targetScenes.length === 0) {
      return '// No written scenes in the selected scope yet.';
    }

    if (exportFormat === 'workshop') {
      return targetScenes.map(({ scene }) => formatWorkshopScene(scene)).join('\n\n');
    }
    if (exportFormat === 'tsv') {
      return formatTsvRows(targetScenes.map(({ scene }) => scene));
    }

    let lastChId = '';
    const blocks = [];
    for (const { chapter, scene } of targetScenes) {
      if (chapter.id !== lastChId) {
        blocks.push(`# ${chapter.label}: ${chapter.title}`);
        if (chapter.purpose) blocks.push(`> *Arc Goal:* ${chapter.purpose}`);
        lastChId = chapter.id;
      }
      blocks.push(formatMarkdownScene(scene));
    }
    return blocks.join('\n\n');
  }, [exportFormat, exportScope, state, activeChapter, activeScene]);

  const handleCopyExport = async () => {
    const ok = await copyTextSafe(exportOutput);
    if (ok) {
      setCopiedKey(exportFormat);
      window.setTimeout(() => setCopiedKey(''), 2000);
      showToast('Copied to clipboard.');
    } else {
      setErrorBanner('Could not copy automatically. Select the preview text by hand.');
    }
  };

  const handleDownloadExport = () => {
    const ext = { json: 'json', markdown: 'md', tsv: 'tsv', workshop: 'txt' }[exportFormat];
    const base = exportFormat === 'json' ? 'aot-script-studio' : exportScope === 'scene' ? activeScene?.sceneId || 'scene' : exportScope === 'chapter' ? activeChapter?.id || 'chapter' : 'aot-all-chapters';
    downloadFile(`${base}-${exportFormat}.${ext}`, exportOutput, exportFormat === 'json' ? 'application/json' : 'text/plain;charset=utf-8');
    showToast(`Downloaded ${base}-${exportFormat}.${ext}`);
  };

  const activeTrajectoryReport = state.auditReports.trajectory.all?.schema === AUDIT_SCHEMA_VERSION ? state.auditReports.trajectory.all : null;
  const storylineRaw = state.auditReports.storyline[activeChapter?.id];
  const activeStorylineReport = storylineRaw?.schema === AUDIT_SCHEMA_VERSION ? storylineRaw : null;

  // Read Mode's QA pill for one scene: the mechanical errors and the audit findings, worked out now.
  const sceneQa = (sc) => {
    if (!sc.lines.length) return null;
    const m = mech.filter((e) => e.sceneKey === sc.id).map((e) => `L${e.lineIndex + 1} (${e.speaker || 'n/a'}): ${e.message}`);
    const a = (sc.audit?.issues || []).map((x) => `${x.lineNumber ? `L${x.lineNumber}` : 'Scene'} ${x.mode}: ${x.problem}`);
    const notes = [...m, ...a];
    const label = notes.length ? `QA: ${notes.length} to fix` : sc.audit?.passed ? 'QA: clean' : 'Mechanical: clean';
    return { notes, passed: notes.length === 0, label };
  };

  const StageView = STAGE_VIEW[stage];
  const NAV = [
    { id: 'vault', label: 'Reference Library', icon: BookOpen },
    { id: 'read', label: 'Read Mode', icon: Eye },
    { id: 'io', label: 'Import / Export', icon: ArrowDownUp },
    { id: 'audits', label: 'Audits', icon: ShieldCheck },
  ];

  // ==========================================================================
  // RENDER
  // ==========================================================================

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-indigo-500/30">
      <input ref={vaultFileInputRef} type="file" multiple accept=".md,.txt,text/markdown,text/plain" onChange={handleVaultUpload} className="hidden" />
      <input ref={projectImportRef} type="file" accept=".json,application/json" onChange={handleImportProjectJSON} className="hidden" data-testid="project-import-input" />
      <datalist id="aot-cast-datalist">
        {QUICK_CAST.map((c) => (
          <option key={c} value={c} />
        ))}
      </datalist>

      <header className="sticky top-0 z-30 bg-slate-950/95 backdrop-blur border-b border-slate-800/90">
        {/* Slim top utility bar: chapter on the left, utilities on the right */}
        <div className="max-w-7xl mx-auto px-4 h-11 flex items-center justify-between gap-3" data-testid="top-bar">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-6 h-6 rounded-md bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shrink-0">
              <Clapperboard className="w-3.5 h-3.5 text-white" />
            </div>
            <span className="hidden sm:inline text-xs font-bold tracking-tight text-white whitespace-nowrap">Script Studio</span>
            <select
              value={activeChapter.id}
              onChange={(e) => handleSelectChapter(e.target.value)}
              aria-label="Chapter"
              data-testid="chapter-select"
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1 text-xs font-semibold text-white focus:outline-none focus:border-indigo-400 min-w-0 max-w-[9.5rem] sm:max-w-[16rem]"
            >
              {state.chapters.map((ch) => (
                <option key={ch.id} value={ch.id}>
                  {ch.label}
                  {ch.title && ch.title !== ch.label ? `: ${ch.title}` : ''}
                  {ch.scenes.length ? ` (${ch.scenes.length} scenes)` : ''}
                </option>
              ))}
            </select>
          </div>
          <button
            type="button"
            onClick={() => (cloudStatus === 'off' || cloudStatus === 'error') && setSettingsOpen(true)}
            data-testid="cloud-chip"
            data-status={cloudStatus}
            title={cloudStatus === 'off' ? 'Open API Settings and paste the GitHub token once on this device. Script Studio then syncs by itself.' : cloudStatus === 'conflict' ? 'The cloud has progress this browser has not seen.' : 'Your script is kept in the cloud on the studio branch of the repo.'}
            className={`hidden sm:inline-flex shrink-0 items-center gap-1.5 px-2 py-1 rounded-md text-[11px] font-medium border ${cloudStatus === 'off' || cloudStatus === 'error' ? 'cursor-pointer hover:bg-slate-800/60' : 'cursor-default'} ${cloudStatus === 'conflict' ? 'text-amber-300 border-amber-500/50 bg-amber-500/10' : cloudStatus === 'error' ? 'text-rose-300 border-rose-500/40' : cloudStatus === 'saved' ? 'text-emerald-300 border-emerald-500/30' : 'text-slate-400 border-slate-800'}`}
          >
            {statusText(cloudStatus, cloudWhen) || 'Cloud: ready'}
          </button>
          <nav className="flex items-center gap-0.5 shrink-0" aria-label="Utilities">
            {NAV.map((n) => {
              const Icon = n.icon;
              const on = view === n.id;
              return (
                <button
                  key={n.id}
                  type="button"
                  onClick={() => setView(on ? 'pipeline' : n.id)}
                  data-testid={`nav-${n.id}`}
                  aria-pressed={on}
                  className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-medium whitespace-nowrap transition ${on ? 'bg-slate-800 text-white' : 'text-slate-400 hover:text-slate-100'}`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span className="hidden md:inline">{n.label}</span>
                  {n.id === 'vault' && vaultStats.mandatoryMissing.length > 0 && <span className="w-1.5 h-1.5 rounded-full bg-rose-400" title="A mandatory source is missing" />}
                </button>
              );
            })}
            <button
              type="button"
              onClick={() => setSettingsOpen(true)}
              data-testid="nav-settings"
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-medium whitespace-nowrap text-slate-400 hover:text-slate-100 transition"
            >
              <span className={`w-1.5 h-1.5 rounded-full ${!keyGaps.length ? (testConnState.status === 'success' ? 'bg-emerald-400' : 'bg-amber-400') : 'bg-rose-400'}`} />
              <Settings className="w-3.5 h-3.5" />
              <span className="hidden md:inline">API Settings</span>
            </button>
          </nav>
        </div>

        {/* Primary journey stepper */}
        <div className="border-t border-slate-800/80 bg-slate-950">
          <div className="max-w-7xl mx-auto px-4 py-1.5 flex items-stretch gap-1 overflow-x-auto" role="tablist" aria-label="Writing stages" data-testid="stepper">
            {STAGES.map((s, i) => {
              const on = view === 'pipeline' && stage === s.id;
              return (
                <React.Fragment key={s.id}>
                  {i > 0 && <ChevronRight className="hidden lg:block w-3.5 h-3.5 text-slate-700 self-center shrink-0" />}
                  <button
                    type="button"
                    role="tab"
                    aria-selected={on}
                    onClick={() => goStage(s.id)}
                    data-testid={`step-${s.id}`}
                    data-status={status[s.id]}
                    className={`flex items-center gap-1.5 lg:gap-2 px-2 lg:px-3 py-1.5 rounded-lg text-xs whitespace-nowrap border transition ${on ? 'bg-slate-900 border-indigo-500/70 text-white' : 'border-transparent text-slate-400 hover:text-slate-100 hover:bg-slate-900/70'}`}
                  >
                    <span className="font-semibold">
                      {s.n}. {s.label}
                    </span>
                    <Pill status={status[s.id]} />
                  </button>
                </React.Fragment>
              );
            })}
          </div>
        </div>
      </header>


      {/* LOADING & ERROR BANNERS */}
      {loadingStatus && (
        <div data-testid="loading-banner" className="bg-indigo-950/95 border-b border-indigo-500/40 px-4 py-2.5">
          <div className="max-w-7xl mx-auto flex items-center gap-2.5 text-xs sm:text-sm text-indigo-200">
            <Loader2 className="w-4 h-4 animate-spin text-indigo-400 shrink-0" />
            <span className="font-medium">{loadingStatus}</span>
          </div>
        </div>
      )}

      {errorBanner && (
        <div data-testid="error-banner" data-state="blocked" className="bg-rose-950/95 border-b border-rose-500/40 px-4 py-2.5">
          <div className="max-w-7xl mx-auto flex items-start justify-between gap-3 text-xs sm:text-sm text-rose-200">
            <div className="flex items-start gap-2">
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
              <span className="break-words">{asBlocked(errorBanner)}</span>
            </div>
            <button onClick={() => setErrorBanner('')} className="text-rose-300 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {/* TOAST */}
      {toast && (
        <div data-testid="toast" className="pointer-events-none fixed top-24 right-5 z-50 max-w-[calc(100vw-2.5rem)] bg-slate-900 border border-indigo-500/40 text-slate-100 px-4 py-2.5 rounded-xl shadow-2xl flex items-center gap-2 text-xs sm:text-sm">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{toast}</span>
        </div>
      )}

      <main className="max-w-7xl mx-auto px-4 py-5">
        {/* ================================================================ */}
        {/* THE ACTIVE STAGE (the whole workspace belongs to it)             */}
        {/* ================================================================ */}
        {cloudClash && (
          <div className="mb-4 rounded-xl border border-amber-500/50 bg-amber-950/30 px-4 py-3 text-sm text-amber-100" data-testid="cloud-clash">
            <p className="font-semibold">The cloud has progress this browser has not seen. Nothing was overwritten.</p>
            <p className="mt-1 text-xs text-amber-200/80">
              Cloud copy: saved {new Date(cloudClash.savedAt).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })} on {cloudClash.device || 'another device'}. This browser: {loadCloud().changedAt ? `last changed ${new Date(loadCloud().changedAt).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })}` : 'has its own unsaved work'}.
            </p>
            <div className="mt-2 flex flex-wrap gap-2">
              <button type="button" onClick={useCloudCopy} data-testid="cloud-use" className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 text-white hover:bg-indigo-500">Use the cloud copy (this browser's copy downloads first)</button>
              <button type="button" onClick={keepMyCopy} data-testid="cloud-keep" className="px-3 py-1.5 rounded-lg text-xs font-semibold border border-amber-500/50 text-amber-100 hover:bg-amber-500/10">Keep this browser's copy and replace the cloud</button>
            </div>
          </div>
        )}
        {view === 'pipeline' && activeChapter && (
          <>
            {keyGaps.length > 0 && (
              <p className="mb-4 text-[11px] text-slate-400" data-testid="key-hint">
                No {keyGaps.map((k) => PROVIDERS[k].label).join(' or ')} API key yet for the selected model. Open <button type="button" className="text-indigo-300 underline" onClick={() => setSettingsOpen(true)}>API Settings</button> to add one. Everything typed by hand works without it.
              </p>
            )}
            {activeChapter.pipeline.legacy && !activeChapter.pipeline.approved.break && (
              <p className="mb-4 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2.5 text-xs text-slate-300" data-testid="legacy-note">
                This chapter came from an older save. Every scene and line is kept (see Stage 4 and Read Mode). Each old scene is one beat card here: review and approve Stages 1 to 3 to generate again.
              </p>
            )}
            <StageWorkspace stage={stage} ctx={ctx} mode={stageMode} setMode={setStageMode}>
              <StageView ctx={ctx} />
            </StageWorkspace>
          </>
        )}

        {/* ================================================================ */}
        {/* REFERENCE LIBRARY (VAULT)                                         */}
        {/* ================================================================ */}
        {view === 'vault' && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/70 border border-slate-800 rounded-xl p-4">
              <div>
                <h2 className="text-base font-semibold text-white">Reference Library (Vault)</h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  The storage library. A stage reads only the small extract it needs from here, never the whole library in one call. The three docs marked Mandatory must stay loaded and checked, or every stage stops with an error.
                </p>
                <p className="text-[11px] text-slate-500 mt-1" data-testid="vault-stats">
                  {vaultStats.injectedCount}/{vaultStats.total} active (~{vaultStats.totalTokens.toLocaleString()} tok stored)
                  {vaultStats.mandatoryMissing.length > 0 && <span className="text-rose-300"> · Not ready: {vaultStats.mandatoryMissing.join(', ')}</span>}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleSyncHostedDefaults}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                  title="Reset the 7 core slots to the latest hosted files"
                >
                  <RefreshCw className="w-3.5 h-3.5 text-slate-400" />
                  Sync Hosted Defaults
                </button>
                <button
                  onClick={() => vaultFileInputRef.current?.click()}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white transition"
                >
                  <Upload className="w-3.5 h-3.5" />
                  Upload .md / .txt
                </button>
                <button
                  onClick={() => setShowNewDocInput((v) => !v)}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                >
                  <Plus className="w-3.5 h-3.5" />
                  Add Doc
                </button>
              </div>
            </div>

            {showNewDocInput && (
              <div className="flex items-center gap-2 bg-slate-900 border border-indigo-500/40 rounded-xl p-3">
                <input
                  type="text"
                  value={newDocName}
                  onChange={(e) => setNewDocName(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleAddNewDoc()}
                  placeholder="e.g. ch5-notes.md"
                  className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-indigo-400"
                />
                <button
                  onClick={handleAddNewDoc}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white"
                >
                  Create
                </button>
                <button
                  onClick={() => setShowNewDocInput(false)}
                  className="p-1.5 text-slate-400 hover:text-white"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
              <div className="lg:col-span-4 space-y-2">
                {state.vaultDocs.map((doc) => {
                  const isLoaded = doc.content.trim().length > 0;
                  const isSelected = selectedDoc?.id === doc.id;
                  return (
                    <div
                      key={doc.id}
                      onClick={() => setSelectedDocId(doc.id)}
                      className={`cursor-pointer rounded-xl p-3 border transition ${
                        isSelected
                          ? 'bg-slate-900 border-indigo-500/60'
                          : 'bg-slate-900/40 border-slate-800 hover:border-slate-700'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2 min-w-0">
                          <input
                            type="checkbox"
                            checked={doc.inject}
                            onClick={(e) => e.stopPropagation()}
                            onChange={(e) => {
                              const checked = e.target.checked;
                              setState((prev) => ({
                                ...prev,
                                vaultDocs: prev.vaultDocs.map((d) =>
                                  d.id === doc.id ? { ...d, inject: checked } : d
                                ),
                              }));
                            }}
                            title="Inject: let the stages and audits read this doc"
                            className="rounded border-slate-600 bg-slate-950 text-indigo-500"
                          />
                          <span className="text-xs sm:text-sm font-mono font-medium text-slate-100 truncate">
                            {doc.name}
                          </span>
                          {MANDATORY_DOCS.some((m) => m.name === doc.name.toLowerCase()) && (
                            <span className="shrink-0 text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-200 border border-indigo-500/40">Mandatory</span>
                          )}
                        </div>
                        <span
                          className={`shrink-0 text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full border ${
                            isLoaded
                              ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                              : 'bg-slate-800 text-slate-500 border-slate-700'
                          }`}
                        >
                          {isLoaded ? 'Loaded' : 'Empty'}
                        </span>
                      </div>

                      <div className="flex items-center justify-between mt-1.5 pl-6 text-[11px] text-slate-500">
                        <span>
                          {doc.content.length.toLocaleString()} ch · ~
                          {approxTokens(doc.content).toLocaleString()} tok
                        </span>
                        {!doc.core && (
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              setState((prev) => ({
                                ...prev,
                                vaultDocs: prev.vaultDocs.filter((d) => d.id !== doc.id),
                              }));
                            }}
                            className="text-slate-500 hover:text-rose-400"
                            title="Delete custom doc"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="lg:col-span-8 bg-slate-900/60 border border-slate-800 rounded-xl flex flex-col overflow-hidden min-h-[500px]">
                {selectedDoc && (
                  <>
                    <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 border-b border-slate-800 bg-slate-900">
                      <div className="flex items-center gap-2">
                        <FileText className="w-4 h-4 text-indigo-400" />
                        <span className="font-mono text-sm font-semibold text-white">
                          {selectedDoc.name}
                        </span>
                        {selectedDoc.uploadedContent &&
                          selectedDoc.content !== selectedDoc.uploadedContent && (
                            <span className="text-[10px] px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/30">
                              Edited
                            </span>
                          )}
                      </div>

                      <div className="flex items-center gap-2">
                        {selectedDoc.uploadedContent &&
                          selectedDoc.content !== selectedDoc.uploadedContent && (
                            <button
                              onClick={() => {
                                setState((prev) => ({
                                  ...prev,
                                  vaultDocs: prev.vaultDocs.map((d) =>
                                    d.id === selectedDoc.id
                                      ? { ...d, content: d.uploadedContent }
                                      : d
                                  ),
                                }));
                                showToast(`Reverted ${selectedDoc.name}.`);
                              }}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-amber-300 border border-slate-700"
                            >
                              <RotateCcw className="w-3.5 h-3.5" />
                              Revert
                            </button>
                          )}

                        <div className="inline-flex rounded-lg bg-slate-950 p-0.5 border border-slate-800">
                          <button
                            onClick={() => setDocViewMode('preview')}
                            className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition ${
                              docViewMode === 'preview'
                                ? 'bg-indigo-600 text-white'
                                : 'text-slate-400 hover:text-white'
                            }`}
                          >
                            <Eye className="w-3.5 h-3.5" /> Preview
                          </button>
                          <button
                            onClick={() => setDocViewMode('edit')}
                            className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition ${
                              docViewMode === 'edit'
                                ? 'bg-indigo-600 text-white'
                                : 'text-slate-400 hover:text-white'
                            }`}
                          >
                            <Edit3 className="w-3.5 h-3.5" /> Edit
                          </button>
                        </div>
                      </div>
                    </div>

                    <div className="flex-1 p-4 overflow-y-auto">
                      {docViewMode === 'preview' ? (
                        <SimpleMarkdownPreview content={selectedDoc.content} />
                      ) : (
                        <textarea
                          value={selectedDoc.content}
                          onChange={(e) => {
                            const val = e.target.value;
                            setState((prev) => ({
                              ...prev,
                              vaultDocs: prev.vaultDocs.map((d) =>
                                d.id === selectedDoc.id ? { ...d, content: val } : d
                              ),
                            }));
                          }}
                          placeholder={`Paste or write ${selectedDoc.name} here...`}
                          className="w-full h-[450px] bg-slate-950 border border-slate-800 rounded-lg p-3.5 font-mono text-xs sm:text-sm text-slate-200 leading-relaxed focus:outline-none focus:border-indigo-500 resize-y"
                        />
                      )}
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        )}


        {/* ================================================================ */}
        {/* READ MODE                                                       */}
        {/* ================================================================ */}
        {view === 'read' && activeChapter && (() => {
          const readScenes = readScope === 'chapter' ? activeChapter.scenes : activeScene ? [activeScene] : [];
          const sceneIdx = activeChapter.scenes.findIndex((sc) => sc.id === activeScene?.id);
          return (
            <div className="max-w-2xl mx-auto" data-testid="read-view">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-6 text-xs">
                <div className="inline-flex bg-slate-900 p-0.5 rounded-lg border border-slate-800">
                  {[['scene', 'Current Scene'], ['chapter', 'Full Chapter']].map(([id, label]) => (
                    <button
                      key={id}
                      onClick={() => setReadScope(id)}
                      className={`px-3 py-1 rounded-md font-medium transition ${readScope === id ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-slate-100'}`}
                    >
                      {label}
                    </button>
                  ))}
                </div>
                <CopyBtn label="Copy Full Chapter Script" testId="copy-chapter-script" primary ctx={ctx} text={() => toText(chapterScript(activeChapter))} />
                {readScope === 'scene' && activeChapter.scenes.length > 1 && (
                  <div className="inline-flex items-center gap-1 text-slate-400">
                    <button
                      disabled={sceneIdx <= 0}
                      onClick={() => setState((prev) => ({ ...prev, activeSceneId: activeChapter.scenes[sceneIdx - 1].id }))}
                      className="px-2 py-1 rounded hover:bg-slate-800 disabled:opacity-30"
                      aria-label="Previous scene"
                    >
                      <ArrowLeft className="w-3.5 h-3.5" />
                    </button>
                    <span className="font-mono">{sceneIdx + 1}/{activeChapter.scenes.length}</span>
                    <button
                      disabled={sceneIdx < 0 || sceneIdx >= activeChapter.scenes.length - 1}
                      onClick={() => setState((prev) => ({ ...prev, activeSceneId: activeChapter.scenes[sceneIdx + 1].id }))}
                      className="px-2 py-1 rounded hover:bg-slate-800 disabled:opacity-30"
                      aria-label="Next scene"
                    >
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                )}
              </div>
              {readScenes.length === 0 && <p className="text-slate-500 text-center py-16">No scenes in this chapter yet.</p>}
              {readScenes.map((sc) => (
                <section key={sc.id} className="mb-14" data-testid="read-scene">
                  <header className="mb-6 pb-3 border-b border-slate-800">
                    <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                      <h2 className="text-base font-bold tracking-wide uppercase text-slate-100">{sc.title || sc.sceneId}</h2>
                      <span className="text-[11px] font-mono text-slate-500">{sc.sceneId}</span>
                      {sceneQa(sc) && (
                        <button
                          onClick={() => setReadQaOpen((o) => ({ ...o, [sc.id]: !o[sc.id] }))}
                          data-testid="read-qa-pill"
                          title="Show or hide the QA notes"
                          className={`text-[11px] font-mono px-2 py-0.5 rounded-full border ${
                            sceneQa(sc).passed ? 'text-emerald-300 border-emerald-500/40 bg-emerald-500/10' : 'text-amber-300 border-amber-500/40 bg-amber-500/10'
                          }`}
                        >
                          {sceneQa(sc).label}
                        </button>
                      )}
                    </div>
                    {(sc.location || sc.mapId) && <p className="text-xs text-slate-500 mt-1">{sc.location || sc.mapId}</p>}
                    {sceneQa(sc) && readQaOpen[sc.id] && (
                      <ul className="mt-2 space-y-1 list-disc pl-5 text-xs text-slate-400" data-testid="read-qa-notes">
                        {sceneQa(sc).notes.length === 0 ? <li>No remaining notes.</li> : sceneQa(sc).notes.map((n, i) => <li key={i}>{n}</li>)}
                      </ul>
                    )}
                  </header>
                  {sc.lines.length === 0 && <p className="text-slate-600 italic text-sm">No lines yet.</p>}
                  <div className="space-y-4 font-serif text-[17px] leading-relaxed text-slate-200">
                    {sc.lines.map((line, idx) => (
                      <div
                        key={line.id}
                        onClick={() => handleEditFromRead(sc.id, idx)}
                        data-testid="read-line"
                        title="Click to edit this line in Stage 4"
                        className="group relative cursor-pointer rounded-md px-3 -mx-3 py-1 hover:bg-slate-900/70 transition"
                      >
                        {line.type === 'dialogue' ? (
                          <>
                            <div className="text-center text-[13px] font-bold uppercase tracking-widest text-slate-100">
                              {line.speaker || 'Speaker'}
                              {line.mood && line.mood !== 'none' && (
                                <span className="font-normal normal-case tracking-normal text-slate-500"> ({line.mood})</span>
                              )}
                            </div>
                            <p className="text-center">{line.text}</p>
                          </>
                        ) : branchLabel(line) ? (
                          <div className="ml-6 pl-4 border-l-2 border-amber-500/50" data-testid="read-branch">
                            <span className="inline-block mb-1 text-[11px] font-sans font-bold tracking-wider text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded px-1.5 py-0.5">
                              [{branchLabel(line)}]
                            </span>
                            <p className="italic text-slate-400">{line.text}</p>
                          </div>
                        ) : (
                          <p className="italic text-slate-400">{line.text}</p>
                        )}
                        <Edit3 className="w-3.5 h-3.5 absolute right-2 top-2 text-slate-500 opacity-0 group-hover:opacity-100 transition" />
                      </div>
                    ))}
                  </div>
                </section>
              ))}
            </div>
          );
        })()}

        {/* ================================================================ */}
        {/* CHAPTER AUDITS                                                  */}
        {/* ================================================================ */}
        {view === 'audits' && activeChapter && (
          <div className="space-y-5">
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h2 className="text-base font-semibold text-white">Narrative Audits</h2>
                  <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-indigo-300">
                    Audit Model: {auditModelId || 'Not set'}
                  </span>
                </div>
                <p className="text-xs text-slate-400">
                  Coherence Audit grades <strong>{activeChapter.label}</strong> ({activeChapter.scenes.length} scene
                  {activeChapter.scenes.length === 1 ? '' : 's'}); Tie-In Audit reads every populated chapter ({state.chapters.filter((c) => c.scenes.length > 0).length}). Click any card to jump to it.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={activeChapter.id}
                  onChange={(e) => handleSelectChapter(e.target.value)}
                  className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-indigo-500"
                >
                  {state.chapters.map((ch) => (
                    <option key={ch.id} value={ch.id}>
                      {ch.label} ({ch.scenes.length} sc)
                    </option>
                  ))}
                </select>

                <button
                  onClick={handleRunTrajectoryAudit}
                  disabled={Boolean(loadingStatus)}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white transition"
                >
                  <ShieldCheck className="w-4 h-4" />
                  Cross-Chapter Tie-In Audit
                </button>

                <button
                  onClick={handleRunStorylineAudit}
                  disabled={Boolean(loadingStatus)}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-violet-600 hover:bg-violet-500 disabled:opacity-50 text-white transition"
                >
                  <Compass className="w-4 h-4" />
                  Chapter Coherence Audit
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {/* CROSS-CHAPTER TIE-IN REPORT (trajectory) */}
              <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div>
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <ShieldCheck className="w-4 h-4 text-indigo-400" />
                      Cross-Chapter Tie-In Audit
                    </h3>
                    {activeTrajectoryReport && (
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {activeTrajectoryReport.ranAt} · {activeTrajectoryReport.model} · chapters{' '}
                        {(activeTrajectoryReport.chaptersAudited || []).join(', ')}
                      </p>
                    )}
                  </div>
                  {activeTrajectoryReport && <StatusBadge status={activeTrajectoryReport.overallStatus} />}
                </div>

                {!activeTrajectoryReport ? (
                  <div className="py-12 text-center text-slate-500 text-xs">
                    Run <strong>Cross-Chapter Tie-In Audit</strong> to check the escalation curve, the setup and payoff ledger, and cross-chapter contradictions across every populated chapter.
                  </div>
                ) : (
                  <div className="space-y-4">
                    <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">{activeTrajectoryReport.summary}</p>

                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Escalation Curve</h4>
                        <StatusBadge status={activeTrajectoryReport.escalationCurve?.status} />
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed">{activeTrajectoryReport.escalationCurve?.analysis}</p>
                      {(activeTrajectoryReport.escalationCurve?.chapters || []).map((c, i) => (
                        <div key={i} className="flex items-start gap-2 bg-slate-950/70 border border-slate-800 rounded-lg p-2.5 text-xs">
                          {c.biggerThanPrevious ? (
                            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                          ) : (
                            <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                          )}
                          <div>
                            <span className="font-mono text-indigo-300 mr-1.5">Ch {c.chapterNumber}</span>
                            <span className="text-slate-200 font-medium">{c.objectSize}</span>
                            <span className="text-slate-500 ml-1.5">({c.source})</span>
                            {c.note && <p className="text-slate-400 mt-0.5">{c.note}</p>}
                          </div>
                        </div>
                      ))}
                    </div>

                    <div className="space-y-1.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Setup & Payoff Ledger ({activeTrajectoryReport.setupPayoffLedger?.length || 0})
                      </h4>
                      {(activeTrajectoryReport.setupPayoffLedger || []).map((l, i) => {
                        const tone =
                          l.status === 'PAID_OFF'
                            ? 'text-emerald-300 bg-emerald-500/15 border-emerald-500/30'
                            : l.status === 'OPEN'
                            ? 'text-sky-300 bg-sky-500/15 border-sky-500/30'
                            : 'text-rose-300 bg-rose-500/15 border-rose-500/30';
                        return (
                          <div key={i} className="bg-slate-950/70 border border-slate-800 rounded-lg p-2.5 text-xs">
                            <div className="flex items-start justify-between gap-2">
                              <span className="text-slate-100 font-medium">{l.clue}</span>
                              <span className={`px-2 py-0.5 rounded-full border text-[10px] font-semibold shrink-0 ${tone}`}>{l.status}</span>
                            </div>
                            <p className="text-slate-400 mt-0.5">
                              Planted: {l.plantedIn || 'n/a'} · Payoff: {l.paidOffIn || 'none'}
                            </p>
                            {l.note && <p className="text-slate-300 mt-0.5">{l.note}</p>}
                            {(l.status === 'DANGLING' || l.status === 'UNEARNED') && l.fix && (
                              <p className="text-emerald-300/90 mt-0.5">Fix: {l.fix}</p>
                            )}
                          </div>
                        );
                      })}
                    </div>

                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Contradictions ({activeTrajectoryReport.contradictions?.length || 0})
                      </h4>
                      {(activeTrajectoryReport.contradictions || []).length === 0 && (
                        <p className="text-xs text-slate-500">None found.</p>
                      )}
                      {(activeTrajectoryReport.contradictions || []).map((c, i) => (
                        <button
                          key={i}
                          onClick={() => handleJumpToChapterScene((c.chapterNumbers || [])[0], c.sceneId)}
                          className="w-full text-left bg-slate-950 hover:bg-slate-800/80 border border-slate-800 hover:border-indigo-500/50 rounded-lg p-3 transition"
                        >
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="font-mono text-xs font-bold text-indigo-300">
                              {c.kind} · Ch {(c.chapterNumbers || []).join(' vs ')}
                              {c.sceneId ? ` · ${c.sceneId}` : ''}
                            </span>
                            <span className="text-[11px] text-indigo-400 inline-flex items-center gap-1">
                              Jump <ExternalLink className="w-3 h-3" />
                            </span>
                          </div>
                          <p className="text-xs text-slate-200 font-medium">{c.problem}</p>
                          <p className="text-xs text-emerald-300/90 mt-1">Fix: {c.fix}</p>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* SINGLE-CHAPTER COHERENCE REPORT CARD (storyline) */}
              <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div>
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <Compass className="w-4 h-4 text-violet-400" />
                      Chapter Coherence Report Card
                    </h3>
                    {activeStorylineReport && (
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {activeChapter.label} · {activeStorylineReport.ranAt} · {activeStorylineReport.model}
                      </p>
                    )}
                  </div>
                  {activeStorylineReport && (
                    <div className="flex items-center gap-2">
                      <span className="text-2xl font-bold text-violet-300">
                        {activeStorylineReport.coherenceScore}
                        <span className="text-xs text-slate-500 font-normal">/10</span>
                      </span>
                      <StatusBadge status={activeStorylineReport.overallStatus} />
                    </div>
                  )}
                </div>

                {!activeStorylineReport ? (
                  <div className="py-12 text-center text-slate-500 text-xs">
                    Run <strong>Chapter Coherence Audit</strong> to grade this chapter on mythology alignment, cause and effect, tie-in value and the knowledge gate.
                  </div>
                ) : (
                  <div className="space-y-4">
                    <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">{activeStorylineReport.summary}</p>
                    <div className="space-y-2.5">
                      {[
                        { title: 'Mythology Alignment', data: activeStorylineReport.checks?.mythologyAlignment },
                        { title: 'Internal Cause & Effect', data: activeStorylineReport.checks?.causeAndEffect },
                        { title: 'Tie-In Value', data: activeStorylineReport.checks?.tieInValue },
                        { title: 'Knowledge Gate Check', data: activeStorylineReport.checks?.knowledgeGate },
                      ].map((pillar, i) => (
                        <div key={i} className="bg-slate-950/80 border border-slate-800 rounded-lg p-3">
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="text-xs font-semibold text-white">
                              {pillar.title}
                              <span className="ml-2 font-mono text-slate-400">{pillar.data?.score}/10</span>
                            </span>
                            <StatusBadge status={pillar.data?.status} />
                          </div>
                          <p className="text-xs text-slate-300 leading-relaxed">{pillar.data?.analysis}</p>
                        </div>
                      ))}
                    </div>

                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Fix List ({activeStorylineReport.issues?.length || 0})
                      </h4>
                      {(activeStorylineReport.issues || []).length === 0 && (
                        <p className="text-xs text-slate-500">Nothing to fix.</p>
                      )}
                      <ul className="space-y-2">
                        {(activeStorylineReport.issues || []).map((iss, i) => (
                          <li key={i}>
                            <button
                              onClick={() => handleJumpToIssue(iss.sceneId, iss.lineNumber)}
                              className="w-full text-left bg-slate-950 hover:bg-slate-800/80 border border-slate-800 hover:border-violet-500/50 rounded-lg p-3 transition"
                            >
                              <div className="flex items-center justify-between gap-2 mb-1">
                                <span className="font-mono text-xs font-bold text-violet-300">
                                  {iss.sceneId}
                                  {iss.lineNumber > 0 ? ` · L${iss.lineNumber}` : ''} · {iss.check}
                                </span>
                                <span className="text-[11px] text-violet-400 inline-flex items-center gap-1">
                                  Jump <ExternalLink className="w-3 h-3" />
                                </span>
                              </div>
                              <p className="text-xs text-slate-200">
                                <strong>What feels random or broken:</strong> {iss.whatFeelsBroken}
                              </p>
                              <p className="text-xs text-emerald-300/90 mt-1">
                                <strong>Concrete fix:</strong> {iss.concreteFix}
                              </p>
                            </button>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}


        {/* ================================================================ */}
        {/* IMPORT / EXPORT                                                 */}
        {/* ================================================================ */}
        {view === 'io' && (
          <div className="space-y-4" data-testid="io-view">
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold text-white">Import / Export</h2>
                <p className="text-xs text-slate-400 mt-0.5">The project file holds every chapter, stage and line. Files saved by older versions of Script Studio load too, with all their dialogue.</p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button onClick={() => projectImportRef.current?.click()} data-testid="import-project" className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition">
                  <Upload className="w-3.5 h-3.5" /> Import Project JSON
                </button>
                <button onClick={handleExportProjectJSON} data-testid="export-project" className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition">
                  <Download className="w-3.5 h-3.5" /> Export Project JSON
                </button>
                <button onClick={() => setPasteModalOpen(true)} data-testid="paste-script" className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition">
                  <ClipboardPaste className="w-3.5 h-3.5" /> Paste a Script or Workshop Packet
                </button>
              </div>
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2">
                {[
                  { id: 'workshop', label: 'Workshop Paste-Back (W <id> <n>)' },
                  { id: 'markdown', label: 'Clean Markdown Script' },
                  { id: 'tsv', label: 'TSV (one row per line)' },
                  { id: 'json', label: 'Full Project JSON' },
                ].map((fmt) => (
                  <button
                    key={fmt.id}
                    data-testid={`export-${fmt.id}`}
                    onClick={() => setExportFormat(fmt.id)}
                    className={`px-3.5 py-2 rounded-lg text-xs font-semibold border transition ${
                      exportFormat === fmt.id
                        ? 'bg-indigo-600 text-white border-indigo-500'
                        : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                    }`}
                  >
                    {fmt.label}
                  </button>
                ))}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {exportFormat !== 'json' && (
                  <select
                    value={exportScope}
                    onChange={(e) => setExportScope(e.target.value)}
                    className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                  >
                    <option value="scene">Current Scene ({activeScene?.sceneId || 'none'})</option>
                    <option value="chapter">Active Chapter ({activeChapter?.label})</option>
                    <option value="all">All Written Chapters</option>
                  </select>
                )}

                <button
                  onClick={handleCopyExport}
                  className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-500 text-white transition"
                >
                  {copiedKey === exportFormat ? (
                    <>
                      <Check className="w-3.5 h-3.5" /> Copied
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" /> Copy
                    </>
                  )}
                </button>

                <button
                  onClick={handleDownloadExport}
                  className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                >
                  <Download className="w-3.5 h-3.5" /> Download
                </button>
              </div>
            </div>

            <div className="bg-slate-900/70 border border-slate-800 rounded-xl overflow-hidden">
              <div className="px-4 py-2.5 bg-slate-900 border-b border-slate-800 flex items-center justify-between text-xs text-slate-400">
                <span className="font-mono">
                  {exportFormat === 'workshop'
                    ? 'Workshop Paste-Back Format'
                    : exportFormat === 'markdown'
                    ? 'Markdown Script Preview'
                    : exportFormat === 'tsv'
                    ? 'TSV: scene_id, map, line, type, speaker, mood, text, chars'
                    : 'Project JSON Backup (API key excluded)'}
                </span>
                <span>{exportOutput.length.toLocaleString()} chars</span>
              </div>
              <pre data-testid="export-preview" className="p-4 text-xs sm:text-sm font-mono text-slate-200 overflow-x-auto max-h-[580px] overflow-y-auto whitespace-pre-wrap leading-relaxed">
                {exportOutput}
              </pre>
            </div>
          </div>
        )}
      </main>

      {/* ================================================================== */}
      {/* PASTE WORKSHOP SCRIPT MODAL                                        */}
      {/* ================================================================== */}
      {pasteModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl max-w-xl w-full shadow-2xl overflow-hidden">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <ClipboardPaste className="w-4 h-4 text-indigo-400" />
                <h2 className="text-base font-bold text-white">Paste Existing Script / Workshop Packet</h2>
              </div>
              <button
                onClick={() => setPasteModalOpen(false)}
                className="text-slate-400 hover:text-white p-1"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 space-y-3">
              <p className="text-xs text-slate-400">
                Paste a Workshop block (<code className="text-indigo-300">W ch1_s1 6</code> + <code className="text-indigo-300">L1: TOM (tell): ...</code>) or plain <code className="text-indigo-300">SPEAKER: line</code> dialogue. It will parse straight into editable cards with live linting.
              </p>
              <textarea
                value={pasteText}
                onChange={(e) => setPasteText(e.target.value)}
                rows={10}
                placeholder={'W ch1_s1 4\nL1: TOM (tell): ...\nL2: GRACE (unimpressed): ...'}
                className="w-full bg-slate-950 border border-slate-700 rounded-xl p-3 font-mono text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div className="px-5 py-3 border-t border-slate-800 flex justify-end gap-2">
              <button
                onClick={() => setPasteModalOpen(false)}
                className="px-3.5 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200"
              >
                Cancel
              </button>
              <button
                onClick={handleImportPastedScript}
                className="px-4 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white"
              >
                Import Lines
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ================================================================== */}
      {/* API SETTINGS & BANNED WORDS MODAL                                  */}
      {/* ================================================================== */}
      {settingsOpen && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl max-w-lg w-full max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Key className="w-4 h-4 text-indigo-400" />
                <h2 className="text-base font-bold text-white">API Settings</h2>
              </div>
              <button
                onClick={() => setSettingsOpen(false)}
                className="text-slate-400 hover:text-white p-1"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-5 space-y-5">
              <div>
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block mb-1.5">
                  Gemini API Key (Google AI Studio)
                </label>
                <div className="flex gap-2">
                  <input
                    type={showApiKey ? 'text' : 'password'}
                    value={state.settings.apiKey}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, apiKey: e.target.value },
                      }))
                    }
                    placeholder="AIzaSy..."
                    className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-indigo-500"
                  />
                  <button
                    onClick={() => setShowApiKey((v) => !v)}
                    className="px-3 py-2 rounded-lg text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
                  >
                    {showApiKey ? 'Hide' : 'Show'}
                  </button>
                </div>
              </div>

              {[
                ['anthropicKey', 'Anthropic API Key (Claude)', 'sk-ant-...', 'anthropic-key'],
                ['openaiKey', 'OpenAI API Key (ChatGPT)', 'sk-...', 'openai-key'],
              ].map(([field, label, ph, tid]) => (
                <div key={field}>
                  <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block mb-1.5">
                    {label} <span className="normal-case tracking-normal text-slate-500">(optional)</span>
                  </label>
                  <input
                    type={showApiKey ? 'text' : 'password'}
                    value={state.settings[field] || ''}
                    data-testid={tid}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, [field]: e.target.value },
                      }))
                    }
                    placeholder={ph}
                    autoComplete="off"
                    className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
              ))}
              <p className="text-[11px] text-slate-500 -mt-3">Keys stay in this browser only. Each model below can use a different provider.</p>

              <div data-testid="gh-token-box">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block mb-1.5">
                  GitHub Token (cloud copy) <span className="normal-case tracking-normal text-slate-500">{hasToken ? '- saved on this device' : '- not set'}</span>
                </label>
                <div className="flex gap-2">
                  <input
                    type={showApiKey ? 'text' : 'password'}
                    value={tokenDraft}
                    data-testid="gh-token"
                    onChange={(e) => setTokenDraft(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') saveGithubToken();
                    }}
                    placeholder={hasToken ? 'Paste a new token to replace it' : 'github_pat_... or ghp_...'}
                    autoComplete="off"
                    className="flex-1 min-w-0 bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-indigo-500"
                  />
                  <button
                    type="button"
                    onClick={saveGithubToken}
                    disabled={!tokenDraft.trim()}
                    data-testid="gh-token-save"
                    className="px-3 py-2 rounded-lg text-xs font-semibold bg-indigo-600 text-white hover:bg-indigo-500 disabled:opacity-40 disabled:hover:bg-indigo-600"
                  >
                    Save
                  </button>
                  {hasToken && (
                    <button
                      type="button"
                      onClick={clearGithubToken}
                      data-testid="gh-token-clear"
                      className="px-3 py-2 rounded-lg text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
                    >
                      Clear
                    </button>
                  )}
                </div>
                <p className="text-[11px] text-slate-500 mt-1.5">Needs write access to the repo's contents. It stays in this browser (the Art Library uses the same one) and is never in the project export. Saving it turns the cloud copy on right away.</p>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
                  Writer Model (Stage 4 drafts, rewrites and 5C punch-up)
                </label>
                <select
                  value={state.settings.genModelPreset}
                  onChange={(e) =>
                    setState((prev) => ({
                      ...prev,
                      settings: { ...prev.settings, genModelPreset: e.target.value },
                    }))
                  }
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                >
                  {MODEL_GROUPS.map((g) => (
                    <optgroup key={g.label} label={g.label}>
                      {g.models.map((m) => (
                        <option key={m.id} value={m.id}>
                          {m.label}
                        </option>
                      ))}
                    </optgroup>
                  ))}
                  <option value={CUSTOM_MODEL_OPTION.id}>{CUSTOM_MODEL_OPTION.label}</option>
                </select>
                {state.settings.genModelPreset === 'custom' && (
                  <input
                    type="text"
                    value={state.settings.genCustomModel}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, genCustomModel: e.target.value },
                      }))
                    }
                    placeholder="Exact model ID (Gemini, claude-..., gpt-... or o3...)"
                    className="w-full bg-slate-950 border border-indigo-500/50 rounded-lg px-3 py-2 text-xs font-mono text-indigo-200 focus:outline-none"
                  />
                )}
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
                  Planner and Audit Model (Stages 1 to 3, 5B and Chapter Audits)
                </label>
                <select
                  value={state.settings.auditModelPreset}
                  onChange={(e) =>
                    setState((prev) => ({
                      ...prev,
                      settings: { ...prev.settings, auditModelPreset: e.target.value },
                    }))
                  }
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                >
                  {MODEL_GROUPS.map((g) => (
                    <optgroup key={g.label} label={g.label}>
                      {g.models.map((m) => (
                        <option key={m.id} value={m.id}>
                          {m.label}
                        </option>
                      ))}
                    </optgroup>
                  ))}
                  <option value={CUSTOM_MODEL_OPTION.id}>{CUSTOM_MODEL_OPTION.label}</option>
                </select>
                {state.settings.auditModelPreset === 'custom' && (
                  <input
                    type="text"
                    value={state.settings.auditCustomModel}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, auditCustomModel: e.target.value },
                      }))
                    }
                    placeholder="Exact audit model ID (Gemini, claude-..., gpt-... or o3...)"
                    className="w-full bg-slate-950 border border-violet-500/50 rounded-lg px-3 py-2 text-xs font-mono text-violet-200 focus:outline-none"
                  />
                )}
              </div>

              <div className="space-y-2 rounded-lg border border-slate-800 bg-slate-950/40 p-3" data-testid="polish-settings">
                <label className="flex items-start gap-2 text-xs text-slate-200 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={state.settings.polishOn !== false}
                    data-testid="polish-toggle"
                    onChange={(e) => setState((prev) => ({ ...prev, settings: { ...prev.settings, polishOn: e.target.checked } }))}
                    className="mt-0.5 accent-indigo-500"
                  />
                  <span>
                    <strong className="font-semibold">Stage 4 Refinement Loop</strong> (on by default). After every Draft Scene or Rewrite, each iteration runs three
                    checkpoints: A, the code linter; B, a room-reality auditor; C, a voice and comedy judge (passes at 8 of 10). A failed iteration gets one repair
                    pass on open lines only. Locked lines are never touched.
                  </span>
                </label>
                {state.settings.polishOn !== false && (
                  <>
                    {[
                      ['polishModelPreset', 'polishCustomModel', 'Checkpoint B model (Room-Reality Auditor)', 'polish-model'],
                      ['gateCModelPreset', 'gateCCustomModel', 'Checkpoint C model (Voice and Comedy Judge)', 'gatec-model'],
                    ].map(([field, custom, label, tid]) => (
                      <div key={field} className="space-y-1">
                        <span className="text-[11px] text-slate-400">{label}</span>
                        <select
                          value={state.settings[field]}
                          data-testid={tid}
                          onChange={(e) => setState((prev) => ({ ...prev, settings: { ...prev.settings, [field]: e.target.value } }))}
                          className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                        >
                          {MODEL_GROUPS.map((g) => (
                            <optgroup key={g.label} label={g.label}>
                              {g.models.map((m) => (
                                <option key={m.id} value={m.id}>
                                  {m.label}
                                </option>
                              ))}
                            </optgroup>
                          ))}
                          <option value={CUSTOM_MODEL_OPTION.id}>{CUSTOM_MODEL_OPTION.label}</option>
                        </select>
                        {state.settings[field] === 'custom' && (
                          <input
                            type="text"
                            value={state.settings[custom] || ''}
                            onChange={(e) => setState((prev) => ({ ...prev, settings: { ...prev.settings, [custom]: e.target.value } }))}
                            placeholder="Exact model ID (Gemini, claude-..., gpt-... or o3...)"
                            className="w-full bg-slate-950 border border-emerald-500/50 rounded-lg px-3 py-2 text-xs font-mono text-emerald-200 focus:outline-none"
                          />
                        )}
                      </div>
                    ))}
                    <label className="flex items-center justify-between gap-3 text-[11px] text-slate-400">
                      <span>Most iterations per scene ({REFINEMENT_LOOPS_MIN} to {REFINEMENT_LOOPS_MAX})</span>
                      <select
                        value={state.settings.maxRefinementLoops || DEFAULT_REFINEMENT_LOOPS}
                        data-testid="max-loops"
                        onChange={(e) => setState((prev) => ({ ...prev, settings: { ...prev.settings, maxRefinementLoops: Number(e.target.value) } }))}
                        className="bg-slate-950 border border-slate-700 rounded-lg px-2 py-1.5 text-sm text-white focus:outline-none focus:border-indigo-500"
                      >
                        {Array.from({ length: REFINEMENT_LOOPS_MAX - REFINEMENT_LOOPS_MIN + 1 }, (_, i) => REFINEMENT_LOOPS_MIN + i).map((n) => (
                          <option key={n} value={n}>
                            {n}
                          </option>
                        ))}
                      </select>
                    </label>
                  </>
                )}
              </div>

              <div className="space-y-2" data-testid="effort-settings">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">Reasoning effort (Claude models only)</label>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  {[
                    ['writerEffort', 'Writer and Repair', 'effort-writer'],
                    ['plannerEffort', 'Planner', 'effort-planner'],
                    ['polishEffort', 'Checkpoint B', 'effort-polish'],
                    ['gateCEffort', 'Checkpoint C', 'effort-gatec'],
                  ].map(([field, label, tid]) => (
                    <label key={field} className="text-[11px] text-slate-400 space-y-1 block">
                      {label}
                      <select
                        value={state.settings[field] || DEFAULT_EFFORTS[field]}
                        data-testid={tid}
                        onChange={(e) => setState((prev) => ({ ...prev, settings: { ...prev.settings, [field]: e.target.value } }))}
                        className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2 py-1.5 text-sm text-white focus:outline-none focus:border-indigo-500"
                      >
                        {EFFORT_LEVELS.map((l) => (
                          <option key={l} value={l}>
                            {l}
                          </option>
                        ))}
                      </select>
                    </label>
                  ))}
                </div>
                <p className="text-[11px] text-slate-500">Defaults: Writer and Repair high, Planner medium, Checkpoint B medium, Checkpoint C high. Stage 0 always runs Claude Opus 5.5 at high.</p>
              </div>

              <div className="flex items-center justify-between gap-3 pt-1">
                <button
                  onClick={handleTestConnection}
                  data-testid="test-connection"
                  disabled={testConnState.status === 'loading'}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white transition"
                >
                  {testConnState.status === 'loading' ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Zap className="w-3.5 h-3.5" />
                  )}
                  Test Connection
                </button>
                {testConnState.status !== 'idle' && (
                  <span className="text-xs flex-1 text-right text-slate-400" data-testid="test-conn-summary">
                    {testConnState.status === 'loading' ? testConnState.message : ''}
                  </span>
                )}
              </div>
              {testConnState.results.length > 0 && (
                <ul className="space-y-1" data-testid="test-conn-results">
                  {testConnState.results.map((r) => (
                    <li
                      key={`${r.provider}-${r.modelId}`}
                      data-testid={`test-conn-${r.provider}`}
                      className={`text-xs ${r.ok ? 'text-emerald-400' : 'text-rose-400'}`}
                    >
                      {r.ok ? '' : 'Failed: '}
                      {r.message}
                    </li>
                  ))}
                </ul>
              )}

              <div className="pt-4 border-t border-slate-800 space-y-2.5" data-testid="dials">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">Global Comedy Dials</label>
                <p className="text-[11px] text-slate-500">Four short lines that ride along in every Stage 4 payload.</p>
                {[
                  ['humorDensity', 'Humor density'],
                  ['banterSpeed', 'Banter speed'],
                  ['groundedVsGoofy', 'Grounded (0) to goofy (10)'],
                  ['sentimentWarmth', 'Warmth'],
                ].map(([key, label]) => (
                  <label key={key} className="flex items-center gap-3 text-xs text-slate-300">
                    <span className="w-44">{label}</span>
                    <input
                      type="range"
                      min="0"
                      max="10"
                      value={dials[key] ?? DEFAULT_DIALS[key]}
                      onChange={(e) => setState((prev) => ({ ...prev, settings: { ...prev.settings, dials: { ...DEFAULT_DIALS, ...(prev.settings.dials || {}), [key]: Number(e.target.value) } } }))}
                      className="flex-1 accent-indigo-500"
                      data-testid={`dial-${key}`}
                    />
                    <span className="w-6 text-right font-mono text-slate-400">{dials[key] ?? DEFAULT_DIALS[key]}</span>
                  </label>
                ))}
              </div>

              <div className="pt-4 border-t border-slate-800 space-y-2.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
                  Banned Words
                </label>
                <p className="text-[11px] text-slate-500">Click a word to switch it off or on for {activeChapter.label} only. The X removes it everywhere.</p>
                <div className="flex flex-wrap gap-1.5">
                  {(state.settings.bannedWords || []).map((w) => {
                    const off = (activeChapter.disabledBannedWords || []).includes(w);
                    return (
                      <span
                        key={w}
                        className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs border ${off ? 'bg-slate-800 text-slate-500 border-slate-700 line-through' : 'bg-rose-500/15 text-rose-200 border-rose-500/30'}`}
                      >
                        <button
                          type="button"
                          title={off ? `Off for ${activeChapter.label}. Click to switch on.` : `On for ${activeChapter.label}. Click to switch off.`}
                          onClick={() => {
                            const cur = activeChapter.disabledBannedWords || [];
                            updateChapter(activeChapter.id, { disabledBannedWords: off ? cur.filter((x) => x !== w) : [...cur, w] });
                          }}
                        >
                          {w}
                        </button>
                        <button
                          type="button"
                          aria-label={`Remove ${w}`}
                          onClick={() => setState((prev) => ({ ...prev, settings: { ...prev.settings, bannedWords: prev.settings.bannedWords.filter((x) => x !== w) } }))}
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    );
                  })}
                </div>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={newBannedWord}
                    onChange={(e) => setNewBannedWord(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && newBannedWord.trim()) {
                        const word = newBannedWord.trim().toLowerCase();
                        if (!state.settings.bannedWords.includes(word)) {
                          setState((prev) => ({
                            ...prev,
                            settings: {
                              ...prev.settings,
                              bannedWords: [...prev.settings.bannedWords, word],
                            },
                          }));
                        }
                        setNewBannedWord('');
                      }
                    }}
                    placeholder="Add banned word..."
                    className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-indigo-500"
                  />
                  <button
                    onClick={() => {
                      const word = newBannedWord.trim().toLowerCase();
                      if (word && !state.settings.bannedWords.includes(word)) {
                        setState((prev) => ({
                          ...prev,
                          settings: {
                            ...prev.settings,
                            bannedWords: [...prev.settings.bannedWords, word],
                          },
                        }));
                      }
                      setNewBannedWord('');
                    }}
                    className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                  >
                    Add
                  </button>
                </div>
              </div>
            </div>

            <div className="px-5 py-3 border-t border-slate-800 flex justify-end">
              <button
                onClick={() => setSettingsOpen(false)}
                className="px-4 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-white"
              >
                Done
              </button>
            </div>
          </div>
        </div>
      )}

      {/* IN-PAGE CONFIRMATION MODAL */}
      {confirmModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl max-w-sm w-full p-5 space-y-4 shadow-2xl">
            <h3 className="text-base font-bold text-white">{confirmModal.title}</h3>
            <p className="text-sm text-slate-300">{confirmModal.message}</p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setConfirmModal(null)}
                className="px-3.5 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200"
              >
                Cancel
              </button>
              <button
                onClick={confirmModal.onConfirm}
                className="px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white"
              >
                {confirmModal.confirmLabel || 'Confirm'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

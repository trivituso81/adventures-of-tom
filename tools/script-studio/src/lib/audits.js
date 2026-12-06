// Chapter Coherence Audit and Cross-Chapter Tie-In Audit: schemas and report finalizers.

export const STATUS_ENUM = ['PASS', 'WARN', 'FAIL'];
export const AUDIT_SCHEMA_VERSION = 2;

export const STORYLINE_AUDIT_SCHEMA = {
  type: 'OBJECT',
  properties: {
    overallStatus: { type: 'STRING', enum: STATUS_ENUM },
    coherenceScore: { type: 'NUMBER' },
    summary: { type: 'STRING' },
    checks: {
      type: 'OBJECT',
      properties: {
        mythologyAlignment: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
        causeAndEffect: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
        tieInValue: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
        knowledgeGate: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
      },
      required: ['mythologyAlignment', 'causeAndEffect', 'tieInValue', 'knowledgeGate'],
    },
    issues: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          sceneId: { type: 'STRING' },
          lineNumber: { type: 'INTEGER' },
          check: { type: 'STRING', enum: ['Mythology', 'CauseAndEffect', 'TieIn', 'KnowledgeGate'] },
          severity: { type: 'STRING', enum: ['high', 'medium', 'low'] },
          whatFeelsBroken: { type: 'STRING' },
          concreteFix: { type: 'STRING' },
        },
        required: ['sceneId', 'lineNumber', 'check', 'severity', 'whatFeelsBroken', 'concreteFix'],
      },
    },
  },
  required: ['overallStatus', 'coherenceScore', 'summary', 'checks', 'issues'],
};

export const TRAJECTORY_AUDIT_SCHEMA = {
  type: 'OBJECT',
  properties: {
    overallStatus: { type: 'STRING', enum: STATUS_ENUM },
    summary: { type: 'STRING' },
    escalationCurve: {
      type: 'OBJECT',
      properties: {
        status: { type: 'STRING', enum: STATUS_ENUM },
        analysis: { type: 'STRING' },
        chapters: {
          type: 'ARRAY',
          items: {
            type: 'OBJECT',
            properties: {
              chapterNumber: { type: 'INTEGER' },
              source: { type: 'STRING', enum: ['built', 'story-thread'] },
              objectSize: { type: 'STRING' },
              biggerThanPrevious: { type: 'BOOLEAN' },
              note: { type: 'STRING' },
            },
            required: ['chapterNumber', 'source', 'objectSize', 'biggerThanPrevious', 'note'],
          },
        },
      },
      required: ['status', 'analysis', 'chapters'],
    },
    setupPayoffLedger: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          clue: { type: 'STRING' },
          plantedIn: { type: 'STRING' },
          paidOffIn: { type: 'STRING' },
          status: { type: 'STRING', enum: ['PAID_OFF', 'OPEN', 'DANGLING', 'UNEARNED'] },
          note: { type: 'STRING' },
          fix: { type: 'STRING' },
        },
        required: ['clue', 'plantedIn', 'paidOffIn', 'status', 'note', 'fix'],
      },
    },
    contradictions: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          kind: { type: 'STRING', enum: ['Coast', 'PartyRoster', 'BossBlockRules', 'Other'] },
          chapterNumbers: { type: 'ARRAY', items: { type: 'INTEGER' } },
          sceneId: { type: 'STRING' },
          problem: { type: 'STRING' },
          fix: { type: 'STRING' },
        },
        required: ['kind', 'chapterNumbers', 'sceneId', 'problem', 'fix'],
      },
    },
  },
  required: ['overallStatus', 'summary', 'escalationCurve', 'setupPayoffLedger', 'contradictions'],
};

export const STATUS_RANK = { PASS: 0, WARN: 1, FAIL: 2 };
export function worstStatus(...list) {
  return list.reduce((a, b) => (STATUS_RANK[b] > STATUS_RANK[a] ? b : a), 'PASS');
}
export function normStatus(s) {
  const u = String(s || '').toUpperCase();
  return STATUS_RANK[u] != null ? u : 'WARN';
}

// The badge is never kinder than the checks underneath it.
export function finalizeStorylineReport(r) {
  const checks = r.checks || {};
  const statuses = Object.values(checks).map((c) => normStatus(c?.status));
  const score = Math.max(1, Math.min(10, Number(r.coherenceScore) || 0));
  const fromScore = score < 5 ? 'FAIL' : score < 8 ? 'WARN' : 'PASS';
  const highIssues = (r.issues || []).some((i) => i.severity === 'high') ? 'WARN' : 'PASS';
  return {
    ...r,
    coherenceScore: score,
    overallStatus: worstStatus(normStatus(r.overallStatus), fromScore, highIssues, ...statuses),
    schema: AUDIT_SCHEMA_VERSION,
  };
}

export function finalizeTrajectoryReport(r) {
  const ledger = r.setupPayoffLedger || [];
  const bad = ledger.some((l) => l.status === 'DANGLING' || l.status === 'UNEARNED');
  const derived = worstStatus(
    normStatus(r.escalationCurve?.status),
    bad || (r.contradictions || []).length ? 'WARN' : 'PASS'
  );
  return { ...r, overallStatus: worstStatus(normStatus(r.overallStatus), derived), schema: AUDIT_SCHEMA_VERSION };
}

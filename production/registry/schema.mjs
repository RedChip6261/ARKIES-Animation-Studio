// Typed schema for the canonical ARKIES artifact registry.
// One stable id per character, variant, location, prop, effect, motion, voice,
// scene, shot, cut, episode and render profile. No seed may create a new
// identity, and no fallback geometry may stand in for a missing asset.

export const KINDS = Object.freeze([
  'character', 'rig', 'costume', 'expression', 'handPose', 'motion',
  'location', 'subzone', 'prop', 'creature', 'effect',
  'voice', 'audio', 'scene', 'shot', 'cut', 'episode', 'renderProfile',
]);

// Status vocabulary. Only evidence advances a state.
export const STATUSES = Object.freeze([
  'missing', 'planned', 'implemented', 'validated', 'approved', 'blocked',
]);

export const APPROVAL = Object.freeze({
  draft: 'draft',
  validated: 'validated',
  approved: 'approved',
  blocked: 'blocked',
});

const ID_RE = /^(character|rig|costume|expression|hand|motion|location|subzone|prop|creature|effect|voice|audio|scene|shot|cut|episode|render):[A-Za-z0-9_.:-]+$/;

export function checkId(id) {
  if (typeof id !== 'string' || !ID_RE.test(id)) {
    throw Error(`Invalid registry id: ${JSON.stringify(id)}. Use kind:slug with stable spelling.`);
  }
  return id;
}

export function emptyAsset(id, kind, label) {
  return {
    id: checkId(id),
    kind,
    label: String(label ?? id),
    status: 'missing',
    revision: 0,
    approval: APPROVAL.draft,
    meters: null,
    dependencies: [],
    sources: [],
    evidence: [],
    notes: '',
  };
}

// Validation is structural and intentional. It rejects fabricated completion:
// an "approved" artifact must name evidence, and an "implemented" geometry
// artifact must publish metric dimensions.
export function validateAsset(a, knownIds) {
  const errors = [];
  const fail = (m) => errors.push(`${a.id}: ${m}`);
  try { checkId(a.id); } catch (e) { errors.push(e.message); }
  if (!KINDS.includes(a.kind)) fail(`unknown kind ${a.kind}`);
  if (!STATUSES.includes(a.status)) fail(`unknown status ${a.status}`);
  if (!Object.values(APPROVAL).includes(a.approval)) fail(`unknown approval ${a.approval}`);
  if (!Number.isInteger(a.revision) || a.revision < 0) fail('revision must be a non-negative integer');
  if (!Array.isArray(a.dependencies)) fail('dependencies must be an array');
  else for (const d of a.dependencies) if (!knownIds.has(d)) fail(`unresolved dependency ${d}`);
  if (!Array.isArray(a.evidence)) fail('evidence must be an array');
  if (a.approval === APPROVAL.approved && a.evidence.length === 0) fail('approved without evidence');
  if (a.metersPending && a.approval === APPROVAL.approved) fail('approved while metric size is pending');
  if (a.status === 'approved' && a.approval !== APPROVAL.approved) fail('status approved but approval not approved');
  if (a.status === 'implemented' && ['character', 'location', 'prop'].includes(a.kind) && !a.meters) {
    // Pending measurement must be declared, never silently blank.
    if (typeof a.metersPending !== 'string' || a.metersPending.length < 10) {
      fail('implemented geometry artefact must publish meters or a metersPending reason');
    }
  }
  if (a.metersPending != null && typeof a.metersPending !== 'string') fail('metersPending must be a reason string');
  if (a.meters) {
    for (const k of ['height', 'width', 'depth']) {
      if (a.meters[k] != null && !(Number.isFinite(a.meters[k]) && a.meters[k] >= 0)) fail(`meters.${k} is not a finite size`);
    }
  }
  return errors;
}

// Allowed state transitions. Nothing jumps straight to approved.
const NEXT = Object.freeze({
  missing: ['planned', 'blocked'],
  planned: ['missing', 'implemented', 'blocked'],
  implemented: ['planned', 'validated', 'blocked'],
  validated: ['implemented', 'approved', 'blocked'],
  approved: ['implemented', 'blocked'],
  blocked: ['planned', 'implemented', 'missing'],
});

export function canTransition(from, to) {
  return (NEXT[from] || []).includes(to);
}

export function assertTransition(from, to) {
  if (!canTransition(from, to)) throw Error(`Illegal status transition ${from} -> ${to}`);
  return true;
}

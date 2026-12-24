// Cross-agent artifact contracts, dependency graph and handoff queue.
//
// Agents exchange structured artifacts, not independent guesses. Each artifact
// carries an owner, a version, a content hash, upstream dependency ids with the
// exact upstream version/hash it was built from, an approval state and any
// structured issues. A changed upstream invalidates only the affected
// downstream artifacts. Stale references are rejected at run time.
//
// This module is pure and deterministic so it can be tested without a browser.

import {createHash} from 'node:crypto';

export const STATES = Object.freeze(['draft', 'validated', 'approved', 'blocked']);

export const digest = (value) => createHash('sha256').update(stable(value)).digest('hex');

export function stable(value) {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(stable).join(',')}]`;
  return `{${Object.keys(value).sort().map((k) => `${JSON.stringify(k)}:${stable(value[k])}`).join(',')}}`;
}

export class ContractError extends Error {
  constructor(message, {artifact, agent, issues = []} = {}) {
    super(message);
    this.name = 'ContractError';
    this.artifact = artifact;
    this.agent = agent;
    this.issues = issues;
  }
}

export class ArtifactRegistry {
  constructor({now = () => new Date().toISOString()} = {}) {
    this.artifacts = new Map();
    this.handoffs = [];
    this.now = now;
  }

  define(id, {kind, owner, content = null, state = 'draft', dependsOn = [], notes = ''} = {}) {
    if (this.artifacts.has(id)) throw new ContractError(`Duplicate artifact id ${id}`, {artifact: id});
    if (!owner) throw new ContractError(`Artifact ${id} needs an owner agent`, {artifact: id});
    if (!STATES.includes(state)) throw new ContractError(`Bad state ${state}`, {artifact: id});
    const deps = {};
    for (const dep of dependsOn) {
      const upstream = this.artifacts.get(dep);
      if (!upstream) throw new ContractError(`Missing upstream ${dep} for ${id}`, {artifact: id, agent: owner});
      deps[dep] = {version: upstream.version, hash: upstream.hash};
    }
    const hash = digest({id, kind, content});
    const record = {
      id, kind, owner, state, notes,
      version: 1, hash,
      base: deps,
      content,
      issues: [],
      history: [{version: 1, hash, state, at: this.now()}],
    };
    this.artifacts.set(id, record);
    return record;
  }

  // Save a new version of an artifact. Its own dependants become stale.
  update(id, content, {notes = ''} = {}) {
    const a = this.get(id);
    if (a.state === 'approved') {
      throw new ContractError(`Artifact ${id} is approved and locked; open a revision instead`, {artifact: id, agent: a.owner});
    }
    a.version += 1;
    a.hash = digest({id, kind: a.kind, content});
    a.content = content;
    a.notes = notes;
    a.state = 'draft';
    a.history.push({version: a.version, hash: a.hash, state: a.state, at: this.now()});
    return a;
  }

  get(id) {
    const a = this.artifacts.get(id);
    if (!a) throw new ContractError(`Unknown artifact ${id}`, {artifact: id});
    return a;
  }

  // True when an upstream dependency moved after this artifact was built.
  staleReasons(id) {
    const a = this.get(id);
    const out = [];
    for (const [dep, seen] of Object.entries(a.base)) {
      const up = this.artifacts.get(dep);
      if (!up) { out.push(`${dep} removed`); continue; }
      if (up.version !== seen.version) out.push(`${dep} version ${seen.version} -> ${up.version}`);
      if (up.hash !== seen.hash) out.push(`${dep} content changed`);
    }
    return out;
  }

  isStale(id) { return this.staleReasons(id).length > 0; }

  setState(id, state, {evidence = [], issues = []} = {}) {
    const a = this.get(id);
    if (!STATES.includes(state)) throw new ContractError(`Bad state ${state}`, {artifact: id});
    if (this.isStale(id)) {
      throw new ContractError(`Cannot advance stale artifact ${id}: ${this.staleReasons(id).join('; ')}`, {artifact: id, agent: a.owner});
    }
    if (state === 'approved' && evidence.length === 0) {
      throw new ContractError(`Artifact ${id} cannot be approved without evidence`, {artifact: id, agent: a.owner});
    }
    if (state === 'validated' && a.history.length < 1) throw new ContractError('No revision to validate', {artifact: id});
    if (state === 'approved' && a.state !== 'validated') {
      throw new ContractError(`Artifact ${id} must be validated before approval (state ${a.state})`, {artifact: id, agent: a.owner});
    }
    a.state = state;
    a.issues = issues;
    a.history.push({version: a.version, hash: a.hash, state, at: this.now(), evidence});
    return a;
  }

  // Downstream closure of one change. Bounded to artifacts that actually depend
  // on this id (directly or transitively), not the whole project.
  affected(id) {
    const hit = new Set([id]);
    let grew = true;
    while (grew) {
      grew = false;
      for (const a of this.artifacts.values()) {
        if (hit.has(a.id)) continue;
        if (Object.keys(a.base).some((d) => hit.has(d))) { hit.add(a.id); grew = true; }
      }
    }
    hit.delete(id);
    return [...hit].sort();
  }

  // Department handoff with dependency ids, upstream versions, owner, next task.
  handoff({from, to, task, artifact, next, issues = [], maxAttempts = 3}) {
    const a = this.get(artifact);
    if (this.isStale(artifact)) {
      throw new ContractError(`Refusing stale handoff of ${artifact}`, {artifact, agent: to, issues: this.staleReasons(artifact)});
    }
    if (!to || !task) throw new ContractError('Handoff needs a receiving agent and a task', {artifact, agent: to});
    const record = {
      id: `handoff:${String(this.handoffs.length + 1).padStart(4, '0')}`,
      from, to, task, next: next ?? null, artifact,
      artifactVersion: a.version, artifactHash: a.hash,
      upstream: a.base,
      state: 'queued', attempts: 0, maxAttempts,
      issues, results: [], at: this.now(),
    };
    this.handoffs.push(record);
    return record;
  }

  // Bounded retries with actionable failure records.
  attempt(handoffId, run) {
    const h = this.handoffs.find((x) => x.id === handoffId);
    if (!h) throw new ContractError(`Unknown handoff ${handoffId}`);
    if (h.state === 'done') throw new ContractError(`Handoff ${handoffId} is already done`);
    if (h.attempts >= h.maxAttempts) {
      h.state = 'failed';
      throw new ContractError(`Handoff ${handoffId} failed after ${h.attempts} attempts; escalate to owner`, {artifact: h.artifact, agent: h.to});
    }
    h.attempts += 1;
    h.state = 'running';
    try {
      const result = run(h);
      h.results.push({attempt: h.attempts, ok: true, result});
      h.state = 'done';
      return result;
    } catch (err) {
      h.results.push({attempt: h.attempts, ok: false, error: err.message});
      h.issues.push(err.message);
      h.state = h.attempts >= h.maxAttempts ? 'failed' : 'queued';
      throw err;
    }
  }

  // Deterministic sequential crew: equivalent to the live agents when parallel
  // subagents are unavailable. Runs tasks in dependency order, skipping tasks
  // whose upstream artifacts are stale, and records every outcome.
  runTasks(tasks) {
    const done = new Map();
    const blocked = [];
    const order = [];
    const visit = (t, stack = []) => {
      if (done.has(t.id) || blocked.some((b) => b.id === t.id)) return;
      if (stack.includes(t.id)) throw new ContractError(`Task cycle: ${[...stack, t.id].join(' -> ')}`);
      for (const dep of t.dependsOn || []) {
        const next = tasks.find((x) => x.id === dep);
        if (!next) throw new ContractError(`Task ${t.id} depends on unknown task ${dep}`);
        visit(next, [...stack, t.id]);
        if (blocked.some((b) => b.id === dep)) { blocked.push({id: t.id, reason: `upstream task ${dep} blocked`}); return; }
      }
      const stale = t.artifacts.flatMap((id) => this.staleReasons(id).map((r) => `${id}: ${r}`));
      if (stale.length) { blocked.push({id: t.id, reason: stale.join('; ')}); return; }
      try {
        done.set(t.id, t.run());
        order.push(t.id);
      } catch (err) {
        blocked.push({id: t.id, reason: err.message});
      }
    };
    for (const t of tasks) visit(t);
    return {
      order,
      results: Object.fromEntries(done),
      blocked,
      ok: blocked.length === 0,
    };
  }
}

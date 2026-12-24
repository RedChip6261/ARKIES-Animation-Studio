// ARKIES authoritative metric system.
//
// Sunforge geometry and rig data are stored in legacy "pattern units". New data
// must be authored in metres. This module publishes the one tested conversion.
//
// ANCHOR (measured, not guessed): the rig places a planted bare foot at
// y = 21.99 pattern units above the actor origin. CHARACTER_BIBLE.json lists
// anklePivotCm = 8.0 for Krishna, so 21.99 u = 0.080 m.
// Consequence: 1 m = 274.875 pattern units. Krishna then stands 1.70 m tall
// (467 u), a house is 6.40 m wide (1,760 u) and the banyan temple tree is
// 10.40 m (2,860 u).
// These cross-checks are asserted in tests/registry.test.mjs.
//
// Y is up. The actor faces +Z. Near (actor left) is +X. This matches
// ARCHITECTURE.md and must not be changed per shot.

export const UNIT_SYSTEM = Object.freeze({
  id: 'sunforge-pattern-unit',
  axisUp: 'Y',
  actorForward: '+Z',
  actorNear: '+X',
  anchorDescription: 'planted bare foot at rig y=21.99 u equals CHARACTER_BIBLE anklePivotCm=8.0 cm',
  anchorUnits: 21.99,
  anchorMeters: 0.08,
});

export const METERS_PER_UNIT = UNIT_SYSTEM.anchorMeters / UNIT_SYSTEM.anchorUnits;
export const UNITS_PER_METER = 1 / METERS_PER_UNIT;

export const u2m = (u) => u * METERS_PER_UNIT;
export const m2u = (m) => m * UNITS_PER_METER;
export const round = (n, p = 4) => Math.round(n * 10 ** p) / 10 ** p;

// Metric box from a pattern-unit box. Values are estimates derived from
// geometry, never measured on a physical set.
export function boxMeters(min, max) {
  return {
    width: round(u2m(max[0] - min[0]), 3),
    height: round(u2m(max[1] - min[1]), 3),
    depth: round(u2m(max[2] - min[2]), 3),
    min: min.map((v) => round(u2m(v), 3)),
    max: max.map((v) => round(u2m(v), 3)),
    estimated: true,
  };
}

// Reference sizes used by the metric scale board and QA. All in metres.
export const SCALE_REFERENCES = Object.freeze({
  actorKrishna: 1.7,
  actorShiva: 1.79,
  door: 1.21,
  houseWidth: 6.4,
  courtyardTamarind: 5.79,
  templeBanyan: 10.4,
  plinth: 0.41,
  stoneCrown: 0.61,
  mandapaLintel: 2.95,
});

// ARKIES cast identity + anatomy source of truth (independent character engine).
//
// Every identity here owns its own data: story role, age, physique, facial
// anatomy, costume, hair, props, voice, realm and timeline. Nothing inherits
// another character's body. `masterGeometry: null` on every identity means no
// mesh is derived from Krishna.
//
// Bases are explicit:
//   bible     — read from CHARACTER_BIBLE.json (which was built from the 108 scripts)
//   authored  — a design decision written here, in metres, for that identity only
//   pending   — no design source yet; the field stays null with a reason
//
// Heights are design targets in metres for the identity's own body. They are
// not measured model extents; measured extents come from buildAnatomy().
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '../..');
const bible = JSON.parse(fs.readFileSync(path.join(ROOT, 'CHARACTER_BIBLE.json'), 'utf8'));
const renderable = bible.renderableModels ?? {};

// Authoring order from the production brief: Krishna first, then Shiva, Tata,
// Lakshmi, Ila, Guru, the students, then the remaining canon in screenplay order.
export const BUILD_ORDER = Object.freeze([
  'krishna', 'shiva', 'tata', 'lakshmi', 'ila', 'guru', 'boy', 'student',
  'karthik', 'kalanemi', 'vishakha', 'devadatta', 'dronavarma', 'chinni',
  'villager', 'child', 'messenger', 'echo', 'guard', 'delegate', 'announcer',
  'scribe', 'sister', 'king', 'wind_master', 'attendant', 'healer', 'elder',
  'competitor', 'traveller', 'boatman', 'secret_voice', 'voice',
  'illusion_voice', 'karthik_follower', 'mother', 'gatekeeper', 'spy',
  'guard_voice', 'families', 'narrator',
]);

// Categories decide how an identity may be used on screen. A background extra
// is never given a named character's face, and a voice-only identity is never
// given a body.
const CATEGORY = {
  krishna: 'lead', shiva: 'lead', tata: 'lead', lakshmi: 'lead', ila: 'lead',
  karthik: 'supporting', kalanemi: 'supporting', vishakha: 'supporting',
  devadatta: 'supporting', dronavarma: 'supporting', chinni: 'creature',
  guru: 'recurring', boy: 'recurring', student: 'recurring', villager: 'recurring',
  messenger: 'recurring', child: 'recurring', echo: 'recurring', guard: 'recurring',
  delegate: 'recurring', announcer: 'recurring', scribe: 'recurring',
  sister: 'recurring', king: 'recurring', wind_master: 'recurring',
  attendant: 'recurring', healer: 'recurring', elder: 'recurring',
  competitor: 'recurring', traveller: 'recurring', boatman: 'recurring',
  karthik_follower: 'recurring', mother: 'recurring', gatekeeper: 'recurring',
  spy: 'recurring', families: 'background',
  narrator: 'voice-only', secret_voice: 'voice-only', voice: 'voice-only',
  illusion_voice: 'voice-only', guard_voice: 'voice-only',
};

// Per-identity anatomy. Values are that character's own body, in metres.
// Ratios differ on purpose: skull index, jaw, neck, shoulder/hip balance, limb
// length, hand and foot size, muscle, belly and stoop are all independent.
// `null` means "no design yet" — never a copy of another identity.
const AUTHORED = {
  krishna: {
    basis: 'bible design target for Krishna, kept exactly as approved',
    heightM: 1.70, weightKg: 58, physique: 'lean adolescent, wiry',
    skull: {lengthM: 0.213, widthM: 0.148, depthM: 0.187, jawWidthM: 0.118, chinM: 0.058, browRidgeM: 0.006, noseLengthM: 0.050, noseWidthM: 0.031, eyeSpacingM: 0.062},
    neck: {lengthM: 0.058, widthM: 0.092},
    torso: {shoulderWidthM: 0.360, chestDepthM: 0.196, waistWidthM: 0.252, hipWidthM: 0.268, lengthM: 0.470, belly: 0.05, muscle: 0.42},
    limbs: {armLengthM: 0.690, upperArmM: 0.300, forearmM: 0.250, handLengthM: 0.180, handWidthM: 0.082, legLengthM: 0.890, thighM: 0.430, shinM: 0.400, footLengthM: 0.243, footWidthM: 0.092},
    ageMarks: {stoopDeg: 2, skinSag: 0.0},
    hair: 'black topknot, one left-side fall',
    costume: 'indigo vest, ivory pleats, terracotta sash, seal thread on the right wrist',
    props: ['unlit clay diya', 'black seal thread'],
    realm: null,
  },
  shiva: {
    basis: 'bible: heavy, grounded, broad; own references',
    heightM: 1.79, weightKg: 73, physique: 'broad farmer build, thick neck, heavy shoulders',
    skull: {lengthM: 0.232, widthM: 0.162, depthM: 0.198, jawWidthM: 0.140, chinM: 0.066, browRidgeM: 0.014, noseLengthM: 0.055, noseWidthM: 0.038, eyeSpacingM: 0.069},
    neck: {lengthM: 0.052, widthM: 0.116},
    torso: {shoulderWidthM: 0.458, chestDepthM: 0.245, waistWidthM: 0.310, hipWidthM: 0.286, lengthM: 0.500, belly: 0.18, muscle: 0.66},
    limbs: {armLengthM: 0.740, upperArmM: 0.320, forearmM: 0.268, handLengthM: 0.199, handWidthM: 0.096, legLengthM: 0.930, thighM: 0.448, shinM: 0.412, footLengthM: 0.262, footWidthM: 0.104},
    ageMarks: {stoopDeg: 1, skinSag: 0.0},
    hair: 'short cropped waves, vermilion tilak',
    costume: 'saffron shoulder wrap, chest-baring dhoti, gold studs',
    props: ['roasted peanuts', 'gravity arrows'],
    realm: 'Mūla 6',
  },
  tata: {
    basis: 'bible: stooped, limping, white stubble',
    heightM: 1.63, weightKg: 54, physique: 'thin elderly frame, forward stoop, uneven right leg',
    skull: {lengthM: 0.226, widthM: 0.151, depthM: 0.196, jawWidthM: 0.104, chinM: 0.052, browRidgeM: 0.019, noseLengthM: 0.058, noseWidthM: 0.036, eyeSpacingM: 0.066},
    neck: {lengthM: 0.062, widthM: 0.084},
    torso: {shoulderWidthM: 0.330, chestDepthM: 0.180, waistWidthM: 0.250, hipWidthM: 0.262, lengthM: 0.455, belly: 0.08, muscle: 0.22},
    limbs: {armLengthM: 0.660, upperArmM: 0.286, forearmM: 0.242, handLengthM: 0.184, handWidthM: 0.080, legLengthM: 0.845, thighM: 0.408, shinM: 0.372, footLengthM: 0.248, footWidthM: 0.088},
    ageMarks: {stoopDeg: 14, skinSag: 0.72, whiteHair: true, limp: 0.08},
    hair: 'white stubble, thin white beard, bound hair',
    costume: 'worn slate shoulder cloth with ivory edging, patched dhoti',
    props: ['cracked brass bell'],
    realm: 'Mokṣa-Dvāra (hidden)',
  },
  lakshmi: {
    basis: 'bible: small, white-haired, strong farm hands',
    heightM: 1.52, weightKg: 48, physique: 'small elderly woman, round soft torso, strong forearms',
    skull: {lengthM: 0.202, widthM: 0.139, depthM: 0.176, jawWidthM: 0.100, chinM: 0.049, browRidgeM: 0.008, noseLengthM: 0.046, noseWidthM: 0.030, eyeSpacingM: 0.059},
    neck: {lengthM: 0.052, widthM: 0.078},
    torso: {shoulderWidthM: 0.302, chestDepthM: 0.174, waistWidthM: 0.252, hipWidthM: 0.298, lengthM: 0.430, belly: 0.22, muscle: 0.26},
    limbs: {armLengthM: 0.608, upperArmM: 0.262, forearmM: 0.224, handLengthM: 0.166, handWidthM: 0.076, legLengthM: 0.780, thighM: 0.372, shinM: 0.342, footLengthM: 0.222, footWidthM: 0.084},
    ageMarks: {stoopDeg: 9, skinSag: 0.66, whiteHair: true},
    hair: 'white hair in a low bun',
    costume: 'green cotton sari, faded border, bangles',
    props: ['copper pot of buttermilk'],
    realm: null,
  },
  ila: {
    basis: 'bible: slim, long braid, silver thread',
    heightM: 1.66, weightKg: 50, physique: 'slim, long-limbed, upright carriage',
    skull: {lengthM: 0.208, widthM: 0.142, depthM: 0.180, jawWidthM: 0.104, chinM: 0.052, browRidgeM: 0.005, noseLengthM: 0.047, noseWidthM: 0.028, eyeSpacingM: 0.063},
    neck: {lengthM: 0.070, widthM: 0.080},
    torso: {shoulderWidthM: 0.328, chestDepthM: 0.180, waistWidthM: 0.224, hipWidthM: 0.274, lengthM: 0.472, belly: 0.03, muscle: 0.34},
    limbs: {armLengthM: 0.700, upperArmM: 0.306, forearmM: 0.256, handLengthM: 0.178, handWidthM: 0.074, legLengthM: 0.884, thighM: 0.434, shinM: 0.396, footLengthM: 0.234, footWidthM: 0.082},
    ageMarks: {stoopDeg: 0, skinSag: 0.0},
    hair: 'long braid with a silver thread, kohl-lined eyes',
    costume: 'pale moon-blue wrap cut for movement, scroll case at the hip',
    props: ['hand mirror', 'scroll case'],
    realm: 'Svādhi 3',
  },
  guru: {
    basis: 'authored: village teacher, middle-aged and soft-framed',
    heightM: 1.66, weightKg: 62, physique: 'middle-aged, soft middle, narrow shoulders',
    skull: {lengthM: 0.222, widthM: 0.150, depthM: 0.191, jawWidthM: 0.114, chinM: 0.056, browRidgeM: 0.011, noseLengthM: 0.054, noseWidthM: 0.034, eyeSpacingM: 0.064},
    neck: {lengthM: 0.056, widthM: 0.098},
    torso: {shoulderWidthM: 0.352, chestDepthM: 0.212, waistWidthM: 0.300, hipWidthM: 0.284, lengthM: 0.468, belly: 0.30, muscle: 0.28},
    limbs: {armLengthM: 0.672, upperArmM: 0.290, forearmM: 0.244, handLengthM: 0.182, handWidthM: 0.086, legLengthM: 0.860, thighM: 0.416, shinM: 0.380, footLengthM: 0.246, footWidthM: 0.094},
    ageMarks: {stoopDeg: 6, skinSag: 0.20, greying: true},
    hair: 'brushed-back greying hair, moustache',
    costume: 'sand-coloured vest, amber shoulder cloth',
    props: ['student register', 'pen'],
    realm: null,
  },
  boy: {
    basis: 'authored: youngest village boy, still growing',
    heightM: 1.44, weightKg: 36, physique: 'child, narrow chest, large head to body ratio',
    skull: {lengthM: 0.200, widthM: 0.142, depthM: 0.178, jawWidthM: 0.100, chinM: 0.044, browRidgeM: 0.004, noseLengthM: 0.040, noseWidthM: 0.028, eyeSpacingM: 0.061},
    neck: {lengthM: 0.048, widthM: 0.074},
    torso: {shoulderWidthM: 0.286, chestDepthM: 0.156, waistWidthM: 0.214, hipWidthM: 0.226, lengthM: 0.392, belly: 0.10, muscle: 0.24},
    limbs: {armLengthM: 0.558, upperArmM: 0.236, forearmM: 0.198, handLengthM: 0.146, handWidthM: 0.068, legLengthM: 0.742, thighM: 0.352, shinM: 0.320, footLengthM: 0.206, footWidthM: 0.080},
    ageMarks: {stoopDeg: 0, skinSag: 0.0},
    hair: 'close crop',
    costume: 'leaf-green vest, plain village cloth',
    props: ['slate'],
    realm: null,
  },
  student: {
    basis: 'authored: testing student, lanky adolescent',
    heightM: 1.58, weightKg: 46, physique: 'lanky adolescent, thin arms, flat chest',
    skull: {lengthM: 0.214, widthM: 0.145, depthM: 0.184, jawWidthM: 0.108, chinM: 0.052, browRidgeM: 0.006, noseLengthM: 0.048, noseWidthM: 0.031, eyeSpacingM: 0.064},
    neck: {lengthM: 0.064, widthM: 0.082},
    torso: {shoulderWidthM: 0.322, chestDepthM: 0.172, waistWidthM: 0.226, hipWidthM: 0.246, lengthM: 0.436, belly: 0.04, muscle: 0.30},
    limbs: {armLengthM: 0.652, upperArmM: 0.284, forearmM: 0.238, handLengthM: 0.172, handWidthM: 0.076, legLengthM: 0.836, thighM: 0.404, shinM: 0.372, footLengthM: 0.236, footWidthM: 0.084},
    ageMarks: {stoopDeg: 1, skinSag: 0.0},
    hair: 'side-swept fringe',
    costume: 'clay-red vest, plain village cloth',
    props: ['testing slate'],
    realm: null,
  },
  karthik: {
    basis: 'bible: academy rival, proud; authored athletic build',
    heightM: 1.82, weightKg: 76, physique: 'tall athletic adolescent, trained shoulders, long legs',
    skull: {lengthM: 0.236, widthM: 0.158, depthM: 0.198, jawWidthM: 0.132, chinM: 0.060, browRidgeM: 0.016, noseLengthM: 0.058, noseWidthM: 0.034, eyeSpacingM: 0.068},
    neck: {lengthM: 0.066, widthM: 0.104},
    torso: {shoulderWidthM: 0.442, chestDepthM: 0.228, waistWidthM: 0.284, hipWidthM: 0.278, lengthM: 0.508, belly: 0.02, muscle: 0.70},
    limbs: {armLengthM: 0.766, upperArmM: 0.334, forearmM: 0.278, handLengthM: 0.200, handWidthM: 0.092, legLengthM: 0.962, thighM: 0.466, shinM: 0.428, footLengthM: 0.268, footWidthM: 0.098},
    ageMarks: {stoopDeg: 0, skinSag: 0.0},
    hair: 'combed high, academy tie',
    costume: 'academy white and saffron training wrap',
    props: ['Suryakiran spear'],
    realm: 'Tejas 4',
  },
  kalanemi: {
    basis: 'bible: main villain; authored tall gaunt presence',
    heightM: 1.97, weightKg: 84, physique: 'very tall, gaunt, long neck, broad hands',
    skull: {lengthM: 0.248, widthM: 0.150, depthM: 0.212, jawWidthM: 0.122, chinM: 0.070, browRidgeM: 0.024, noseLengthM: 0.066, noseWidthM: 0.032, eyeSpacingM: 0.070},
    neck: {lengthM: 0.086, widthM: 0.092},
    torso: {shoulderWidthM: 0.448, chestDepthM: 0.206, waistWidthM: 0.252, hipWidthM: 0.256, lengthM: 0.560, belly: 0.0, muscle: 0.52},
    limbs: {armLengthM: 0.850, upperArmM: 0.372, forearmM: 0.308, handLengthM: 0.216, handWidthM: 0.098, legLengthM: 1.010, thighM: 0.492, shinM: 0.452, footLengthM: 0.276, footWidthM: 0.096},
    ageMarks: {stoopDeg: 0, skinSag: 0.10},
    hair: 'shaved scalp, dark brow tattoos',
    costume: 'dark layered armour cloth, void trim',
    props: ['Silent Conch'],
    realm: 'unknown',
  },
  vishakha: {
    basis: 'bible: general, tragic; authored tall armoured woman',
    heightM: 1.74, weightKg: 66, physique: 'tall, strong-shouldered woman, armoured carriage',
    skull: {lengthM: 0.216, widthM: 0.146, depthM: 0.186, jawWidthM: 0.112, chinM: 0.054, browRidgeM: 0.010, noseLengthM: 0.050, noseWidthM: 0.030, eyeSpacingM: 0.064},
    neck: {lengthM: 0.062, widthM: 0.092},
    torso: {shoulderWidthM: 0.396, chestDepthM: 0.212, waistWidthM: 0.262, hipWidthM: 0.288, lengthM: 0.492, belly: 0.03, muscle: 0.58},
    limbs: {armLengthM: 0.716, upperArmM: 0.312, forearmM: 0.262, handLengthM: 0.186, handWidthM: 0.084, legLengthM: 0.916, thighM: 0.446, shinM: 0.408, footLengthM: 0.250, footWidthM: 0.090},
    ageMarks: {stoopDeg: 0, skinSag: 0.04},
    hair: 'tight battle braid',
    costume: 'grey-violet general armour over dark cloth',
    props: ['general blade', 'signal horn'],
    realm: 'Ājñā 5',
  },
  devadatta: {
    basis: 'bible: mystery figure; authored lean and wrapped',
    heightM: 1.76, weightKg: 62, physique: 'lean, narrow-hipped, hidden gait',
    skull: {lengthM: 0.222, widthM: 0.144, depthM: 0.190, jawWidthM: 0.110, chinM: 0.056, browRidgeM: 0.012, noseLengthM: 0.052, noseWidthM: 0.030, eyeSpacingM: 0.065},
    neck: {lengthM: 0.066, widthM: 0.086},
    torso: {shoulderWidthM: 0.352, chestDepthM: 0.184, waistWidthM: 0.242, hipWidthM: 0.250, lengthM: 0.492, belly: 0.02, muscle: 0.42},
    limbs: {armLengthM: 0.722, upperArmM: 0.314, forearmM: 0.264, handLengthM: 0.188, handWidthM: 0.082, legLengthM: 0.930, thighM: 0.452, shinM: 0.414, footLengthM: 0.252, footWidthM: 0.088},
    ageMarks: {stoopDeg: 3, skinSag: 0.06},
    hair: 'wrapped head cloth, no visible fringe',
    costume: 'travel-worn ochre wrap, deep hood',
    props: ['sealed letter'],
    realm: null,
  },
  dronavarma: {
    basis: 'bible: academy gatekeeper; authored heavy older master',
    heightM: 1.71, weightKg: 78, physique: 'stocky older master, deep chest, short neck',
    skull: {lengthM: 0.228, widthM: 0.158, depthM: 0.194, jawWidthM: 0.128, chinM: 0.060, browRidgeM: 0.020, noseLengthM: 0.056, noseWidthM: 0.038, eyeSpacingM: 0.068},
    neck: {lengthM: 0.050, widthM: 0.114},
    torso: {shoulderWidthM: 0.424, chestDepthM: 0.238, waistWidthM: 0.312, hipWidthM: 0.294, lengthM: 0.478, belly: 0.26, muscle: 0.50},
    limbs: {armLengthM: 0.694, upperArmM: 0.300, forearmM: 0.252, handLengthM: 0.190, handWidthM: 0.094, legLengthM: 0.878, thighM: 0.426, shinM: 0.388, footLengthM: 0.252, footWidthM: 0.098},
    ageMarks: {stoopDeg: 5, skinSag: 0.34, greying: true},
    hair: 'cropped grey, full grey beard',
    costume: 'academy master saffron sash over white',
    props: ['gate staff'],
    realm: 'Tejas 6',
  },
  chinni: {
    basis: 'bible: spirit-monkey cub, ember-orange fur',
    heightM: 0.42, weightKg: 2.4, physique: 'small quadruped-capable spirit cub, long tail',
    skull: {lengthM: 0.086, widthM: 0.074, depthM: 0.082, jawWidthM: 0.048, chinM: 0.020, browRidgeM: 0.002, noseLengthM: 0.014, noseWidthM: 0.014, eyeSpacingM: 0.028},
    neck: {lengthM: 0.026, widthM: 0.040},
    torso: {shoulderWidthM: 0.108, chestDepthM: 0.084, waistWidthM: 0.092, hipWidthM: 0.098, lengthM: 0.168, belly: 0.12, muscle: 0.44},
    limbs: {armLengthM: 0.176, upperArmM: 0.078, forearmM: 0.064, handLengthM: 0.048, handWidthM: 0.028, legLengthM: 0.166, thighM: 0.078, shinM: 0.064, footLengthM: 0.058, footWidthM: 0.028},
    ageMarks: {stoopDeg: 0, skinSag: 0.0},
    hair: 'ember-orange fur, curled tail, cream muzzle',
    costume: 'no clothing; ember-marked chest',
    props: ['stolen peanuts'],
    realm: null,
  },
  villager: {
    basis: 'bible: recurring village extra; authored average adult farmer',
    heightM: 1.70, weightKg: 62, physique: 'average adult farmer, moderate build',
    skull: {lengthM: 0.218, widthM: 0.150, depthM: 0.190, jawWidthM: 0.120, chinM: 0.058, browRidgeM: 0.010, noseLengthM: 0.050, noseWidthM: 0.033, eyeSpacingM: 0.063},
    neck: {lengthM: 0.060, widthM: 0.095},
    torso: {shoulderWidthM: 0.380, chestDepthM: 0.205, waistWidthM: 0.275, hipWidthM: 0.280, lengthM: 0.480, belly: 0.10, muscle: 0.40},
    limbs: {armLengthM: 0.700, upperArmM: 0.305, forearmM: 0.255, handLengthM: 0.182, handWidthM: 0.084, legLengthM: 0.900, thighM: 0.435, shinM: 0.400, footLengthM: 0.250, footWidthM: 0.092},
    ageMarks: {stoopDeg: 3, skinSag: 0.10},
    hair: 'short dark hair, simple part',
    costume: 'plain earth-toned dhoti and shoulder cloth',
    props: [],
    realm: null,
  },
};
// identity but no invented body. Each keeps its own record and a reason.
const NO_DESIGN_REASON = 'No physical description in CHARACTER_BIBLE.json or the scripts. Needs a named design pass before geometry is built; no other character may stand in.';

function episodeOf(lineId) {
  const m = /^E(\d{3})_/.exec(lineId ?? '');
  return m ? Number(m[1]) : null;
}

function buildIdentity(c) {
  const a = AUTHORED[c.id] ?? null;
  const speaker = c.speaker ?? null;
  const category = CATEGORY[c.id] ?? (c.kind === 'named' ? 'supporting' : 'recurring');
  const first = speaker?.firstLine ?? null;
  const last = speaker?.lastLine ?? null;
  const rm = renderable[c.id] ?? null;
  const geometry = rm ? 'approved' : 'pending'; // Krishna only; others reviewed later
  return {
    id: c.id,
    identityId: `character:${c.id}`,
    name: c.name,
    kind: c.kind,
    category,
    speaking: (speaker?.dialogueLines ?? 0) > 0,
    dialogueLines: speaker?.dialogueLines ?? 0,
    labelsTe: speaker?.labels_te ?? [],
    timeline: {
      firstLine: first,
      lastLine: last,
      firstEpisode: episodeOf(first),
      lastEpisode: episodeOf(last),
      episodes: first && last ? episodeOf(last) - episodeOf(first) + 1 : 0,
    },
    story: {
      role: c.storyProfile?.Role ?? null,
      age: c.storyProfile?.Age ?? null,
      personality: c.storyProfile?.Personality ?? null,
      voiceHabit: c.storyProfile?.['Voice habit'] ?? c.voice?.direction ?? null,
      motif: c.storyProfile?.Motif ?? null,
      realm: c.startingRealm ?? c.storyProfile?.['Realm at start'] ?? null,
      look: c.design?.look ?? null,
      palette: c.design?.palette ?? null,
      source: c.source,
      sources: c.design?.sources ?? [c.source],
    },
    voice: c.voice?.id ?? null,
    anatomy: a ? {
      basis: a.basis,
      heightM: a.heightM,
      weightKg: a.weightKg,
      physique: a.physique,
      skull: a.skull,
      neck: a.neck,
      torso: a.torso,
      limbs: a.limbs,
      ageMarks: a.ageMarks,
      hair: a.hair,
      costume: a.costume,
      props: a.props,
      realm: a.realm ?? null,
    } : null,
    anatomyPending: a ? null : NO_DESIGN_REASON,
    // No identity may point at another identity's mesh. Krishna's approved model
    // is its own; every other identity must get its own generated geometry.
    masterGeometry: c.id === 'krishna' ? 'samples/Krishna_F001.glb' : null,
    inheritedFrom: null,
    geometry: {
      state: c.id === 'krishna' ? 'approved' : (a ? 'designed' : 'pending'),
      source: c.id === 'krishna' ? 'samples/Krishna_F001.glb (approved, untouched)' : (a ? 'src/anatomy.js buildAnatomy()' : null),
      meshId: c.id === 'krishna' ? 'mesh:krishna.glb' : (a ? `mesh:${c.id}.anatomy` : null),
      hash: null,
      bounds: null,
    },
    sheet: {
      turnaround: rm?.turnaround ?? null,
      status: c.id === 'krishna' ? 'approved' : 'pending',
    },
    approval: c.id === 'krishna' ? 'approved' : 'unapproved',
    notes: rm ? (rm.status ?? '') : (a ? 'Anatomy designed; mesh generation and review pending.' : 'Identity only; anatomy pending.'),
  };
}

export const CAST = Object.freeze(bible.characters.map(buildIdentity));

export const BUILT_IDS = Object.freeze(CAST.filter((c) => c.anatomy).map((c) => c.id));
export const PENDING_ANATOMY = Object.freeze(CAST.filter((c) => !c.anatomy).map((c) => c.id));
export const byId = (id) => CAST.find((c) => c.id === id) ?? null;

export function castReport() {
  const speaking = CAST.filter((c) => c.speaking);
  return {
    identities: CAST.length,
    speakingIndividuals: speaking.length,
    background: CAST.filter((c) => c.category === 'background').length,
    voiceOnly: CAST.filter((c) => c.category === 'voice-only').length,
    withAnatomy: BUILT_IDS.length,
    withoutAnatomy: PENDING_ANATOMY.length,
    approved: CAST.filter((c) => c.approval === 'approved').length,
    order: BUILD_ORDER.filter((id) => byId(id)),
    unknownIds: CAST.map((c) => c.id).filter((id) => !BUILD_ORDER.includes(id)),
    missingFromOrder: BUILD_ORDER.filter((id) => !byId(id)),
  };
}

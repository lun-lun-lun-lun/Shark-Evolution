// Spec: wiki/systems/animation.md ("Swimming body")
//
// A player shark's swimming body, after real sharks and the best games and films (reports/Shark swimming in life and
// games.md). The head goes where the movement puts it. The body follows its path, held to it by the water, so a turn
// bends it round and a loop coils it. The tail beats in a travelling wave written in body lengths, its sweep steady
// and its beat carrying the speed. Roll travels down the body as a short twist. The fins stay stiff until they have a
// job: turning, climbing, diving, braking, boosting. Every clock slows with size, and one-shot moves (bites, dodges,
// rolls, breaches and each species' signature) carry the drama. Cosmetic only: it never feeds back into movement, and
// the bite point stays the head's.
//
// Engine-agnostic on purpose, so the game's Luau port drives bones the same way: it reads each bone's rest head and
// tail (model space, +Y up, the snout towards +Z), takes the head's frame each frame, and writes each driven bone's
// rotation as a delta from rest in model space. An adapter turns those into local rotations: for a bone b with parent
// p, local = rest(p)⁻¹ · delta(p)⁻¹ · delta(b) · rest(b), where rest() is the bone's rest orientation in model space;
// in Roblox that is the Bone's Transform, rest(b)⁻¹ · delta(p)⁻¹ · delta(b) · rest(b). Nothing allocates per frame.
import { Matrix4, Quaternion, Vector3 } from 'three';

// The spine, snout to tail: segment k runs from joint k to joint k + 1, and each is one bone.
export const CHAIN = ['Head', 'Chest', 'Spine1', 'Spine2', 'Spine3', 'Spine4', 'Tail'];
// Fins on springs, each list a bone chain from the body outwards. Bones a shark lacks are skipped.
export const FINS = [['PectoralL', 'PectoralL2'], ['PectoralR', 'PectoralR2'], ['Dorsal'], ['Dorsal2'],
  ['TailUpper', 'TailWhip'], ['TailLower']];
const PLACE_ORDER = ['Chest', 'Spine1', 'Head', 'Spine2', 'Spine3', 'Spine4', 'Tail'];  // the chain, parents first

// Tunables. The wiki page names each one next to its value. Rates and frequencies are a 7.9-stud lemon shark's: every clock
// is multiplied by the shark's `clock` (size, below).
export const SWIM = {
  maxStep: 1 / 60,        // s: frames longer than this run in equal substeps
  maxDt: 1 / 15,          // s: a longer frame (a hitch, a hidden tab) is cut to this
  maxMoves: 4,            // one-shot moves playing at once, mixed; one started past this isn't played
  // A thrash, its jaws in something and tearing: set by the caller each frame, 0 to 1. The head whips from side to side hz
  // times a second (times the clock) by headDeg, the whole body bends against it by bendDeg, rolls by rollDeg at half the
  // rate and bobs by liftDeg; the tail sweeps wider and beats faster, and the jaw clamps to jawDeg.
  thrash: { hz: 4.2, headDeg: 36, bendDeg: 16, rollDeg: 20, liftDeg: 8, sweep: 0.5, beats: 1.6, jawDeg: 14 },
  // Size: clock = (total length / size.ref)^size.exponent, kept within size.min..size.max, so a shark 10 times the
  // lemon shark's length runs every clock at about a third of the speed and reads as big: its beat's floor and cap, its fin
  // springs, its spine's spring-back, its twist and its easing. Moves last clock^-size.moves times as long. The water's
  // drag isn't a clock: it holds every size to its path alike.
  size: { ref: 7.9, exponent: -0.5, min: 0.25, max: 1.25, moves: 0.5 },
  // The spine. The water damps each joint's momentum weakly along its segment and strongly across it, so the body
  // follows the head's path instead of skidding outward. Each joint springs back towards its rest angle against the
  // segment in front without that spring-back turning into momentum, and bends at most `bend` degrees.
  dragAlong: 3.2,         // 1/s
  dragSide: 25,           // 1/s: 15 keeps more swing; 40 follows the head almost exactly
  stiff: [0, 6, 4.5, 4, 3.5, 3.5, 3.5],  // 1/s per segment
  bend: [0, 28, 34, 38, 42, 44, 46],     // degrees per segment
  twist: { looseRate: 9, looseMaxDeg: 26 },  // set pieces loosen each style's twist to this, so a roll corkscrews
  // Curled into a spin's wheel, the fins hold to their pose: each fin's spring lets go of its swing at this rate a second
  // for each radian the wheel curls, times the clock.
  wheelFinHold: 12,
  beat: {
    minHz: 0.35,          // the beat's floor: slow sharks make big, lazy sweeps
    maxHz: 3.2,           // its cap (a 30 fps phone draws 9 frames a beat here)
    boostBeats: 0.2,      // more beats for the same speed while boosting: a shorter stride
    boostSweep: 0.25,     // a wider sweep while boosting
    kick: 0.35,           // the first beat of a boost, a dodge or a breach sweeps this much wider...
    maxSweep: 1.5,        // and nothing makes the sweep more than this many times the style's
    kickRate: 2.5,        // ...fading at this rate per second
    ampRate: 20,          // the sweep eases to what it should be at this rate per second, so a kick or a move never jolts the tail
    headMaxDeg: 10,       // the wave turns the head at most this far either way, so the camera and the bite stay steady
    headOscRatio: 1.5,    // a hammerhead sweeps its head this many times per tail beat
  },
  trim: { slow: 0.5, level: 1.75, rate: 2 },  // nose up by style.trimDeg below `slow` body lengths a second, level by `level`
  glide: {
    descentDeg: 10, fullDeg: 20,  // diving steeper than this without boosting glides, fully by fullDeg
    residual: 0.25,       // the sweep left while gliding
    slowBeat: 0.5,        // and the beat slows by this share
    rate: 2.5,            // eased in and out at this rate per second
    longBoost: 1.5, coast: 0.8,   // after boosting this long, coast this long before beating again
    flickEvery: 2.5,      // a long glide flicks the tail this often, so the shark never looks as if it floats
  },
  fin: {                  // hz: the spring (damped relative to where the fin is carried), and never under beats
                          // times the tail beat, so the beat can't set it ringing; zeta: its damping ratio; maxDeg: the
                          // most it flexes from its pose; sweepDeg: swept back per total length a second of speed
    Pectoral: { hz: 3.2, beats: 2.5, zeta: 0.6, maxDeg: 30, sweepDeg: 6, sweepMaxDeg: 12 },
    Pectoral2: { hz: 3.8, beats: 2.5, zeta: 0.6, maxDeg: 24, sweepDeg: 3, sweepMaxDeg: 6 },
    Dorsal: { hz: 6, beats: 6, zeta: 0.7, maxDeg: 7, sweepDeg: 1.5, sweepMaxDeg: 3 },
    Dorsal2: { hz: 3.6, beats: 2.5, zeta: 0.6, maxDeg: 15, sweepDeg: 2, sweepMaxDeg: 5 },
    TailUpper: { hz: 7, beats: 3, zeta: 0.7, maxDeg: 0, sweepDeg: 0, sweepMaxDeg: 0 },  // maxDeg 0: the style's lobeMaxDeg
    TailLower: { hz: 7, beats: 3, zeta: 0.7, maxDeg: 0, sweepDeg: 0, sweepMaxDeg: 0 },
    TailWhip: { hz: 4.5, beats: 2, zeta: 0.55, maxDeg: 40, sweepDeg: 0, sweepMaxDeg: 0 },
  },
  pectoral: {             // the pectoral fins' jobs, in degrees
    turnFwdDeg: 13, turnDownDeg: 20, turnTwistDeg: 5, turnRef: 2.5,  // the inside fin brakes a turn of turnRef rad/s
    climbDeg: 14, diveDeg: 22, pitchRef: 1,  // trailing edges flip up to climb and down to dive, at pitchRef rad/s
    brakeDeg: 25, brakeRef: 1.5,  // both spread forward when slowing at brakeRef body lengths a second squared
    tuckDeg: 18,          // and tuck back while boosting
    scullDeg: 12,         // the angel shark rows with them, with the beat
    walkDeg: 25, walkHz: 1.1, walkBelow: 0.4,  // the epaulette walks on them below walkBelow body lengths a second
  },
  jaw: { cruiseDeg: 2, boostDeg: 10, rate: 6 },   // the mouth hangs a little open, more while boosting
  bank: { gain: 0.3, rate: 5 },                   // roll into turns: see bankUp(); each style caps it
  side: { deg: 55, after: 4, quietTurn: 0.35, rate: 0.8, hold: 40 },  // the great hammerhead's side-swimming
  gapeDeg: 55,            // a bite's gape, unless the shark sets its own
};

// Swim styles, from the measured species (the report's table). wavelength: the body wave's length; sweep: the tail
// tip's sweep, peak to peak; both in total lengths. envelope: the wave's amplitude along the body, a + b·x + c·x² with
// x from the snout (0) to the tail tip (1). stride: total lengths swum per beat. bankDeg: the most it banks in a turn.
// twistRate (1/s) and twistMaxDeg: how a roll travels down the body. trimDeg: nose up at slow speed. lobeMaxDeg: how
// far the tail lobes flex. headOscDeg: a hammerhead's extra head sweep.
export const STYLES = {
  lamnid: { wavelength: 1.15, sweep: 0.17, envelope: [0.2, -0.825, 1.625], stride: 0.8, bankDeg: 18, twistRate: 30,
    twistMaxDeg: 11, trimDeg: 0, lobeMaxDeg: 12, headOscDeg: 0 },
  requiem: { wavelength: 0.95, sweep: 0.2, envelope: [0.25, -0.65, 1.4], stride: 0.7, bankDeg: 38, twistRate: 30,
    twistMaxDeg: 11, trimDeg: 8, lobeMaxDeg: 20, headOscDeg: 0 },
  hammerhead: { wavelength: 0.95, sweep: 0.2, envelope: [0.25, -0.65, 1.4], stride: 0.7, bankDeg: 10, twistRate: 30,
    twistMaxDeg: 11, trimDeg: 6, lobeMaxDeg: 20, headOscDeg: 4 },
  bottom: { wavelength: 0.75, sweep: 0.21, envelope: [0.31, -0.16, 0.85], stride: 0.55, bankDeg: 40, twistRate: 30,
    twistMaxDeg: 12, trimDeg: 10, lobeMaxDeg: 22, headOscDeg: 0 },
  eel: { wavelength: 0.65, sweep: 0.2, envelope: [0.367, 0.323, 0.31], stride: 0.5, bankDeg: 45, twistRate: 9,
    twistMaxDeg: 26, trimDeg: 4, lobeMaxDeg: 24, headOscDeg: 0 },
  giant: { wavelength: 1, sweep: 0.18, envelope: [0.25, -0.65, 1.4], stride: 0.75, bankDeg: 25, twistRate: 30,
    twistMaxDeg: 11, trimDeg: 3, lobeMaxDeg: 16, headOscDeg: 0 },
};

// Each player shark: its style and anything it sets differently. flex multiplies the bend limits and divides the
// stiffness (eel-like and slender sharks above 1, heavy and stiff-bodied ones below). special: its signature move.
// sideSwim, walk, scull: behaviours (the great hammerhead, the epaulette, the angel shark). Unlisted sharks swim as
// requiem sharks.
export const SHARKS = {
  'mako-shark': { style: 'lamnid', flex: 0.85, special: 'slap' },
  'great-white': { style: 'lamnid', flex: 0.85, special: 'slap' },
  'megalodon': { style: 'lamnid', flex: 0.8, special: 'slap', gapeDeg: 65 },
  'cretoxyrhina': { style: 'lamnid', flex: 0.85, special: 'slap' },
  'lemon-shark': { style: 'requiem' },
  'blacktip-reef-shark': { style: 'requiem' },
  'bull-shark': { style: 'requiem', flex: 0.9 },
  'blue-shark': { style: 'requiem', flex: 1.2 },
  'tiger-shark': { style: 'requiem', flex: 0.9 },
  'sand-tiger': { style: 'requiem', trimDeg: 0, lobeMaxDeg: 30 },
  'thresher-shark': { style: 'requiem', flex: 1.2, special: 'whip', bankDeg: 25, trimDeg: 0 },
  'helicoprion': { style: 'requiem' },
  'goldfish': { style: 'requiem' },
  'bonnethead': { style: 'hammerhead', flex: 1.15, headOscDeg: 5, special: 'corkscrew' },
  'great-hammerhead': { style: 'hammerhead', flex: 1.15, headOscDeg: 3, sideSwim: true, special: 'corkscrew' },
  'nurse-shark': { style: 'bottom', flex: 1.1 },
  'bamboo-shark': { style: 'bottom', flex: 1.25 },
  'epaulette-shark': { style: 'bottom', flex: 1.3, walk: true },
  'zebra-shark': { style: 'bottom', flex: 1.15 },
  'wobbegong': { style: 'bottom', flex: 1.1 },
  'leopard-shark': { style: 'bottom', flex: 1.15, wavelength: 0.77 },
  'horn-shark': { style: 'bottom' },
  'swell-shark': { style: 'bottom', flex: 0.9 },
  'sawshark': { style: 'bottom', flex: 1.1 },
  'spiny-dogfish': { style: 'bottom', flex: 1.1 },
  'dwarf-lanternshark': { style: 'bottom', flex: 1.1 },
  'cookiecutter-shark': { style: 'bottom', special: 'spin' },
  'sixgill-shark': { style: 'bottom', flex: 1.1 },
  'angel-shark': { style: 'bottom', flex: 0.8, scull: true, special: 'strike' },
  'goblin-shark': { style: 'bottom', special: 'slingshot', gapeDeg: 60 },
  'frilled-shark': { style: 'eel', flex: 1.55 },
  'whale-shark': { style: 'giant', flex: 0.75, special: 'feed' },
  'basking-shark': { style: 'giant', flex: 0.75, special: 'feed' },
  'greenland-shark': { style: 'giant', flex: 0.85 },
  'ptychodus': { style: 'giant', flex: 0.8 },
};

// One-shot moves and how long each lasts on the lemon shark, in seconds. Every shark has the first six; `special` names
// its signature, one of the rest.
export const MOVES = {
  bite: 0.42,       // the head lifts as the jaw opens, gape peaks fast, the jaw snaps shut as the head drops
  shake: 1,         // hold and shake: a saw-bite's head-shaking, compressed to a second
  dodge: 0.32,      // a C-start: the body bends 60° in 0.15 s, counter-bends and is done in a third of a second
  roll: 0.7,        // a barrel roll that corkscrews down the body
  breach: 1.3,      // a burst: the beat triples, the body pitches up and rolls as it goes
  hunch: 3.5,       // the threat display: snout up, back arched, fins down, exaggerated swimming
  slap: 1.1,        // a white shark's side-roll tail slap
  whip: 1.9,        // a thresher's overhead tail slap: fins in, the rear lifts, the tail flies over the head in 0.4 s
  strike: 0.5,      // an angel shark's ambush: the head snaps up and the jaws open in under a tenth of a second
  slingshot: 1.4,   // a goblin shark's jaws shoot out and snap shut
  spin: 1.3,        // a cookiecutter's spinning bite
  corkscrew: 1.8,   // a hammerhead's corkscrew display
  feed: 4,          // a filter feeder's open-mouthed cruise
};
export const BASIC_MOVES = ['bite', 'shake', 'dodge', 'roll', 'breach', 'hunch'];

// A shark's swimming profile: its style with its own settings laid over it.
export function profileFor(name) {
  const s = SHARKS[name] || {};
  const style = { ...STYLES[s.style || 'requiem'] };
  for (const k of Object.keys(style)) if (s[k] !== undefined) style[k] = s[k];
  return { name, styleName: s.style || 'requiem', style, flex: s.flex ?? 1, special: s.special || 'shake',
    gapeDeg: s.gapeDeg ?? SWIM.gapeDeg, sideSwim: !!s.sideSwim, walk: !!s.walk, scull: !!s.scull };
}

const DEG = Math.PI / 180, TAU = 2 * Math.PI;
const _a = new Vector3(), _b = new Vector3(), _c = new Vector3(), _d = new Vector3(), _x = new Vector3();
const _f = new Vector3(), _u = new Vector3(), _w = new Vector3();
const _q = new Quaternion(), _q2 = new Quaternion(), _q3 = new Quaternion(), _m = new Matrix4();
const _axis = new Vector3(), _turn = new Quaternion();  // turnTowards' own: callers pass the other scratch vectors
const UP = new Vector3(0, 1, 0), RIGHT = new Vector3(1, 0, 0), FORWARD = new Vector3(0, 0, 1);

const clamp = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x);
const smoothstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const bump = (u, a, b, c, d) => smoothstep(a, b, u) * (1 - smoothstep(c, d, u));

// up made perpendicular to the unit vector dir, normalised; a fallback if they're parallel.
function orthoUp(out, up, dir) {
  out.copy(up).addScaledVector(dir, -up.dot(dir));
  if (out.lengthSq() < 1e-10) out.copy(Math.abs(dir.y) < 0.9 ? UP : RIGHT).addScaledVector(dir, -(Math.abs(dir.y) < 0.9 ? dir.y : dir.x));
  return out.normalize();
}

// The rotation taking model axes (+Z forward, +Y up) to a frame facing dir with up (unit, perpendicular).
export function frameQuat(out, dir, up) {
  _x.crossVectors(up, dir);
  _m.makeBasis(_x, up, dir);
  return out.setFromRotationMatrix(_m);
}

// Turn unit vector v towards unit vector target by at most maxAngle radians.
function turnTowards(v, target, maxAngle) {
  const cos = Math.min(1, Math.max(-1, v.dot(target)));
  const ang = Math.acos(cos);
  if (ang <= maxAngle || ang < 1e-6) return v.copy(target);
  _axis.crossVectors(v, target);
  if (_axis.lengthSq() < 1e-12) _axis.copy(Math.abs(v.y) < 0.9 ? UP : RIGHT).cross(v);
  _turn.setFromAxisAngle(_axis.normalize(), maxAngle);
  return v.applyQuaternion(_turn).normalize();
}

// out = the rotation turning unit vector v by angle about the axis v × target (towards target); identity if they're
// parallel.
function swingTowards(out, v, target, angle) {
  _axis.crossVectors(v, target);
  const l = _axis.length();
  return l < 1e-6 ? out.set(0, 0, 0, 1) : out.setFromAxisAngle(_axis.multiplyScalar(1 / l), angle);
}

// Visual bank: the up a swimmer leans to in a turn, like a plane's: tipped from world up towards the turn's centre by
// its sideways acceleration (in body lengths per second squared), at most maxDeg (the style's bankDeg). The movement
// keeps the physics body upright; this only rolls what's drawn, and the roll then travels down the body.
export function bankUp(out, forward, latAccel, bodyLength, maxDeg = 45, gain = SWIM.bank.gain) {
  out.copy(latAccel).multiplyScalar(gain / Math.max(bodyLength, 1e-6)).add(UP);
  orthoUp(out, out, forward);
  const max = maxDeg * DEG;
  orthoUp(_a, UP, forward);
  const ang = Math.acos(Math.min(1, Math.max(-1, out.dot(_a))));
  if (ang > max) { _b.copy(out); out.copy(_a); turnTowards(out, _b, max); }
  return out;
}

class Fin {
  constructor(name, parent, rest, len, cfg, maxDeg) {
    this.name = name; this.parent = parent; this.rest = rest; this.len = len; this.cfg = cfg;
    this.maxAngle = maxDeg * DEG;
    this.side = /L2?$/.test(name) ? 1 : /R2?$/.test(name) ? -1 : 0;  // +1 on the left (+X), -1 on the right
    this.kind = name.replace(/[LR](2?)$/, '$1');
    this.restDir = rest.tail.clone().sub(rest.head).normalize();
    this.head = new Vector3(); this.goal = new Vector3(); this.goalDir = new Vector3(); this.tip = new Vector3();
    this.off = new Vector3(); this.offVel = new Vector3();       // the spring: the tip's offset from its goal
    this.goalPrev = new Vector3(); this.goalVel = new Vector3(); this.fresh = true;
    this.pose = new Quaternion();
    this.x0 = 0; this.x1 = 0; this.lat = 0; this.vert = 0;  // tail lobes: where they sit on the midline, and their turns
  }
}

export class SwimBody {
  // bones: name -> { parent, head: [x, y, z], tail: [x, y, z] } in model space. profile: profileFor(name), or a number
  // (a flex for an unlisted requiem shark). opts.length: the shark's total length in studs for its clock, if its
  // bones aren't in studs.
  constructor(bones, profile = 1, opts = {}) {
    if (typeof profile === 'number') profile = { ...profileFor(''), flex: profile };
    const v = (a) => new Vector3(a[0], a[1], a[2]);
    this.profile = profile; this.style = profile.style;
    this.rest = {};  // name -> { parent, head, tail } as Vector3s
    for (const [name, b] of Object.entries(bones)) this.rest[name] = { parent: b.parent, head: v(b.head), tail: v(b.tail) };
    const r = this.rest;
    // Joints, snout to tail base: snout, neck, centre, then the end of each spine bone behind it.
    this.R = [r.Head.tail, r.Head.head, r.Chest.head, r.Spine1.tail, r.Spine2.tail, r.Spine3.tail, r.Spine4.tail,
      r.Tail.tail].map((p) => p.clone());
    const n = CHAIN.length;
    this.e = []; this.len = []; this.u = []; this.restInv = [];
    for (let k = 0; k < n; k++) {
      const e = this.R[k + 1].clone().sub(this.R[k]);
      this.len.push(e.length()); e.normalize(); this.e.push(e);
      const u = orthoUp(new Vector3(), UP, e); this.u.push(u);
      this.restInv.push(frameQuat(new Quaternion(), e, u).invert());
    }
    this.length = this.len.reduce((s, x) => s + x, 0);  // snout to tail base
    // Total length, snout to the farthest tail tip along the body's axis, and each joint's place along it (0 at the
    // snout, 1 at the tail tip): the wave is written in these.
    const axis = this.R[0].clone().sub(this.R[n]).normalize(), snout = this.R[0];
    const along = (p) => _a.copy(snout).sub(p).dot(axis);
    this.TL = along(this.R[n]);
    for (const nm of ['TailUpper', 'TailLower', 'TailWhip']) if (r[nm]) this.TL = Math.max(this.TL, along(r[nm].tail));
    this.xj = this.R.map((p) => along(p) / this.TL);
    this.xm = this.e.map((_, k) => (this.xj[k] + this.xj[k + 1]) / 2);
    this.xc = this.xj[2];
    // A curl toward the belly into a wheel, set by the caller each frame (a fast spin in the air): how far the snout's
    // and the tail's segments turn down, in radians, the curve even between (π closes the ring).
    this.wheel = 0;
    // How hard it's thrashing, set by the caller each frame, 0 to 1 (SWIM.thrash).
    this.thrash = 0; this.thrashPhase = 0;
    const studs = opts.length ?? this.TL;
    this.clock = clamp((studs / SWIM.size.ref) ** SWIM.size.exponent, SWIM.size.min, SWIM.size.max);
    this.moveScale = this.clock ** -SWIM.size.moves;
    this.flex = profile.flex;
    this.stiff = SWIM.stiff.map((s) => s / profile.flex);
    this.bend = SWIM.bend.map((d) => d * profile.flex * DEG);
    // State.
    this.X = this.R.map((p) => p.clone()); this.P = this.R.map((p) => p.clone());
    this.W = this.u.map((u) => u.clone()); this.D = this.u.map(() => new Quaternion());
    this.lead = { pos: new Vector3(), quat: new Quaternion(), prevPos: new Vector3(), prevQuat: new Quaternion(),
      raw: new Quaternion() };
    this.phase = 0; this.headPhase = 0; this.walkPhase = 0; this.hz = 0; this.amp = 0;
    this.speed = 0; this.boost = 0; this.accel = 0; this.yawRate = 0; this.pitchRate = 0;
    this.kick = 0; this.glide = 0; this.glideTime = 0; this.boostTime = 0; this.coastLeft = 0;
    this.trim = 0; this.sideRoll = 0; this.sideSign = 1; this.straightTime = 0; this.sideHeld = 0;
    this.jawEase = SWIM.jaw.cruiseDeg * DEG; this.jaw = this.jawEase;
    // Moves playing, mixed: a fixed set of slots, each free or holding one move's name, time, length and side. `move`
    // names the newest still playing.
    this.moves = Array.from({ length: SWIM.maxMoves }, () => ({ name: null, t: 0, dur: 1, dir: 1 }));
    this.move = null; this.moveDir = 1;
    this.mv = { headYaw: 0, cBend: 0, tailFlick: 0, headLift: 0, arch: 0, curl: 0, roll: 0, pitch: 0, beatMul: 1,
      ampMul: 1, jaw: 0, jawW: 0, jawFwd: 0, pecDown: 0, pecTuck: 0, loose: 0 };
    this.lastH = SWIM.maxStep; this.ratio = 1;  // the last substep's length, for time-corrected Verlet
    this.y = this.R.map(() => 0);               // the midline's sideways offset at each joint, in total lengths
    this.ang = this.e.map(() => 0);             // each segment's turn from the wave and the moves, sideways...
    this.angV = this.e.map(() => 0);            // ...and up
    // Outputs: a model-space delta per driven bone, and each driven bone's head.
    this.out = {}; this.headPos = {}; this.jawShift = new Vector3();
    for (const name of ['Root', 'Jaw', ...CHAIN]) if (r[name]) this.out[name] = new Quaternion(), this.headPos[name] = new Vector3();
    this.fins = [];
    for (const chain of FINS) {
      let parent = r[chain[0]] ? r[chain[0]].parent : null;
      for (const name of chain) {
        if (!r[name] || r[name].parent !== parent) break;
        const key = name.replace(/[LR](2?)$/, '$1');
        const cfg = SWIM.fin[key] || SWIM.fin.Dorsal;
        const f = new Fin(name, parent, r[name], r[name].tail.distanceTo(r[name].head), cfg, cfg.maxDeg || this.style.lobeMaxDeg);
        if (key.startsWith('Tail')) { f.x0 = along(r[name].head) / this.TL; f.x1 = along(r[name].tail) / this.TL; }
        this.fins.push(f);
        this.out[name] = new Quaternion(); this.headPos[name] = new Vector3();
        parent = name;
      }
    }
    this.waveDelta = this.u.map(() => new Quaternion());
    this.headDir = r.Head.tail.clone().sub(r.Head.head).normalize();
  }

  // Put the body straight, at rest shape, with its snout at pos facing quat.
  reset(pos, quat) {
    const L = this.lead;
    L.pos.copy(pos); L.quat.copy(quat); L.prevPos.copy(pos); L.prevQuat.copy(quat); L.raw.copy(quat);
    for (let k = 0; k < this.R.length; k++) {
      this.X[k].copy(this.R[k]).sub(this.R[0]).applyQuaternion(quat).add(pos); this.P[k].copy(this.X[k]);
    }
    for (let k = 0; k < this.u.length; k++) { this.W[k].copy(this.u[k]).applyQuaternion(quat); this.D[k].copy(quat); }
    this.yawRate = 0; this.pitchRate = 0; this.accel = 0; this.kick = 0; this.glide = 0; this.glideTime = 0;
    this.boostTime = 0; this.coastLeft = 0; this.trim = 0; this.sideRoll = 0; this.straightTime = 0; this.sideHeld = 0;
    for (const c of this.moves) c.name = null;
    this.move = null; this.evalMove();
    this.pose(0, true);
  }

  // Start a one-shot move (MOVES) on top of whatever's playing: moves mix, each running its own course, so starting one
  // never cuts another off (evalMove). dir: +1 or -1 picks a side for dodges and rolls; by default they alternate.
  play(name, dir = 0) {
    if (!(name in MOVES)) return;
    const slot = this.moves.find((c) => !c.name);
    if (!slot) return;
    this.moveDir = dir || -this.moveDir;
    slot.name = name; slot.t = 0; slot.dur = MOVES[name] * this.moveScale; slot.dir = this.moveDir;
    this.move = name;
    if (name === 'dodge' || name === 'breach') this.kick = 1;
  }

  // Whether a move is playing, among any others.
  isPlaying(name) { return this.moves.some((c) => c.name === name); }

  // Advance by dt. pos and quat: the snout's position and the head's frame this frame (model axes to world).
  // speed: body lengths per second along the path. boost: 0 to 1. coast: 0 to 1, the caller asking the tail to rest
  // (in the air, say).
  step(dt, pos, quat, speed, boost = 0, coast = 0) {
    dt = Math.min(Math.max(dt, 0), SWIM.maxDt);
    const L = this.lead, st = this.style, c = this.clock, B = SWIM.beat, G = SWIM.glide;
    // How the movement turns: the head frame's angular velocity, eased so a jittery frame doesn't twitch the fins.
    if (dt > 0) {
      _q.copy(L.raw).invert().premultiply(quat);
      if (_q.w < 0) _q.set(-_q.x, -_q.y, -_q.z, -_q.w);
      const s = Math.sqrt(_q.x * _q.x + _q.y * _q.y + _q.z * _q.z);
      _a.set(0, 0, 0);
      if (s > 1e-9) _a.set(_q.x, _q.y, _q.z).multiplyScalar(2 * Math.atan2(s, _q.w) / (s * dt));
      const yaw = _a.dot(_b.copy(UP).applyQuaternion(quat)), pitch = -_a.dot(_b.copy(RIGHT).applyQuaternion(quat));
      const e = 1 - Math.exp(-10 * dt);
      this.yawRate += (yaw - this.yawRate) * e; this.pitchRate += (pitch - this.pitchRate) * e;
      this.accel += ((speed - this.speed) / dt - this.accel) * (1 - Math.exp(-6 * dt));
    }
    L.raw.copy(quat);
    if (boost > 0.35 && this.boost <= 0.35) this.kick = 1;   // the first beat of a boost sweeps wide
    this.speed = speed; this.boost = boost;
    this.kick *= Math.exp(-B.kickRate * c * dt);
    if (this.thrash > 0) this.thrashPhase = (this.thrashPhase + TAU * SWIM.thrash.hz * c * dt) % (2 * TAU);
    // Moves.
    if (this.move) {
      this.move = null;
      let newest = Infinity;
      for (const c of this.moves) {
        if (!c.name) continue;
        c.t += dt;
        if (c.t >= c.dur) c.name = null;
        else if (c.t < newest) { newest = c.t; this.move = c.name; }
      }
    }
    this.evalMove();
    const mv = this.mv;
    // Glides: down steep descents, and coasting after a long boost; a long glide still flicks the tail now and then.
    _b.set(0, 0, 1).applyQuaternion(quat);
    const diveDeg = -Math.asin(clamp(_b.y, -1, 1)) / DEG;
    if (boost > 0.5) this.boostTime += dt;
    else { if (this.boostTime > G.longBoost) this.coastLeft = G.coast * this.moveScale; this.boostTime = 0; }
    this.coastLeft = Math.max(0, this.coastLeft - dt);
    const glideGoal = Math.max(smoothstep(G.descentDeg, G.fullDeg, diveDeg) * (1 - boost), this.coastLeft > 0 ? 1 : 0,
      clamp(coast, 0, 1)) * (this.move || this.thrash > 0 ? 0 : 1);
    this.glide += (glideGoal - this.glide) * (1 - Math.exp(-G.rate * c * dt));
    if (this.glide > 0.8) { this.glideTime += dt; if (this.glideTime > G.flickEvery * this.moveScale) { this.kick = 1; this.glideTime = 0; } }
    else this.glideTime = 0;
    // The beat: speed in total lengths a second over the stride, so the sweep holds steady and the beat carries the
    // speed; within its floor and cap, both slowed by size.
    const speedTL = speed * this.length / this.TL;
    let hz = clamp(speedTL / st.stride * (1 + B.boostBeats * boost), B.minHz * c, B.maxHz * c);
    hz = Math.min(hz * mv.beatMul, B.maxHz * c * 1.5) * (1 - G.slowBeat * this.glide);  // a breach may pass the cap
    this.hz = hz;
    const ampGoal = st.sweep * Math.min((1 + B.boostSweep * boost) * (1 + B.kick * this.kick) * mv.ampMul, B.maxSweep) *
      (1 - (1 - G.residual) * this.glide);
    this.amp += (ampGoal - this.amp) * (1 - Math.exp(-B.ampRate * c * dt));
    // The jaw hangs a little open, more while boosting; a move's gape takes over while it plays.
    const jawGoal = (SWIM.jaw.cruiseDeg + (SWIM.jaw.boostDeg - SWIM.jaw.cruiseDeg) * boost) * DEG;
    this.jawEase += (jawGoal - this.jawEase) * (1 - Math.exp(-SWIM.jaw.rate * c * dt));
    this.jaw = this.jawEase + (mv.jaw - this.jawEase) * mv.jawW;
    // Nose up at slow speed (by style), side-swimming (the great hammerhead), and the moves' rolls and pitches: all
    // drawn on the head's frame, so the body takes them up behind it.
    const trimGoal = st.trimDeg * DEG * (1 - smoothstep(SWIM.trim.slow, SWIM.trim.level, speed));
    this.trim += (trimGoal - this.trim) * (1 - Math.exp(-SWIM.trim.rate * c * dt));
    if (this.profile.sideSwim) this.sideSwim(dt);
    _q2.setFromAxisAngle(RIGHT, -(this.trim + mv.pitch));
    _q3.setFromAxisAngle(FORWARD, this.sideRoll + mv.roll);
    L.prevPos.copy(L.pos); L.prevQuat.copy(L.quat);
    L.pos.copy(pos); L.quat.copy(quat).multiply(_q2).multiply(_q3);
    const steps = Math.max(1, Math.ceil(dt / SWIM.maxStep - 1e-9));
    const h = dt / steps;
    for (let s = 1; s <= steps; s++) {
      const t = s / steps;
      this.phase = (this.phase + TAU * hz * h) % TAU;
      this.headPhase = (this.headPhase + TAU * hz * B.headOscRatio * h) % TAU;
      this.walkPhase = (this.walkPhase + TAU * SWIM.pectoral.walkHz * c * h) % TAU;
      this.ratio = Math.min(h / this.lastH, 2); this.lastH = h;
      _c.lerpVectors(L.prevPos, L.pos, t);
      _q.slerpQuaternions(L.prevQuat, L.quat, t);
      this.spine(h, _c, _q);
      this.pose(h);
    }
    return this;
  }

  // The great hammerhead swims rolled onto one side after a few quiet seconds of cruising, switching sides now and
  // then, and rights itself to turn, boost or move.
  sideSwim(dt) {
    const S = SWIM.side, quiet = Math.abs(this.yawRate) < S.quietTurn && this.boost < 0.2 && !this.move && !(this.thrash > 0);
    this.straightTime = quiet ? this.straightTime + dt : 0;
    let goal = 0;
    if (this.straightTime > S.after * this.moveScale) {
      goal = this.sideSign * S.deg * DEG;
      this.sideHeld += dt;
      if (this.sideHeld > S.hold * this.moveScale) { this.sideSign = -this.sideSign; this.sideHeld = 0; }
    } else if (this.sideHeld > 0) { this.sideSign = -this.sideSign; this.sideHeld = 0; }
    this.sideRoll += (goal - this.sideRoll) * (1 - Math.exp(-S.rate * this.clock * dt));
  }

  // The playing moves' knobs at this moment, mixed (all neutral with none). Each move runs on its own clock and starts and
  // ends neutral, so none can jolt another: turns and lifts add, rates multiply, the loosest twist wins, and the jaw
  // goes to a mean of what each move wants, leaning to the widest, for as long as any of them holds it.
  evalMove() {
    const m = this.mv, gape = this.profile.gapeDeg * DEG;
    m.headYaw = 0; m.cBend = 0; m.tailFlick = 0; m.headLift = 0; m.arch = 0; m.curl = 0; m.roll = 0; m.pitch = 0;
    m.beatMul = 1; m.ampMul = 1; m.jaw = 0; m.jawW = 0; m.jawFwd = 0; m.pecDown = 0; m.pecTuck = 0; m.loose = 0;
    let jawSum = 0, jawNorm = 0, jawFree = 1;
    for (const c of this.moves) {
      if (!c.name) continue;
      const u = clamp(c.t / c.dur, 0, 1), d = c.dir;
      const secs = u * MOVES[c.name];  // seconds into the move on the lemon shark's clock
      const jawIn = smoothstep(0, 0.08, u);  // a move takes the jaw over from wherever it hangs, not at once
      let jaw = 0, jawW = 0;
      switch (c.name) {
        case 'bite': {
          const open = u < 0.3 ? smoothstep(0, 0.3, u) : 1 - smoothstep(0.3, 0.55, u);
          jaw = gape * open; jawW = jawIn * (1 - smoothstep(0.8, 1, u));
          m.headLift += (12 * open - 4 * bump(u, 0.5, 0.65, 0.7, 0.95)) * DEG;
          m.ampMul *= 1 + 0.15 * smoothstep(0, 0.1, u) * (1 - smoothstep(0, 0.5, u));
          break;
        }
        case 'shake': {
          const e = smoothstep(0, 0.1, u) * (1 - smoothstep(0.85, 1, u));
          m.headYaw += 16 * DEG * Math.sin(TAU * 3.5 * secs) * e; jaw = 16 * DEG; jawW = e;
          break;
        }
        case 'dodge': {
          const C = u < 0.45 ? smoothstep(0, 0.45, u) : u < 0.75 ? 1 - 1.2 * smoothstep(0.45, 0.75, u) : -0.2 * (1 - smoothstep(0.75, 1, u));
          m.cBend += d * 42 * DEG * C;
          break;
        }
        case 'roll': m.roll += d * TAU * smoothstep(0, 1, u); m.loose = Math.max(m.loose, 1 - smoothstep(0.85, 1, u)); break;
        case 'breach': {
          const up = bump(u, 0, 0.15, 0.6, 0.8);
          m.beatMul *= 1 + 2.5 * up; m.ampMul *= 1 + 0.25 * up;
          m.pitch += 30 * DEG * bump(u, 0.1, 0.45, 0.55, 0.95);
          m.roll += d * 25 * DEG * bump(u, 0.5, 0.7, 0.8, 1); m.loose = Math.max(m.loose, 0.5 * bump(u, 0.45, 0.6, 0.85, 1));
          break;
        }
        case 'hunch': {
          const e = smoothstep(0, 0.15, u) * (1 - smoothstep(0.85, 1, u));
          m.headLift += 14 * DEG * e; m.arch += 10 * DEG * e; m.pecDown += 30 * DEG * e;
          m.ampMul *= 1 + 0.6 * e; m.beatMul *= 1 - 0.2 * e;
          break;
        }
        case 'slap': {
          const r = bump(u, 0, 0.28, 0.7, 1);
          m.roll += d * 80 * DEG * r; m.loose = Math.max(m.loose, 0.6 * r);
          m.tailFlick += -d * 55 * DEG * bump(u, 0.38, 0.5, 0.52, 0.68);
          break;
        }
        case 'whip': {
          const tuck = smoothstep(0, 0.25, u) * (1 - smoothstep(0.7, 0.9, u));
          m.pecTuck += 35 * DEG * tuck; m.headLift += -8 * DEG * tuck; m.beatMul *= 1 - 0.7 * tuck;
          m.curl += (30 * smoothstep(0.1, 0.45, u) + 110 * smoothstep(0.45, 0.66, u)) * DEG * (1 - smoothstep(0.66, 1, u));
          break;
        }
        case 'strike': {
          const up = u < 0.16 ? smoothstep(0, 0.16, u) : 1 - smoothstep(0.3, 1, u);
          m.headLift += 70 * DEG * up; m.curl += -12 * DEG * up;
          jaw = gape * bump(u, 0, 0.12, 0.22, 0.4); jawW = jawIn * (1 - smoothstep(0.6, 1, u));
          break;
        }
        case 'slingshot': {
          jaw = gape * smoothstep(0.05, 0.3, u) * (1 - smoothstep(0.38, 0.46, u)); jawW = jawIn * (1 - smoothstep(0.85, 1, u));
          m.jawFwd += 0.09 * smoothstep(0.25, 0.38, u) * (1 - smoothstep(0.5, 0.9, u));
          m.headLift += 12 * DEG * smoothstep(0.05, 0.3, u) * (1 - smoothstep(0.5, 0.9, u));
          break;
        }
        case 'spin': {
          jaw = Math.max(0.7 * gape * bump(u, 0, 0.12, 0.15, 0.22), 10 * DEG * bump(u, 0.15, 0.22, 0.85, 1));
          jawW = jawIn * (1 - smoothstep(0.9, 1, u));
          m.roll += d * 2 * TAU * smoothstep(0.15, 0.9, u); m.loose = Math.max(m.loose, bump(u, 0.1, 0.2, 0.85, 1));
          break;
        }
        case 'corkscrew': {
          m.roll += d * TAU * smoothstep(0, 1, u); m.loose = Math.max(m.loose, 1 - smoothstep(0.85, 1, u));
          m.headYaw += 6 * DEG * Math.sin(TAU * 2 * secs) * bump(u, 0, 0.1, 0.9, 1);
          break;
        }
        case 'feed': {
          const e = smoothstep(0, 0.15, u) * (1 - smoothstep(0.85, 1, u));
          jaw = 35 * DEG * e; jawW = e; m.beatMul *= 1 - 0.3 * e;
          break;
        }
      }
      if (jawW > 0) { jawSum += jawW * jaw * jaw; jawNorm += jawW * jaw; jawFree *= 1 - jawW; }
    }
    // The thrash mixes in like a move.
    if (this.thrash > 0) {
      const T = SWIM.thrash, e = this.thrash, p = this.thrashPhase, jaw = T.jawDeg * DEG;
      m.headYaw += T.headDeg * DEG * Math.sin(p) * e;
      m.cBend += T.bendDeg * DEG * Math.sin(p - 0.9) * e;
      m.roll += T.rollDeg * DEG * Math.sin(0.5 * p) * e;
      m.headLift += T.liftDeg * DEG * Math.sin(1.5 * p) * e;
      m.ampMul *= 1 + T.sweep * e; m.beatMul *= 1 + T.beats * e;
      m.loose = Math.max(m.loose, e);
      jawSum += e * jaw * jaw; jawNorm += e * jaw; jawFree *= 1 - e;
    }
    if (jawNorm > 1e-6) m.jaw = jawSum / jawNorm;
    m.jawW = 1 - jawFree;
  }

  // The spine on one substep: the head rides the lead frame; every joint behind it keeps the momentum the water
  // leaves it, springs back towards its rest angle, keeps its bone's length and bends no further than its limit; then
  // each segment takes up the roll of the one in front, with a lag.
  spine(h, pos, quat) {
    const X = this.X, P = this.P, W = this.W, D = this.D, n = this.e.length, c = this.clock, st = this.style;
    const dampAlong = Math.exp(-SWIM.dragAlong * h), dampSide = Math.exp(-SWIM.dragSide * h), ratio = this.ratio;
    X[0].copy(pos); P[0].copy(pos);
    X[1].copy(this.R[1]).sub(this.R[0]).applyQuaternion(quat).add(pos); P[1].copy(X[1]);
    D[0].copy(quat); W[0].copy(this.u[0]).applyQuaternion(quat);
    const loose = this.mv.loose;
    const twist = 1 - Math.exp(-(st.twistRate + (SWIM.twist.looseRate - st.twistRate) * loose) * c * h);
    const twistMax = (st.twistMaxDeg + (SWIM.twist.looseMaxDeg - st.twistMaxDeg) * loose) * DEG;
    for (let k = 2; k <= n; k++) {
      const seg = k - 1, x = X[k], p = P[k];
      _a.subVectors(x, p).multiplyScalar(ratio);           // momentum: the last substep's motion...
      _d.copy(FORWARD).applyQuaternion(D[seg]);            // ...damped weakly along the body's line here (the
      const fwd = _a.dot(_d);                              // segment's heading less its rest bend), strongly across
      _a.addScaledVector(_d, -fwd).multiplyScalar(dampSide).addScaledVector(_d, fwd * dampAlong);
      p.copy(x); x.add(_a);
      _b.copy(this.e[seg]).applyQuaternion(D[seg - 1]);     // the rest angle, carried by the segment in front
      _c.copy(X[k - 1]).addScaledVector(_b, this.len[seg]);
      _d.copy(x);
      x.lerp(_c, 1 - Math.exp(-this.stiff[seg] * c * h));   // spring back towards it...
      p.add(_d.subVectors(x, _d));                          // ...moving the last position too, so it adds no momentum
      _a.subVectors(x, X[k - 1]).normalize();
      const ang = Math.acos(Math.min(1, Math.max(-1, _a.dot(_b))));
      if (ang > this.bend[seg]) { _c.copy(_a); turnTowards(_c, _b, ang - this.bend[seg]); _a.copy(_c); }
      x.copy(X[k - 1]).addScaledVector(_a, this.len[seg]);
      // Roll: this segment's up eases towards the up the segment in front carries, never more than twistMax apart.
      _b.copy(this.u[seg]).applyQuaternion(D[seg - 1]);
      orthoUp(_b, _b, _a);
      orthoUp(_c, W[seg], _a);
      const tw = Math.acos(Math.min(1, Math.max(-1, _c.dot(_b))));
      turnTowards(_c, _b, tw - Math.min(tw * (1 - twist), twistMax));
      W[seg].copy(_c);
      frameQuat(D[seg], _a, W[seg]).multiply(this.restInv[seg]);
    }
  }

  // The midline's sideways offset at x (0 snout, 1 tail tip), in total lengths: y = ½·A·ā(x)·sin(φ − 2πx/λ), ā the
  // style's envelope scaled to 1 at the tail tip.
  midline(x) {
    const e = this.style.envelope;
    return 0.5 * this.amp * (e[0] + e[1] * x + e[2] * x * x) / (e[0] + e[1] + e[2]) *
      Math.sin(this.phase - TAU * x / this.style.wavelength);
  }

  // A move's sideways turn of a segment centred at x, measured as its far end (from the centre joint) moving to the
  // shark's left.
  moveYaw(x, head) {
    const m = this.mv;
    let a = m.cBend * Math.abs(x - this.xc) / 0.5 + m.tailFlick * smoothstep(0.4, 1, x);
    if (m.headYaw) a += head === 0 ? m.headYaw : head === 1 ? 0.4 * m.headYaw : -0.25 * m.headYaw * smoothstep(0.3, 1, x);
    return a;
  }

  // A move's upward turn of a segment centred at x (its far end rising).
  moveLift(x, head) {
    const m = this.mv;
    let a = 0;
    if (head === 0) a += m.headLift; else if (head === 1) a += 0.35 * m.headLift;
    if (m.arch) a += (head >= 0 ? m.arch : -m.arch) * Math.abs(x - this.xc) / 0.5;
    if (m.curl && head < 0 && x > 0.35) a += m.curl * ((x - 0.35) / 0.65) ** 1.5;
    if (this.wheel) a -= this.wheel * Math.abs(x - this.xc) / 0.5;
    return a;
  }

  // The drawn pose: the wave and the moves laid over the spine, the bones placed down the chain, then the fins.
  // snap: put each fin at its pose, still (a reset).
  pose(h, snap = false) {
    const r = this.rest, out = this.out, hp = this.headPos, n = this.e.length, TL = this.TL, X = this.X, W = this.W;
    const y = this.y, ang = this.ang, angV = this.angV, maxHead = SWIM.beat.headMaxDeg * DEG;
    for (let j = 0; j < y.length; j++) y[j] = this.midline(this.xj[j]);
    for (let k = 0; k < n; k++) {
      // Aim each bone along its chord of the midline: the midline's rise over the segment's run along the body, so a
      // steep wave levels off instead of folding a short bone sideways. Head and Chest reach from the centre towards
      // the snout, the rest towards the tail; a turn about the segment's up by +a swings a snout-ward far end left, a
      // tail-ward one right.
      const head = k <= 1, far = head ? k : k + 1, near = head ? k + 1 : k;
      let a = Math.atan2((y[far] - y[near]) * TL, Math.abs(this.xj[far] - this.xj[near]) * TL);
      if (k === 0) a = clamp(a, -maxHead, maxHead) + this.style.headOscDeg * DEG * Math.sin(this.headPhase);
      a += this.moveYaw(this.xm[k], head ? k : -1);
      ang[k] = head ? a : -a;
      angV[k] = this.moveLift(this.xm[k], head ? k : -1);
      this.waveDelta[k].setFromAxisAngle(W[k], ang[k]).multiply(this.D[k]);
      if (angV[k]) {
        // Up: about the axis taking the far end towards the segment's up.
        _f.subVectors(X[k + 1], X[k]).normalize(); if (head) _f.negate();
        _x.crossVectors(_f, W[k]).normalize();
        this.waveDelta[k].premultiply(_q.setFromAxisAngle(_x, angV[k]));
      }
    }
    // Root carries the chest's frame, placed so the chest and the spine start at the centre joint, and the whole body
    // sways by the midline's offset there.
    out.Root.copy(this.waveDelta[1]);
    hp.Root.copy(r.Chest.head).sub(r.Root.head).applyQuaternion(out.Root).negate().add(X[2]);
    _f.subVectors(X[3], X[2]).normalize();
    hp.Root.addScaledVector(_x.crossVectors(_f, W[2]).normalize(), y[2] * TL);
    for (let k = 0; k < n; k++) out[CHAIN[k]].copy(this.waveDelta[k]);
    // Heads down the chain, in the order bones appear (parents first).
    for (const name of PLACE_ORDER) this.place(name);
    if (out.Jaw) {
      out.Jaw.copy(out.Head).multiply(_q.setFromAxisAngle(RIGHT, this.jaw));
      this.place('Jaw');
      this.jawShift.copy(this.headDir).applyQuaternion(out.Head).multiplyScalar(this.mv.jawFwd * TL);
      hp.Jaw.add(this.jawShift);
    }
    for (const f of this.fins) this.fin(f, h, snap);
  }

  // One fin: its pose (the jobs it's doing), then a spring towards it that the body's motion excites but steady
  // swimming doesn't bend, never flexing more than the fin's maxDeg.
  fin(f, h, snap) {
    const out = this.out, pd = out[f.parent], cfg = f.cfg, P = SWIM.pectoral, m = this.mv;
    this.place(f.name);
    f.head.copy(this.headPos[f.name]);
    _d.copy(f.restDir).applyQuaternion(pd);                    // where the posed body carries it
    _f.set(0, 0, 1).applyQuaternion(pd); _u.set(0, 1, 0).applyQuaternion(pd);
    const speedTL = this.speed * this.length / this.TL;
    const sweep = Math.min(cfg.sweepMaxDeg, cfg.sweepDeg * speedTL) * DEG;
    f.pose.set(0, 0, 0, 1);
    if (f.kind === 'Pectoral') {
      const side = f.side;
      const inside = clamp(side * this.yawRate / P.turnRef, 0, 1);
      const climb = clamp(this.pitchRate / P.pitchRef, 0, 1), dive = clamp(-this.pitchRate / P.pitchRef, 0, 1);
      const brake = clamp(-this.accel / P.brakeRef, 0, 1) * (1 - this.boost);
      let fwd = P.turnFwdDeg * inside + P.brakeDeg * brake - P.tuckDeg * this.boost;
      let down = P.turnDownDeg * inside + 0.4 * P.brakeDeg * brake;
      let twist = P.climbDeg * climb - P.diveDeg * dive + P.turnTwistDeg * inside;
      if (this.profile.walk) {
        const walk = 1 - smoothstep(0, P.walkBelow, this.speed), s = Math.sin(this.walkPhase + (side > 0 ? 0 : Math.PI));
        fwd += P.walkDeg * walk * s; down += 6 * walk * Math.max(0, Math.cos(this.walkPhase + (side > 0 ? 0 : Math.PI)));
      }
      if (this.profile.scull) down += P.scullDeg * Math.sin(this.phase + Math.PI / 2);
      fwd = fwd * DEG - sweep - m.pecTuck; down = down * DEG + m.pecDown;
      swingTowards(f.pose, _d, _f, fwd);                      // forward (or back)
      _w.copy(_d).applyQuaternion(f.pose);
      swingTowards(_q2, _w, _u.negate(), down);               // down
      f.pose.premultiply(_q2);
      _w.copy(_d).applyQuaternion(f.pose);
      f.pose.premultiply(_q2.setFromAxisAngle(_w, side * twist * DEG));  // the trailing edge up or down
    } else if (f.kind === 'TailUpper' || f.kind === 'TailLower' || f.kind === 'TailWhip') {
      // Carry the wave on through the tail: aim the lobe along the midline's chord from its pivot to its tip, and
      // curl it with the rear in a whip.
      const parentLat = f.parent === 'Tail' ? this.ang[6] : this.finByName(f.parent).lat;
      const parentVert = f.parent === 'Tail' ? this.angV[6] : this.finByName(f.parent).vert;
      // Turning about the tail's up swings the tip by its reach across that axis, not its length along the body.
      const xm = (f.x0 + f.x1) / 2, cosUp = _d.dot(this.W[6]), reach = f.len * Math.sqrt(Math.max(0, 1 - cosUp * cosUp));
      let a = reach > 0.2 * f.len ? Math.atan2((this.midline(f.x1) - this.midline(f.x0)) * this.TL, reach) : 0;
      a += this.moveYaw(xm, -1);
      f.lat = -a; f.vert = this.moveLift(xm, -1) * (f.kind === 'TailLower' ? 0.5 : 1.2);
      f.pose.setFromAxisAngle(this.W[6], f.lat - parentLat);
      if (f.vert !== parentVert) {
        _w.subVectors(this.X[7], this.X[6]).normalize();
        f.pose.premultiply(_q2.setFromAxisAngle(_x.crossVectors(_w, this.W[6]).normalize(), f.vert - parentVert));
      }
    } else if (sweep > 0) swingTowards(f.pose, _d, _f.negate(), sweep);  // dorsal fins and pectoral tips sweep back
    f.goalDir.copy(_d).applyQuaternion(f.pose);
    f.goal.copy(f.head).addScaledVector(f.goalDir, f.len);
    if (snap) { f.off.set(0, 0, 0); f.offVel.set(0, 0, 0); f.goalPrev.copy(f.goal); f.goalVel.set(0, 0, 0); f.fresh = true; }
    if (h > 0) {
      // The goal's change of velocity jolts the tip, which then rings back on a damped spring, solved exactly over the
      // substep so it rings the same at any frame rate. Moving steadily, the fin doesn't bend.
      _w.subVectors(f.goal, f.goalPrev).multiplyScalar(1 / h);
      if (!f.fresh) f.offVel.sub(_x.subVectors(_w, f.goalVel));
      f.fresh = false; f.goalVel.copy(_w); f.goalPrev.copy(f.goal);
      const w = TAU * Math.max(cfg.hz * this.clock, cfg.beats * this.hz), z = cfg.zeta, wd = w * Math.sqrt(1 - z * z);
      const e = Math.exp(-z * w * h), cs = Math.cos(wd * h), sn = Math.sin(wd * h) / wd;
      _w.copy(f.off).multiplyScalar(e * (cs + z * w * sn)).addScaledVector(f.offVel, e * sn);
      f.offVel.multiplyScalar(e * (cs - z * w * sn)).addScaledVector(f.off, -e * w * w * sn);
      f.off.copy(_w);
      // Curled into a spin's wheel, the fins are held to their pose, the more the tighter it curls. A spin past its fins'
      // ring drives them to their limit, where they chattered every frame (2026-11-13).
      if (this.wheel) {
        const hold = Math.exp(-SWIM.wheelFinHold * Math.abs(this.wheel) * this.clock * h);
        f.off.multiplyScalar(hold);
        f.offVel.multiplyScalar(hold);
      }
    }
    _a.copy(f.goal).add(f.off).sub(f.head).normalize();
    const ang = Math.acos(Math.min(1, Math.max(-1, _a.dot(f.goalDir))));
    if (ang > f.maxAngle) {
      _c.copy(_a); _a.copy(f.goalDir); turnTowards(_a, _c, f.maxAngle);
      f.off.copy(f.head).addScaledVector(_a, f.len).sub(f.goal);
      _w.copy(f.off).normalize();                             // at its limit it stops moving outward
      const out = f.offVel.dot(_w);
      if (out > 0) f.offVel.addScaledVector(_w, -out);
    }
    f.tip.copy(f.head).addScaledVector(_a, f.len);
    out[f.name].setFromUnitVectors(f.goalDir, _a).multiply(f.pose).multiply(pd);
  }

  finByName(name) { for (const f of this.fins) if (f.name === name) return f; return null; }

  // A driven bone's head, from its parent's head and delta.
  place(name) {
    const r = this.rest[name], p = r.parent;
    this.headPos[name].copy(r.head).sub(this.rest[p].head).applyQuaternion(this.out[p]).add(this.headPos[p]);
  }
}

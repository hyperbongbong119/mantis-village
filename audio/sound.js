/* 사마귀 마을 (Mantis Village) — sound engine v2.  window.SND
 * Real recorded instruments (VCSL, CC0 — see docs/SOUND.md) played by a small sampler,
 * generative calm music per mood/land, ambient beds, soft musical SFX and mantis babble.
 * Every sampled sound has a procedural fallback, so nothing breaks if files fail to load
 * (file://, offline, blocked fetch). All public calls are exception-safe.
 */
(function (root) {
'use strict';
const AC = root.AudioContext || root.webkitAudioContext;
const OAC = root.OfflineAudioContext || root.webkitOfflineAudioContext;

// ---------------------------------------------------------------- utils
const rnd = (a, b) => a + Math.random() * (b - a);
const rint = (a, b) => Math.floor(rnd(a, b + 1));
const pick = a => a[Math.floor(Math.random() * a.length)];
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const mtof = m => 440 * Math.pow(2, (m - 69) / 12);
const semi = n => Math.pow(2, n / 12);
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const E = 0.0001;
const PENT = [0, 2, 4, 7, 9];

// ================================================================ SAMPLES
// pitched: inst -> [[fileNote, measured sounding MIDI root]] (roots measured by FFT, so detuned
// or octave-labelled VCSL samples play in tune). perc: name -> number of variants.
const SMP = {"balafon":[["F3",65.16],["C4",71.96],["F4",77.01],["C5",83.99]],"bowpad":[["C4",71.97],["Fs4",78.01],["C5",84.0],["Fs5",90.02]],"chimes":[["C4",72.01],["Fs4",78.05],["C5",84.01],["Fs5",90.02],["C6",95.98]],"dantranh":[["B2",59.25],["Fs3",65.88],["Cs4",72.9],["Gs4",80.04]],"glock":[["G4",79.08],["C5",84.12],["G5",91.12],["C6",96.16],["G6",103.16]],"harmonica":[["C3",59.99],["G3",67.0],["C4",72.01],["G4",78.99],["C5",84.02]],"harp":[["D2",37.94],["C3",47.97],["G3",54.89],["D4",61.87],["A4",68.92],["E5",75.89],["B5",82.91]],"kalimba":[["C3",59.95],["G3",66.79],["C4",71.78],["F4",77.17],["A4",81.07]],"marimba":[["F3",65.0],["C4",72.05],["G4",78.98],["B4",83.0]],"ocarina":[["A3",69.0],["D4",74.03],["A4",81.08],["Cs5",85.08]],"piano":[["C2",35.83],["C3",48.0],["Fs3",53.98],["C4",60.0],["Fs4",65.97],["C5",72.02],["Fs5",77.98],["C6",84.05]],"pianosoft":[["C3",47.99],["C4",59.98],["C5",71.91]],"recorder":[["F3",65.04],["C4",72.06],["Fs4",78.1],["C5",84.03],["E5",88.03]],"strum":[["D2",50.02],["A2",56.99],["E3",64.0],["B3",70.99],["E4",75.98],["A4",80.92]],"vibes":[["C3",60.0],["G3",67.0],["D4",74.0],["A4",81.0],["E5",88.0]],"vibesbow":[["E3",63.98],["D4",74.0],["A4",81.0]],"xylo":[["G4",79.14],["C5",84.15],["G5",91.16],["C6",96.17]]};
const PERCN = { shaker: 2, wood: 2, clave: 1, slit: 2, frame: 2, tamb: 1, sleigh: 2, tri: 1, fcym: 1, darbuka: 2, bongo: 2, cabasa: 1, marktree: 2, ocean: 2, ratchet: 1, guiro: 1, horn: 1, handbell: 2 };
// per-instrument playing info: v = level trim, ring = max ring time (s), sus = sustained (release at note end),
// mid = melodic sweet-spot centre (MIDI), syn = procedural fallback voice
const INFO = {
  piano: { v: .9, ring: 3.5, mid: 74, syn: 'epiano' }, pianosoft: { v: 1, ring: 3.5, mid: 72, syn: 'epiano' },
  kalimba: { v: .95, ring: 2, mid: 76, syn: 'kalimba' }, marimba: { v: .9, ring: 1.6, mid: 76, syn: 'marimba' },
  glock: { v: .5, ring: 2.4, mid: 88, syn: 'box' }, vibes: { v: .8, ring: 3.4, mid: 76, syn: 'bellsoft' },
  vibesbow: { v: .55, ring: 5, sus: true, a: .3, rel: 1, mid: 72, syn: 'pad' }, harp: { v: .9, ring: 3, mid: 74, syn: 'harp' },
  bowpad: { v: .45, ring: 5, sus: true, a: .25, rel: 1, mid: 72, syn: 'pad' }, recorder: { v: .55, ring: 3.4, sus: true, a: .03, rel: .25, mid: 79, syn: 'flute' },
  ocarina: { v: .6, ring: 3, sus: true, a: .03, rel: .25, mid: 79, syn: 'flute' }, harmonica: { v: .5, ring: 3.4, sus: true, a: .04, rel: .3, mid: 74, syn: 'flute' },
  strum: { v: .85, ring: 3, mid: 70, syn: 'harp' }, dantranh: { v: .85, ring: 3, mid: 74, syn: 'harp' },
  chimes: { v: .6, ring: 3.4, mid: 86, syn: 'bellsoft' }, balafon: { v: .85, ring: 1.4, mid: 76, syn: 'marimba' },
  xylo: { v: .55, ring: 1.4, mid: 88, syn: 'xylo' },
};
const BASE = (() => { try { const s = document.currentScript && document.currentScript.src; if (s) return new URL('smp/', s).href; } catch (e) {} return 'audio/smp/'; })();
const BUF = {}, PEND = {};
let decoder = null, ctx = null, G = null;
function decodeCtx() { if (ctx) return ctx; if (!decoder && OAC) { try { decoder = new OAC(1, 1, 44100); } catch (e) {} } return decoder; }
function loadFile(name) {
  if (name in BUF) return Promise.resolve(BUF[name]);
  if (PEND[name]) return PEND[name];
  const dc = decodeCtx();
  if (!dc || typeof fetch !== 'function') { BUF[name] = null; return Promise.resolve(null); }
  return (PEND[name] = fetch(BASE + name + '.mp3').then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
    .then(ab => new Promise((res, rej) => { const p = dc.decodeAudioData(ab, res, rej); if (p && p.then) p.then(res, rej); }))
    .then(b => (BUF[name] = b), () => (BUF[name] = null)));
}
function instFiles(inst) { return SMP[inst] ? SMP[inst].map(r => inst + '_' + r[0]) : PERCN[inst] ? Array.from({ length: PERCN[inst] }, (_, i) => inst + '_' + (i + 1)) : []; }
function loadSet(list) { return Promise.all([].concat(...list.map(instFiles)).map(loadFile)); }
const SFX_SET = ['glock', 'kalimba', 'marimba', 'chimes', 'harp', 'vibes', 'vibesbow', 'wood', 'slit', 'frame', 'handbell', 'marktree', 'ocean', 'shaker', 'cabasa', 'ratchet', 'horn', 'guiro', 'tamb', 'sleigh'];

/** Sampled note (falls back to synthesis when no buffer is loaded). */
function note(c, out, inst, m, t, dur, v, o) {
  o = o || {};
  const L = SMP[inst]; let best = null, bd = 99;
  if (L) for (const [n, r] of L) { const b = BUF[inst + '_' + n]; if (b) { const d = Math.abs(m - r); if (d < bd) { bd = d; best = [b, r]; } } }
  const I = INFO[inst] || {};
  if (!best || bd > 14) { (SYN[I.syn] || SYN.box)(c, out, mtof(m), t, dur, v * .4); return false; }
  const src = c.createBufferSource(), g = c.createGain(), rate = Math.pow(2, (m - best[1]) / 12);
  src.buffer = best[0]; src.playbackRate.value = rate; if (src.detune) src.detune.value = rnd(-3, 3);
  const vv = v * (I.v || 1), rel = o.rel || I.rel || .3, a = o.a || I.a || .004;
  const len = best[0].duration / rate, end = t + Math.min(len, I.sus ? Math.max(.12, dur) : Math.max(dur, o.ring || I.ring || 2));
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vv, t + a);
  if (end - t > a + .01) g.gain.setValueAtTime(vv, end - .01);
  g.gain.linearRampToValueAtTime(0, end + rel);
  src.connect(g); g.connect(out); src.start(t); src.stop(end + rel + .05);
  return true;
}
/** Percussion / one-shot sample. o: {rate, off, dur, lp, pan, n(variant)} */
function hit(c, out, name, t, v, o) {
  o = o || {};
  const n = PERCN[name]; if (!n) return false;
  const b = BUF[name + '_' + (o.n || rint(1, n))] || BUF[name + '_1']; if (!b) return false;
  const src = c.createBufferSource(), g = c.createGain(); src.buffer = b; src.playbackRate.value = (o.rate || 1) * rnd(.98, 1.02);
  let node = g;
  if (o.lp) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.lp; g.connect(f); node = f; }
  node.connect(o.pan != null ? panNode(c, out, o.pan) : out);
  const off = o.off || 0, dur = Math.min(o.dur || 99, b.duration - off);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + (o.a || .003));
  if (o.dur) { g.gain.setValueAtTime(v, t + Math.max(.01, dur - (o.fade || .2))); g.gain.linearRampToValueAtTime(0, t + dur); }
  src.connect(g); src.start(t, off); src.stop(t + dur / (o.rate || 1) + .05);
  return true;
}

// per-context caches
const caches = new WeakMap();
function cache(c) { let k = caches.get(c); if (!k) { k = {}; caches.set(c, k); } return k; }
function noiseBuf(c, kind) {
  kind = kind || 'white';
  const k = cache(c); if (k['n_' + kind]) return k['n_' + kind];
  const sr = c.sampleRate, len = Math.floor(sr * 2), F = Math.floor(sr * 0.05), tmp = new Float32Array(len + F);
  let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0, l = 0;
  for (let i = 0; i < len + F; i++) {
    const w = Math.random() * 2 - 1;
    if (kind === 'pink') {
      b0 = .99886 * b0 + w * .0555179; b1 = .99332 * b1 + w * .0750759; b2 = .969 * b2 + w * .153852;
      b3 = .8665 * b3 + w * .3104856; b4 = .55 * b4 + w * .5329522; b5 = -.7616 * b5 - w * .016898;
      tmp[i] = b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * .5362; b6 = w * .115926;
    } else if (kind === 'brown') { l = (l + .02 * w) / 1.02; tmp[i] = l; }
    else tmp[i] = w;
  }
  const b = c.createBuffer(1, len, sr), d = b.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = tmp[i];
  for (let i = 0; i < F; i++) { const x = i / F; d[i] = d[i] * x + tmp[len + i] * (1 - x); }
  let pk = 0; for (let i = 0; i < len; i++) pk = Math.max(pk, Math.abs(d[i]));
  const s = 0.9 / (pk || 1); for (let i = 0; i < len; i++) d[i] *= s;
  return (k['n_' + kind] = b);
}
function impulse(c, secs, decay) {
  const sr = c.sampleRate, len = Math.floor(sr * secs), b = c.createBuffer(2, len, sr), pre = Math.floor(sr * 0.015);
  for (let ch = 0; ch < 2; ch++) {
    const d = b.getChannelData(ch); let lp = 0;
    for (let i = pre; i < len; i++) {
      const x = (i - pre) / (len - pre), k = 0.4 + 0.55 * x;
      lp = lp * k + (Math.random() * 2 - 1) * (1 - k);
      d[i] = lp * Math.pow(1 - x, decay) * 1.6;
    }
  }
  return b;
}

// ---------------------------------------------------------------- synth primitives (fallback + soft details)
function tn(c, out, t, f, d, v, o) {
  o = o || {};
  const ny = c.sampleRate * .45; if (f > ny) return null;
  const os = c.createOscillator(), g = c.createGain(), a = o.a == null ? .005 : o.a, h = o.h || 0;
  os.type = o.type || 'sine';
  os.frequency.setValueAtTime(f, t);
  if (o.f2) os.frequency.exponentialRampToValueAtTime(Math.min(o.f2, ny), t + (o.glide || (a + h + d)));
  if (o.det) os.detune.value = o.det;
  g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(v, t + a);
  if (h) g.gain.setValueAtTime(v, t + a + h);
  g.gain.exponentialRampToValueAtTime(E, t + a + h + d);
  os.connect(g); g.connect(out); os.start(t); os.stop(t + a + h + d + .03);
  return os;
}
function nz(c, out, t, d, v, o) {
  o = o || {};
  const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), a = o.a == null ? .004 : o.a, h = o.h || 0;
  s.buffer = noiseBuf(c, o.kind); s.loop = true;
  f.type = o.ft || 'bandpass'; f.Q.value = o.q == null ? 1 : o.q;
  f.frequency.setValueAtTime(o.f || 1000, t);
  if (o.f2) f.frequency.exponentialRampToValueAtTime(o.f2, t + a + h + d);
  g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(v, t + a);
  if (h) g.gain.setValueAtTime(v, t + a + h);
  g.gain.exponentialRampToValueAtTime(E, t + a + h + d);
  s.connect(f); f.connect(g); g.connect(out);
  s.start(t, Math.random() * 1.5); s.stop(t + a + h + d + .03);
}
function bell(c, out, t, f, d, v) { tn(c, out, t, f, d, v, { a: .002 }); tn(c, out, t, f * 2.76, d * .45, v * .22, { a: .002 }); tn(c, out, t, f * 5.4, d * .2, v * .07, { a: .001 }); }
function fm(c, out, t, f, ratio, index, d, v) {
  const car = c.createOscillator(), mod = c.createOscillator(), mg = c.createGain(), g = c.createGain();
  car.frequency.value = f; mod.frequency.value = f * ratio;
  mg.gain.setValueAtTime(f * index, t); mg.gain.exponentialRampToValueAtTime(f * index * .05 + 1, t + d * .6);
  mod.connect(mg); mg.connect(car.frequency);
  g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(v, t + .004); g.gain.exponentialRampToValueAtTime(E, t + d);
  car.connect(g); g.connect(out); car.start(t); mod.start(t); car.stop(t + d + .03); mod.stop(t + d + .03);
}
function panNode(c, out, pan) { if (!c.createStereoPanner) return out; const p = c.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); p.connect(out); return p; }
/** soft paper / leaf rustle (several small filtered noise grains) */
function rustle(c, o, t, d, v, f) { const n = Math.max(3, Math.round(d * 14)); for (let i = 0; i < n; i++) nz(c, o, t + (i / n) * d + rnd(0, .03), rnd(.03, .08), v * rnd(.5, 1), { f: (f || 3200) * rnd(.7, 1.4), q: .8, a: .01, kind: 'pink' }); }
function drops(c, o, t, n, spread, v) { for (let i = 0; i < n; i++) { const f = rnd(900, 1700); tn(c, o, t + rnd(0, spread), f, .05, v * rnd(.6, 1), { f2: f * 1.7, a: .002 }); } }

const SYN = {
  box(c, o, f, t, d, v) { tn(c, o, t, f, 1.6, v, { a: .003 }); tn(c, o, t, f * 2, .6, v * .18, { a: .003 }); },
  kalimba(c, o, f, t, d, v) { tn(c, o, t, f * 1.012, 1.1, v, { a: .002, f2: f, glide: .03 }); tn(c, o, t, f * 5.9, .09, v * .1, { a: .001 }); },
  marimba(c, o, f, t, d, v) { tn(c, o, t, f, .55, v, { a: .002 }); tn(c, o, t, f * 4, .07, v * .16, { a: .001 }); },
  xylo(c, o, f, t, d, v) { tn(c, o, t, f, .35, v, { a: .001 }); tn(c, o, t, f * 3, .12, v * .22, { a: .001 }); },
  bellsoft(c, o, f, t, d, v) { tn(c, o, t, f, 2.2, v, { a: .01 }); tn(c, o, t, f * 2.76, .6, v * .07, { a: .01 }); },
  epiano(c, o, f, t, d, v) { fm(c, o, t, f, 1, 1.1, Math.max(1, d * 1.3), v); },
  harp(c, o, f, t, d, v) { tn(c, o, t, f, 1.8, v, { a: .003, type: 'triangle' }); },
  flute(c, o, f, t, d, v) {
    const dur = Math.max(.25, d), os = c.createOscillator(), g = c.createGain(), l = c.createOscillator(), lg = c.createGain();
    os.frequency.value = f; l.frequency.value = 5; lg.gain.setValueAtTime(0, t); lg.gain.linearRampToValueAtTime(f * .006, t + .35); l.connect(lg); lg.connect(os.frequency);
    g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(v, t + .07); g.gain.setValueAtTime(v * .85, t + dur); g.gain.exponentialRampToValueAtTime(E, t + dur + .2);
    os.connect(g); g.connect(o); [os, l].forEach(x => { x.start(t); x.stop(t + dur + .25); });
  },
  pad(c, o, f, t, d, v) {
    const lp = c.createBiquadFilter(), g = c.createGain(); lp.type = 'lowpass'; lp.frequency.value = 1100;
    const a = Math.min(1.2, d * .4);
    g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(v * .5, t + a); g.gain.setValueAtTime(v * .5, t + d); g.gain.exponentialRampToValueAtTime(E, t + d + .9);
    lp.connect(g); g.connect(o);
    [-8, 8].forEach(dt => { const os = c.createOscillator(); os.type = 'triangle'; os.frequency.value = f; os.detune.value = dt; os.connect(lp); os.start(t); os.stop(t + d + 1); });
  },
};
const PSYN = { // procedural percussion fallback
  shaker(c, o, t, v) { nz(c, o, t, .05, v * .5, { ft: 'highpass', f: 6000, a: .008 }); },
  wood(c, o, t, v) { tn(c, o, t, 1000, .05, v * .6, { a: .001 }); },
  clave(c, o, t, v) { tn(c, o, t, 2200, .05, v * .5, { a: .001 }); },
  slit(c, o, t, v) { tn(c, o, t, 300, .15, v * .7, { a: .002 }); },
  frame(c, o, t, v) { tn(c, o, t, 110, .2, v * .7, { f2: 60, a: .003 }); },
  bongo(c, o, t, v) { tn(c, o, t, 330, .1, v * .6, { f2: 280, a: .002 }); },
  darbuka(c, o, t, v) { tn(c, o, t, 220, .15, v * .6, { f2: 160, a: .002 }); },
  tamb(c, o, t, v) { nz(c, o, t, .15, v * .4, { ft: 'highpass', f: 7000 }); },
  sleigh(c, o, t, v) { for (let i = 0; i < 4; i++) bell(c, o, t + i * .02, rnd(3000, 4200), .3, v * .1); },
  tri(c, o, t, v) { tn(c, o, t, 2900, 1.2, v * .3, { a: .002 }); },
  fcym(c, o, t, v) { tn(c, o, t, 2500, 1.5, v * .3, { a: .002 }); tn(c, o, t, 3700, 1, v * .15, { a: .002 }); },
  cabasa(c, o, t, v) { nz(c, o, t, .08, v * .4, { ft: 'highpass', f: 5000, a: .01 }); },
};
const P = (c, o, name, t, v, opt) => hit(c, o, name, t, v, opt) || (PSYN[name] && (PSYN[name](c, o, t, v), true));

// ---------------------------------------------------------------- graph
function buildGraph(c) {
  const G = {};
  G.master = c.createGain();
  const comp = c.createDynamicsCompressor();
  comp.threshold.value = -14; comp.knee.value = 10; comp.ratio.value = 3.5; comp.attack.value = .004; comp.release.value = .25;
  const soft = c.createBiquadFilter(); soft.type = 'lowpass'; soft.frequency.value = 12000; soft.Q.value = .5;
  G.master.connect(comp); comp.connect(soft); soft.connect(c.destination);
  G.music = c.createGain(); G.amb = c.createGain(); G.sfx = c.createGain();
  const warm = c.createBiquadFilter(); warm.type = 'lowpass'; warm.frequency.value = 9000; warm.Q.value = .4; // gentle top roll-off for music
  G.music.connect(warm); warm.connect(G.master); G.amb.connect(G.master); G.sfx.connect(G.master);
  G.musicRev = c.createConvolver(); G.musicRev.buffer = impulse(c, 3.2, 2.6); G.musicRev.connect(G.music);
  G.sfxRev = c.createConvolver(); G.sfxRev.buffer = impulse(c, 2.2, 2.6); G.sfxRev.connect(G.sfx);
  return G;
}

// ================================================================ SFX
let dewCombo = 0, dewLast = 0;
const pent = (base, i) => base + PENT[((i % 5) + 5) % 5] + 12 * Math.floor(i / 5);
/** soft voice babble + helpers */
const VOW = { a: [800, 1250], e: [480, 1900], i: [320, 2400], o: [520, 880], u: [360, 760] };
function syl(c, out, t, dur, fs, vA, vB, vol, size, click) {
  const src = c.createOscillator(), body = c.createOscillator(), g = c.createGain(), bg = c.createGain();
  src.type = 'sawtooth'; body.type = 'sine';
  [src, body].forEach(os => {
    os.frequency.setValueAtTime(fs[0], t);
    if (fs.length > 2) { os.frequency.exponentialRampToValueAtTime(fs[1], t + dur * .45); os.frequency.exponentialRampToValueAtTime(fs[2], t + dur); }
    else os.frequency.exponentialRampToValueAtTime(fs[fs.length - 1], t + dur);
  });
  const sc = 1 + .12 * (2 - clamp(size, 0, 2)), A = VOW[vA], B = VOW[vB || vA];
  const mix = c.createGain(), soft = c.createBiquadFilter(); soft.type = 'lowpass'; soft.frequency.value = 3200; mix.connect(soft);
  [[0, 5, 2.0], [1, 7, 1.0]].forEach(([k, q, gg]) => {
    const f = c.createBiquadFilter(), fg = c.createGain(); f.type = 'bandpass'; f.Q.value = q;
    f.frequency.setValueAtTime(A[k] * sc, t); f.frequency.linearRampToValueAtTime(B[k] * sc, t + dur);
    fg.gain.value = gg; src.connect(f); f.connect(fg); fg.connect(mix);
  });
  bg.gain.value = .45; body.connect(bg); bg.connect(mix);
  const a = Math.min(.02, dur * .25);
  g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(vol, t + a);
  g.gain.setValueAtTime(vol, t + Math.max(a, dur - .03)); g.gain.exponentialRampToValueAtTime(E, t + dur + .06);
  soft.connect(g); g.connect(out);
  src.start(t); body.start(t); src.stop(t + dur + .08); body.stop(t + dur + .08);
  if (click) nz(c, out, t, .006, vol * .35, { ft: 'highpass', f: 3500, a: .001 });
  return dur + .05;
}
function babble(c, out, t, kind, size, p) {
  size = clamp(size == null ? 1 : size, 0, 2); p = p || 1;
  const base = 560 * Math.pow(.75, size) * semi(rnd(-1.5, 1.5)) * p;
  const V = 'aeiou', vw = () => V[rint(0, 4)];
  let tt = t, n, k;
  switch (kind) {
    case 'curious':
      n = rint(2, 3);
      for (k = 0; k < n; k++) { const f = base * semi(pick([0, 2, -1])); syl(c, out, tt, rnd(.07, .1), [f, f * semi(1)], pick(['u', 'e', 'o']), null, .16, size, Math.random() < .4); tt += rnd(.09, .12); }
      syl(c, out, tt, .22, [base, base * semi(8)], 'u', 'i', .17, size, false); tt += .27; break;
    case 'sleepy':
      n = rint(2, 3);
      for (k = 0; k < n; k++) { const f = base * .9 * semi(-k * 2); syl(c, out, tt, rnd(.18, .25), [f, f * semi(-2)], pick(['o', 'u']), null, .11, size, false); tt += rnd(.26, .34); }
      nz(c, out, tt, .45, .05, { f: 900, f2: 500, q: 1.5, a: .12 }); tt += .55; break;
    case 'surprised':
      if (Math.random() < .6) { syl(c, out, tt, .06, [base, base * semi(2)], 'o', null, .14, size, true); tt += .09; }
      syl(c, out, tt, .2, [base * semi(7), base * semi(12), base * semi(10)], 'o', 'a', .2, size, false); tt += .25; break;
    case 'sad':
      n = rint(3, 4); const st = [0, -1, -3, -5, -7];
      for (k = 0; k < n; k++) { const f = base * semi(st[k]), last = k == n - 1, d = last ? .32 : rnd(.13, .17); syl(c, out, tt, d, [f, f * semi(last ? -3 : -.5)], pick(['u', 'o']), null, .13, size, false); tt += d + .05; }
      break;
    case 'laugh':
      n = rint(4, 6);
      for (k = 0; k < n; k++) { const f = base * semi(7 - k); syl(c, out, tt, .06, [f * semi(1), f], pick(['i', 'e']), null, .16, size, k == 0); tt += rnd(.1, .12); }
      break;
    default:
      n = rint(3, 6); let s = 0;
      for (k = 0; k < n; k++) { s = clamp(s + pick([-2, 2, 3, -3, 4, 0]), -4, 7); const f = base * semi(s), last = k == n - 1;
        syl(c, out, tt, last ? .16 : rnd(.065, .09), last ? [f, f * semi(5)] : [f * semi(.5), f], vw(), null, .16, size, Math.random() < .35); tt += last ? .2 : rnd(.08, .11); }
  }
  return tt - t;
}
function gull(c, o, t, v) { for (let i = 0; i < rint(2, 3); i++) { const tt = t + i * rnd(.28, .4), f = rnd(1300, 1600); const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2600; lp.connect(o);
  tn(c, lp, tt, f, .22, v, { f2: f * 1.25, glide: .08, a: .02, type: 'triangle' }); tn(c, lp, tt + .08, f * 1.2, .18, v * .7, { f2: f * .85, a: .01, type: 'triangle' }); } }

// Each def: fn(c, out, t, p) -> duration. p = random pitch multiplier. Sample-based where possible;
// note()/P() fall back to synthesis automatically.
const D = {
  ui_tap: { rev: .05, vr: 1.5, fn(c, o, t, p) { if (!hit(c, o, 'wood', t, .5, { rate: 1.5 * p, n: 1 })) tn(c, o, t, 880 * p, .07, .3, { f2: 620 * p, a: .002 }); return .2; } },
  ui_tab: { rev: .1, vr: 0, fn(c, o, t) { note(c, o, 'marimba', pick([84, 86, 88, 91]), t, .3, .5); return .5; } },
  ui_open: { rev: .12, vr: .5, fn(c, o, t, p) { const b = pick([72, 74, 79]); note(c, o, 'kalimba', b, t, .3, .42); note(c, o, 'kalimba', b + 7, t + .07, .4, .42); rustle(c, o, t, .12, .025, 4000); return .8; } },
  ui_close: { rev: .1, vr: .5, fn(c, o, t) { const b = pick([79, 81, 84]); note(c, o, 'kalimba', b, t, .3, .4); note(c, o, 'kalimba', b - 7, t + .07, .4, .38); return .8; } },
  buy: { rev: .25, vr: 0, fn(c, o, t) { note(c, o, 'glock', 88, t, .5, .42); note(c, o, 'glock', 95, t + .09, .8, .42); note(c, o, 'chimes', 84, t + .02, 1, .18); return 1.4; } },
  build_hammer: { rev: .1, vr: 2, fn(c, o, t, p) { P(c, o, 'wood', t, .55, { rate: .62 * p, n: 2 }); P(c, o, 'slit', t, .3, { rate: p * 1.1 }); if (Math.random() < .5) { P(c, o, 'wood', t + .16, .32, { rate: .66 * p, n: 2 }); return .5; } return .35; } },
  build_done: { rev: .3, vr: 0, fn(c, o, t) { [72, 76, 79, 84].forEach((m, i) => note(c, o, 'harp', m, t + i * .065, 1.2, .42)); note(c, o, 'chimes', 84, t + .3, 1.5, .32); note(c, o, 'chimes', 88, t + .3, 1.5, .26); note(c, o, 'glock', 96, t + .36, 1, .16); return 2; } },
  levelup: { rev: .3, vr: 0, fn(c, o, t) { [72, 74, 76, 79, 81, 84].forEach((m, i) => note(c, o, 'marimba', m, t + i * .07, .4, .36)); note(c, o, 'glock', 91, t + .45, 1.2, .3); note(c, o, 'chimes', 84, t + .45, 1.5, .25); return 2; } },
  dew_collect: { rev: .2, vr: 0, fn(c, o, t) {
    const live = c === ctx, now = c.currentTime; let combo = 0;
    if (live) { dewCombo = (now - dewLast < 1.6) ? Math.min(dewCombo + 1, 9) : 0; dewLast = now; combo = dewCombo; }
    const m = pent(79, combo); tn(c, o, t, mtof(m) * .5, .08, .18, { f2: mtof(m) * 1.1, a: .003 }); note(c, o, 'kalimba', m, t + .03, .6, .42); return 1.2; } },
  coin_rain: { rev: .3, vr: 0, fn(c, o, t) { P(c, o, 'marktree', t, .42, { n: 1, dur: 3.5, fade: 1.5 }); for (let i = 0; i < 7; i++) note(c, o, 'glock', pent(84, rint(0, 7)), t + .1 + i * .12 + rnd(0, .04), .6, .2 * (1 - i / 12)); return 3.6; } },
  hatch: { rev: .25, vr: .5, fn(c, o, t, p) { [0, .13, .22].forEach((d, i) => nz(c, o, t + d, .02, .14 + i * .04, { f: 2400 * p, q: 2, a: .001 })); [76, 79, 84, 88].forEach((m, i) => note(c, o, 'kalimba', m, t + .36 + i * .08, .6, .4)); note(c, o, 'chimes', 88, t + .7, 1.5, .25); return 2.2; } },
  molt: { rev: .4, vr: 0, fn(c, o, t) { note(c, o, 'vibesbow', 72, t, 1.3, .5); [72, 74, 76, 79, 81, 84, 86, 88].forEach((m, i) => note(c, o, 'harp', m, t + .15 + i * .045, .8, .26)); note(c, o, 'glock', 96, t + .6, 1, .22); note(c, o, 'chimes', 84, t + .6, 1.5, .24); return 2.4; } },
  photo: { rev: .12, vr: .5, fn(c, o, t, p) { nz(c, o, t, .02, .3, { ft: 'highpass', f: 2500, a: .001 }); nz(c, o, t + .06, .03, .24, { f: 1600 * p, q: 2, a: .001 }); note(c, o, 'glock', 91, t + .14, .6, .22); return .8; } },
  door: { rev: .3, vr: 1, fn(c, o, t, p) { P(c, o, 'wood', t, .4, { rate: .5 * p, n: 2 }); if (!hit(c, o, 'handbell', t + .03, .35, { rate: 1.1 * p, n: 1, dur: 2, fade: 1 })) bell(c, o, t + .02, 1760 * p, .9, .12); return 2; } },
  eat: { rev: .03, vr: 1.5, fn(c, o, t, p) { for (let i = 0; i < 3; i++) { const tt = t + i * .16 + rnd(0, .03); nz(c, o, tt, .06, .3, { f: rnd(900, 1500) * p, q: 1.2, a: .006 }); tn(c, o, tt, 160 * p, .05, .12, { f2: 110 * p }); } return .6; } },
  drink: { rev: .06, vr: 1, fn(c, o, t, p) { for (let i = 0; i < 2; i++) { const tt = t + i * .22; tn(c, o, tt, 280 * p, .1, .25, { f2: 520 * p, a: .012 }); } return .5; } },
  splash: { rev: .15, vr: 1, fn(c, o, t, p) { if (!hit(c, o, 'ocean', t, .7, { rate: 1.4 * p, off: rnd(1, 5), dur: .6, fade: .4, lp: 3000 })) nz(c, o, t, .5, .4, { ft: 'lowpass', f: 4000, f2: 600, a: .005 }); drops(c, o, t + .1, 4, .45, .08); return .9; } },
  reel: { rev: .05, vr: 1, fn(c, o, t, p) { if (!hit(c, o, 'ratchet', t, .45, { rate: p, dur: 1.2, fade: .4 })) { let tt = t; for (let i = 0; i < 14; i++) { nz(c, o, tt, .012, .3, { f: 3500 * p, q: 3, a: .001 }); tt += .035 + i * .002; } } return 1.3; } },
  kick: { rev: .08, vr: 1.5, fn(c, o, t, p) { P(c, o, 'frame', t, .6, { n: 2, rate: p }); P(c, o, 'wood', t, .18, { rate: 1.3 * p, n: 1 }); return .5; } },
  swing_creak: { rev: .1, vr: 1.5, fn(c, o, t, p) { nz(c, o, t, .45, .12, { f: 500 * p, f2: 950 * p, q: 1.2, a: .2, kind: 'pink' }); hit(c, o, 'guiro', t + .1, .08, { rate: .7 * p, dur: .5, fade: .3, lp: 2500 }); return .8; } },
  slide_whoosh: { rev: .15, vr: 1, fn(c, o, t, p) { nz(c, o, t, .6, .28, { f: 300 * p, f2: 2400 * p, q: 1.2, a: .25, kind: 'pink' }); [91, 88, 86, 84, 81, 79].forEach((m, i) => note(c, o, 'harp', m, t + .1 + i * .06, .5, .18)); return 1.2; } },
  boing: { rev: .1, vr: 1.5, fn(c, o, t, p) {
    const os = c.createOscillator(), g = c.createGain(), l = c.createOscillator(), lg = c.createGain();
    os.frequency.setValueAtTime(170 * p, t); os.frequency.exponentialRampToValueAtTime(480 * p, t + .12); os.frequency.exponentialRampToValueAtTime(300 * p, t + .45);
    l.frequency.value = 13; lg.gain.setValueAtTime(50 * p, t); lg.gain.exponentialRampToValueAtTime(2, t + .45); l.connect(lg); lg.connect(os.frequency);
    g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(.3, t + .01); g.gain.exponentialRampToValueAtTime(E, t + .5);
    os.connect(g); g.connect(o); os.start(t); l.start(t); os.stop(t + .52); l.stop(t + .52); P(c, o, 'frame', t, .3, { n: 2, rate: 1.4 * p }); return .6; } },
  merry_go: { rev: .25, vr: 0, fn(c, o, t) {
    const pn = c.createStereoPanner ? c.createStereoPanner() : null, out = pn || o;
    if (pn) { pn.pan.setValueAtTime(-.6, t); pn.pan.linearRampToValueAtTime(.6, t + 1); pn.connect(o); }
    const b = pick([0, 2, 5]); [79, 83, 86, 91, 86].slice(0, rint(4, 5)).forEach((m, i) => note(c, out, 'glock', m + b, t + i * .16, .5, .3)); return 1.8; } },
  sand_dig: { rev: .04, vr: 1.5, fn(c, o, t, p) { for (let i = 0; i < 2; i++) { const tt = t + i * .25; if (!hit(c, o, 'shaker', tt, .45, { rate: .55 * p })) nz(c, o, tt, .16, .3, { f: 2600 * p, f2: 1800 * p, q: .9, a: .03 }); } return .7; } },
  page_turn: { rev: .05, vr: 1, fn(c, o, t, p) { rustle(c, o, t, .22, .2, 3500 * p); nz(c, o, t + .22, .02, .24, { f: 4000 * p, q: 1, a: .002 }); return .35; } },
  snore: { rev: .08, vr: 1, fn(c, o, t, p) {
    nz(c, o, t, .3, .12, { f: 500 * p, f2: 900 * p, q: 2, a: .5, kind: 'pink' });
    const s = c.createOscillator(), lp = c.createBiquadFilter(), g = c.createGain(); s.type = 'triangle'; s.frequency.value = 95 * p; lp.type = 'lowpass'; lp.frequency.value = 300;
    g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(.12, t + .6); g.gain.exponentialRampToValueAtTime(E, t + .95);
    s.connect(lp); lp.connect(g); g.connect(o); s.start(t); s.stop(t + 1);
    tn(c, o, t + 1.05, 1300 * p, .45, .035, { f2: 950 * p, a: .15 }); return 1.7; } },
  yawn: { rev: .1, vr: 1.5, fn(c, o, t, p) { return syl(c, o, t, 1.0, [500 * p, 680 * p, 380 * p], 'a', 'o', .2, 1, false) + .1; } },
  giggle: { rev: .1, vr: 1, fn(c, o, t, p) { return babble(c, o, t, 'laugh', rnd(.2, 1.2), p); } },
  cheer: { rev: .2, vr: .5, fn(c, o, t, p) {
    for (let i = 0; i < 4; i++) { const tt = t + rnd(0, .15), f = 440 * semi(rnd(-2, 6)) * p; syl(c, o, tt, rnd(.28, .4), [f, f * 1.35, f * 1.25], 'e', 'i', .1, rnd(0, 1.5), false); }
    P(c, o, 'tamb', t + .1, .25); [79, 84, 88].forEach((m, i) => note(c, o, 'glock', m, t + .2 + i * .08, .6, .14)); return 1.4; } },
  sparkle: { rev: .35, vr: 0, fn(c, o, t) { shuffle([86, 88, 91, 93, 96, 98]).slice(0, 4).sort((a, b) => a - b).forEach((m, i) => note(c, o, 'glock', m, t + i * rnd(.05, .08), .7, .2 * (1 - i / 6))); note(c, o, 'chimes', 96, t + .25, 1.5, .12); return 1.6; } },
  fire_crackle: { rev: .05, vr: 0, fn(c, o, t) { nz(c, o, t, .8, .1, { ft: 'lowpass', f: 300, a: .3, kind: 'brown' }); const n = rint(5, 9); for (let i = 0; i < n; i++) nz(c, o, t + rnd(0, 1), rnd(.008, .02), rnd(.12, .32), { f: rnd(1500, 3500), q: 1, a: .001 }); return 1.3; } },
  water_pour: { rev: .1, vr: 1, fn(c, o, t, p) { nz(c, o, t, .3, .18, { f: 700 * p, f2: 1600 * p, q: 4, a: .1, h: .8 }); nz(c, o, t, .3, .03, { ft: 'highpass', f: 3000, a: .1, h: .8 }); drops(c, o, t + .1, 6, 1, .06); return 1.3; } },
  spa_bubble: { rev: .12, vr: 1, fn(c, o, t, p) { const n = rint(5, 8); for (let i = 0; i < n; i++) { const f = rnd(180, 320) * p; tn(c, o, t + rnd(0, .9), f, .07, .18, { f2: f * 2.2, a: .006 }); } return 1.1; } },
  firework: { rev: .4, vr: 1, fn(c, o, t, p) {
    tn(c, o, t, 700 * p, .6, .035, { f2: 1500 * p, glide: .7, a: .1 });
    P(c, o, 'frame', t + .75, .5, { n: 1, rate: .7 }); nz(c, o, t + .75, .5, .12, { ft: 'lowpass', f: 700, f2: 200, a: .01, kind: 'pink' });
    for (let i = 0; i < 8; i++) note(c, o, 'glock', pent(86, rint(0, 7)), t + .85 + rnd(0, .8), .5, .12);
    hit(c, o, 'marktree', t + .9, .18, { n: 2, dur: 2.5, fade: 1.2 }); return 3.4; } },
  error: { rev: .08, vr: 0, fn(c, o, t) { note(c, o, 'marimba', 67, t, .3, .4); note(c, o, 'marimba', 64, t + .16, .4, .38); return .8; } },
  // ---- new v2 cues
  letter: { rev: .25, vr: .5, fn(c, o, t, p) { if (!hit(c, o, 'handbell', t, .3, { n: 2, rate: 1.3 * p, dur: 2, fade: 1 })) bell(c, o, t, 2000 * p, .8, .1); rustle(c, o, t + .15, .3, .08, 3000); note(c, o, 'kalimba', 84, t + .35, .5, .32); note(c, o, 'kalimba', 91, t + .47, .7, .32); return 2.1; } },
  stamp: { rev: .2, vr: .5, fn(c, o, t, p) { P(c, o, 'frame', t, .65, { n: 1, rate: .95 * p }); P(c, o, 'wood', t, .16, { rate: .5, n: 2 }); note(c, o, 'chimes', 84, t + .18, 1.5, .3); note(c, o, 'chimes', 91, t + .26, 1.5, .26); note(c, o, 'glock', 96, t + .3, .8, .12); return 2; } },
  pet: { rev: .15, vr: 1, fn(c, o, t, p) {
    const os = c.createOscillator(), am = c.createOscillator(), ag = c.createGain(), g = c.createGain(), lp = c.createBiquadFilter();
    os.type = 'triangle'; os.frequency.setValueAtTime(260 * p, t); os.frequency.exponentialRampToValueAtTime(390 * p, t + .4);
    am.frequency.value = 26; ag.gain.value = .5; am.connect(ag); ag.connect(g.gain); lp.type = 'lowpass'; lp.frequency.value = 1400;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.5, t + .06); g.gain.linearRampToValueAtTime(0, t + .45);
    const env = c.createGain(); env.gain.value = .35; os.connect(g); g.connect(lp); lp.connect(env); env.connect(o);
    os.start(t); am.start(t); os.stop(t + .5); am.stop(t + .5);
    syl(c, o, t + .42, .12, [700 * p, 980 * p], 'i', null, .1, .5, false);
    note(c, o, 'glock', 91, t + .5, .5, .12); note(c, o, 'glock', 96, t + .58, .6, .1); return 1.2; } },
  wish_done: { rev: .35, vr: 0, fn(c, o, t) { note(c, o, 'harp', 60, t, 2, .3); [72, 76, 79, 84, 88].forEach((m, i) => note(c, o, 'chimes', m, t + i * .09, 1.6, .26)); hit(c, o, 'marktree', t + .3, .25, { n: 1, dur: 3, fade: 1.5 }); return 3.3; } },
  visitor: { rev: .45, vr: 0, fn(c, o, t) {
    if (!hit(c, o, 'horn', t, .5, { rate: .5, lp: 900, dur: 2.6, fade: 1 })) { tn(c, o, t, 196, 1.6, .1, { a: .3, type: 'triangle' }); tn(c, o, t, 247, 1.6, .07, { a: .3, type: 'triangle' }); }
    gull(c, panNode(c, o, .5), t + 1.6, .05); gull(c, panNode(c, o, -.4), t + 2.6, .035); return 3.6; } },
  tree_grow: { rev: .25, vr: .5, fn(c, o, t, p) { rustle(c, o, t, .6, .07, 2500); [67, 71, 74, 79].forEach((m, i) => note(c, o, 'kalimba', m, t + .15 + i * .11, .6, .34)); hit(c, o, 'guiro', t + .1, .06, { rate: .5, dur: .6, fade: .3, lp: 1800 }); note(c, o, 'glock', 91, t + .65, .8, .15); return 1.8; } },
  land_open: { rev: .45, vr: 0, fn(c, o, t) {
    note(c, o, 'vibesbow', 60, t, 2.2, .4); note(c, o, 'vibesbow', 67, t, 2.2, .35);
    [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 88].forEach((m, i) => note(c, o, 'harp', m, t + i * .05, 1.4, .26));
    [72, 79, 84, 88].forEach(m => note(c, o, 'chimes', m, t + .65, 2, .2)); hit(c, o, 'marktree', t + .5, .25, { n: 1, dur: 3.5, fade: 1.5 }); P(c, o, 'frame', t + .62, .25, { n: 1, rate: .6 }); return 4.2; } },
  map_open: { rev: .15, vr: .5, fn(c, o, t, p) { rustle(c, o, t, .35, .1, 2600 * p); rustle(c, o, t + .4, .18, .06, 3400 * p); note(c, o, 'marimba', 72, t + .3, .4, .3); note(c, o, 'marimba', 79, t + .42, .5, .3); return 1.2; } },
  weather_rain_start: { rev: .35, vr: 0, fn(c, o, t) { rustle(c, o, t, .8, .04, 2000); drops(c, o, t + .2, 10, 1.6, .05); [84, 79, 76, 72].forEach((m, i) => note(c, o, 'vibes', m, t + .1 + i * .28, 1.2, .2)); return 2.8; } },
};
// calibration trims (from SND._renderAll short-term RMS; see SKILL.md)
const GAIN = {
  voice: .6, yawn: .28, giggle: .72, ui_tap: 1.5, ui_tab: .33, ui_close: 1.1, build_hammer: .75, build_done: .4, levelup: .38, dew_collect: 1.5,
  coin_rain: 2, hatch: 1.1, molt: .44, photo: 1.5, door: .75, eat: 1.8, drink: .9, splash: .7, kick: .5, swing_creak: 6, slide_whoosh: .44,
  boing: .78, merry_go: .85, sand_dig: .42, page_turn: 3, snore: .65, cheer: .52, sparkle: .88, fire_crackle: 1.5, water_pour: 1.5,
  firework: .48, error: .2, letter: 1.6, stamp: .44, pet: .46, wish_done: .43, visitor: .33, tree_grow: .62, land_open: .47, map_open: .37, weather_rain_start: .42,
};

// ================================================================ MUSIC (generative, sampled)
const SCALE = { maj: [0, 2, 4, 5, 7, 9, 11], mix: [0, 2, 4, 5, 7, 9, 10], lyd: [0, 2, 4, 6, 7, 9, 11], pent: [0, 2, 4, 7, 9], hij: [0, 1, 4, 5, 7, 8, 10] };
const CH = {
  I: [0, [0, 4, 7]], Imaj7: [0, [0, 4, 7, 11]], Iadd9: [0, [0, 4, 7, 14]], ii: [2, [0, 3, 7]], ii7: [2, [0, 3, 7, 10]], II: [2, [0, 4, 7]],
  iii: [4, [0, 3, 7]], iii7: [4, [0, 3, 7, 10]], IV: [5, [0, 4, 7]], IVmaj7: [5, [0, 4, 7, 11]], IVadd9: [5, [0, 4, 7, 14]],
  iv: [5, [0, 3, 7]], V: [7, [0, 4, 7]], Vsus: [7, [0, 5, 7]], V7: [7, [0, 4, 7, 10]], V9sus: [7, [0, 5, 7, 10, 14]],
  vi: [9, [0, 3, 7]], vi7: [9, [0, 3, 7, 10]], bVII: [10, [0, 4, 7]], bII: [1, [0, 4, 7]], bvii: [10, [0, 3, 7]], Isus: [0, [0, 5, 7]],
};
const RH4 = {
  mid: [[[0, 3], [3, 1], [4, 4]], [[0, 2], [2, 2], [4, 4]], [[0, 4], [4, 2], [6, 2]], [[0, 2], [2, 1], [3, 1], [4, 4]], [[0, 3], [3, 3], [6, 2]], [[0, 2], [2, 2], [4, 2], [6, 2]], [[1, 1], [2, 2], [4, 4]]],
  sparse: [[[0, 4], [4, 4]], [[0, 6], [6, 2]], [[2, 2], [4, 4]], [[0, 8]], [[0, 3], [3, 5]], [[0, 2], [4, 4]], [[0, 4], [6, 2]]],
};
const RH3 = {
  mid: [[[0, 2], [2, 2], [4, 2]], [[0, 3], [3, 1], [4, 2]], [[0, 4], [4, 2]], [[0, 2], [2, 1], [3, 1], [4, 2]]],
  sparse: [[[0, 6]], [[0, 4], [4, 2]], [[2, 4]], [[0, 2], [2, 4]]],
};
const CAD4 = [[[0, 2], [2, 2], [4, 4]], [[0, 4], [4, 4]], [[0, 8]], [[0, 3], [3, 5]]];
const CAD3 = [[[0, 6]], [[0, 2], [2, 4]], [[0, 4], [4, 2]]];
const ARP = { 4: [[0, 1, 2, 3, 2, 1, 0, 1], [0, 2, 1, 3, 0, 2, 1, 3], [0, 1, 2, 1, 3, 2, 1, 2], [0, 2, 3, 2, 1, 2, 3, 2]], 3: [[0, 1, 2, 3, 2, 1], [0, 2, 3, 1, 3, 2], [0, 1, 2, 3, 4, 3]] };

// comp styles: arp, arpq (quarter notes), block, strum, waltz, bounce   bass: root, pedal, waltz, walk, bounce
const MOODS = {
  day: { vol: 1.1, bpm: 74, beats: 4, keys: [60, 65, 62, 67], lead: ['kalimba', 'glock', 'pianosoft'], answer: ['marimba', 'vibes'], comp: [['arp', 'harp'], ['arp', 'pianosoft'], ['arpq', 'harp']], bass: ['root', 'piano'], perc: 'soft', spark: 'chimes', dens: 'mid', swing: .05, rev: .32,
    prog: [['I', 'V', 'vi', 'IV'], ['I', 'iii', 'IV', 'V'], ['IV', 'I', 'ii7', 'V'], ['I', 'vi', 'ii7', 'V'], ['IVmaj7', 'V', 'iii7', 'vi'], ['I', 'IV', 'I', 'V'], ['vi', 'IV', 'I', 'V']] },
  night: { vol: 1, bpm: 60, beats: 4, keys: [56, 53, 58, 51], lead: ['pianosoft', 'vibes', 'glock'], answer: ['vibes', 'harp'], comp: [['block', 'pianosoft'], ['arpq', 'harp']], pad: 'bowpad', bass: ['pedal', 'piano'], perc: null, spark: 'chimes', dens: 'sparse', swing: 0, rev: .5, intro: 2,
    prog: [['Imaj7', 'IVmaj7'], ['vi7', 'IVmaj7', 'Imaj7', 'V9sus'], ['IVmaj7', 'iii7', 'vi7', 'Iadd9'], ['Imaj7', 'vi7', 'ii7', 'IVmaj7']] },
  playground: { vol: .85, bpm: 80, beats: 4, keys: [67, 62, 65], lead: ['xylo', 'marimba', 'kalimba'], answer: ['kalimba', 'glock'], comp: [['bounce', 'marimba']], bass: ['bounce', 'harp'], perc: 'play', spark: 'glock', dens: 'mid', swing: .1,
    rev: .22, prog: [['I', 'IV', 'V', 'I'], ['I', 'vi', 'ii', 'V'], ['IV', 'I', 'V', 'vi'], ['I', 'V', 'IV', 'V']] },
  mountain: { vol: .78, bpm: 70, beats: 3, keys: [62, 57, 64], lead: ['recorder', 'harp'], answer: ['harp', 'vibes'], comp: [['arp', 'harp']], pad: 'vibesbow', bass: ['waltz', 'harp'], perc: null, spark: 'chimes', dens: 'mid', swing: 0, rev: .45,
    prog: [['I', 'V', 'vi', 'IV'], ['I', 'bVII', 'IV', 'I'], ['vi', 'IV', 'I', 'V'], ['IVmaj7', 'I', 'V', 'vi']] },
  rain: { vol: .62, bpm: 64, beats: 4, keys: [65, 63, 60], lead: ['pianosoft', 'vibes'], answer: ['vibes', 'pianosoft'], comp: [['block', 'pianosoft'], ['arpq', 'vibes']], bass: ['root', 'piano'], perc: 'lofi', spark: 'chimes', dens: 'sparse', swing: .12, rev: .42,
    prog: [['IVmaj7', 'iii7', 'vi7', 'ii7'], ['Imaj7', 'vi7', 'ii7', 'V9sus'], ['ii7', 'V9sus', 'Imaj7', 'vi7'], ['IVmaj7', 'V9sus', 'iii7', 'vi7']] },
  festival: { vol: .9, bpm: 80, beats: 4, keys: [60, 62, 65], lead: ['marimba', 'ocarina', 'glock'], answer: ['glock', 'kalimba'], comp: [['strum', 'strum']], bass: ['walk', 'harp'], perc: 'festival', spark: 'glock', dens: 'mid', swing: .08, rev: .28,
    prog: [['I', 'IV', 'V', 'I'], ['I', 'V', 'vi', 'IV'], ['IV', 'V', 'I', 'vi'], ['I', 'iii', 'IV', 'V']] },
  harbor: { vol: 1.4, bpm: 66, beats: 3, keys: [62, 60, 65], lead: ['harmonica', 'ocarina'], answer: ['ocarina', 'harmonica'], comp: [['waltz', 'strum']], bass: ['waltz', 'strum'], perc: 'shanty', spark: 'chimes', dens: 'mid', swing: 0, rev: .4,
    prog: [['I', 'IV', 'I', 'V'], ['I', 'bVII', 'IV', 'I'], ['vi', 'IV', 'V', 'I'], ['I', 'V', 'vi', 'IV']] },
  firefly: { vol: 1, bpm: 62, beats: 4, keys: [62, 57, 64], lead: ['kalimba', 'glock'], answer: ['glock', 'vibes'], comp: [['arpq', 'harp']], pad: 'bowpad', bass: ['pedal', 'harp'], perc: null, spark: 'chimes', dens: 'sparse', swing: 0, rev: .5, scale: 'lyd',
    prog: [['I', 'II', 'IVmaj7', 'I'], ['Imaj7', 'II', 'vi7', 'Imaj7'], ['IVmaj7', 'II', 'I', 'Isus']] },
  sunflower: { vol: .86, bpm: 78, beats: 4, keys: [67, 62, 60], lead: ['recorder', 'ocarina'], answer: ['kalimba', 'marimba'], comp: [['strum', 'strum'], ['arp', 'harp']], bass: ['root', 'piano'], perc: 'soft', spark: 'glock', dens: 'mid', swing: .06, rev: .3,
    prog: [['I', 'IV', 'I', 'V'], ['I', 'V', 'IV', 'I'], ['IV', 'V', 'I', 'vi'], ['I', 'ii7', 'IV', 'V']] },
  lotus: { vol: .63, bpm: 62, beats: 4, keys: [63, 65, 60], lead: ['dantranh', 'vibes'], answer: ['vibes', 'chimes'], comp: [['arpq', 'harp']], pad: 'vibesbow', bass: ['pedal', 'harp'], perc: 'lotus', spark: 'chimes', dens: 'sparse', swing: 0, rev: .5, scale: 'pent',
    prog: [['I', 'vi', 'IV', 'I'], ['IVadd9', 'I', 'vi', 'Iadd9'], ['I', 'ii', 'vi', 'I']] },
  bamboo: { vol: .83, bpm: 66, beats: 4, keys: [62, 64, 59], lead: ['ocarina', 'recorder', 'dantranh'], answer: ['dantranh', 'marimba'], comp: [['arp', 'dantranh']], bass: ['pedal', 'harp'], perc: 'bamboo', spark: 'chimes', dens: 'sparse', swing: 0, rev: .45, scale: 'pent',
    prog: [['vi', 'IV', 'I', 'V'], ['vi', 'V', 'IV', 'vi'], ['vi', 'I', 'IV', 'vi'], ['IV', 'V', 'vi', 'vi']] },
  oasis: { vol: .86, bpm: 68, beats: 4, keys: [62, 64, 60], lead: ['ocarina', 'dantranh'], answer: ['harp', 'balafon'], comp: [['arp', 'harp']], pad: 'bowpad', bass: ['pedal', 'harp'], perc: 'oasis', spark: 'chimes', dens: 'sparse', swing: .05, rev: .45, scale: 'hij',
    prog: [['I', 'bII', 'I', 'I'], ['I', 'iv', 'bII', 'I'], ['iv', 'I', 'bII', 'I'], ['I', 'bvii', 'bII', 'I']] },
  jungle: { vol: 1, bpm: 76, beats: 4, keys: [65, 62, 60], lead: ['balafon', 'marimba'], answer: ['kalimba', 'xylo'], comp: [['arp', 'kalimba']], bass: ['root', 'harp'], perc: 'jungle', spark: 'glock', dens: 'mid', swing: .1, rev: .3, scale: 'pent',
    prog: [['I', 'IV', 'I', 'V'], ['vi', 'IV', 'I', 'V'], ['I', 'vi', 'IV', 'V']] },
  maple: { vol: 1, bpm: 68, beats: 3, keys: [60, 65, 57], lead: ['pianosoft', 'harp'], answer: ['harp', 'recorder'], comp: [['waltz', 'harp']], bass: ['waltz', 'piano'], perc: null, spark: 'chimes', dens: 'mid', swing: 0, rev: .42,
    prog: [['I', 'iii', 'IV', 'V'], ['vi', 'IV', 'I', 'V'], ['ii7', 'V', 'Imaj7', 'IVmaj7'], ['I', 'V', 'vi', 'iii', 'IV', 'I', 'ii7', 'V']] },
  snow: { vol: .82, bpm: 64, beats: 3, keys: [65, 60, 62], lead: ['glock', 'pianosoft', 'chimes'], answer: ['vibes', 'harp'], comp: [['arp', 'pianosoft']], pad: 'bowpad', bass: ['waltz', 'piano'], perc: 'snow', spark: 'chimes', dens: 'sparse', swing: 0, rev: .5,
    prog: [['I', 'vi', 'IV', 'V'], ['IVmaj7', 'I', 'ii7', 'V'], ['I', 'iii', 'vi', 'IV']] },
  mushroom: { vol: .88, bpm: 72, beats: 4, keys: [62, 60, 65], lead: ['kalimba', 'marimba'], answer: ['xylo', 'vibes'], comp: [['arpq', 'vibes'], ['bounce', 'marimba']], bass: ['root', 'harp'], perc: 'mushroom', spark: 'glock', dens: 'mid', swing: .1, rev: .35, scale: 'lyd',
    prog: [['I', 'II', 'IV', 'I'], ['I', 'II', 'vi', 'V'], ['IVmaj7', 'II', 'I', 'V']] },
  observatory: { vol: .9, bpm: 60, beats: 4, keys: [60, 62, 57], lead: ['vibes', 'glock', 'pianosoft'], answer: ['glock', 'chimes'], comp: [['block', 'pianosoft'], ['arpq', 'harp']], pad: 'vibesbow', bass: ['pedal', 'piano'], perc: null, spark: 'chimes', dens: 'sparse', swing: 0, rev: .6, scale: 'lyd', intro: 2,
    prog: [['Imaj7', 'II'], ['Imaj7', 'II', 'vi7', 'II'], ['IVmaj7', 'Imaj7', 'II', 'Isus']] },
  maze: { vol: .9, bpm: 74, beats: 3, keys: [67, 60, 62], lead: ['recorder', 'xylo'], answer: ['xylo', 'marimba'], comp: [['waltz', 'marimba']], bass: ['waltz', 'harp'], perc: 'maze', spark: 'glock', dens: 'mid', swing: 0, rev: .3,
    prog: [['I', 'V', 'I', 'IV'], ['vi', 'ii', 'V', 'I'], ['I', 'IV', 'V', 'I']] },
  balloon: { vol: 1, bpm: 78, beats: 4, keys: [65, 60, 67], lead: ['ocarina', 'kalimba'], answer: ['glock', 'marimba'], comp: [['strum', 'strum'], ['bounce', 'marimba']], bass: ['root', 'harp'], perc: 'balloon', spark: 'glock', dens: 'mid', swing: .08, rev: .3,
    prog: [['I', 'V', 'IV', 'V'], ['I', 'vi', 'IV', 'V'], ['IV', 'I', 'V', 'I']] },
};
const MOOD_ALIAS = { falls: 'mountain', forest: 'firefly', main: 'day' };
const moodInst = M => { const s = new Set([].concat(M.lead, M.answer, M.comp.map(x => x[1]), [M.bass[1]], M.pad ? [M.pad] : [], M.spark ? [M.spark] : [])); const pc = PERC_SETS[M.perc]; if (pc) pc.forEach(x => s.add(x)); return [...s]; };
const PERC_SETS = { soft: ['shaker', 'wood'], play: ['wood', 'shaker', 'clave'], lofi: ['shaker', 'frame'], festival: ['frame', 'tamb', 'shaker', 'tri'], shanty: ['frame', 'tamb', 'ocean'], lotus: ['fcym'], bamboo: ['slit', 'wood'], oasis: ['darbuka', 'fcym'], jungle: ['bongo', 'shaker', 'slit'], snow: ['sleigh', 'tri'], mushroom: ['wood', 'clave'], maze: ['wood', 'clave'], balloon: ['shaker', 'tri'] };

function genMotif(M, dens) {
  const lib = (M.beats == 3 ? RH3 : RH4)[dens];
  const rh = pick(lib); let s = 0; const ct = [0];
  for (let i = 1; i < rh.length; i++) { s += pick([-2, -1, -1, 1, 1, 2, 3, -3, 0]); ct.push(s); }
  return { rh, ct, var: pick([ct.map(x => -x), ct.map(x => x + pick([-2, -1, 1, 2])), ct.map((x, i) => i == ct.length - 1 ? x + 2 : x)]) };
}
function newSong(M, night) {
  const S = { bar: 0, key: pick(M.keys), prev: null, cyc: 0, night: !!night };
  genCycle(S, M); return S;
}
function genCycle(S, M) {
  const pr = shuffle(M.prog.slice()), dens = S.night ? 'sparse' : M.dens;
  S.progA = pr[0]; S.progB = pr[1 % pr.length];
  S.motA = genMotif(M, dens); S.motB = genMotif(M, dens);
  S.arpA = pick(ARP[M.beats]); S.arpB = pick(ARP[M.beats]);
  S.breakB = Math.random() < .35;
  if (S.cyc > 0 && Math.random() < .6) S.key = pick(M.keys);
  const leads = shuffle(M.lead.slice()); S.lead = leads[0]; S.answer = pick(M.answer.filter(x => x !== S.lead).concat(leads.slice(1)));
  if (S.night && !M.pad) S.lead = pick(['pianosoft', 'vibes', S.lead]);
  S.comp = pick(M.comp); S.bpm = M.bpm * (S.night ? .92 : 1) * rnd(.97, 1.03);
  S.cyc++;
}
function poolFor(M, key, pcs, lo, hi) {
  const sc = SCALE[M.scale || 'maj'].map(x => (key + x) % 12), all = [], ch = [];
  for (let m = lo; m <= hi; m++) {
    const pc = m % 12, isCh = pcs.includes(pc);
    if (isCh && (M.scale !== 'pent' || sc.includes(pc))) { all.push(m); ch.push(m); }
    else if (sc.includes(pc) && !pcs.some(q => { const d = (pc - q + 12) % 12; return d == 1 || d == 11; })) all.push(m);
  }
  if (!ch.length) pcs.forEach(pc => { for (let m = lo; m <= hi; m++) if (m % 12 == pc) { ch.push(m); if (!all.includes(m)) all.push(m); } });
  all.sort((a, b) => a - b); ch.sort((a, b) => a - b);
  return { all, ch };
}
const nearest = (arr, m) => arr.reduce((b, x) => Math.abs(x - m) < Math.abs(b - m) ? x : b, arr[0]);
function voicing(root, iv, lo) { let r = root; while (r < lo) r += 12; while (r >= lo + 12) r -= 12; return iv.map(x => r + x); }
const ROLE_PAN = { lead: -.08, answer: .3, comp: -.3, bass: 0, pad: 0, perc: .18, spark: .4 };
function roles(c, out) {
  const k = cache(c); k.roles = k.roles || new WeakMap();
  let r = k.roles.get(out); if (r) return r;
  r = {}; for (const n in ROLE_PAN) r[n] = panNode(c, out, ROLE_PAN[n]);
  k.roles.set(out, r); return r;
}

/** Schedule one bar at time t. Returns bar duration. Works in live and offline contexts. */
function scheduleBar(c, out, M, S, t) {
  const R = roles(c, out), beat = 60 / S.bpm, e8 = beat / 2, nS = M.beats * 2, barDur = beat * M.beats;
  const slotT = s => t + s * e8 + (s % 2 ? M.swing * e8 : 0) + rnd(-.008, .008);
  const intro = M.intro || 1, b = S.bar - intro, CYC = 34; // 32 bars + 2 breathing bars
  if (b >= 0 && b % CYC == 0 && b > 0) genCycle(S, M);
  const cb = b < 0 ? 0 : b % CYC, breath = cb >= 32, sec = b < 0 || breath ? -1 : Math.floor(cb / 8), inSec = cb % 8, ph = inSec % 4;
  const isB = sec == 2, prog = isB ? S.progB : S.progA, chN = breath ? 'I' : prog[inSec % prog.length], nextN = prog[(inSec + 1) % prog.length];
  const [ro, iv] = CH[chN], root = S.key + ro, pcs = iv.map(x => (root + x) % 12);
  const inten = sec < 0 ? 0 : sec == 0 ? (S.cyc == 1 ? 1 : 2) : sec == 2 ? (S.breakB ? 0 : 2) : (sec == 3 && inSec == 7 ? 0 : 2);
  const hum = () => rnd(.82, 1.08);

  // ---- bass
  const [bStyle, bInst] = M.bass, bR = voicing(root, [0], bInst == 'strum' ? 50 : 38)[0], bF = bR + 7;
  const B = (m, s, len, v) => note(c, R.bass, bInst, m, slotT(s), len * e8, v * hum());
  if (bStyle == 'pedal' || inten == 0) B(bR, 0, nS, .32);
  else if (bStyle == 'root') { B(bR, 0, 4, .34); if (Math.random() < .6) B(Math.random() < .5 ? bF : bR + 12, M.beats == 3 ? 4 : 4, 3, .22); }
  else if (bStyle == 'waltz') B(bR, 0, nS, .34);
  else if (bStyle == 'bounce') [bR, bF, bR + 12, bF].slice(0, M.beats).forEach((m, i) => B(m, i * 2, 1.5, i % 2 ? .2 : .3));
  else if (bStyle == 'walk') { const nr = voicing(S.key + CH[nextN][0], [0], 38)[0]; [bR, bR + iv[1], bF, nr + pick([-1, 1, 2])].forEach((m, i) => B(m, i * 2, 2, .26)); }

  // ---- pad
  const vc = voicing(root, iv.length > 3 ? iv.slice(0, 4) : iv.concat([12]), 55);
  if (M.pad && (inten > 0 || S.night || !M.perc)) vc.slice(0, 3).forEach(m => note(c, R.pad, M.pad, m + 12, t, barDur * 1.02, .22));

  // ---- comp
  const [cStyle, cInst] = S.comp, ext = vc.concat([vc[0] + 12, vc[1] + 12]);
  const Cn = (m, s, len, v) => note(c, R.comp, cInst, m, slotT(s), len * e8, v * hum());
  if (inten == 0 && cStyle != 'block') { Cn(ext[0], 0, nS, .3); Cn(ext[2], M.beats == 3 ? 2 : 4, 4, .22); }
  else if (cStyle == 'arp') { const pat = isB ? S.arpB : S.arpA; for (let s = 0; s < nS; s++) Cn(ext[pat[s] % ext.length], s, 2, (s % 2 ? .2 : .26)); }
  else if (cStyle == 'arpq') { const pat = isB ? S.arpB : S.arpA; for (let s = 0; s < nS; s += 2) Cn(ext[pat[s] % ext.length], s, 3, .26); }
  else if (cStyle == 'block') { vc.forEach((m, i) => Cn(m, 0, nS, .2)); if (Math.random() < .5) vc.slice(1).forEach(m => Cn(m + 12 * (Math.random() < .3), M.beats == 3 ? 4 : 5, 3, .13)); }
  else if (cStyle == 'strum') { const hits = M.beats == 3 ? [0, 2, 4] : pick([[0, 3, 4, 6], [0, 2, 4, 6], [0, 3, 6]]);
    hits.forEach((s, j) => { const up = j % 2; (up ? ext.slice(0, 4).reverse() : ext.slice(0, 4)).forEach((m, i) => note(c, R.comp, cInst, m, slotT(s) + i * .022, 2 * e8, (j ? .14 : .2) * hum())); }); }
  else if (cStyle == 'waltz') { [2, 4].forEach(s => vc.slice(0, 3).forEach((m, i) => note(c, R.comp, cInst, m + 12, slotT(s) + i * .012, 1.5 * e8, .15 * hum()))); }
  else if (cStyle == 'bounce') { [1, 3, 5, 7].slice(0, M.beats).forEach(s => vc.slice(0, 3).forEach(m => Cn(m + 12, s, 1, .12))); }

  // ---- melody (call on lead, answer echo on bar 3 of each phrase, cadence on bar 4)
  if (sec >= 0) {
    const dens = S.night ? 'sparse' : M.dens, mot = isB ? S.motB : S.motA, RHl = M.beats == 3 ? RH3 : RH4, cad = ph == 3;
    const inst = (ph == 2 && Math.random() < .75) || (isB && Math.random() < .5) ? S.answer : S.lead;
    let rh, ct, rest = false;
    if (cad) { rh = pick(M.beats == 3 ? CAD3 : CAD4); ct = rh.map((_, i) => i ? pick([-1, 1, -2]) : 0); }
    else if (ph == 0) { rh = mot.rh; ct = mot.ct; }
    else if (ph == 1) { rh = mot.rh; ct = (sec == 1 || sec == 3) && inSec > 3 ? mot.ct.map(x => x + 1) : mot.var; rest = dens == 'sparse' && Math.random() < .3; }
    else { rh = Math.random() < .5 ? mot.rh : pick(RHl[dens]); let s = 0; ct = rh.map((_, i) => i ? (s += pick([-2, -1, 1, 2, 0])) : pick([-2, 2, 3])); }
    const I = INFO[inst] || { mid: 76 }, sh = isB ? 2 : 0;
    const lo = I.mid - 8 + sh - (S.night ? 3 : 0), hi = I.mid + 9 + sh - (S.night ? 3 : 0);
    const pool = poolFor(M, S.key, pcs, lo, hi), ctr = (lo + hi) / 2;
    const startT = S.prev == null ? ctr : clamp(S.prev, lo, hi) * .7 + ctr * .3;
    const i0 = pool.all.indexOf(nearest(pool.ch, startT));
    let last = null;
    if (!rest) rh.forEach(([s, len], i) => {
      let m = pool.all[clamp(i0 + ct[i], 0, pool.all.length - 1)];
      const strong = M.beats == 3 ? s == 0 : s % 4 == 0;
      if (strong || i == 0) m = nearest(pool.ch, m);
      if (cad && i == rh.length - 1) { const pref = pool.ch.filter(x => x % 12 == root % 12 || (inSec != 7 && x % 12 == (root + iv[1]) % 12)); m = nearest(pref.length ? pref : pool.ch, m); }
      const v = .42 * (strong ? 1 : .85) * hum() * (inten == 0 ? .85 : 1);
      note(c, inst === S.lead ? R.lead : R.answer, inst, m, slotT(s), len * e8 * .95, v);
      last = m;
    });
    if (last != null) S.prev = last;
    // sparkle: a soft high answer at phrase ends
    if (M.spark && cad && Math.random() < .55) { const sp = pool.ch.filter(x => x >= 0).map(x => x + 12).slice(-3); sp.forEach((m, i) => note(c, R.spark, M.spark, clamp(m, 76, 98), t + barDur * .55 + i * e8 * .5, 1, .14)); }
  } else if (breath && cb == 33 && M.spark) note(c, R.spark, M.spark, S.key + 24, t + barDur * .4, 2, .12);

  // ---- percussion (soft; off at night / in breaks)
  if (M.perc && !S.night && inten > 0) {
    const Pp = (n, s, v, o) => P(c, R.perc, n, slotT(s), v * hum(), o);
    for (let s = 0; s < nS; s++) {
      switch (M.perc) {
        case 'soft': if (s % 2 && inten == 2) Pp('shaker', s, .12); if (s == 6 && Math.random() < .25) Pp('wood', s, .1, { rate: 1.2 }); break;
        case 'play': if (s % 2) Pp('shaker', s, .14); if ((s == 2 || s == 6) && inten == 2) Pp('wood', s, .14, { rate: s == 2 ? 1 : 1.2 }); if (s == 0) Pp('clave', s, .1); break;
        case 'lofi': if (s == 0 || s == 5) Pp('frame', s, .22, { n: 2 }); if (s % 2) Pp('shaker', s, .07); break;
        case 'festival': if (s == 0 || s == 4) Pp('frame', s, .3, { n: 1 }); if (s == 2 || s == 6) Pp('tamb', s, .14); if (s % 2) Pp('shaker', s, .1); if (s == 0 && cb % 4 == 0) Pp('tri', s, .16); break;
        case 'shanty': if (s == 0) Pp('frame', s, .26, { n: 1 }); if (s == 4) Pp('tamb', s, .08); if (s == 0 && cb % 8 == 0 && inten == 2) Pp('ocean', s, .14, { off: rnd(1, 6), dur: barDur * 2, fade: 1.5, lp: 1800 }); break;
        case 'lotus': if (s == 0 && cb % 8 == 0) Pp('fcym', s, .14); break;
        case 'bamboo': if (s == 0) Pp('slit', s, .22, { n: 2 }); if (s == 5 && Math.random() < .4) Pp('slit', s, .14, { n: 1 }); if (s == 3 && Math.random() < .2) Pp('wood', s, .08); break;
        case 'oasis': if (s == 0) Pp('darbuka', s, .25, { n: 1 }); if (s == 3 || s == 6) Pp('darbuka', s, .12, { n: 2 }); if (s == 0 && cb % 8 == 0) Pp('fcym', s, .12); break;
        case 'jungle': if (s == 0 || s == 3) Pp('bongo', s, .2, { n: 1 }); if (s == 6) Pp('bongo', s, .16, { n: 2 }); if (s % 2) Pp('shaker', s, .1); if (s == 4 && inten == 2) Pp('slit', s, .14, { n: 1 }); break;
        case 'snow': if (s == 0) Pp('sleigh', s, .1, { n: 1 }); if (s == 0 && cb % 8 == 0) Pp('tri', s, .12); break;
        case 'mushroom': if (s == 2 || s == 6) Pp('wood', s, .12, { rate: s == 2 ? .9 : 1.1 }); if (s == 7 && Math.random() < .3) Pp('clave', s, .08); break;
        case 'maze': if (s == 2 || s == 4) Pp('wood', s, .1, { rate: 1.1 }); if (s == 0) Pp('clave', s, .08); break;
        case 'balloon': if (s % 2 && inten == 2) Pp('shaker', s, .11); if (s == 0 && cb % 4 == 0) Pp('tri', s, .12); break;
      }
    }
  }
  S.bar++;
  return barDur;
}

// ================================================================ AMBIENCE
function loopN(c, kind, out, ft, f, q, vol) {
  const s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain();
  s.buffer = noiseBuf(c, kind); s.loop = true; fl.type = ft; fl.frequency.value = f; fl.Q.value = q; g.gain.value = vol;
  s.connect(fl); fl.connect(g); g.connect(out); s.start(c.currentTime, Math.random() * 1.9); return { s, f: fl, g };
}
function lfo(c, param, freq, depth) {
  const l = c.createOscillator(), g = c.createGain(); l.frequency.value = freq * rnd(.85, 1.15); g.gain.value = depth;
  l.connect(g); g.connect(param); l.start(c.currentTime); return l;
}
function cricketBuf(c, i) {
  const k = cache(c), key = 'cr' + i; if (k[key]) return k[key];
  const sr = c.sampleRate, iv = rnd(.38, .62), n = 4, len = Math.floor(sr * iv * n), b = c.createBuffer(1, len, sr), d = b.getChannelData(0);
  const f = rnd(4000, 4800), pulses = rint(2, 4), pl = .016, gap = .03;
  for (let ch = 0; ch < n; ch++) {
    const st = ch * iv + rnd(0, .05);
    for (let p = 0; p < pulses; p++) {
      const s0 = Math.floor((st + p * gap) * sr), L = Math.floor(pl * sr);
      for (let j = 0; j < L && s0 + j < len; j++) d[s0 + j] += Math.sin(2 * Math.PI * f * j / sr) * Math.sin(Math.PI * j / L) * .8;
    }
  }
  return (k[key] = b);
}
function birdSong(c, out, t, vm) {
  const o = panNode(c, out, rnd(-.8, .8)), type = pick(['trill', 'twee', 'warble', 'chirps']), v = rnd(.02, .035) * (vm || 1);
  if (type == 'trill') { const n = rint(6, 11), f0 = rnd(3000, 4000); for (let i = 0; i < n; i++) tn(c, o, t + i * .045, f0, .035, v, { f2: f0 * 1.15, a: .004 }); }
  else if (type == 'twee') { const f = rnd(3400, 4000); tn(c, o, t, f, .22, v, { f2: f * .88, a: .03 }); tn(c, o, t + .32, f * .82, .2, v * .9, { a: .03 }); }
  else if (type == 'warble') {
    const os = c.createOscillator(), g = c.createGain(), l = c.createOscillator(), lg = c.createGain(), f = rnd(2600, 3200);
    os.frequency.setValueAtTime(f, t); os.frequency.linearRampToValueAtTime(f * 1.2, t + .4); l.frequency.value = rnd(18, 28); lg.gain.value = 250;
    l.connect(lg); lg.connect(os.frequency); g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(v, t + .05); g.gain.exponentialRampToValueAtTime(E, t + .45);
    os.connect(g); g.connect(o); os.start(t); l.start(t); os.stop(t + .5); l.stop(t + .5);
  } else { const n = rint(2, 4); for (let i = 0; i < n; i++) tn(c, o, t + i * .15, 2500, .06, v, { f2: 4000, a: .005 }); }
}
const wave = (c, o, t) => { if (!hit(c, o, 'ocean', t, .3, { off: rnd(0, 5), dur: rnd(4, 6), fade: 2, lp: 1600, a: 1.2, pan: rnd(-.5, .5) })) nz(c, panNode(c, o, rnd(-.6, .6)), t, 2.4, .12, { f: 800, f2: 300, q: .7, a: 1.2, kind: 'pink' }); };
const frog = (c, o, t) => { const p = panNode(c, o, rnd(-.8, .8)); for (let i = 0; i < rint(2, 3); i++) tn(c, p, t + i * .11, 210, .06, .03, { type: 'triangle', f2: 180, a: .01 }); };
const plink = (c, o, t) => { const f = rnd(900, 1500); tn(c, panNode(c, o, rnd(-.8, .8)), t, f, .04, .025, { f2: f * 2 }); };
const gust = (c, o, t) => nz(c, panNode(c, o, rnd(-.6, .6)), t, 2.5, .05, { f: 600, f2: 1300, q: .7, a: 1.5, kind: 'pink' });
const ZONES = {
  sea: { vol: .45, bed(c, o) { const a = loopN(c, 'pink', o, 'lowpass', 520, .7, .22), b = loopN(c, 'brown', o, 'lowpass', 300, .7, .3), h = loopN(c, 'white', o, 'highpass', 3000, .7, .012);
      return [a.s, b.s, h.s, lfo(c, a.f.frequency, .071, 260), lfo(c, a.g.gain, .093, .11), lfo(c, b.g.gain, .052, .12), lfo(c, h.g.gain, .071, .009)]; },
    ev: [[7, 13, wave], [2, 5, (c, o, t) => { const f = rnd(260, 340); tn(c, panNode(c, o, rnd(-.7, .7)), t, f, .08, .03, { f2: f * .6 }); }]] },
  harbor: { vol: .68, bed(c, o) { const a = loopN(c, 'pink', o, 'lowpass', 380, .7, .1); return [a.s, lfo(c, a.g.gain, .12, .05)]; },
    ev: [[8, 18, (c, o, t) => gull(c, panNode(c, o, rnd(-.8, .8)), t, .03)], [18, 40, (c, o, t) => hit(c, o, 'handbell', t, .07, { rate: .6, lp: 1500, pan: rnd(-.6, .6), dur: 2.5, fade: 1.2 })],
         [6, 14, (c, o, t) => tn(c, panNode(c, o, rnd(-.5, .5)), t, rnd(280, 330), .3, .012, { f2: rnd(330, 380), a: .12, type: 'triangle' })], [9, 15, wave]] },
  meadow: { vol: 1.7, bed(c, o) { const w = loopN(c, 'pink', o, 'bandpass', 600, .6, .05), l = loopN(c, 'white', o, 'highpass', 3000, .7, .01); return [w.s, l.s, lfo(c, w.g.gain, .07, .035), lfo(c, w.f.frequency, .05, 300), lfo(c, l.g.gain, .13, .008)]; },
    ev: [[2, 6, birdSong], [18, 40, (c, o, t) => { const p = c.createStereoPanner ? c.createStereoPanner() : null, s = c.createOscillator(), lp = c.createBiquadFilter(), g = c.createGain(), d = rnd(2.5, 4), dir = pick([-1, 1]);
      s.type = 'sawtooth'; s.frequency.setValueAtTime(rnd(150, 180), t); s.frequency.linearRampToValueAtTime(rnd(150, 190), t + d); lp.type = 'lowpass'; lp.frequency.value = 600;
      g.gain.setValueAtTime(E, t); g.gain.linearRampToValueAtTime(.02, t + d / 2); g.gain.linearRampToValueAtTime(E, t + d); s.connect(lp); lp.connect(g);
      if (p) { p.pan.setValueAtTime(-.8 * dir, t); p.pan.linearRampToValueAtTime(.8 * dir, t + d); g.connect(p); p.connect(o); } else g.connect(o); s.start(t); s.stop(t + d + .05); }]] },
  forest: { vol: 2.1, bed(c, o) { const w = loopN(c, 'pink', o, 'bandpass', 900, .5, .05), l = loopN(c, 'white', o, 'highpass', 3500, .7, .008); return [w.s, l.s, lfo(c, w.g.gain, .06, .035), lfo(c, l.g.gain, .1, .006)]; },
    ev: [[3, 8, birdSong], [25, 50, (c, o, t) => { const pn = rnd(-.7, .7); for (let i = 0; i < rint(5, 8); i++) hit(c, o, 'wood', t + i * .075, .04, { rate: rnd(.95, 1.05), n: 1, lp: 2500, pan: pn }); }], [6, 12, (c, o, t) => rustle(c, panNode(c, o, rnd(-.7, .7)), t, .8, .02, 2500)]] },
  night: { vol: 1.6, bed(c, o) { const w = loopN(c, 'pink', o, 'lowpass', 400, .7, .03), n = [w.s, lfo(c, w.g.gain, .05, .02)];
      for (let i = 0; i < 3; i++) { const s = c.createBufferSource(), g = c.createGain(), p = panNode(c, o, [-.6, .1, .7][i]); s.buffer = cricketBuf(c, i); s.loop = true; s.playbackRate.value = rnd(.95, 1.05); g.gain.value = rnd(.012, .02); s.connect(g); g.connect(p); s.start(c.currentTime + rnd(0, 1)); n.push(s); }
      return n; },
    ev: [[20, 45, (c, o, t) => { const p = panNode(c, o, rnd(-.7, .7)), lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900; lp.connect(p); [[0, .045], [.55, .03], [.8, .035]].forEach(([d, v]) => tn(c, lp, t + d, 400, .25, v, { f2: 360, a: .08, h: .05 })); }], [10, 25, frog]] },
  pond: { vol: 1.6, bed(c, o) { const a = loopN(c, 'pink', o, 'lowpass', 600, .7, .05); return [a.s, lfo(c, a.g.gain, .08, .02)]; }, ev: [[4, 10, frog], [1.5, 4, plink], [8, 16, birdSong]] },
  waterfall: { vol: .6, bed(c, o) { const a = loopN(c, 'brown', o, 'lowpass', 800, .7, .32), b = loopN(c, 'pink', o, 'bandpass', 1400, .5, .16), h = loopN(c, 'white', o, 'highpass', 5000, .7, .02); return [a.s, b.s, h.s, lfo(c, b.g.gain, .21, .04), lfo(c, a.g.gain, .07, .05)]; },
    ev: [[.7, 2.2, plink], [6, 14, birdSong]] },
  stream: { vol: 2.75, bed(c, o) { const n = []; for (let i = 0; i < 3; i++) { const a = loopN(c, 'pink', o, 'bandpass', [700, 1200, 2000][i], 3, .07); n.push(a.s, lfo(c, a.f.frequency, rnd(.3, .9), [200, 350, 500][i]), lfo(c, a.g.gain, rnd(.5, 1.3), .04)); } return n; },
    ev: [[.2, .5, (c, o, t) => { const p = panNode(c, o, rnd(-.6, .6)); for (let i = 0; i < rint(1, 3); i++) { const f = rnd(500, 1100); tn(c, p, t + rnd(0, .2), f, .04, .015, { f2: f * 1.6 }); } }]] },
  wind: { vol: 2.2, bed(c, o) { const w = loopN(c, 'pink', o, 'bandpass', 500, .6, .05), l = loopN(c, 'pink', o, 'bandpass', 1800, .8, .02); return [w.s, l.s, lfo(c, w.g.gain, .05, .035), lfo(c, w.f.frequency, .04, 200), lfo(c, l.g.gain, .09, .015)]; },
    ev: [[6, 12, gust], [30, 60, (c, o, t) => hit(c, o, 'marktree', t, .05, { n: rint(1, 2), dur: 4, fade: 2, pan: rnd(-.6, .6) })]] },
  jungle: { vol: 1.5, bed(c, o) { const a = loopN(c, 'pink', o, 'lowpass', 700, .7, .06), ins = loopN(c, 'white', o, 'bandpass', 3100, 8, .006); return [a.s, ins.s, lfo(c, ins.g.gain, 7, .004), lfo(c, a.g.gain, .05, .02)]; },
    ev: [[1, 3, birdSong], [6, 12, (c, o, t) => { const p = panNode(c, o, rnd(-.8, .8)), f = rnd(700, 900); tn(c, p, t, f, .25, .03, { f2: f * 1.8, a: .05 }); tn(c, p, t + .35, f * 1.2, .25, .025, { f2: f * 2, a: .05 }); }], [10, 20, frog]] },
  snow: { vol: 2.9, bed(c, o) { const w = loopN(c, 'pink', o, 'bandpass', 420, .6, .035); return [w.s, lfo(c, w.g.gain, .04, .025)]; },
    ev: [[20, 40, (c, o, t) => hit(c, o, 'sleigh', t, .05, { n: 2, lp: 3000, pan: rnd(-.7, .7), dur: 1.5, fade: .8 })], [8, 16, gust]] },
  desert: { vol: 2.15, bed(c, o) { const w = loopN(c, 'pink', o, 'bandpass', 350, .7, .05), s = loopN(c, 'white', o, 'highpass', 4500, .7, .006); return [w.s, s.s, lfo(c, w.g.gain, .04, .035), lfo(c, s.g.gain, .06, .005)]; },
    ev: [[7, 14, gust], [25, 50, (c, o, t) => hit(c, o, 'marktree', t, .05, { n: 1, dur: 4, fade: 2, pan: rnd(-.6, .6) })]] },
  playground: { vol: .8, bed(c, o) { const w = loopN(c, 'pink', o, 'bandpass', 500, .6, .035), s = loopN(c, 'pink', o, 'lowpass', 400, .7, .08); return [w.s, s.s, lfo(c, w.g.gain, .06, .02), lfo(c, s.g.gain, .08, .04)]; },
    ev: [[1.2, 3.5, (c, o, t) => { const lp = c.createBiquadFilter(), g = c.createGain(); lp.type = 'lowpass'; lp.frequency.value = 2200; g.gain.value = .3; lp.connect(g); g.connect(panNode(c, o, rnd(-.9, .9))); babble(c, lp, t, pick(['happy', 'happy', 'laugh', 'curious', 'surprised']), rnd(0, 1)); }]] },
  rain: { vol: .85, bed(c, o) { const a = loopN(c, 'white', o, 'bandpass', 2500, .4, .06), b = loopN(c, 'pink', o, 'lowpass', 1000, .7, .14), d = loopN(c, 'brown', o, 'lowpass', 250, .7, .08); return [a.s, b.s, d.s, lfo(c, b.g.gain, .05, .04), lfo(c, a.g.gain, .04, .015)]; },
    ev: [[.25, .5, (c, o, t) => { const n = rint(5, 10); for (let i = 0; i < n; i++) nz(c, panNode(c, o, rnd(-.9, .9)), t + rnd(0, .5), .01, rnd(.02, .05), { f: rnd(2000, 5000), q: 1.5, a: .001 }); }], [.6, 1.6, plink]] },
  fire: { vol: 1.2, bed(c, o) { const a = loopN(c, 'brown', o, 'lowpass', 300, .7, .08); return [a.s, lfo(c, a.g.gain, .3, .03)]; },
    ev: [[.15, .5, (c, o, t) => nz(c, panNode(c, o, rnd(-.3, .3)), t, rnd(.008, .02), rnd(.05, .14), { f: rnd(1500, 3500), q: 1, a: .001 })]] },
};
// Optional real recordings: put a seamless mono loop at audio/smp/amb_<zone>.mp3 and list the zone here.
// When it loads it replaces that zone's synthesised bed (events still play on top).
const AMB_FILES = [];

// land key -> music mood + ambient layers (scene())
const LANDS = {
  main: ['day', ['sea', 'meadow']], playground: ['playground', ['sea', 'playground']], falls: ['mountain', ['waterfall', 'forest']],
  harbor: ['harbor', ['sea', 'harbor']], firefly: ['firefly', ['forest', 'stream']], sunflower: ['sunflower', ['meadow', 'wind']], lotus: ['lotus', ['pond']],
  bamboo: ['bamboo', ['wind', 'stream']], oasis: ['oasis', ['desert', 'stream']], jungle: ['jungle', ['jungle']], maple: ['maple', ['wind', 'stream']],
  snow: ['snow', ['snow']], mushroom: ['mushroom', ['forest', 'pond']], observatory: ['observatory', ['wind']], maze: ['maze', ['meadow']], balloon: ['balloon', ['meadow', 'playground']],
};
const NIGHT_SWAP = { meadow: 'night', forest: 'night', jungle: 'night', playground: null, wind: 'night', desert: 'night' };
const NIGHT_MOOD = { day: 'night', playground: 'night', sunflower: 'night', maze: 'night', balloon: 'night', festival: 'festival' };

// ================================================================ ENGINE STATE
const vol = { master: .8, music: .4, ambient: .5, sfx: .7 };
const on = { music: false, ambient: false, sfx: true };
const L = { x: 0, z: 0, yaw: 0, zoom: 20 };
const MAX_VOICES = 14;
let active = [];
const lastPlay = {};
let curMood = 'day', curNight = false, song = null, moodBus = {}, nextBarT = 0, musicTimer = null, moodReadyAt = 0;
const layers = {};
let wantZones = ['sea', 'meadow'];
let pauseHidden = true;
let sceneApplied = null, scenePending = null, scenePendingT = 0;

function busGain(name) {
  if (name === 'music') return on.music ? vol.music : 0;
  if (name === 'ambient') return on.ambient ? vol.ambient : 0;
  if (name === 'sfx') return on.sfx ? vol.sfx : 0;
  return vol.master;
}
function applyVolumes(ramp) {
  if (!ctx) return;
  const t = ctx.currentTime, r = ramp == null ? .15 : ramp;
  G.master.gain.setTargetAtTime(busGain('master'), t, r);
  G.music.gain.setTargetAtTime(busGain('music'), t, r * 4);
  G.amb.gain.setTargetAtTime(busGain('ambient'), t, r * 4);
  G.sfx.gain.setTargetAtTime(busGain('sfx'), t, r);
}
function init() {
  try {
    if (!AC) return false;
    if (!ctx) {
      ctx = new AC({ latencyHint: 'playback' });
      G = buildGraph(ctx);
      G.master.gain.value = 0; G.music.gain.value = 0; G.amb.gain.value = 0; G.sfx.gain.value = busGain('sfx');
      applyVolumes(.3);
      if (typeof document !== 'undefined') document.addEventListener('visibilitychange', () => {
        try { if (!ctx) return; if (document.hidden && pauseHidden) ctx.suspend(); else if (!document.hidden) ctx.resume(); } catch (e) {}
      });
      loadSet(SFX_SET); loadSet(moodInst(MOODS[curMood]));
      if (on.music) startMusic();
      if (on.ambient) syncZones();
    }
    if (ctx.state !== 'running' && !(typeof document !== 'undefined' && document.hidden && pauseHidden)) { const p = ctx.resume(); if (p && p.catch) p.catch(() => {}); }
    return true;
  } catch (e) { return false; }
}
const ready = () => !!ctx && ctx.state === 'running';

// ---------------------------------------------------------------- music runtime
function getMoodBus(name) {
  if (moodBus[name]) return moodBus[name];
  const g = ctx.createGain(), s = ctx.createGain(); g.gain.value = 0; s.gain.value = MOODS[name].rev;
  g.connect(G.music); g.connect(s); s.connect(G.musicRev);
  return (moodBus[name] = g);
}
function prepMood(name) { // load instruments; hold the first bar up to 3 s so the piece starts with real samples
  let done = false; moodReadyAt = Date.now() + 3000;
  loadSet(moodInst(MOODS[name])).then(() => { done = true; if (curMood === name) moodReadyAt = 0; });
}
function musicTick() {
  try {
    if (!ctx || !on.music) { musicTimer = null; return; }
    const now = ctx.currentTime;
    if (Date.now() >= moodReadyAt) {
      if (nextBarT < now + .05) nextBarT = now + .1;
      let guard = 0;
      while (nextBarT < now + 1.6 && guard++ < 4) nextBarT += scheduleBar(ctx, getMoodBus(curMood), MOODS[curMood], song, nextBarT);
    }
  } catch (e) {}
  musicTimer = setTimeout(musicTick, 250);
}
function startMusic() {
  if (!ctx) return;
  if (!song) song = newSong(MOODS[curMood], curNight);
  prepMood(curMood);
  const g = getMoodBus(curMood), t = ctx.currentTime; g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(MOODS[curMood].vol || 1, t, .8);
  if (!musicTimer) musicTick();
}
function setMood(name, night) {
  name = MOOD_ALIAS[name] || name; night = !!night;
  if (!MOODS[name] || (name === curMood && night === curNight)) return;
  const old = curMood; curMood = name; curNight = night; song = newSong(MOODS[name], night);
  if (!ctx) return;
  const t = ctx.currentTime;
  if (moodBus[old] && old !== name) { moodBus[old].gain.cancelScheduledValues(t); moodBus[old].gain.setTargetAtTime(0, t, 1.2); }
  const g = getMoodBus(name); g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.setTargetAtTime(MOODS[name].vol || 1, t + .3, 1.2);
  if (on.music) prepMood(name);
  nextBarT = Math.max(t + .15, Math.min(nextBarT, t + .6));
}

// ---------------------------------------------------------------- ambience runtime
function startLayer(name) {
  const Z = ZONES[name], g = ctx.createGain(), bed = ctx.createGain(), t = ctx.currentTime;
  g.gain.setValueAtTime(E, t); g.gain.exponentialRampToValueAtTime(Z.vol || 1, t + 3); g.connect(G.amb); bed.connect(g);
  const lay = { g, nodes: Z.bed(ctx, bed), timers: [], alive: true };
  if (AMB_FILES.includes(name)) loadFile('amb_' + name).then(b => {
    if (!b || !lay.alive) return; const s = ctx.createBufferSource(), sg = ctx.createGain(), n = ctx.currentTime; s.buffer = b; s.loop = true;
    sg.gain.setValueAtTime(0, n); sg.gain.linearRampToValueAtTime(1, n + 3); bed.gain.setTargetAtTime(0, n, 1); s.connect(sg); sg.connect(g); s.start(n, rnd(0, b.duration)); lay.nodes.push(s);
  });
  Z.ev.forEach(([mn, mx, fn]) => {
    const loop = () => { if (!lay.alive) return; try { if (ready()) fn(ctx, g, ctx.currentTime + .03); } catch (e) {} lay.timers.push(setTimeout(loop, rnd(mn, mx) * 1000)); if (lay.timers.length > 50) lay.timers.splice(0, 40); };
    lay.timers.push(setTimeout(loop, rnd(mn * .3, mx) * 1000));
  });
  layers[name] = lay;
}
function stopLayer(name) {
  const lay = layers[name]; if (!lay) return; delete layers[name];
  lay.alive = false; lay.timers.forEach(clearTimeout);
  const t = ctx.currentTime; lay.g.gain.cancelScheduledValues(t); lay.g.gain.setTargetAtTime(0, t, .8);
  setTimeout(() => { lay.nodes.forEach(n => { try { n.stop(); } catch (e) {} try { n.disconnect(); } catch (e) {} }); try { lay.g.disconnect(); } catch (e) {} }, 4000);
}
function syncZones() {
  if (!ctx) return;
  const want = on.ambient ? wantZones : [];
  Object.keys(layers).forEach(n => { if (!want.includes(n)) stopLayer(n); });
  want.forEach(n => { if (!layers[n] && ZONES[n]) startLayer(n); });
}

// ---------------------------------------------------------------- sfx runtime
function spatial(opts) {
  if (!opts || opts.x == null || opts.z == null) return { g: 1, pan: opts && opts.pan || 0 };
  const dx = opts.x - L.x, dz = opts.z - L.z, d = Math.hypot(dx, dz);
  const ref = 6 + L.zoom * .3, max = 30 + L.zoom;
  const g = Math.pow(clamp(1 - Math.max(0, d - ref) / (max - ref), 0, 1), 1.5);
  const rx = Math.cos(L.yaw), rz = -Math.sin(L.yaw);
  const pan = d > .01 ? clamp((dx * rx + dz * rz) / d * Math.min(1, d / 5), -.85, .85) : 0;
  return { g, pan };
}
function prune(now) {
  active = active.filter(v => v.end > now);
  while (active.length >= MAX_VOICES) { const v = active.shift(); try { v.g.gain.cancelScheduledValues(now); v.g.gain.setTargetAtTime(0, now, .02); } catch (e) {} }
}
function voiceStart(rev, gain, opts, run) {
  const sp = spatial(opts), g = gain * sp.g * (opts && opts.vol != null ? opts.vol : 1);
  if (g < .03) return false;
  const now = ctx.currentTime; prune(now);
  const vg = ctx.createGain(); vg.gain.value = g;
  const pn = panNode(ctx, G.sfx, sp.pan); vg.connect(pn);
  let sn = null; if (rev > 0) { sn = ctx.createGain(); sn.gain.value = rev; vg.connect(sn); sn.connect(G.sfxRev); }
  const t = now + .01 + (opts && opts.delay || 0);
  const dur = run(vg, t) || 1;
  const v = { g: vg, end: t + dur + .1 }; active.push(v);
  setTimeout(() => { [vg, pn, sn].forEach(n => { if (n && n !== G.sfx) try { n.disconnect(); } catch (e) {} }); }, (dur + 1 + (opts && opts.delay || 0)) * 1000);
  return true;
}
function rateOk(key, now) {
  const r = lastPlay[key] || (lastPlay[key] = []);
  while (r.length && now - r[0] > .3) r.shift();
  if (r.length >= 4 || (r.length && now - r[r.length - 1] < .035)) return false;
  r.push(now); return true;
}
function playSfx(name, opts) {
  const d = D[name]; if (!d || !on.sfx || !ready()) return false;
  if (!rateOk(name, ctx.currentTime)) return false;
  const p = semi(rnd(-1, 1) * (d.vr == null ? 1 : d.vr) + (opts && opts.pitch || 0));
  const gain = (GAIN[name] || 1) * rnd(.9, 1.05);
  return voiceStart(d.rev, gain, opts, (o, t) => d.fn(ctx, o, t, p));
}
function playVoice(kind, size, opts) {
  if (!on.sfx || !ready()) return false;
  if (!rateOk('voice', ctx.currentTime)) return false;
  return voiceStart(.1, (GAIN.voice || 1), opts, (o, t) => babble(ctx, o, t, kind || 'happy', size));
}

// ================================================================ offline render test
async function renderTest(name, secs) {
  if (!OAC) throw new Error('no OfflineAudioContext');
  const sr = 44100; let kind = 'sfx', arg = name;
  if (name.indexOf(':') > 0) { const s = name.split(':'); kind = s[0]; arg = s[1]; }
  secs = secs || (kind === 'sfx' ? 4 : kind === 'voice' ? 2.5 : 16);
  if (kind === 'mood') await loadSet(moodInst(MOODS[MOOD_ALIAS[arg] || arg])); else await loadSet(SFX_SET);
  const c = new OAC(2, Math.ceil(sr * secs), sr), g = buildGraph(c);
  g.master.gain.value = 1; g.music.gain.value = 1; g.amb.gain.value = 1; g.sfx.gain.value = 1;
  const t0 = .05;
  if (kind === 'sfx') {
    const d = D[arg]; if (!d) throw new Error('unknown sfx ' + arg);
    const vg = c.createGain(), sn = c.createGain(); vg.gain.value = GAIN[arg] || 1; sn.gain.value = d.rev;
    vg.connect(g.sfx); vg.connect(sn); sn.connect(g.sfxRev); d.fn(c, vg, t0, 1);
  } else if (kind === 'voice') {
    const vg = c.createGain(); vg.gain.value = GAIN.voice || 1; vg.connect(g.sfx); babble(c, vg, t0, arg, +(name.split(':')[2] || 1));
  } else if (kind === 'mood') {
    const M = MOODS[MOOD_ALIAS[arg] || arg], S = newSong(M, name.split(':')[2] === 'night'), mb = c.createGain(), s = c.createGain(); s.gain.value = M.rev; mb.gain.value = M.vol || 1;
    mb.connect(g.music); mb.connect(s); s.connect(g.musicRev);
    let t = t0; while (t < secs) t += scheduleBar(c, mb, M, S, t);
  } else if (kind === 'zone') {
    const Z = ZONES[arg], zg = c.createGain(); zg.gain.value = Z.vol || 1; zg.connect(g.amb); Z.bed(c, zg);
    Z.ev.forEach(([mn, mx, fn]) => { let t = rnd(0, mn); while (t < secs - .5) { fn(c, zg, t); t += rnd(mn, mx); } });
  }
  const buf = await c.startRendering();
  let pk = 0, sum = 0, n = 0, lastLoud = 0;
  for (let ch = 0; ch < buf.numberOfChannels; ch++) {
    const d = buf.getChannelData(ch);
    for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > pk) pk = a; sum += d[i] * d[i]; n++; if (a > .001 && i > lastLoud) lastLoud = i; }
  }
  let st = 0; { const W = Math.floor(sr * .3), H = Math.floor(sr * .05), chs = [];
    for (let ch = 0; ch < buf.numberOfChannels; ch++) chs.push(buf.getChannelData(ch));
    for (let s0 = 0; s0 + W <= buf.length; s0 += H) { let q = 0; for (const d of chs) for (let i = s0; i < s0 + W; i++) q += d[i] * d[i]; st = Math.max(st, Math.sqrt(q / (W * chs.length))); } }
  const act = Math.max(1, lastLoud - Math.floor(t0 * sr)), rms = Math.sqrt(sum / (act * buf.numberOfChannels));
  const db = x => x > 0 ? Math.round(20 * Math.log10(x) * 10) / 10 : -Infinity;
  return { name, peak: +pk.toFixed(3), peakDb: db(pk), stDb: db(st), rms: +rms.toFixed(4), rmsDb: db(rms), active: +(act / sr).toFixed(2), clip: pk >= .999, silent: pk < .005 };
}

// ================================================================ public API
const SND = {
  version: '2.0',
  init,
  ctx: () => ctx,
  get ready() { return ready(); },
  setVolumes(o) { try { for (const k in o) if (k in vol && isFinite(o[k])) vol[k] = clamp(+o[k], 0, 1); applyVolumes(); } catch (e) {} return Object.assign({}, vol); },
  music(v) { try { on.music = !!v; if (!ctx) return on.music; applyVolumes(); if (on.music) startMusic(); } catch (e) {} return on.music; },
  ambient(v) { try { on.ambient = !!v; if (!ctx) return on.ambient; applyVolumes(); syncZones(); } catch (e) {} return on.ambient; },
  sfx(v) { try { on.sfx = !!v; applyVolumes(); } catch (e) {} return on.sfx; },
  /** mood(name, night?) — crossfade to a mood / land theme. night=true gives the calmer night arrangement. */
  mood(name, night) { try { setMood(name, night); } catch (e) {} return curMood; },
  zone(names) { try { const z = (Array.isArray(names) ? names : [names]).filter(n => ZONES[n]); wantZones = z; syncZones(); } catch (e) {} return wantZones.slice(); },
  /** Call ~1×/s. o: {night, land (key string or 0/1/2), rain, festival}. 2 s hysteresis. */
  scene(o) {
    try {
      o = o || {};
      let land = o.land; if (land === 1) land = 'playground'; else if (land === 2) land = 'falls'; else if (!land || !LANDS[land]) land = 'main';
      const [lm, lz] = LANDS[land]; let mood = lm, night = !!o.night;
      if (o.festival) { mood = 'festival'; night = false; }
      else if (o.rain && land === 'main') { mood = 'rain'; night = false; }
      else if (night && NIGHT_MOOD[mood]) { mood = NIGHT_MOOD[mood]; night = false; }
      let z = lz.map(n => night || o.night ? (n in NIGHT_SWAP ? NIGHT_SWAP[n] : n) : n).filter(Boolean);
      if (o.rain) z.push('rain');
      z = [...new Set(z)];
      const key = mood + (night ? '*' : '') + '|' + z.join(','), now = Date.now();
      if (sceneApplied === key) { scenePending = null; return; }
      if (sceneApplied) { if (scenePending !== key) { scenePending = key; scenePendingT = now; return; } if (now - scenePendingT < 2000) return; }
      sceneApplied = key; scenePending = null; setMood(mood, night); SND.zone(z);
    } catch (e) {}
  },
  play(name, opts) { try { return playSfx(name, opts); } catch (e) { return false; } },
  voice(kind, size, opts) { try { return playVoice(kind, size, opts); } catch (e) { return false; } },
  listener(x, z, yaw, zoom) { if (isFinite(x)) L.x = x; if (isFinite(z)) L.z = z; if (isFinite(yaw)) L.yaw = yaw; if (isFinite(zoom)) L.zoom = zoom; },
  pauseWhenHidden(v) { pauseHidden = !!v; },
  /** load every sample now (otherwise loaded lazily per mood). Resolves to {loaded, failed}. */
  preload() { return loadSet(Object.keys(SMP).concat(Object.keys(PERCN))).then(r => ({ loaded: r.filter(Boolean).length, failed: r.filter(x => !x).length })); },
  state() { const n = Object.keys(BUF); return { vol: Object.assign({}, vol), on: Object.assign({}, on), mood: curMood, night: curNight, zones: wantZones.slice(), ctx: ctx ? ctx.state : 'none', voices: active.length, samples: n.filter(k => BUF[k]).length, sampleFails: n.filter(k => !BUF[k]).length }; },
  list: { sfx: Object.keys(D), moods: Object.keys(MOODS), zones: Object.keys(ZONES), voices: ['happy', 'curious', 'sleepy', 'surprised', 'sad', 'laugh'], lands: Object.keys(LANDS) },
  _renderTest: renderTest,
  async _renderAll(opt) {
    opt = opt || {}; const out = [];
    if (opt.sfx !== false) for (const n of Object.keys(D)) out.push(await renderTest(n));
    if (opt.voice !== false) for (const k of SND.list.voices) for (const s of [0, 2]) out.push(await renderTest('voice:' + k + ':' + s));
    if (opt.mood !== false) for (const m of Object.keys(MOODS)) out.push(await renderTest('mood:' + m, opt.secs || 24));
    if (opt.zone !== false) for (const z of Object.keys(ZONES)) out.push(await renderTest('zone:' + z, 12));
    return out;
  },
  _gain: GAIN,
};

if (typeof window !== 'undefined') {
  const g = () => { if (init() && ctx && ctx.state === 'running') ['pointerdown', 'keydown', 'touchend'].forEach(e => window.removeEventListener(e, g, true)); };
  ['pointerdown', 'keydown', 'touchend'].forEach(e => window.addEventListener(e, g, true));
}
root.SND = SND;
})(typeof window !== 'undefined' ? window : globalThis);

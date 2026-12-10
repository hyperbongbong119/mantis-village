---
name: game-sound
description: Design, source, sample, compose, calibrate and verify cosy game audio for 사마귀 마을 / browser games — a Web Audio sampler over CC0 recorded instruments (VCSL) with generative calm music per mood/land, ambient zones, soft musical SFX/notification cues and mantis babble, with procedural fallback. Use when adding or changing a sound event, music mood/land theme, ambient zone, sample instrument or voice in audio/sound.js, when sounds feel "electronic", too loud/quiet or repetitive, or when hooking audio into index.html.
---

# game-sound — cosy sampled + generative Web Audio

Files: `audio/sound.js` (`window.SND`), `audio/smp/*.mp3` (109 VCSL CC0 samples, 2.2 MB), `audio/CREDITS.md` (one source URL per file),
`audio/tools/` (pick.py, proc.sh, tune.py), `audio/demo.html` (test page), `docs/SOUND.md` (Korean: events, moods, lands, integration).

## Lessons from v1 → v2
- Players heard pure oscillator synthesis as "electronic". **Recorded acoustic instruments** played by a small sampler fixed it.
  Keep synthesis for details that sound natural as noise (water drops, paper and leaf rustle, wind, crickets) and as the fallback.
- Slow and spacious works best for a healing game: 60–80 bpm, 3/4 waltzes, sparse rhythms, rests, call and response between two instruments, a big soft reverb (3.2 s IR), and a gentle 9 kHz roll-off on the music bus.

## Sourcing (licence first)
- **VCSL** (Versilian Community Sample Library) is CC0. Fetch files from `https://raw.githubusercontent.com/sgossner/VCSL/master/<path>`.
  To find paths, use strudel's index `https://raw.githubusercontent.com/felixroos/dough-samples/main/vcsl.json`: `_base` + paths. Pitched instruments map note → path.
  github.com, api.github.com and codeload were blocked here, but raw.githubusercontent.com worked. URL-quote paths that contain spaces or commas.
- kenney.nl, freesound.org, opengameart.org and wikimedia were blocked by the proxy in this environment. Don't route around a block: report it.
  Real ambience loops can be dropped in later via `AMB_FILES` and `audio/smp/amb_<zone>.mp3`.
- Download into a fresh scratch dir. Record every file's URL in `audio/CREDITS.md`. Only use CC0, or CC-BY with attribution. Never use material from commercial games.

## Pipeline (`audio/tools`)
1. `pick.py vcsl.json > list.tsv` lists the instrument notes to fetch: about 3–8 roots per instrument, spaced 5–7 semitones apart. Then curl each file into `dl/`.
2. `proc.sh dl out`: mono downmix → normalise to -1 dBFS **before** trimming silence (some VCSL files peak at -40 dB) → trim leading silence → fixed length per instrument with a 45% fade-out → LAME VBR q6 MP3.
   ffmpeg needs `0.4`, not `.4`, in `atrim`. Check for near-silent sources (max_volume below -55 dB) and replace them.
3. `tune.py out > manifest.json` measures each file's sounding pitch (FFT peak near the label, ×1/×2/×3 harmonics, parabolic refinement). Paste the result into `SMP` in sound.js.
   **Many VCSL idiophones and winds sound an octave above their label** (marimba, glock, xylo, vibes, chimes, recorder, ocarina, harmonica, strumstick, dantranh, balafon, kalimba). Kalimbas are also ±20–35 cents off.
   The measured float roots make the sampler play in tune.
4. Budget: brief allowed up to about 8 MB, current total 2.2 MB.

## Engine architecture (keep)
- `note(c,out,inst,midi,t,dur,vel)` picks the nearest loaded root and sets `playbackRate = 2^((midi-root)/12)`. Per-instrument `INFO`: level `v`, `ring`, `sus` (release at note end), attack, release, melodic `mid`, and `syn` (fallback voice).
  When no buffer is loaded it automatically plays the synth fallback at reduced level. `hit(c,out,name,t,v,{rate,off,dur,lp,pan,n})` plays one-shot or percussion samples. `P()` is `hit` with a procedural percussion fallback.
- Decoding uses the live ctx, or an `OfflineAudioContext(1,1,44100)` before init or in tests. AudioBuffers are shared across contexts. Loading is lazy: the SFX set loads at init and mood instruments load on `mood()`. The first bar waits up to 3 s for samples.
- `buildGraph(c)` is identical for live and offline contexts: buses → master → compressor → lowpass, plus music/sfx convolvers.
- Music: `MOODS[name]` = vol, bpm, beats, keys, scale (maj/lyd/mix/pent/hij), lead[], answer[], comp [[style, inst]], pad, bass [style, inst], perc set, spark, dens, swing, rev, prog[].
  `scheduleBar` form: intro, then 34-bar cycles (A A′ B A″ plus 2 breathing bars). Each cycle regenerates progressions, motifs, lead/answer instruments, key and tempo.
  Melody consonance: strong beats use chord tones, and weak beats drop scale notes a semitone from a chord tone. Melody register comes from the instrument's `mid`. Role panners spread lead, answer, comp and so on across the stereo field.
  Night variant: slower, sparse, no percussion, lower register.
- Ambience: `ZONES[name] = {vol, bed(c,out) → nodes, ev:[[min,max,fn]]}`. These are layered and crossfaded. `LANDS` maps a land key to [mood, zones]. `NIGHT_SWAP` and `NIGHT_MOOD` handle night; `scene()` adds 2 s hysteresis.
- SFX: `D[name] = {rev, vr, fn(c,out,t,p) → dur}` and `GAIN[name]` (calibration). Voice cap 14, rate limit, nodes disconnected after each sound. Rewards and cues use pentatonic notes so they never clash with the music.

## Add a sound / mood / land
1. SFX: add a `D` entry using `note()` and `hit()` (they fall back by themselves), plus a short procedural detail if needed.
   Mood: add to `MOODS` (bpm 60–80, a palette of 2–3 leads, progressions of 4 chords). Land: add to `LANDS`.
2. Measure with Playwright. Server: `curl -s localhost:8766/`, otherwise start `python3 -m http.server 8766` from the repo root.
   Launch args: `['--use-gl=angle','--use-angle=swiftshader','--autoplay-policy=no-user-gesture-required']`. Then `await SND._renderAll()` or `SND._renderTest('letter' | 'voice:happy:0' | 'mood:harbor' | 'mood:snow:night' | 'zone:sea')`.
3. Calibrate `GAIN`, mood `vol` or zone `vol` with gain = 10^((target − stDb)/20). Targets for short-term RMS at full bus:
   UI -26 · rewards -20 · world actions -25 · notification cues -19 to -23 · voices -22 · music -16 · sea/waterfall/rain -22 · quiet nature beds -28 to -32. Keep peak ≤ 0.65 and never clip.
   Renders are random, so allow ±3 dB.
4. Robustness checks: 0 console errors, warnings and failed requests on demo.html after clicking everything. Then repeat with `page.route('**/smp/**', r => r.abort())`: no page errors, every event still plays, and nothing renders silent.
5. Update `docs/SOUND.md` (event table, mood or land table) and `audio/CREDITS.md`.

## Gutters
- `exponentialRampToValueAtTime` needs a target above 0 (`E = 1e-4`). The base value of an LFO-driven param must stay above the LFO depth.
- Loop noise needs a seam crossfade. Normalise noise buffers.
- Don't create the AudioContext before a gesture. The engine hooks the first pointerdown/keydown/touchend.
- index.html belongs to the lead: hand over exact snippets in docs/SOUND.md instead of editing it.

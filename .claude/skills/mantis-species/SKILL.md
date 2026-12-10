---
name: mantis-species
description: Add or reshape a mantis species in 사마귀 마을 (Mantis Village). Covers the proportion spec in tools/mantis_gen.py, the Blender generator run, the preview sheet check, normal/handedness checks, triangle budget, embedding to models/m_<k>.json, and the SP/SPX/SPREQ/MODELS entries in index.html. Use whenever a species is added, a species looks too similar to another, or a body feature (horn, lobes, wing pattern, spines) is added to the generator.
---

# Mantis species pipeline (validated)

The method that worked for 16 species: **describe a species as numbers and feature tags, never as a hand-modelled mesh.** One generator builds every species from the same skeleton, so the in-game rig (head / thorax / armL / armR / abd / wings / leg{0,1}{L,R}) never changes, and only proportions and attached features differ.

## 1. Decide what makes the species recognisable

Pick at most three traits that a child can see from the game camera (about 6 m away, mantis about 1.35 tall):

1. **Silhouette ratio.** Thin or thick (`th`), long abdomen (`al`), wide or narrow (`aw`/`ah`), how high the head sits (`top`), leg spread.
2. **One signature feature.** Horn, crown, shield, lobes, spines, petal legs, curled abdomen.
3. **Colour block.** Body / Dark / Light / Wing colours in `SP`, plus a wing pattern.

If two species share all three, change one. This happened once already: the three white-and-green species (thistle, spiny, orchid) looked alike, so thistle became sage-grey with dark mottling and spiny got a curled abdomen with pink bands. The three green Korean species were split the same way: 왕사마귀 is the biggest and longest (`sc` 1.12, `al` 1.2) with tan wings and a green costa; 항라사마귀 is small (`sc` .92) and yellow-lime with a larger eyespot (`eye_r`); 넓적배사마귀 is emerald with a very wide abdomen and big white wing spots (`stig`). Check look-alikes with a lineup render at game distance (`docs/green_species.png`), not only close-ups.

## 2. Spec entry in `tools/mantis_gen.py`

Add to `SPEC` (defaults are in `D`):

| key | meaning |
|---|---|
| `top=(x,y)` | head attach point. Must match `top` in index.html SP |
| `th`, `armth`, `legth` | thickness multipliers (body / raptorial arms / walking legs) |
| `aw, ah, al, prof` | abdomen width, height, length, and its 7-point radius profile |
| `curl, curlpow` | abdomen lift toward the tip (spiny, leaf, orchid) |
| `wl, ww` | wing length and width ratio |
| `stig`, `eye_r` | white wing-spot radius (`stigma`), forearm eyespot radius (`spot`) |
| `fem, spread` | femur bulge, leg spread |
| `pro=[…]` | pronotum: `bulge`, `knobs`, `edge`, `lobes`, `shield(wavy)`, `violin` |
| `head=[…]` | `leafcrest`, `devilhorn`, `crown`, `cone`, `unicorn`, `forked` |
| `abdf=[…]` | abdomen: `lobes`, `flange`, `spines`, `bands` |
| `wing=[…]` | `costa`, `stigma`, `eyespot`, `spiral`, `crinkle`, `blush`, `band`, `deadleaf`, `mottle` |
| `arm=[…]`, `leg=[…]` | `spot`, `dark`, `tub`, `devil`, `orchid`, `leaf`, `lobe`, `eye`, `spines2` / `petal`, `lobe` |
| `mottle=(mat, n)` | seeded random spots (seed = species key, so the output does not change between runs) |

Material names `Body/Dark/Light/Wing` take the species colours at runtime. Every other name (`Pink`, `Yellow`, `Black`, …) is a fixed colour.

## 3. Generate → embed

```bash
bl/bin/python -I tools/mantis_gen.py -- <outdir> <k> [k…]     # bpy 5.x venv
python3 -I tools/embed.py <outdir> models m_<k> [m_<k>…]
```

## 4. Checks (all required)

- **Triangle budget:** 18k–30k tris per species. The generator prints `tris`. Over 30k, lower `faces=` in `Soup.build`.
- **Normals:** dark grey patches on mirrored parts mean a left-handed basis. `axes_matrix` already flips `az` when `det<0`. Keep any new feature going through `ell_obj`/`axes_matrix`.
- **Preview sheet:** `node tools/mprev.js <prefix> <spIdx,…>` with the game served on :8766. It renders 5 views per species into the scratchpad. Compose them into a sheet and **look at it**. Compare against the closest look-alike species, not in isolation.
- **Game check:** v2 fresh/rich runs with 0 console errors, and the encyclopedia thumbnail fits. `thumb()` scales by `top[1]`.

## 5. index.html entries

- `SP` entry. Required: `n`, `s` (scientific name), `size`, `home`, `cost`, `inc`, `hatch`, `k`, colours `b/d/l/w`, facts `f`/`x`. Optional: `sc` (overall scale), `top`, and `j` (juvenile colour override; ant mantis nymphs are black).
- `SPX` entry with `dt` (detail) and a `fun` list.
- `SPREQ` (unlock requirement), and `m_<k>` in `MODELS`.

Facts must be true and kid-readable (age 10, Korean, polite -요 form).

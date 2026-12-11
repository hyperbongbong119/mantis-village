---
name: game-structures
description: Build or rebuild a 3D building / facility / structure model for 사마귀 마을 (Mantis Village) with the validated Blender pipeline — size everything from the mantis character (doors, seats, counters, eaves), author in three.js coordinates with assets-src/fac_lib.py, name top-level nodes by build phase (found_/wall_/pillar_/door/win_/roof_/deco_) so the game's construction animation and door swing work, export + embed to models/fac_<id>.json, then render toon+outline previews and pass the automatic checks (door clearance, inverted normals, floating parts, tri/KB budget). Use whenever a facility model is added or reshaped, a building looks the wrong size next to mantises, a door is too low, or a model renders with dark/missing faces.
---

# Game structures pipeline (validated on cafe, library, icecream, nursery, spa)

The rule that matters most: **size comes from the character, not from how the building looks.**
Decide the door, seat, counter and eave heights from the mantis first, then shape the building around them.

## 1. Scale-from-character rules

| Thing | Value (1 unit = world unit) |
|---|---|
| Adult mantis | 1.35 to the top of the head (antennae ~1.7), body length ~1.6 |
| Child / baby | 1.1 / 0.8 |
| Door opening | 1.55–1.7 tall, 0.85–1.0 wide, threshold at y≈0 (≤0.06 floor board) |
| Clearance anywhere an adult walks | ≥ 1.35 + 0.15 = 1.50 (eaves, lintels, cap/roof undersides) |
| Seat / table / counter | 0.35–0.4 / 0.5–0.6 / 0.75–0.85 |
| Window sill | ~0.7–0.9 |

- Keep the **origin and footprint of the procedural version** in `buildFac` (index.html): origin = ground centre,
  same axes. Read every `slot(x,z,y,ry,pose)` first and keep those spots empty, at the right seat height, and reachable.
  `ry=0` faces +x, `ry=-PI/2` faces +z, `ry=PI/2` faces -z.
- If an old layout is impossible at the right scale (e.g. the nursery box overlapped a kid slot), move the *building*, never the slots,
  and write the change down in docs/ASSETS.md.
- Every door must lead somewhere: put a dark `Inside` box/arch prism behind the door plane so an opened door shows a room.

## 2. Blender scripting conventions (`assets-src/fac_lib.py`)

Run with the bpy module: `<blender-python> -I assets-src/fac_gen.py -- <gltf_dir> models [ids…]`.

- Author **in three.js coordinates** (y up, +z toward the default camera). `emit()` converts to Blender (`C3`), and the glTF
  exporter with `export_yup=True` converts back, so numbers from index.html can be copied 1:1.
- One `Node(name, pivot)` per top-level glTF node. Add primitives to it; `finish()` joins them, moves the object origin to
  `pivot` and exports. Primitives: `box` (bevelled, harden normals), `cyl`, `ell`, `torus`, `lathe` (profile revolve with
  `rfun` ring deformer, `fmat` per-face material, `bands`, `sharp`), `prism` (extruded 2D outline), `sweep_rect`
  (arched frames), `tube`, helpers `arch_pts`, `arch_path`, `circle_pts`, `star_pts`, `prof_y`.
- Lathe profiles go **bottom → outward → top → inward** (CCW in r/y) so normals face out.
- Normals: `orient()` flips each closed island to positive signed volume. Do **not** use `bmesh.ops.recalc_face_normals`
  — it flips small meshes that sit far from the origin (shows as black faces under toon shading).
- After moving origins to pivots, call `bpy.context.view_layer.update()` before any measuring (`finish()` does). Without it
  `matrix_world` is stale and every node with a non-zero pivot is measured in the wrong place (false floating/intruder reports).
- Scenes whose lowest point is not y=0 (a room floor below the tank, a boat keel below the waterline) pass `ground=<y>` to
  `finish()`; extra scene checks go in `extra=lambda: {...}` (e.g. `interior_empty()` in room_gen.py proves an "empty slot"
  volume really is empty).
- Thin sheets (waterfalls, flags) get `bev=0`; a bevel wider than half the thickness inverts the mesh.
- Bevels: `seg=1` (chamfer + harden normals) is enough under a 4-step toon ramp; keep `seg=2` for hero edges only.
- Materials are named by role and created from `PAL` (sRGB hex identical to the game's `toon(0x…)`); the Base Color is
  stored **linear** because the game runs `ColorManagement.legacyMode=false` and reads `color.getHex(SRGBColorSpace)`.
  Add new colours to `PAL`, never set colours ad hoc. `Glow` = windows/lamps (lit at night), `Inside` = dark interior.
- Reuse the shared builders in `fac_gen.py`: `arched_door()` (vestibule + frame + hinged `door`), `round_window()`
  (porthole `win_*`, `lo=True` for a cheap one), `sign_post()` (round board for an icon sign — icons only, no text).
- Budget per building: **≤ 6,000 triangles, ≤ 250 KB json**. Biggest savers: lathe `seg`, torus `seg/sides`,
  `ell(seg, rings)` on small things (6×3 for flowers), `bev=0` on tiny boxes.
- Style: chunky, rounded, pastel soft-vinyl toy; toy details (bolts, planks, lanterns, flower boxes); original designs only.

## 3. Phase-named nodes (build animation + door)

| Prefix | Phase | Notes |
|---|---|---|
| `found_` | 0 | floor, plinth, deck, stepping stones, pool |
| `wall_`, `pillar_` | 1 | walls, stem, posts, beams; split big walls into a few nodes so they pop in sequence |
| `door` | 1 | exactly one node named `door`; pivot on the hinge (-x jamb), panel extends +x, door plane faces +z (local). `rotation.y<0` swings it outward |
| `win_` | 1 | windows, contain `Glow` |
| `roof_` | 2 | roof pieces; pivot at the roof base so it grows from the walls |
| `deco_` | 2 (+0.6 s) | signs, lamps, flowers, furniture that slots need (stools, benches, counters' props) |

Node origins are the scale pivots of the construction animation (`animateBuild` scales each top-level child from ~0 to 1).

## 4. Export / embed

`finish(out_dir, 'fac_<id>', door_spec, models_dir)` exports `GLTF_SEPARATE` (`export_yup=True`, `export_texcoords=False`,
`export_apply=True`) and calls `tools/embed.py` to write a single `models/fac_<id>.json` (the host refuses .glb).
`door_spec = dict(hinge=(x,y,z), along=(1,0,0), width=W, normal=(0,0,1))`.

## 5. Preview + verification checklist

1. Generator prints `REPORT fac_<id> {...}` — must show `inverted: []`, `floating: []`, `door.ok: true`
   (`clear_height` ≥ 1.50, `blocked_rays: []`), `tris` ≤ 6000, `kb` ≤ 250.
   - If `clear_height` ≈ the floor height, the threshold board top sits at the ray origin: lower it a few mm.
   - A floating report usually means a part was placed at the origin (missing `c=`) — the check found real bugs this way.
2. Render: serve the repo (`python3 -m http.server 8766`) and run
   `NODE_PATH=<dir containing playwright> THREE_DIR=<three@0.147.0 dir> node assets-src/fac_preview.js fac_<id> <capsuleX,Z> docs/assets/fac_<id>.png <frontYawDeg>`.
   The page draws like the game (MeshToonMaterial + 4-step gradient + OutlineEffect, legacyMode=false) with a 1.35 pink capsule
   in the doorway, a 1.50 clearance ring, and 4 panels: front, 3/4 game-camera, side, door-open close-up.
   Extra page params through env `PQ`: `gy` ground height, `gc` ground colour hex (water `8fe0e8`), `gr` ground radius,
   `cy` capsule base height, `hide=<node>` adds a close-up panel with that node hidden (e.g. `glass_front`, `roof_leaf`),
   `ck` close-up distance. Material `Glass` is drawn transparent (opacity .28), like the game will.
3. Look at the PNG: capsule fits under the ring and the door, no black faces, nothing hovering, slots visibly free,
   silhouette readable from the 3/4 view, colours match the palette (if everything looks washed-out pink, the colour space is wrong).
4. Optional in-game check: copy index.html to a scratch dir (symlink models/tex/sfx/audio), apply the integration snippet from
   docs/ASSETS.md, spawn the facility and screenshot. Never edit the real index.html from the asset role.
5. Update docs/ASSETS.md: tri count, KB, footprint, door plane/centre/size/hinge, approach point, slot notes.

## Files

- `assets-src/fac_lib.py` — primitives, orientation, checks, export/embed
- `assets-src/fac_gen.py` — one `build_<id>()` per facility; returns `(door_spec, preview_args)`
- `assets-src/room_gen.py` — non-facility scenes (my-room terrarium, tour boat): same Node/finish flow, functional node
  names (`glass_*`, `lid`, `seat_N`, `flag`) instead of build phases where the lead animates them directly
- `assets-src/fac_preview.html`, `assets-src/fac_preview.js` — game-equivalent renderer
- `docs/ASSETS.md` — asset list, palette, scale table, per-building notes, integration snippet

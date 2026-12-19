# Plan: SoLID forward-angle EC built from sPHENIX EMCal blocks

Goal: a solid_gemc geometry `geometry/ec_FA_sPHENIX_EMCal` that replaces the forward-angle EC of
`geometry/ec_segmented_separated` with reused sPHENIX barrel EMCal blocks. Same z (old EC front
surface), similar transverse size. Layout idea: `HELIA_ECal_options_latest.pdf` (X. Zheng, 2026-12-16).

Status (2026-12-18): PVDIS layout under discussion: `layout_pvdis.md`. No-cut candidates S1 (slide pattern + corner columns, all 64 sectors, 6.0 % empty) and P2 (square hole, 60 sectors); iron limit at R 270 cm set aside for now. PVDIS layouts redone with the real sector box (decision 13): S1 15.0 %, P1 15.2 %, P2 18.5 % empty, 56 of 64 sectors each. The SIDIS layout (`layout_sidis.md`) is outdated; revisit later.
Earlier status (2026-12-17): Phases 0, 1 and 2 done. **Waiting at Gate 1** (decisions 8 and 12 open): `layout_sidis.md`. Recommended S2 = S2chexr (slide pattern + corner extensions from leftovers, 16 cuts, 5.3 % empty, orientation A, readout shift applied). Cutting-heavy layouts L1-L4: removed 2026-12-18 at the user's request (write-up, tables, figures and code).
History in `log.md`, newest first.

## Decisions (user, 2026-12-17)

| # | Topic | Decision |
|---|---|---|
| 1 | Configuration | SIDIS FA first (used by `script/solid_JPsi*_lite_full.gcard`). **2026-12-18: user switched to designing the PVDIS FA layout** (R 100 cm inner, rough 250 cm outer): `layout_pvdis.md`. The SIDIS study is kept as the record. |
| 2 | z anchor | The new EMCal's **upstream-most surface sits at the old EC front surface**. SIDIS FA: front of the old Pb shield, z = 439.742 − 0.56 = **439.182 cm**. PVDIS FA: 332.742 − 0.56 = **332.182 cm**. |
| 3 | Preshower, shield, support | **Dropped** for now. The new geometry is the EMCal only. |
| 4 | Block material | **Real fibers from the start** (changed 2026-12-18; was a homogenized mixture first). W/epoxy absorber with fiber daughters as in sPHENIX (`SameLengthFiberPerTower`). Energy is recorded in the fiber cores only, so sampling fluctuations and Birks saturation are simulated, not scaled. |
| 5 | Layout source | Build our own layout, **using the slides as inspiration** (the slides are "not to scale"). |
| 6 | TDR | Read the **EMCal chapter only**, PDF route (route 3 of the paper-reading note), as a cross-check. The geometry XML is the primary source. |
| 7 | Orientation | **Preferred: SiPM end facing the target** (orientation A below). Orientation B is kept as the alternative, and every layout result is reported for both. |
| 8 | Layout baseline (Gate 1, 2026-12-18) | TBD: S1 or S2 (`layout_sidis.md`). |
| 9 | Corner extensions | **Reuse cut-off leftover runs** before cutting fresh sectors: fewer cuts, larger angles in the corners accepted. |
| 10 | Readout space vs FA MRPC | **Shift the EMCal downstream** so its 7.5 cm readout space (TDR: LG + SiPM boards + cables) starts at the old EC front, z = 439.18 cm. LG tips at 439.18 + 4.96 = 444.14 cm. |
| 11 | Clearance between bars / pieces | **5 mm** assumed; with boxes it is box to box. Open (2026-12-18): boxes could sit closer, about 0.4 points of coverage per mm. |
| 12 | Phase 3 volume structure | **One volume per sector** (user, 2026-12-18): a sector mother volume (its box outline) holding the box walls and its 96 blocks. 22 original blocks carry the fibers; the blocks inside are copies. Two sector volumes (z > 0 side and its mirror image, which is not a rotated copy because of the 9° tilt); the layout places copies of these two. |
| 13 | Sector box | **Each 96-block sector stays in its stainless box, reused as it is** (2026-12-18). The layout must place boxes, not bare blocks; drawn as outlines. Box used (user, 2026-12-18): real footprint, 171.5 cm long with the extra length at the piece-6 end; cross-section tilted as in the simulation, padded to the TDR depth R 90–115.6 cm. See `module_spec.md`, `layout_pvdis.md`. |

Old SIDIS FA EC, for reference: R 95–220 cm, shield 439.182–440.302, preshower centre 441.302,
support centre 443.302, shower 444.302–489.698 cm (z_shower 467). Virtual planes at 438 and 490 cm.
Tracks from the SIDIS target (z = −350 cm) reach the front at polar angles 6.6–15.1°.

## Module orientation: definitions (decision 7)

Each block carries 4 light guides (LG, 2.54 cm PMMA). Each LG feeds 4 SiPMs on a board. One LG = one tower = one readout channel.
The block's other end is polished, carries an ESR reflector, and is epoxied to the aluminium sawtooth support.

- **A, readout upstream (preferred):** LG + SiPM + board face the target. Particles cross the
  readout before the absorber.
- **B, readout downstream (slide p7):** LG + SiPM behind the block. The sawtooth support faces the target.

Settled in Phase 1 (`module_spec.md`): the LG sits on the block's **narrow** face. In sPHENIX that face points at the
IP (TDR: "read out from the front at the inner radius"). **So A is the native sPHENIX orientation**, and the taper
opens downstream as in sPHENIX.

Flipping a rigid piece to change orientation can be done two ways:
- a 180° rotation about the piece's long axis keeps the block order and **mirrors the tilt**;
- a 180° rotation about the axis perpendicular to both the beam and the piece's long axis keeps the tilt and **reverses the block order**.

That is why "12345" and "54321" orderings both appear on the slides. Phase 2 states which flip each piece uses.

What A costs and what to quantify, rather than assume:
- material in front of the shower: LG PMMA, SiPM boards, cooling, cables, in X0;
- readout cables routed through the acceptance;
- SiPM radiation dose, since the SiPMs now face the target;
- whether the support structure has to change.

B has the sawtooth Al in front instead.

## Phases

### Phase 0: rules
`readme.md` (structure, naming, regeneration), `PLAN.md` (this file), `log.md`, and `.gitignore`
(`sphenix_ref/`: downloaded inputs, not redistributed).
No commits without asking. `solid_gemc` has unrelated staged changes; leave them alone.

### Phase 1: module facts → `module_spec.md`
1. Download into `sphenix_ref/`, pinned as for `prototype/spacal_proto3`:
   - the production geometry XML `calibrations/CEMC/Geometry_2023ProjTilted/cemc_geoparams-0-0-4294967295-1673617702.xml` (the file the default `macros/common/G4_CEmc_Spacal.C` loads);
   - the matching detector source (`PHG4FullProjTiltedSpacalDetector.cc`, `PHG4CylinderGeom_Spacalv3.cc`, …).
2. Extract the per-η-position block geometry: G4Trap parameters, in-sector centre, tilt, azimuthal tilt, skin, fiber lattice (92 × 58 / 2 = 2668), LG shape, sector walls and spacing.
   - Script: `sphenix_xml2param.py`, adapted from the prototype.
3. Settle the orientation facts above from the C++ source.
4. TDR EMCal chapter, route 3: a subagent writes `sphenix_ref/tdr_emcal.md` from the PDF; the main agent checks it against `pdftotext`. Use it to cross-check block, LG, sawtooth, materials and density.
5. **Check:**
   - the rebuilt sector is about 150 cm long and 16–22 cm wide (slides);
   - cutting at 4-block group boundaries gives the slide pieces 1–6;
   - the material density matches the slides (9–10 g/cm³) and the XML/C++.

### Phase 2: layout feasibility (2D, no GEMC) → `layout/`
- **Unit placed:** a rigid cut piece of 4 η-blocks × 4 φ-blocks on its sawtooth. Pieces 1–6 come from cutting a sector at the yellow lines on slide p6.
- **Constraint:** the slides forbid cutting light guides or separating blocks from the support.
- Build candidate layouts for the SIDIS FA annulus (R 95–220 cm), with the upstream-most surface at z = 439.182 cm. Use horizontal bars of pieces, as on slides p7 and p9.
- **Metrics, for orientation A and B:**
  1. coverage of the annulus in r and φ;
  2. dead area: cracks from the 16→22 cm wedge when bars are stacked flat or fanned (the two options on p9);
  3. angle between each block's fiber axis and the straight track from the target. The sPHENIX tilt goes 0 → 45.8° and is meant for a vertex about 1 m away; SoLID tracks come from about 8 m. Fibers parallel to the track (about 0°) cause channeling;
  4. z depth, so the stack fits inside the old EC z range (439.2–489.7 cm), and corners stay clear of Rmax and neighbouring detectors;
  5. number of pieces, blocks and channels, against what is available (32 × 2 sectors).
- **Output:** front, top and side views (SVG/PNG) and a table.
- **Tooling:** host Python (numpy/matplotlib), as in the prototype tooling. This is a geometry calculation, not run analysis.
- **Gate 1:** we discuss the layout before any GEMC work.

### Phase 3: block geometry with fibers in GEMC (decision 4)
- Perl scripts in this folder, following the `ec_segmented_separated` style (`config.dat`, `solid_*.pl`, `__parameters` with the layout table).
- Detector name distinct from upstream names.
- Volumes:
  - one G4Trap per block: W/epoxy absorber with fiber daughters (PMMA cladding + polystyrene core), the sPHENIX
    `SameLengthFiberPerTower` layout already ported and validated in `prototype/spacal_proto3`;
  - 4 LG G4Traps (PMMA) on the end chosen by the orientation;
  - the sector box (decision 13): footprint of the real box (171.5 cm long, tilted, R 90–115.6 cm; decision 13),
    wall material as in the sPHENIX simulation (SS310, 0.0762 cm, 0.159 cm `sidewall_outer_torr`; the block spacing
    already leaves room for the walls);
  - proposal, not decided (conflicts with decision 3, support dropped): a 0.5 cm steel back plate as a placeholder
    for the support, as sPHENIX approximates its support by a 0.5 cm SS310 cylinder (`CEMC_SPT`);
  - SiPM/board as a thin placeholder, if it matters for A;
  - front and rear virtual planes, as the old EC had.
- **Hierarchy:**
  - The 4 φ blocks of an η row have the same shape, and the 3 rows nearest η = 0 share one shape.
    So a sector has 22 distinct shapes.
  - The z < 0 half adds none: each of its blocks is its z > 0 partner turned 180° about the block axis
    (checked for all 24 rows).
  - So 22 originals carry the fibers, and every block placement is a `CopyOf`. That is about 22 × 2668 ≈ 59k fiber
    placements instead of about 16M.
  - Check: a turned copy also turns the fiber lattice (possible half-pitch shift against the real z < 0 block);
    judge whether it matters.
  - Sensitive volume: the fiber cores only. Readout identity = block copy id × tower (LG) in block; check that GEMC
    hits from a `CopyOf` block keep the copy's identity.
- **First step:** one block, then one sector, standalone. Measure CPU and memory, and the sampling fraction
  against sPHENIX (2.0–2.3 %), before the full layout.
- Reuse the GEMC lessons in `prototype/spacal_proto3/SPACAL_PLAN.md`:
  - 11-argument G4Trap; pDx4 planarity fix;
  - rotation convention is the top risk, so verify it with a geantino;
  - alphabetical build order: originals must sort first;
  - no strings in `__parameters`.
- Runs through `bin/solid-gemc-run` from `study/ec_fa_sphenix/` (runs gitignored, log there).
- **Validation:**
  - `CHECK_OVERLAPS`;
  - geantino scan from the target: the coverage map must match Phase 2;
  - visual check;
  - block mass against the analytic value;
  - a geantino along a fiber stays in its core;
  - a new gcard copied from a PVDIS gcard (`script/solid_PVDIS_LD2_moved_full.gcard`, same frame as the old EC) with
    the FA EC swapped, checked for overlaps with neighbours.
- Hit process `solid_spacal` (Birks, light maps), with identity (block, tower).
- **Gate 2:** we discuss the result.

### Phase 4: performance
- Sampling fraction and its angle dependence at our incidence angles, against sPHENIX.
- e⁻ energy scan (resolution, linearity), π⁻ response; small statistics first, ask before full statistics.

## Risks

| Risk | Mitigation |
|---|---|
| Tilt mismatch: sPHENIX tilts focus about 1 m away, SoLID about 8 m | Phase 2 metric 3 per block; choose pieces and flips to minimise it |
| Orientation A puts material and cables in front | Phase 2 tabulates X0 in front; Phase 3 placeholder volumes |
| Wedge cracks between flat-stacked bars | Phase 2 metric 2; fanned option |
| Rotation sign errors in GEMC | geantino test before the full build |
| About 16M fiber placements | 22 fiber-filled originals + `CopyOf` placements (Phase 3) |
| CPU time with real fibers | measured on one block / sector first (Phase 3 first step) |

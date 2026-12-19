# sPHENIX EMCal as the PVDIS forward-angle EC: layout study

Status: draft for discussion (2026-12-18). Layouts now include the real sector box (decision 13). The SIDIS study (`layout_sidis.md`) is outdated and kept as the record.

## 1. Comparison

Terms:
- A **sector** is one mechanical sPHENIX unit in its own box (TDR wording): 24 η rows × 4 φ blocks = 96 blocks. There are 64 in stock, 32 of each mirror-image "side" (z > 0 and z < 0 in sPHENIX).
- **Pieces 1–6** are a sector's 4-row groups, counted from the η = 0 end. Block tilt grows from 0° (piece 1) to 46° (piece 6).
- A **sector pair** is two sectors joined end to end at η = 0, as installed in sPHENIX (the sPHENIX Geant4 code calls this a "sector").
- A run label lists its pieces: `123456` is one whole sector, and `654321|123456` is a whole sector pair.

Three layouts cover the PVDIS annulus (R 100–250 cm) **without cutting any sector**. Every bar is a whole sector or a whole sector pair in its own box (decision 13), with the SiPM end facing the target. The boxes are drawn as outlines; the overlap check runs box to box with 5 mm between boxes.

- **S1**, the slide's pattern: horizontal bars, plus three sectors per corner turned 90° about z. **15.0% empty.**
- **P1**, a pinwheel: four identical arms of bars that run outward from the round hole. **15.2% empty.** Lowest track-to-fiber angle (12° median), because the block tilt grows along each bar as the track angle does.
- **P2**, the same pinwheel with a **square hole** (226 × 226 cm, half-side 112.8 cm), for simpler mechanical support. **18.5% empty** in total, 8.3% outside the square.

Each uses **56 of the 64 sectors**; 8 are left over. All three overhang R = 250 cm with a square-ish outer edge.

![block patterns of the three layouts, sector boxes as outlines](layout/pvdis/figs/patterns_S1_P1_P2_boxreal.png)

The same three layouts from other directions (colours: pieces 1–6, block tilt 0° → 46°; black: sector boxes):

- **3D**, from the target side (light-guide faces) and from downstream (block back faces). The beam direction is stretched ×4 so the depth shows.

![3D views](layout/pvdis/figs/views3d_S1_P1_P2_boxreal.png)

- **Back view**, true size (not projected from the target), seen from downstream, so +X is on the left. Magenta: the magnet endcap iron at R = 270 cm. The box ends, not the blocks, reach furthest out.

![back view](layout/pvdis/figs/back_S1_P1_P2_boxreal.png)

- **Side (YZ) and top (XZ) views** of the whole layout, all sectors overlaid, z stretched. Everything sits in z = 332–358 cm, well inside the old EC's z range; sideways the boxes pass the iron radius in every layout.

![side and top views](layout/pvdis/figs/sidetop_S1_P1_P2_boxreal.png)

| PVDIS layout, real box | Cuts | Sectors | Blocks | Empty (whole / R 110–240) | < 10 X0 | Incidence median / max | Max physical R (blocks / boxes) |
|---|---|---|---|---|---|---|---|
| **S1** | 0 | 56 | 5376 (88%) | **15.0% / 11.2%** | 24.8% | 19.6° / 37° | 345 / 364 cm |
| **P1 pinwheel** | 0 | 56 | 5376 (88%) | **15.2% / 10.7%** | 23.3% | 12.4° / 31° | 340 / 360 cm |
| **P2 pinwheel, square hole** | 0 | 56 | 5376 (88%) | **18.5% / 15.2%** (outside the square: 8.3%) | 26.0% | 12.4° / 31° | 340 / 360 cm |

Columns:
- **Empty**: fraction of straight tracks from the target, spread uniformly over the R 100–250 annulus, that cross no absorber.
- **R 110–240**: the same, with 10 cm edges excluded.
- **< 10 X0**: tracks with less than 10 X0 of absorber, including the empty ones.
- **Incidence**: track-to-fiber angle per block, including blocks beyond R = 250.
- **Max physical R**: largest radius of any block or light-guide corner, and of any box corner.

**What the box costs.** Empty fraction for the same three layout recipes, run without a box, with the simulation's box, and with the real box:

| Layout | No box (before) | Simulation box (149.4 cm long, 22.4 cm outer width) | Real box (171.5 cm, 22.8 cm) |
|---|---|---|---|
| S1 | 6.0% (64 sectors) | 8.3% (60) | 15.0% (56) |
| P1 | 8.6% (60) | 13.6% (56) | 15.2% (56) |
| P2 | 9.9% (60) | 16.2% (56) | 18.5% (56) |

- **Width.** Bars stack at the box's widest face, not at the blocks: the pitch grows from 21.8 cm (block back face 21.3 + gap) to 23.3 cm (box outer face 22.8 + gap). About 9% of each bar's width (2.0 of 23.3 cm) is now box and gap, not absorber; before it was 2%.
- **Length.** The real box runs 21 cm past the blocks at the piece-6 end. In S1 the sector-pair bars therefore reach ±171.5 cm, and the corner columns start 22 cm further out; only 3 per corner still help. With the simulation's box (22 cm shorter, 0.4 cm narrower) S1 loses only 2 points, so for S1 most of the cost is the length.
- **One bar per arm lost.** In P1 and P2 the arm now holds 14 bars, not 15 (the 15th would have less than 30 cm inside R = 250).
- The box shape is still uncertain (tilt, rails, exact length: section 3). The simulation-box column brackets how much a better-known box could recover.

Depth: piece 6 has 30–42% of its tracks below 15 X0 (S1 42%, P1 39%, P2 30%). This is the open question carried over from SIDIS.

S1 against P2:
- S1 and P1 now cover about the same; P2 gives up 3.5 points for its square hole.
- P1/P2 bars all run outward from the hole, so their incidence is lower (12° against 20° median). P2's straight inner edge is simpler to support.

How each layout is built: sections 4 (S1), 5 (P1) and 6 (P2). Setup and conventions: section 2. The unit, the sector pair and the sector box: section 3. The same layouts without the box are kept as a record (`layout/pvdis/*_A_tol30_pieces.csv`, `*_A_pw_pieces.csv`, `figs/patterns_S1_P1_P2.png`).

## 2. Setup

| | SIDIS (record) | PVDIS (this study) |
|---|---|---|
| target centre z | -350 cm | 10 cm |
| old FA EC front (front of its Pb shield) | 439.18 cm | 332.18 cm |
| annulus R (projected to the front) | 95–220 cm | **100–250 cm, rough outer edge** (old EC 100–265) |
| old shower back face | 489.70 cm | 382.70 cm |
| track angle at the EC | 7–16° | 17–38° |

Carried over from SIDIS unchanged:
- SiPM end facing the target (orientation A);
- the 7.5 cm readout space (TDR: light guide + SiPM boards + cables) starts at the old EC front.
  - The 2.54 cm light guides are part of it, so the LG tips are at z = 337.14 cm and the block faces near 339.7 cm.
  - The remaining 4.96 cm in front of the LG tips is for boards and cables.
- 5 mm clearance, now between sector boxes (decision 11).

Result for all three layouts: they are flat. Blocks and light guides span z = 337.1–354.2 cm and the boxes 332.0–357.5 cm, inside the old EC's 332–383 cm. The box front is 0.2 cm upstream of the old EC front: the box starts 5.3 cm in front of the nearest LG tip (sPHENIX R 90 against 95.3 cm), while the layout reserves 4.96 cm there.

Numbers and piece tables: `layout/pvdis/*_boxreal_*` (and `*_boxsim_*`), made with `layout_study.py ... --setup PVDIS --box real`. Figures: `layout_figs.py PVDIS`.

## 3. The unit: a sector and its pieces

![unit](module/figs/unit_sector.png)

- One sPHENIX sector is 24 blocks long (about 150 cm) and 4 blocks wide.
- The slides cut it every 4 blocks into **pieces 1–6**. Blocks stay glued to their sawtooth support and light guides (LG); nothing else is cut. The PVDIS layouts here use whole sectors only.
- The block tilt grows along the sector, 0° at piece 1 to 46° at piece 6, because the sPHENIX blocks point at a vertex about 1 m away.
- The SoLID target is 3.3 m (PVDIS) to 8 m (SIDIS) away, so the native tilt matches SoLID tracks only roughly.
- **Orientation A** (your preference) is the native sPHENIX orientation: the grey LG / SiPM end faces the target.
- In SoLID the sector's long direction becomes a bar (X) and the sPHENIX radius becomes the beam direction (z).

**The sector pair and the sector box.**

![sector pair](module/figs/unit_sector_pair.png)

- In sPHENIX two sectors sit end to end at η = 0 (z = 0): a sector pair, `654321|123456`. The z < 0 sector is the mirror image.
- Each sector has its own thin stainless box, and we reuse it as it is (decision 13). The layouts below place it with every sector.
- The box in the sPHENIX simulation (black) is a tight shell: 149.4 cm long, R 93.5–113.3 cm, tilted 9° with the blocks.
- The real box (red) is **171.5 cm long** (slide 6); by eye the extra 20 cm is all at the high-η end (piece 6). Its depth is drawn as the TDR envelope R 90–115.6 cm, which includes a 3.7 cm rail layer that may be outside the box. It holds the electronics, cooling and sawtooth.
- End view: the blocks do not fit an untilted 11.25° wedge (grey dotted), so the real box must be tilted like the blocks, as in the simulation, unless the TDR drawing predates the tilt. To be checked with sPHENIX drawings.
- **Box used in the layouts ("real"):** the simulation box's tilted side walls extended to the TDR depth R 90–115.6 cm, 171.5 cm long, flush with the blocks at η = 0. Cross-section 17.7 cm wide at the front, 22.8 cm at the back (red in the end view). The back width comes from the TDR depth, which includes the 3.7 cm rail layer; without it the box would be about 22.1 cm wide.
- Details and the slide: `module_spec.md`, "Sector box".

**Check of my rebuild.** I rebuilt a sector pair from the sPHENIX production geometry file and C++ code and checked it against sPHENIX itself:
- no overlaps between blocks;
- 0.38 mm gaps between neighbours (= 2 × their assembly spacing);
- every block and LG sits inside the simulation's sector box: at least 0.278 cm inside its outline (expected 0.273 = 0.159 cm tolerance + 0.076 cm wall + 2 × 0.019 cm spacing), so 0.04 cm clear of the wall's inner face;
- median depth 19.7 X0 seen from their IP (TDR: 20.1 X0). See `module/validate_native_sector_pair.md`.

The piece lengths also reproduce the slide's numbers: 46/52/56/118/150 cm on the slide vs 44/51/56/119/149 cm here.

## 4. S1: slide pattern with no cuts, corners filled by whole sectors turned 90°

![S1 PVDIS](layout/pvdis/figs/S1_A_tol30_boxreal_front.png)

How it is built:
- Bars as on slide p9, every one a whole sector run in its box:
  - hole rows: `123456` from the hole edge on each side;
  - above and below the hole: sector pairs `654321|123456`, including the outermost rows, which overhang the circle.
- The sector-pair bars' blocks span about ±145 cm, but their boxes ±171.5 cm, so the four 45° corners stay open.
- So each corner gets whole sectors turned 90° about the beam (vertical columns), piece 1 next to the hole rows.
  - Each column is set down onto the hole rows' boxes.
  - Columns are stacked outward in X from the ends of the sector-pair boxes (projected X ≈ 183, 206, 230 cm).
  - Each column's sector side is chosen so its 9° azimuthal tilt leans with the track.
- The bars take 44 sectors. Each corner could take 5 more, but a 4th column would start beyond R = 250, so 3 per corner are placed and 8 sectors stay unused.

Result:
- 0 cuts; 56 sectors (28 / 28 per side); **15.0% empty**, 11.2% away from the edges;
- incidence median 19.6°, max 37°;
- 900 blocks have their projected centre beyond R = 250 (square-ish outer edge).
- In the code this is `S1` under `--setup PVDIS` (S1 flags `nv`).

## 5. P1: pinwheel of whole sectors, round hole

![P1 PVDIS](layout/pvdis/figs/P1_A_pw_boxreal_front.png)

Why it works: on PVDIS one whole sector is about 145 cm long as seen from the target. The annulus is 150 cm wide, so every bar can be one whole sector pointing outward. Its box's extra 21 cm lies beyond R = 250.

How it is built:
- One arm (the right one) is a stack of 14 horizontal bars, 23.3 cm apart. Each bar is one whole run `123456`, piece 1 inward.
- The other three arms are this arm turned by 90°, 180° and 270° about the beam. Each arm covers one side of the hole plus one corner.
- The 5 bars below Y = 0 start on the hole circle.
- The 9 bars above Y = 0 start at the seam with the next arm (projected X ≈ 113 cm), where their boxes clear the next arm's boxes by 5 mm. The one nearest Y = 0 sits on the hole circle (X ≈ 100 cm).
- Every box is checked against every other box: minimum clearance 0.500 cm.
- Stock: the 9 bars above Y = 0 would need 36 sectors of one side over the four arms, more than the 32 available. So in each arm the bar nearest Y = 0 above it uses the other side, with its azimuthal tilt against the track.

![P1 top view](layout/pvdis/figs/P1_A_pw_boxreal_top.png)

- The top view shows one bar's box: it starts flush with piece 1 and runs 21 cm past piece 6.
- Block tilt runs 0° → 46° from the hole outward, while the tracks run 17° → 38°. So along each bar the block tilt follows the track angle: median incidence 12°.
- The bars of one arm are parallel, not radial. Toward each arm's corner end the tracks lean sideways, and incidence rises to 31° max.

Result: 0 cuts; 56 sectors (32 / 24 per side); **15.2% empty**, 10.7% away from the edges.

## 6. P2: pinwheel with a square hole (easier support)

![P2 PVDIS](layout/pvdis/figs/P2_A_pw_boxreal_front.png)

- Same as P1, but every bar starts on one line: projected |X| or |Y| = 112.8 cm. That is the outer edge of the 5 hole-side bars, so the hole is a 226 × 226 cm square (corners at R 160 cm).
- The boxes cleared each other after a common shift of 0.75 cm.
- Result:
  - 0 cuts; 56 sectors (32 / 24 per side); 5376 blocks;
  - outside the square: **8.3% empty** (P1: 14.2%);
  - the square takes 11.8% of the annulus, and nearly all of that is empty by design;
  - total **18.5% empty**.
- The outer edge is square-ish (overhangs R = 250 at the 45° corners), like S1.
- As in P1, 1 bar per arm takes the other side, with the azimuthal tilt against the track.

## 7. Known issue, deferred: magnet endcap iron at R = 270 cm

- In this frame (`magnet_moved` v4) the endcap cylinder's inner radius is 270 cm for z = 209–530 cm. The old PVDIS EC stops at R = 265.
- All three layouts cross the iron: blocks reach a physical R of 340–345 cm and boxes 360–364 cm at the overhanging corners.
- A first test of P1 (without boxes) with the limit (`--rphys 268`): it then needed 28 cuts and left 13.3% empty. Cutting now also means cutting boxes.
- Set aside for now as you asked. When it comes back, the real outer boundary is the iron, not R = 250.

## 8. Open questions (numbered for answers)

1. S1 or P2 (or both) as the PVDIS candidate(s) to carry forward? With the box, S1 and P1 cover the same (15%); P2 costs 3.5 points more for its square hole.
2. The box drives the loss (6–9 points). The real sector drawing (length, tilt, rails, wall thickness) would settle it; the simulation-sized box would give back up to 7 points in S1. *(2026-12-18: you will try to get it later.)*
3. Clearance between boxes is 5 mm (decision 11). Boxes could sit closer; each mm is worth about 0.4 points of coverage. *(Noted, 2026-12-18: kept at 5 mm for now.)*
4. 8 of the 64 sectors are unused in every layout. Use them (for example beyond R = 250 or in the corners), or keep them as spares?
5. P2's square hole is now 226 × 226 cm. Acceptable?
6. In P1/P2, 1 bar per arm has the azimuthal tilt against the track (stock of 32 per side). Acceptable?
7. The iron at R = 270 cm (section 7): when should it come back in, and with how much clearance?

Deferred (2026-12-18): re-tuning the layout recipes for the box (hole-side bars, S1 corners, the 8 spare sectors). The current layouts are fine for now.

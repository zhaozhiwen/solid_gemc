# sPHENIX EMCal as the PVDIS forward-angle EC: layout study

Status: draft for discussion (2026-12-18). The SIDIS study (`layout_sidis.md`) is kept as the record.

## 1. Comparison

Terms:
- A **half-sector** is one half of an sPHENIX sector: 24 η rows × 4 φ blocks = 96 blocks. There are 64 in stock, 32 of each mirror-image "side".
- **Pieces 1–6** are its 4-row groups, counted from the sector centre. Block tilt grows from 0° (piece 1) to 46° (piece 6).
- A run label lists its pieces: `123456` is one whole half-sector, and `654321|123456` is a whole sector.

Three layouts cover the PVDIS annulus (R 100–250 cm) **without cutting any half-sector**. Every bar is a whole half-sector or a whole sector, with the SiPM end facing the target:

- **S1**, the slide's pattern: horizontal bars, plus four half-sectors per corner turned 90° about z. It uses **all 64 half-sectors** and has the best coverage (6.0% empty).
- **P1**, a pinwheel: four identical arms of bars that run outward from the round hole. It uses 60 half-sectors and has 8.6% empty. It gives the lowest track-to-fiber angle (13° median), because the block tilt grows along each bar as the track angle does.
- **P2**, the same pinwheel with a **square hole** (211 × 211 cm, half-side 105.3 cm), for simpler mechanical support. It uses 60 half-sectors.
  - Outside the square only 2.9% is empty, mostly the cracks between bars.
  - The square's open corners (R 100–149 cm) add about 7% empty, for 9.9% in total.

All three overhang R = 250 cm with a square-ish outer edge, and reach a physical R of 336–340 cm. That crosses the magnet endcap iron at R = 270 cm, which is set aside for now (section 6).

![block patterns of the three layouts](layout/pvdis/figs/patterns_S1_P1_P2.png)

| PVDIS layout | Cuts | Half-sectors | Blocks | Empty (whole / R 110–240) | < 10 X0 | Incidence median / max | Max physical R |
|---|---|---|---|---|---|---|---|
| **S1** | **0** | **64** | **6144 (100%)** | **6.0% / 2.4%** | 12.3% | 19.6° / 37° | 336 cm |
| P1 pinwheel | 0 | 60 | 5760 (94%) | 8.6% / 4.0% | 15.7% | 13.1° / 31° | 339 cm |
| **P2 pinwheel, square hole** | **0** | **60** | **5760 (94%)** | 9.9% / 6.2% (outside the square: 2.9%) | 16.9% | 13.3° / 31° | 340 cm |

Columns:
- **Empty**: fraction of straight tracks from the target, spread uniformly over the R 100–250 annulus, that cross no absorber.
- **R 110–240**: the same, with 10 cm edges excluded.
- **< 10 X0**: tracks with less than 10 X0 of absorber, including the empty ones.
- **Incidence**: track-to-fiber angle per block, including blocks beyond R = 250.
- **Max physical R**: largest radius of any block or light-guide corner.

Depth: piece 6 has 35–40% of its tracks below 15 X0 (S1 40%, P1 40%, P2 35%). This is the open question carried over from SIDIS.

S1 against P2:
- S1 covers more of the round annulus and keeps the slide's bar pattern.
- P2's bars all run outward from the hole, so its incidence is lower (13° against 20° median). Its straight inner edge is simpler to support.

How each layout is built: sections 3 (S1), 4 (P1) and 5 (P2). Setup and conventions: section 2.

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
- 5 mm clearance between rigid runs.

Result for all three layouts: they are flat, z = 337.1–354.2 cm, inside the old EC's 332–383 cm.

Numbers and piece tables: `layout/pvdis/`, made with `layout_study.py ... --setup PVDIS`. Figures: `layout_figs.py PVDIS`.

## 3. S1: slide pattern with no cuts, corners filled by whole half-sectors turned 90°

![S1 PVDIS](layout/pvdis/figs/S1_A_tol30_front.png)

How it is built:
- Bars as on slide p9, every one a whole half-sector run:
  - hole rows: `123456` from the hole edge on each side;
  - above and below the hole: full sectors `654321|123456`, including the two outermost rows, which overhang the circle.
- The full-sector bars span only about ±145 cm, so the four 45° corners would stay empty (the layout would be about 20% empty without them).
- So each corner gets 4 whole half-sectors turned 90° about the beam (vertical columns), piece 1 next to the hole rows.
  - Each column is set down onto the hole rows.
  - Columns are stacked outward in X from the ends of the full-sector bars.
- Each column's half-sector side is chosen so its 9° azimuthal tilt leans with the track.
- The 16 half-sectors not used by the bars (8 per side) split evenly: 4 per corner.

Result:
- 0 cuts; all 64 half-sectors (32 / 32 per side); **6.0% empty**, 2.4% away from the edges;
- incidence median 19.6°, max 37°;
- 968 blocks have their projected centre beyond R = 250 (square-ish outer edge).
- In the code this is `S1` under `--setup PVDIS` (S1 flags `nv`). The SIDIS S1 is unchanged.

## 4. P1: pinwheel of whole half-sectors, round hole

![P1 PVDIS](layout/pvdis/figs/P1_A_pw_front.png)

Why it works: on PVDIS one whole half-sector is about 145 cm long as seen from the target. The annulus is 150 cm wide, so every bar can be one whole half-sector pointing outward.

How it is built:
- One arm (the right one) is a stack of 15 horizontal bars. Each bar is one whole run `123456`, piece 1 inward.
- The other three arms are this arm turned by 90°, 180° and 270° about the beam. Each arm covers one side of the hole plus one corner.
- The 5 bars below Y = 0 start on the hole circle.
- The 10 bars above Y = 0 start at the seam with the next arm (projected X ≈ 105 cm). They were pushed in 3D until the clearance is 5 mm. The two nearest Y = 0 then end up on the hole circle (X ≈ 98–100 cm).
- Every bar is checked against every other bar: minimum clearance is 0.500 cm.
- Stock: 10 + 5 bars per arm would need 40 of one side, more than the 32 available. So the 2 bars nearest Y = 0 in each arm use the other side, with their azimuthal tilt against the track.
  - Their median incidence is 12.6° and 15.4°. The matching correct-side bars just below Y = 0 have 10.0° and 8.6°, so the cost is about 3–7°.

![P1 top view](layout/pvdis/figs/P1_A_pw_top.png)

- Block tilt runs 0° → 46° from the hole outward, while the tracks run 17° → 38°.
- So along each bar the block tilt follows the track angle better than on SIDIS: median incidence 13°.
- The bars of one arm are parallel, not radial. Toward each arm's corner end the tracks lean sideways, and incidence rises to 22° median and 31° max on the outermost bar.

## 5. P2: pinwheel with a square hole (easier support)

![P2 PVDIS](layout/pvdis/figs/P2_A_pw_front.png)

- Same as P1, but every bar starts on one line: projected |X| or |Y| = 105.3 cm. That is the outer edge of the 5 hole-side bars (5 × 21 cm), so the hole is a 211 × 211 cm square.
- In projection each arm is a rectangle of about 145 × 315 cm (Y from −104 to +211 cm for the right arm).
  - It does not reach the next arm's outer end, so a small pocket stays open at each outer corner (R ≈ 235–250 cm).
  - That pocket is part of the 2.9%.
- The square's side is set by the bar pitch: with 4 hole-side bars it would cut into R < 100.
- No 3D shift was needed: the bars clear each other by 0.501 cm.
- Result:
  - 0 cuts; 60 half-sectors (32 / 28 per side); 5760 blocks;
  - outside the square: **2.9% empty**, mostly cracks (P1: 7.9%);
  - the part of the annulus inside the square (R 100–149 at the corners) is 7.8% of its area, and 91% of that is empty by design;
  - total 9.9% empty.
- The outer edge is square-ish (overhangs R = 250 at the 45° corners), like S1.
- Each arm needs 10 bars of one side and 5 of the other. As in P1, 2 bars per arm take the other side, with the azimuthal tilt against the track.

## 6. Known issue, deferred: magnet endcap iron at R = 270 cm

- In this frame (`magnet_moved` v4) the endcap cylinder's inner radius is 270 cm for z = 209–530 cm. The old PVDIS EC stops at R = 265.
- All three layouts cross the iron: they reach a physical R of 336–340 cm at the overhanging corners.
- A first test of P1 with the limit (`--rphys 268`): it then needed 28 cuts and left 13.3% empty.
- Set aside for now as you asked. When it comes back, the real outer boundary is the iron, not R = 250.

## 7. Open questions (numbered for answers)

1. S1 or P2 (or both) as the PVDIS candidate(s) to carry forward? P1 is kept as a reference. It has the round hole but more empty area outside a 211 cm square than P2 (7.9% against 2.9%).
2. P2's square hole is 211 × 211 cm, set by the bar pitch. Acceptable, or should the hole-side bars be arranged differently to bring it to 200 × 200 cm?
3. In P1/P2, 2 bars per arm have the azimuthal tilt against the track (stock of 32 per side). Acceptable?
4. The iron at R = 270 cm (section 6): when should it come back in, and with how much clearance?

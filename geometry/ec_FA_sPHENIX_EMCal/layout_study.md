# Phase 2: does the layout idea work? (Gate 1)

SIDIS forward-angle EC built from sPHENIX EMCal blocks.
- **Target:** centre at z = −350 cm.
- **Front:** the 7.5 cm readout space (SiPM boards, cables) starts at the old EC front, z = 439.2 cm. The light-guide tips are at 444.1 cm (decision 10).
- **Coverage:** annulus R 95–220 cm, needed only roughly.

Block facts: `module_spec.md`. Numbers: `layout/summary_*_S1.md` (made by `layout_study.py`). Figures: `layout/figs/` (made by `layout_figs.py`). Earlier layouts that cut a lot are kept as a record in `layout_cutting.md`.

> **Short answer.** Layout **S1** follows the slide (p9) and cuts very little: 8 cuts. It leaves 14 % of the annulus without absorber. Layout **S2** keeps the same principle and brings that down to 5.3 %, with 16 cuts and 44 of the 64 half-sectors.
>
> **S1** (section 2):
> - rows across the beam hole: uncut half-sectors "123456";
> - rows above and below: uncut full sectors "654321|123456";
> - the outermost rows cut, as on the slide.
>
> **S2** (section 3) adds three changes:
> - corner extensions made from cut-off leftovers (decision 9);
> - one bar centred on Y = 0;
> - split bars start at the hole circle.
>
> **What it costs, in both,** is on the tilted pieces at the outer end of each bar:
> - tracks meet the fibers at up to 36°;
> - depth drops to about 15 X0, instead of about 20 X0 on the central pieces.
>
> **SiPM orientation:** the SiPM end faces the target (native sPHENIX). Turned around (slide p7), full sectors tilt the wrong way for SoLID tracks: up to 56°.
>
> **Already settled** (`PLAN.md`):
> - the EMCal sits 5 cm downstream so its readout space clears the FA MRPC (section 4);
> - the gap between bars is 5 mm;
> - S1 vs S2 and the Phase 3 volume structure are still open.

---

## 1. The unit: a sector and its pieces

![unit](layout/figs/unit_half_sector.png)

- One sPHENIX half-sector is 24 blocks long (about 150 cm) and 4 blocks wide.
- The slides cut it every 4 blocks into **pieces 1–6**. Blocks stay glued to their sawtooth support and light guides (LG); nothing else is cut.
- The block tilt grows along the sector, 0° at piece 1 to 46° at piece 6, because the sPHENIX blocks point at a vertex about 1 m away.
- The SoLID target is about 8 m away, so the tilt fits SoLID only for pieces 1–2.
- **Orientation A** (your preference) is the native sPHENIX orientation: the grey LG / SiPM end faces the target.
- In SoLID the sector's long direction becomes a horizontal bar (X) and the sPHENIX radius becomes the beam direction (z).

**Check of my rebuild.** I rebuilt the sector from the sPHENIX production geometry file and C++ code and checked it against sPHENIX itself:
- no overlaps between blocks;
- 0.38 mm gaps between neighbours (= 2 × their assembly spacing);
- median depth 19.7 X0 seen from their IP (TDR: 20.1 X0). See `layout/validate.md`.

The piece lengths also reproduce the slide's numbers: 46/52/56/118/150 cm on the slide vs 44/51/56/119/149 cm here.

---

---

## 2. Layout S1: the slide's pattern

The slide (p9, drawn for PVDIS) for comparison:

![slide p9](layout/figs/slide_p9_pvdis.png)

S1 builds the same pattern for SIDIS FA. Units are **uncut runs** of a sector, placed rigidly with native block spacing, so a run has no cracks along it.
- **Rows crossing the hole:** one half-sector "123456" on each side, piece 1 at the hole edge.
- **Rows outside the hole:** a native full sector "654321|123456", centred.
- **Outermost rows:** shortened by cutting, "54321|12345" then "321|123", as on the slide.
- **Stacking:** flat (the slide's side-view option 1).
- **Envelope:** runs may stick out past R 220 by up to 30 cm. Following your note, the radius only has to be roughly right.

![S1 front](layout/figs/S1_A_tol30_front.png)

- **Left:** the blocks seen from the target, labelled with each bar's run.
- **Right:** depth along straight tracks.
- **Uncovered areas:**
  - the corners beside the full-sector bars, |X| ≈ 150–200 cm at |Y| ≈ 110–190 cm;
  - thin cracks between bars;
  - small slivers at the hole edge, because the bars start on the hole circle at their inner edge, as drawn on the slide.

![S1 top](layout/figs/S1_A_tol6_top.png)

A full-sector bar seen from above: the native sawtooth, with the light guides (grey) toward the target.

| S1 variant | Half-sectors (of 64) | Cuts | Blocks | No absorber | < 10 X0 | Angle median (10–90 %), max |
|---|---|---|---|---|---|---|
| **overhang ≤ 30 cm (baseline)** | 40 | **8** | 3584 | 14.2 % | 20.7 % | 16.3° (4.2–30.5), 36° |
| strict, runs end within R 220 + 6 cm | 40 | 28 | 3136 | 22.5 % | 29.3 % | 13.8° (3.9–29.0), 36° |
| strict, SiPM downstream (B) | 40 | 28 | 3072 | 20.8 % | 29.8 % | 17.3° (5.0–40.8), **56°** |

S1 baseline per piece type (same physics as before: the tilted outer pieces are shallower):

| piece type | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| angle median (deg) | 5.6 | 7.2 | 13.9 | 20.8 | 27.4 | 30.9 |
| depth median (X0) | 20.1 | 19.1 | 16.8 | 15.7 | 15.4 | 15.0 |
| tracks < 15 X0 | 12 % | 11 % | 13 % | 19 % | 35 % | 50 % |

**Cracks and physics cost.**

![S1 side](layout/figs/S1_A_tol6_side.png)

**Cracks between bars.**
- Each bar is a wedge, because sPHENIX fanned the 4 φ blocks toward its IP.
- Stacked flat, neighbouring bars leave thin V-shaped cracks.
- With 5 mm between bars, about 3 % of tracks cross such a crack without hitting absorber (see the red lines in section 3).
- Along a bar there are no cracks, because the runs are uncut.

**Angle.** It need not hurt energy resolution: in the sPHENIX beam test, V1 blocks at 45° gave 12.1 %/√E against 12.7 %/√E at 10° (TDR Fig. 3.16).

**Depth.** The 15 X0 on piece types 5–6 is the real question (shower leakage at high energy). That, and position resolution and e/π at large angle, are for Phase 3 with electrons in GEMC.

**Why the SiPM should face the target here.**

![S1 B top](layout/figs/S1_B_tol6_top.png)

- Turning a full sector so its light guides point downstream makes its tilted blocks lean against the tracks. Compare the red track lines with the end pieces.
- In a half-sector bar the other half can be chosen to fix the direction; in a full-sector bar it cannot.
- Result: angles up to 56° and more shallow tracks.

**Filling the corners:** see S2 in section 3.

---

## 3. S2: improving coverage with the same principle (recommended)

S2 keeps the same principle as S1: uncut runs, few cuts, flat bars, SiPM facing the target. It fixes what S1 leaves empty:

![empty S1 vs S2](layout/figs/empty_S1_vs_S2.png)

Each red dot is a track that crosses no absorber (200,000 random straight tracks from the target).

S1 loses coverage in three places:
1. **Corners beside the full-sector bars.** A full sector reaches only ±149 cm, but the annulus needs about ±200 cm there.
2. **Above and below the hole.** The slide stacks two bars meeting at Y = 0. The last bar crossing the hole then starts its runs at X ≈ ±38 cm and leaves a strip empty.
3. **Thin cracks between bars.**

Steps, each one switchable in `layout_study.py` (layout name `S2` + letters):

| Step | No absorber (annulus) | Interior R 105–210 | Cuts | Half-sectors (of 64) | Blocks |
|---|---|---|---|---|---|
| S1 (slide pattern) | 14.2 % | 7.2 % | 8 | 40 | 3584 |
| + **x**: extend short bars with a run "1", "12" or "123" from a fresh half-sector, piece 1 next to the bar end | 9.3 % | 3.9 % | 20 | 52 | 3840 |
| + **c, h**: centre one bar on Y = 0, so the bar edges fall at about the hole radius; a bar reaching past the hole top becomes a full-sector bar | 6.0 % | 3.1 % | 24 | 58 | 4160 |
| + **e**: split bars start on the hole circle at their outer edge | 5.5 % | 3.1 % | 24 | 58 | 4160 |
| + **r**: extensions taken from cut-off leftovers first (decision 9) = **S2** | **5.3 %** | 3.2 % | **16** | **44** | 4096 |
| (+ f: fan each bar a few degrees about X, slide side-view option 2) | 5.0 % | 2.7 % | 24 | 58 | 4160 |

![S2 front](layout/figs/S2chexr_A_tol30_front.png)

S2 = `S2chexr`:
- **Middle band:** uncut "123456" half-sectors from the hole edge.
- **Above and below the hole:** full sectors "654321|123456".
- **Ends of those bars:** extension runs, mostly leftovers cut off the outermost bars ("56", "4"); two are fresh.
  - 14 of the 16 extensions come from leftovers. Only two "3456" leftovers stay unused (128 blocks).
  - Leftovers start at a tilted piece, so these corners see larger angles than fresh "1"/"12" runs would. The median incidence of the layout rises from 14.6° to 17.7°.
  - The leftovers are handed out greedily, upper half first, so the two halves differ slightly.
- **Outermost bars:** cut to "4321|1234" and "321|123".

![S2 top](layout/figs/S2chexr_A_tol30_top.png)

Top view of a bar:
- leftover runs at the ends;
- light guides at z = 444 cm;
- the readout space (hatched) between the old EC front and the light guides;
- the FA MRPC (orange) upstream, now clear.

**What remains empty** (5.3 %):
- the cracks between bars (5 mm gap);
- the native ~6 mm seam at X = 0, where sPHENIX's two half-sectors meet;
- small slivers at the outer edge.

**Costs compared with S1:**
- 16 cuts instead of 8;
- 44 half-sectors instead of 40;
- 4096 blocks (67 % of sPHENIX).

**Not worth it:** fanning the bars (f). It gains 0.5 %, adds a tilted support per bar, and raises the minimum angle to about 6°.

**Unchanged** (this is the physics question for Phase 3): angles up to 36° and depth about 15 X0 on piece types 5–6.

---

## 4. Readout space in front (orientation A): resolved

- **The conflict:** the FA MRPC (z 433.6–436.4 cm) is only 2.8 cm upstream of the old EC front. The TDR reserves 7.5 cm for light guides + SiPM boards + preamps + cables in front of the blocks.
- **Decision 10:** the whole EMCal is shifted 4.96 cm downstream.
  - The readout space starts at the old EC front (z = 439.2 cm).
  - The light-guide tips are at 444.1 cm.
  - The blocks occupy 444.1–461.2 cm, well inside the old EC's 489.7 cm.
- All numbers and figures above include this shift.

---

## 5. Limits of this study

- Straight lines from the target centre: no magnetic field, no 40 cm target length, no showers.
- Readout and support material are not counted.
- The gap between bars is 5 mm (decision 11), not yet a mechanical number.
- Tools: host Python (numpy, matplotlib), like the prototype's scripts.

---

## 6. Open questions

1. **Layout:** S2 (16 cuts, 5.3 % empty) or S1 (8 cuts, 14.2 % empty) as the Phase 3 baseline?
2. **Phase 3 structure:** place the blocks directly, one original per η shape (24) and every block a `CopyOf`, using the run transforms in `layout/S2chexr_A_tol30_pieces.csv` (or the S1 one)? Add a thin placeholder for the SiPM/board layer in the readout space?

The open physics question (are 15 X0 on the outer pieces and angles up to 36° acceptable?) is best answered in Phase 3 with electrons in GEMC.

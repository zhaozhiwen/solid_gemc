# Record: earlier layouts that cut a lot (L1–L4)

These were my first layouts, before the "cut as little as possible" rule from the slides was applied. They are superseded
by **S1** in `layout_study.md` and kept for reference only.

How they were built:
- every half-sector is treated as 6 independent cut pieces;
- the pieces are placed greedily, piece by piece, from the hole edge outward;
- each piece is pushed against its neighbour with a convex-solid clearance test (`layout_study.py` layouts L1–L4).

How much they cut:
- **L1:** all 64 half-sectors are touched, with about 30 cuts and about 20 runs of pieces 1–5 left over.
- **L2–L4:** every half-sector is cut into all 6 pieces, about 250 cuts.

The numbers here are from before the 5 cm readout shift (decision 10): the light-guide tips are at z = 439.2 cm, not 444.1.

Unit, coordinates and validation: `layout_study.md` section 1. Numbers: `layout/summary_*_L*.md`.

---

## 1. L1: native tilt, flat bars, SiPM facing the target

![L1 front](layout/figs/L1_A_cover_front.png)

- **Left:** the blocks as the target sees them, coloured by piece type.
- **Pieces through the centre:** each bar through the centre carries pieces 1→6 outward on each side, like the slide's "654321|123456" bars.
- **Pieces at the hole:** bars that cross the beam hole start with piece 1 at the hole edge.
- **Beyond R ≈ 150 cm:** one half-sector is 149 cm long, so the bars continue with extra type-6 pieces.
- **Cuts in practice:** 36 half-sectors used whole, 8 cut once, and 28 extra type-6 pieces. Cutting those 28 touches all 64 half-sectors with about 30 cuts, and about 20 runs of pieces 1–5 are left over. That goes against "cut as little as possible".
- **Right:** absorber depth along straight tracks from the target, right half.
  - Uniform, about 20 X0, near the vertical axis (pieces 1–2).
  - Falls to about 15 X0 at the outer ends (pieces 5–6), because the tilted blocks lie at an angle and a track crosses less absorber.
  - Thin dark horizontal lines are the cracks between bars.

![L1 top](layout/figs/L1_A_cover_top.png)

Top view of one bar:
- Consecutive pieces sit together as in sPHENIX: the sawtooth.
- Tracks (red) are nearly vertical, while blocks at the ends lean up to 46°.
- The whole stack fits in z 439.2–456.2 cm, against the old EC's 439.2–489.7.

![L1 side](layout/figs/L1_A_cover_side.png)

Side view across bars:
- Each bar is a wedge, because sPHENIX fanned the 4 φ blocks toward its IP.
- Stacking wedges flat leaves V-shaped cracks between bars.
- A track that enters a crack near the narrow end can pass through without hitting absorber. Those tracks are the dark lines in the depth map.

### L1 cost 1: angle and depth on the tilted pieces

![per type](layout/figs/per_type.png)

| L1, per piece type | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| track–fiber angle, median (deg) | 5.4 | 7.8 | 14.7 | 21.9 | 27.8 | 31.5 |
| depth along track, median (X0) | 20.1 | 19.1 | 16.6 | 15.7 | 15.2 | 14.6 |
| tracks seeing < 15 X0 | 14 % | 17 % | 23 % | 30 % | 44 % | 55 % |

- **Energy resolution.** The angle alone need not hurt it: in the sPHENIX beam test, V1 blocks at 45° gave 12.1 %/√E against 12.7 %/√E at 10° (TDR Fig. 3.16).
- **Depth.** The 14–15 X0 on types 5–6 is the real concern: shower leakage for high-energy electrons. Types 5–6 are 104 of the 276 pieces.
- **Not known yet:** position resolution and e/π at large angle. Phase 3 GEMC with electrons answers both.

### L1 cost 2: cracks between bars

![zoom](layout/figs/zoom_cracks.png)

Zoom of 60 × 60 cm at 1 mm pixels.
- **L1** (two left panels): cracks only between bars (horizontal lines).
  - Along a bar there are none, because consecutive pieces of a half-sector sit together as in sPHENIX.
  - Their width scales with the clearance between bars: 3.0 % of tracks see no absorber at 5 mm clearance, 1.1 % at 1 mm.
- **L2 and L3** (re-aimed, right panels): cracks in both directions.
- The very thin lines inside pieces are the native 0.4 mm gaps between sPHENIX blocks. sPHENIX tilted its sectors by 9° so that tracks never run along those gaps. In SoLID some tracks do, but the lines are sub-mm.

---

## 2. L2–L4 and orientation B

### L2: every piece re-aimed at the target

![L2 front](layout/figs/L2_A_cover_front.png)

![L2 top](layout/figs/L2_A_cover_top.png)

- **Gains:** each piece is turned so its blocks point at the target (3° off, to avoid fiber channeling). Angles fall to 2–8°, and depth is about 19–20 X0 for all types.
- **Costs:**
  - re-aimed pieces no longer fit their neighbours, so cracks open in both directions: 7.3 % of tracks see no absorber at 5 mm clearance, 4.3 % at 1 mm;
  - every piece needs its own tilted support;
  - the stack is 33 cm deep instead of 17.

### L3: re-aimed, with rows alternating SiPM upstream and downstream

![L3 side](layout/figs/L3_A_cover_side.png)

- Wedges pointing opposite ways nest, so the cracks between rows shrink: 4.8 % no absorber at 5 mm clearance, 2.6 % at 1 mm.
- The price is that **half the SiPMs face away from the target**, against your preference, plus everything L2 costs.
- A checkerboard version (L4) was worse: 8.7 %.

### L1 with the SiPM downstream (orientation B, slide p7)

![L1 B top](layout/figs/L1_B_cover_top.png)

- Same angles as L1-A.
- More shallow tracks: 20 % below 10 X0, against 12 % for A.
- The Al sawtooth and strong-back sit in front; the TDR does not give their thickness.
- B gains nothing geometrically.

---

## 3. Envelope of L1

![L1 inside](layout/figs/L1_A_inside_front.png)

- **"Cover"** (the plots above):
  - pieces are added until R 220 cm is fully covered;
  - corners reach R ≈ 250 cm;
  - 620 of 4416 blocks have their centre beyond R 220;
  - the old EC overshot by only about 6 cm.
- **"Inside"** (this plot):
  - a piece is placed only if its centre is inside R 220;
  - 3712 blocks;
  - the outer edge is partly bare: 7.5 % of the annulus sees no absorber, against 3.9 % in the interior.
- **Neighbours:** nothing in the lite gcard is in the way outward. The solenoid ends at z = 267 cm, and the beam pipe is at R ≈ 20 cm.

---

## 4. Numbers

200,000 random straight tracks from the target centre over the annulus; 5 mm clearance unless noted.

| Layout | SiPM facing target | Blocks (of 6144) | z used (cm) | No absorber | < 10 X0 | Median depth | Angle median (10–90 %), max |
|---|---|---|---|---|---|---|---|
| L1 native, flat (record) | all | 4416 (72 %) | 439–456 | 3.0 % | 12.0 % | 15.7 X0 | 19.3° (4.7–32.4), 36° |
| L1, 1 mm clearance | all | 4480 | 439–456 | 1.1 % | 8.0 % | 15.8 X0 | 19.6° (4.7–32.6), 36° |
| L1, inside R 220 | all | 3712 | 439–456 | 7.5 % (edge) | 16.3 % | 15.7 X0 | 17.3° (4.2–32.2), 36° |
| L1, SiPM downstream (B) | none | 4288 | 439–456 | 3.8 % | 20.0 % | 15.7 X0 | 19.2° (4.7–32.3), 37° |
| L2 re-aimed | all | 4704 | 439–472 | 7.3 % | 15.4 % | 18.8 X0 | 4.2° (2.0–6.4), 8° |
| L2, 1 mm clearance | all | 4928 | 439–471 | 4.3 % | 12.2 % | 18.9 X0 | 4.2° (2.0–6.4), 8° |
| L3 re-aimed, alternating rows | half | 4864 | 439–472 | 4.8 % | 14.0 % | 18.8 X0 | 4.6° (2.2–6.9), 9° |
| L3, 1 mm clearance | half | 5088 | 439–472 | 2.6 % | 10.4 % | 18.9 X0 | 4.6° (2.2–7.1), 9° |
| L4 checkerboard | half | 4608 | 439–472 | 8.7 % | 15.7 % | 18.8 X0 | 4.6° (2.2–7.1), 9° |

**Stock:**
- L1 "cover" uses **all 64 type-6 pieces** and 72 % of all sPHENIX blocks.
- At 1 mm clearance it would need 68 type-6 pieces.

**Limits:** as in `layout_study.md`.

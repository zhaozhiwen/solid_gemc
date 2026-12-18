# log: ec_FA_sPHENIX_EMCal

Newest first. Insert each entry directly below this paragraph.

## 2026-12-18 — Gate 1 decisions applied: leftover reuse, readout shift

User decisions:
- 2 yes: extensions reuse leftovers;
- 3 yes: shift the EMCal so the readout space starts at the old EC front;
- 4: 5 mm gap;
- 1 (S1 vs S2) and 5 (Phase 3 structure): TBD;
- no need for the S2 1 mm option.
Decisions are recorded as 8-12 in `PLAN.md`.

- `layout_study.py`:
  - READOUT = 7.5 - 2.54 cm shift for orientation A (LG tips at 444.14 cm);
  - S2 flag r: a pool of leftover runs, seeded by a pre-pass with the bar-cut leftovers; an extension prefers
    leftovers, and a fresh half-sector costs a cut.
- Rerun of all S layouts with the shift:
  - S1: 14.2 % empty, 8 cuts;
  - S2 = S2chexr: 5.3 % empty, 16 cuts, 44 half-sectors, 4096 blocks; median angle 17.7 deg (leftovers in the corners).
- Stopped the pending 1 mm run at the user's request.
- Lesson: a pure z shift needs only a re-trace of the saved layouts, not a re-pack.
- `layout_study.md` updated: S2 = S2chexr, conflict marked resolved, open questions reduced to layout choice and
  Phase 3 structure.

## 2026-12-18 — S2: better coverage with the same principle

User: keep `layout_study.md` clean, with the cutting-heavy layouts moved to `layout_cutting.md`; improve the default
layout's coverage with the same principle.

- `layout_study.py` S2 flags (on top of S1):
  - c: a bar centred on Y = 0;
  - h: only bars fully in the hole band are split;
  - e: split bars start on the hole circle at their outer edge;
  - x: extension runs 1..k at short bar ends;
  - f: fan the bars about X.
- Fixed two flag-logic bugs on the way: e cut the partial hole row short; f chose the fan direction per row, so it
  had to be made the same for every bar.
- Empty fraction of the annulus:
  - S1: 13.5 % (8 cuts);
  - +x: 8.8 %;
  - +c,h: 5.7 %;
  - +e: 4.9 % (24 cuts, 58 half-sectors, 4160 blocks);
  - +f: 4.6 % (not worth it);
  - S2chex at 1 mm clearance: 2.0 %.
- Remaining: the cracks between bars (clearance), the native X = 0 seam, outer slivers.
- Figures: `layout/figs/S2chex_*`, `empty_S1_vs_S2.png`. `layout_study.md` recommends S2.

## 2026-12-17 — slide-style layout S1 (cut as little as possible)

User: the layout idea says cut as little as possible. Build a layout close to the PDF, keep the previous layouts as a
record, the radius envelope only roughly. The split PDF was deleted (user approved).

- L1 (greedy, piece by piece) touches all 64 half-sectors with about 30 cuts, and L2/L3 about 250. That was not the slide's intent.
- New `S1` in `layout_study.py` follows slide p9 with rigid uncut runs at native spacing:
  - "123456" half-sectors from the hole edge;
  - "654321|123456" full sectors;
  - the outermost rows cut, as the slide's blue and red bars.
- Baseline (overhang <= 30 cm): 40 half-sectors, 8 cuts, 3584 blocks; 13.5 % of the annulus empty (corners beside the
  full-sector rows), angle up to 36 deg, ~15 X0 on pieces 5-6.
- Orientation B with full sectors tilts against the tracks (up to 56 deg), so A is preferred.
- Figures: `layout/figs/S1_*`, `slide_p9_pvdis.png`. `layout_study.md` now has S1 only; L1-L4 moved to `layout_cutting.md` (record).

## 2026-12-17 — Phases 0-2 done; at Gate 1

- Phase 0: `readme.md`, `PLAN.md`, `log.md`, `.gitignore` (`sphenix_ref/` not committed).
- Phase 1: `sphenix_emcal_geom.py` ports the sPHENIX sector assembly (2023 XML + PHG4FullProjTiltedSpacalDetector),
  giving `module/sphenix_sector_blocks.csv`. Facts are in `module_spec.md`.
  - The LG is on the narrow face, which faces the IP, so the user-preferred orientation A is native.
  - Homogenized block: 10.11 g/cm3, X0 0.698 cm.
  - The cut pieces reproduce the slide lengths.
  - TDR EMCal chapter: route 3, `sphenix_ref/tdr_emcal.md` (subagent), checked against pdftotext; Fig. 3.16 (45 deg result) checked on the page image.
- Validation of the port: 514 neighbour block pairs are separated by >= 0.038 cm with no overlaps; median 19.7 X0 from
  the sPHENIX IP (TDR 20.1).
- Phase 2: `layout_study.py` packs the pieces with a convex-solid clearance test and traces 200k random straight rays from
  the target. `layout_figs.py` makes the figures. The illustrated discussion is `layout_study.md`.
  - Recommended L1-A: native tilt, flat bars, SiPM facing the target.
    - 4416 blocks, z 439-456, no absorber 3.0 % (1.1 % at 1 mm clearance).
    - Angle up to 36 deg; depth ~15 X0 on piece types 5-6.
  - L2 (re-aimed): angle 2-8 deg, but more cracks (7.3 %) and 33 cm depth.
  - Conflict: the readout space (7.5 cm) upstream would overlap the FA MRPC (ends z 436.4).
- Fixes on the way:
  - a wrong argument order in the re-aim call;
  - the regular ray grid aliased with straight cracks, so it was replaced by random rays;
  - unsorted random rays made the tracer 10x slow, so the rays are now sorted spatially.
  Only numbers from the final code are in `layout_study.md`; superseded summaries were moved out of `layout/`.
- Deleted the redundant 247 MB `sphenix_ref/tdr_emcal_p69-88.pdf` (from my pdfseparate/pdfunite), user approved.

## 2026-12-17 — start; plan recorded

User request: build `geometry/ec_FA_sPHENIX_EMCal` with sPHENIX EMCal modules replacing the SoLID forward-angle EC
(`ec_segmented_separated`) at the same z with similar size; first find the final module size/shape and internals, check the
HELIA layout idea, build empty modules, discuss, then add module internals.

Decisions (answers to plan questions): SIDIS FA first; upstream-most surface at the old EC front surface (439.182 cm);
preshower/shield dropped; homogenized block material in Phase 3; own layout with slides as inspiration; TDR EMCal chapter
only; SiPM end facing the target preferred, the other way kept as an alternative and made explicit.

Found: production geometry = calibrations `CEMC/Geometry_2023ProjTilted/cemc_geoparams-...-1673617702.xml` (loaded by
`macros/common/G4_CEmc_Spacal.C`). Block 92x58/2 = 2668 fibers, front 4.57 x 5.05 cm, length 13.0-14.7 cm, polar tilt 0 -> 45.8 deg
along the half-sector, LG 2.54 cm.

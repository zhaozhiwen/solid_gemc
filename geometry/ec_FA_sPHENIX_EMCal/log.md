# log: ec_FA_sPHENIX_EMCal

Newest first. Insert each entry directly below this paragraph.

## 2026-12-18 — depth plots show the whole covered area; layout_pvdis.md reviewed

- `layout_figs.py`:
  - the depth panel of the front figures is no longer masked to R 100-250; it spans the projected extent of all blocks
    (red circles mark the nominal annulus);
  - run labels on runs turned 90 deg are drawn vertically.
  - SIDIS and PVDIS figures regenerated.
- `layout_pvdis.md`, after an advisor review for mistakes and clarity:
  - piece-6 depth 35-40 % (the old 35-43 % included the removed layouts);
  - P2's open corners add about 7 % (9.9 % in total);
  - P2 arm about 145 x 315 cm, not 145 x 350 (measured), with a small pocket at each outer corner;
  - P1: the two upper bars nearest Y = 0 sit on the hole circle;
  - S1 corner columns: piece 1 next to the hole rows;
  - all three layouts reach a physical R of 336-340 cm;
  - S1 bars are whole sectors too;
  - "radial" replaced by "run outward" (bars of one arm are parallel);
  - flipped-bar cost measured: +3-7 deg median, not "about 10";
  - square written as 211 x 211 cm;
  - added a terms list and column definitions;
  - readout space spelled out (2.54 cm LG + 4.96 cm boards);
  - P1's role stated in question 1.

## 2026-12-18 — layout_pvdis.md: S2r dropped from the comparison, pattern figure, summary merged

User request:
- S2r row and its S2-only notes removed from the table;
- the empty-area map replaced by `layout/pvdis/figs/patterns_S1_P1_P2.png` (block patterns, from `layout_figs.py`
  `fig_patterns`; `fig_front` now shares its `draw_blocks`);
- the "Short answer" rewritten into the top of section 1.

The S2 outputs stay in `layout/pvdis/` (not shown in the md).

## 2026-12-18 — layout_pvdis.md: comparison moved to the top

User request. The comparison is now section 1, right after the short answer; sections 2-5 renumbered
(the iron limit stays section 6).

## 2026-12-18 — L1-L4 removed; files renamed to match content

User: yes to deleting the L1-L4 material and to the rename proposal.

- Deleted: L1-L4 piece tables, summaries (including `summary_B_cover_gap0.5_L1.md`), quick-looks and figures (`L*`,
  `per_type.png`, `zoom_cracks.png`).
  - `layout_study.py`: removed the L1-L4 builder, `aim_rotation`, `x_segment`, `DELTA` and `--envelope`; the default
    layout is S1.
  - `layout_figs.py`: removed `fig_per_type`, `fig_zoom` and the L main; `layout_figs.py` [SIDIS|PVDIS], default SIDIS.
- Renamed:
  - `layout_study.md` -> `layout_sidis.md`;
  - SIDIS outputs `layout/{S*,summary_*}` -> `layout/sidis/`, and `layout/figs/` -> `layout/sidis/figs/`;
  - `layout/figs/unit_half_sector.png` -> `module/figs/`;
  - `layout/figs/slide_p9_pvdis.png` -> `layout/`;
  - `layout/validate.md` and `.png` -> `module/validate_native_sector.md` and `.png` (`validate` now writes that name).
- Updated: links and paths in the md files, the readme commands and structure, and `.gitignore` (`layout/*/*_front.png`,
  `layout/*/*_views.png`).
- Checks:
  - every md image link and backticked path resolves;
  - `validate` rerun into `module/` gives an identical md;
  - `layout_figs.py` (SIDIS) and `layout_figs.py PVDIS` rerun: git sees the moved SIDIS figures as 100 % identical renames.
- Older log entries keep the old names.

## 2026-12-18 — layout_cutting.md removed

User: `layout_cutting.md` is not needed any more. Deleted. References removed from `layout_study.md` and `readme.md`;
`PLAN.md` notes it. The L1-L4 tables, figures and code paths are still in place (pending the user's call).

## 2026-12-18 — PVDIS: old S1 and S1v removed, S1nv renamed S1

User request: remove S1v and the old PVDIS S1, keep S1nv only, renamed S1.

- `layout_study.py`: `S1` under `--setup PVDIS` now builds with flags `nv` (whole runs + corner columns). The SIDIS S1
  is unchanged (pieces identical on rerun).
- `layout/pvdis/`:
  - deleted the old S1, S1v and S1nv outputs and figures, and the empty-map figures that showed them;
  - reran S1 (same numbers as S1nv: 0 cuts, 64 half-sectors, 6.0 % empty) and S2x/S2chex/S2chexr (summary now without S1).
- `layout_pvdis.md`: one S1 section; comparison table and empty map are S1 / P1 / P2.

## 2026-12-18 — PVDIS: S1 corners filled without cuts (S1nv), square-hole pinwheel (P2)

Request:
- fill the S1 corners with leftover sectors turned 90° about z;
- design a P1-like layout with a square inner hole (easier support);
- then: no cuts at all; the outer edge need not be round.

- `layout_study.py`:
  - S1 flags `v` (corner columns: runs turned 90° about z, set down onto the hole rows) and `n` (no cuts: whole runs only; corners get an equal share of the spare half-sectors);
  - `S1<flags>` now accepted;
  - P2 = pinwheel with every bar starting on a square.
- Results (`layout_pvdis.md`):

  | Layout | Cuts | Half-sectors | Empty |
  |---|---|---|---|
  | S1v | 12 | 52 | 8.9% (record) |
  | S1nv | 0 | 64 (all) | 6.0% |
  | P2 | 0 | 60 | 9.9% (2.9% outside the square, which is 2 × 105 cm) |

- First S1nv run filled corners greedily (5, 5, 4, 2 columns); fixed with an equal share per corner (4 each).

## 2026-12-18 — PVDIS FA layout: S1 rethought as a pinwheel (P1)

Request: design the PVDIS FAEC layout (rough outer R 250 cm, inner R 100 cm); rethink S1 with minimum cuts and
plenty of modules. Later: ignore the 270 cm iron limit for now and show the results.

- `layout_study.py`:
  - `--setup PVDIS` (target z 10, old EC front 332.182, R 100-250, old shower back 382.698);
  - new layout P1: a pinwheel of uncut half-sectors (`build_pinwheel`), variants `P1n<k>` and `P1r`;
  - `--rphys R` (off by default): hard limit on the physical radius;
  - the report now gives the maximum physical radius.
- `layout_figs.py PVDIS`: figures are setup-aware, and the SIDIS ones are unchanged.
- Results (`layout_pvdis.md`):

  | Layout | Cuts | Half-sectors | Empty |
  |---|---|---|---|
  | S1 | 8 | 48 | 20.3% |
  | S2r | 26 | 56 | 7.8% (and 144 blocks inside R < 100) |
  | P1 | 0 | 60 | 8.6% |

  - S2x and S2chex exceed the 64-half-sector stock on PVDIS.
- Found: the magnet endcap iron is at R = 270 cm (`magnet_moved` v4). All layouts cross it, P1 up to R 339.
  - With `--rphys 268`, P1 needs 28 cuts and leaves 13.3% empty.
  - Set aside at the user's request. The iron outputs were moved to the scratchpad, not kept.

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

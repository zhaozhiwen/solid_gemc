# ec_FA_sPHENIX_EMCal

SoLID forward-angle EC made of reused sPHENIX barrel EMCal (W/SciFi SPACAL) blocks, replacing the
forward-angle EC of `../ec_segmented_separated`. Work in progress: see `PLAN.md` (plan, decisions)
and `log.md` (history, newest first).

## Structure

| Path | What goes there |
|---|---|
| `readme.md` | this file: structure, naming, how to regenerate |
| `PLAN.md` | plan, decisions, gates; update when a decision changes |
| `log.md` | dated work log, newest entry first |
| `module_spec.md` | sPHENIX block / light guide / sector facts with sources (Phase 1) |
| `layout_sidis.md` | SIDIS FA layout study: slide-style S1 and the improved S2, with pictures (Gate 1) |
| `layout_pvdis.md` | PVDIS FA layout study (S1 with no cuts, P1/P2 pinwheels); data in `layout/pvdis/` |
| `module/` | Phase 1 derived tables (`sphenix_sector_pair_blocks.csv`, by `sphenix_emcal_geom.py`), the port check `validate_native_sector_pair.*`, `figs/unit_sector.png` and `figs/unit_sector_pair.png` (by `layout_study.py validate`, `layout_figs.py PVDIS`), and `figs/slide_p6_sector_box.png` (slide 6 of the HELIA slides) |
| `HELIA_ECal_options_latest.pdf` | layout idea (X. Zheng, 2026-12-16), input |
| `*.py` | host-Python tools (XML conversion, layout study); scripts only, outputs go elsewhere |
| `layout/sidis/`, `layout/pvdis/` | layout tables (`<layout>_<orient>_<env>_pieces.csv`), summaries (`summary_*.md`) and `figs/`, one folder per setup, regenerable by `layout_study.py` / `layout_figs.py` |
| `layout/slide_p9_pvdis.png` | slide p9 layout idea (input picture, both studies) |
| `sphenix_ref/` | downloaded sPHENIX inputs (XML, C++ source, TDR) at pinned commits; gitignored, not redistributed |
| `config.dat`, `solid_*.pl`, `*__parameters_*.txt`, `*__geometry_*.txt` ... | GEMC detector (Phase 3+), same style as `../ec_segmented_separated` |

Simulation runs go in `study/ec_fa_sphenix/` of the workspace, never here.

## Naming

- GEMC detector name: `solid_SIDIS_ec_FA_sPHENIX` (PVDIS variant: `solid_PVDIS_ec_FA_sPHENIX`), distinct from the
  upstream `solid_*_ec_forwardangle` names.
- sPHENIX terms kept as-is: block (= module, 4 towers), tower (= 1 light guide = 1 readout channel),
  sector (24 eta x 4 phi blocks), piece 1-6 (sector cut every 4 eta blocks, slide p6).

## Regenerate sPHENIX inputs

    C=2a978b36929a6410debcefc21245568dfd38451a   # calibrations commit (same as prototype/spacal_proto3)
    mkdir -p sphenix_ref
    curl -L -o sphenix_ref/cemc_geoparams-0-0-4294967295-1673617702.xml \
      https://raw.githubusercontent.com/sPHENIX-Collaboration/calibrations/$C/CEMC/Geometry_2023ProjTilted/cemc_geoparams-0-0-4294967295-1673617702.xml

    C2=4bd192fab44c7d30d96e54c2c8596c074fe67731  # coresoftware commit
    for f in PHG4FullProjTiltedSpacalDetector.cc PHG4FullProjTiltedSpacalDetector.h PHG4CylinderGeom_Spacalv3.cc \
             PHG4CylinderGeom_Spacalv3.h PHG4CylinderGeom_Spacalv1.cc PHG4CylinderGeom_Spacalv1.h; do
      curl -L -o sphenix_ref/$f https://raw.githubusercontent.com/sPHENIX-Collaboration/coresoftware/$C2/simulation/g4simulation/g4detectors/$f
    done
    curl -L -o sphenix_ref/sphenix_tdr_20190513.pdf https://indico.bnl.gov/event/7081/attachments/25527/38284/sphenix_tdr_20190513.pdf
    pdftotext -f 69 -l 88 -layout sphenix_ref/sphenix_tdr_20190513.pdf sphenix_ref/tdr_emcal_p69-88.txt   # EMCal chapter

## Regenerate derived files (host python3 with numpy, matplotlib)

    python3 -I sphenix_emcal_geom.py sphenix_ref/cemc_geoparams-0-0-4294967295-1673617702.xml module/
    python3 -I layout_study.py module/sphenix_sector_pair_blocks.csv module/ validate                 # port check
    python3 -I layout_study.py module/sphenix_sector_pair_blocks.csv layout/sidis S1                  # strict envelope (tol 6)
    python3 -I layout_study.py module/sphenix_sector_pair_blocks.csv layout/sidis S1 --orient B
    python3 -I layout_study.py module/sphenix_sector_pair_blocks.csv layout/sidis S1 S2x S2chx S2chex S2chexf S2chexr --tol 30   # S2 steps; S2chexr = S2
    python3 -I layout_figs.py                                                                    # SIDIS figures
    # PVDIS with the real sector box (current; decision 13); --box sim for the sensitivity runs
    python3 -I layout_study.py module/sphenix_sector_pair_blocks.csv layout/pvdis S1 --tol 30 --setup PVDIS --box real
    python3 -I layout_study.py module/sphenix_sector_pair_blocks.csv layout/pvdis P1 --setup PVDIS --box real   # one call per layout; same for P2
    # PVDIS records without the box: the same commands without --box (also S2x S2chex S2chexr --tol 30, P1n4);
    # their figures (layout/pvdis/figs/ without _boxreal) are frozen: layout_figs.py no longer makes them
    python3 -I layout_figs.py PVDIS                                                             # PVDIS figures + module/figs

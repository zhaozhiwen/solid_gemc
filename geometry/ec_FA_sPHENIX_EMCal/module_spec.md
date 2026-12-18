# sPHENIX EMCal block, light guide and sector: facts for reuse (Phase 1)

Sources, in order of authority for geometry:
1. **Production simulation geometry:** `sphenix_ref/cemc_geoparams-0-0-4294967295-1673617702.xml` (calibrations
   `CEMC/Geometry_2023ProjTilted`, commit 2a978b3). Loaded by `macros/common/G4_CEmc_Spacal.C` (macros commit in
   `sphenix_ref/macros_commit.txt`).
2. **Detector code:** `PHG4FullProjTiltedSpacalDetector.cc`, `PHG4CylinderGeom_Spacalv1/v3` (coresoftware 4bd192f),
   ported in `sphenix_emcal_geom.py`. Output: `module/sphenix_sector_blocks.csv` (one row per block of one sector, cm).
3. **TDR (2019) Chapter 3:** `sphenix_ref/tdr_emcal.md` (route 3, checked against `tdr_emcal_p69-88.txt`). This is a
   design document, used as a cross-check.
4. **HELIA slides:** `HELIA_ECal_options_latest.pdf`.

Regenerate: `python3 -I sphenix_emcal_geom.py sphenix_ref/cemc_geoparams-0-0-4294967295-1673617702.xml module/`

## Block (= module, 2 × 2 towers)

| Quantity | Value | Source / check |
|---|---|---|
| Blocks | 6144 = 32 φ-sectors × 192 (2 halves × 24 η × 4 φ) | XML; TDR 3.2.1 |
| Shape | G4Trap, tapered in both directions (2D projective) | XML |
| Narrow face (light-guide end) | 4.571 × 5.051 cm (azimuthal × polar), same for all 24 η positions | XML; TDR drawing: 47.8/46.1 × 50.5 mm |
| Wide face | 5.07–5.26 × 5.05–5.78 cm, depends on η | XML; TDR drawing (block 22): 53.0/51.1 × 54.4 mm |
| Length (absorber) | 12.98–14.71 cm, depends on η (14.04 at η ≈ 0) | XML; TDR Table 3.2: 144 mm; block 22 drawing: 141.5 mm |
| Skin | 0.05 cm | XML `ModuleSkinThickness` |
| Polar tilt (from radial) | 0 for η rows 1–3, then 1.5° → 46.5° at row 24 | XML `pRotationAngleX`; table in `sphenix_emcal_geom.py` output |
| Azimuthal tilt | blocks of a sector fanned by 2.81° each, at −13.2, −10.4, −7.6, −4.8°, mean −9° | XML `azimuthal_tilt`, code port |
| Fibers | 92 × 58 / 2 = **2668** per block, triangular lattice | XML `NFiberX/Y`; TDR 3.2.2 (2668); slides (2668) |
| Fiber | core polystyrene Ø 0.044 cm, PMMA cladding 0.0015 cm, outer r 0.0235 cm; BCF-12 | XML; TDR Table 3.1 |
| Fiber area fraction | ≈ 0.186 of the block cross-section | 2668 · π · 0.0235² / mean cross-section 24.8 cm² |
| Absorber | `Spacal_W_Epoxy`: 12.18 g/cm³, W 0.969, C 0.029, H 0.002 (mass) | PHG4Reco.cc (as in `prototype/spacal_proto3`) |
| Block material, homogenized (Phase 3) | **10.11 g/cm³**, W 0.9503, C 0.0463, H 0.0035 (mass) | 0.814 · absorber + 0.186 · fiber (polystyrene, 1.05 g/cm³) |
| X0, homogenized | **0.698 cm** (7.06 g/cm²) | computed from the mass fractions above; TDR: X0 ≈ 7 mm, density 9–10 g/cm³ |
| Molière radius, sampling fraction | ≈ 2.3 cm, ≈ 2.3 % | TDR 3.2.1, Table 3.2 |
| Depth along the axis | 18.6–21.1 X0 | length / X0; TDR: average 20.1 X0, ≥ 18 X0 from the vertex |

## Light guide and readout

| Quantity | Value | Source |
|---|---|---|
| Light guides | 4 per block (one per tower), on the **narrow** (−pDz) face | code: `Construct_LightGuide` displaces the LG by −pDz − LG/2 |
| Size | height 2.54 cm, outer face = 0.5245 × block-face quarter; PMMA (UV acrylic) | XML; TDR Fig. 3.13: 25.4 mm, 24.8 × 22.6 → 12.7 × 12.7 mm |
| SiPM | 4 × Hamamatsu S12572-015P (3 × 3 mm²) per tower, passively summed: 1 channel per tower | TDR 3.2.5; slides |
| Channels | 4 per block | |
| **Which end faces the sPHENIX IP** | **the light-guide / SiPM end** (narrow face at the inner radius) | code (local +z → outward radial for `RotateX(−90°)`); TDR 3.2.4: "read out from the front at the inner radius" |
| Support | wide end (back) glued to an Al sawtooth on a strong-back plate on rails (outer radius) | TDR 3.2.4, Fig. 3.11; slide p6 |
| Material in front of the absorber (sPHENIX) | LG 2.54 cm PMMA ≈ 0.075 X0; light collection + electronics modelled as 1.5 cm teflon ≈ 0.1 X0 total ("10% X0 estimated") | `G4_CEmc_Spacal.C`; TDR Fig. 3.12: 75 mm for LG + electronics + cables |

So **orientation A (SiPM end facing the SoLID target) is the native sPHENIX orientation**: the narrow face and the
light guides face the target, and the block taper opens downstream as in sPHENIX. Orientation B puts the sawtooth
side (Al support, strong back) upstream. Its thickness is not in the TDR, so it is not quantified.

## Sector and the cut pieces

- One half-sector = 24 η rows × 4 φ blocks = 96 blocks. Block centres reach z = 142 cm; the vertex extent is 0.3–149.2 cm.
- Azimuthal width at the light-guide face 18.5 cm, at the back face 21.3 cm. Slides say "16–22 cm"; TDR chords are 177/192/228 mm at R 900/975/1156 mm.
- Pieces from cutting a half-sector every 4 η rows (slide p6). Vertex z extent and polar tilt range:

| Piece | z extent (cm) | length (cm) | tilt (deg) |
|---|---|---|---|
| 1 | 0.3–21.3 | 21.0 | 0.0–1.5 |
| 2 | 20.7–44.4 | 23.7 | 4.6–13.3 |
| 3 | 41.6–68.0 | 26.4 | 16.0–23.7 |
| 4 | 63.6–92.8 | 29.2 | 26.1–32.7 |
| 5 | 87.5–119.7 | 32.2 | 34.7–40.2 |
| 6 | 113.7–149.2 | 35.5 | 41.9–46.5 |

Consecutive pieces overlap in z because the blocks are tilted (sawtooth). The combinations match the slides' numbers:

| Slide (p7) | Combination | Computed |
|---|---|---|
| 46 cm | pieces 1–2 | 44.1 cm |
| 52 cm | 3–4 | 51.3 cm |
| 56 cm | 4–5 | 56.1 cm |
| 118 cm | 1–5 | 119.4 cm |
| 136 cm | "321123", both halves | 2 × 68 cm |
| 150 cm | 1–6 | 148.9 cm |

- Stock: 32 pieces of each type for each half-sector side (z > 0 and z < 0, mirror images), so 64 per type and 384 in total. The slides also give part of the stock to other uses (LAEC); this study does not subtract that.

## Checks done

- **Port of the sector assembly.** On one native sector, the SAT separation between all 514 neighbouring block pairs is ≥ 0.038 cm (= 2 × `assembly_spacing` 0.019 cm), with no overlaps. Light-guide frusta are ≥ 0.034 cm from neighbours. See `module/validate_native_sector.md`.
- **Ray trace from the sPHENIX IP.** Median 19.7 X0 (TDR: 20.1 X0 average); 1 % of rays below 11.9 X0, 0.16 % below 10 X0. See `module/validate_native_sector.png`.
- **Slide numbers.** Fibers per block (2668), piece lengths (table above) and sector width all match.

## TDR inconsistencies noted (see `sphenix_ref/tdr_emcal.md`)

24,596 vs 24576 towers; 11.2° vs 11.25° per sector; absorber length 144 vs 141.5 mm. This geometry follows the XML.

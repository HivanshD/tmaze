# Linearization and Alignment Experiment Log

This file logs the notebooks that test DLC cleaning, temporal alignment, track linearization, shared-axis mapping, and T1/T2 alignment.

The focus is: how the repository turns raw DLC positions into comparable spatial coordinates across trials, and which alignment ideas survived into `NBMASTERFINAL.ipynb`.

## 1. Final reference method

### `notebooks/NBMASTERFINAL.ipynb`

- Method tested:
  - cleaned DLC positions
  - per-trial manual polylines
  - Methods A, B, C for branch assignment
  - shared-axis mapping with T1 branch lengths as offsets
  - neuron registration with `A` footprints
- Exact parameters:
  - DLC cleaning: `LIK_THRESH=0.9`, `MAX_JUMP_PX=50`, `MAX_GAP=5`
  - speed threshold for base mask from config: `2.0 cm/s`
  - Method B junction radius: `10%` of stem length
  - Method C:
    - `STICKY_FACTOR = 2.5`
    - `JUNC_BAND_FRAC = 0.15`
    - `SMOOTH_WIN = 9`
  - registration threshold: `REG_THR = 0.6`
- Outputs/plots:
  - writes geometry outputs into `output/0711_TW1/lin_v3/`
  - uses `output/0711_TW1/placecells_final/` for downstream spatial analysis
- Key result metrics:
  - valid aligned frames: T1 `63.0%`, T2 `60.0%`
  - final base masks: T1 `50.5%`, T2 `54.5%`
  - Method C flips:
    - T1 `43`
    - T2 `122`
  - registration:
    - `958` matched pairs
    - median cosine `0.872`
    - median centroid distance `2.1 px`
- What problem it was solving:
  - how to compare the same physical parts of the maze across two trials with different camera-space geometry
- What survived:
  - this is the current live method
- Possible failure modes:
  - manual polyline placement error
  - unresolved branch switching near the junction
  - output provenance confusion because `lin_v3/` is shared with an earlier notebook

## 2. Raw DLC quality and timing alignment

### `notebooks/NB1_data_quality_diagnostics.ipynb`

- Method tested:
  - raw DLC cleaning
  - interpolation of short gaps
  - alignment of DLC to neural time
  - speed estimation and valid-frame masking
- Exact parameters:
  - `LIK_THRESH = 0.9`
  - `MAX_JUMP_PX = 50`
  - `MAX_GAP = 5`
  - speed threshold around `2.0 cm/s`
- Outputs/plots:
  - `output/0711_TW1/nb1_figures/DLC_likelihood_histogram.png`
  - `output/0711_TW1/nb1_figures/DLC_jump_distribution.png`
  - `output/0711_TW1/nb1_figures/DLC_gap_distribution.png`
  - `output/0711_TW1/nb1_figures/trajectory_overlay.png`
  - `output/0711_TW1/nb1_figures/trajectory_per_trial.png`
  - `output/0711_TW1/nb1_figures/occupancy_T1_vs_T2_shared_arms.png`
  - tables in `output/0711_TW1/nb1_tables/`
- Result metrics:
  - T1 final mask `50.5%`
  - T2 final mask `54.5%`
  - T1 usable behavior `746.4 s`
  - T2 usable behavior `844.5 s`
- Problem solved:
  - establish whether enough clean behavioral data exist to trust spatial maps
- What survived into `NBMASTERFINAL`:
  - almost all of this logic
- What was dropped:
  - nothing major
- Possible failure modes:
  - too much aggressive filtering lowers occupancy
  - if the body part is not stable, position noise remains

### `notebooks/NB3_alignment_registration_qc.ipynb`

- Method tested:
  - temporal offset scan
  - registration QC
  - threshold asymmetry across matched cells
- Exact parameters:
  - footprint registration threshold `0.6`
- Outputs/plots:
  - `output/0711_TW1/nb3_figures/alignment_crosscorr.png`
  - `output/0711_TW1/nb3_figures/alignment_offset_scan.png`
  - `output/0711_TW1/nb3_figures/registration_diagnostics.png`
  - `output/0711_TW1/nb3_figures/threshold_asymmetry.png`
  - `output/0711_TW1/nb3_tables/alignment_registration_summary.csv`
- Result metrics:
  - median overlap `0.872`
  - median centroid distance `2.1 px`
  - printed threshold ratio `T2/T1`: median `0.810`, mean `0.840`
  - earlier audit notes reported best temporal deltas near `-0.25 s` T1 and `+0.75 s` T2, but that exact printed output was not re-found in this pass
- Problem solved:
  - separate true alignment problems from threshold / signal fairness problems
- What survived into `NBMASTERFINAL`:
  - registration method and threshold
  - idea of pooled per-neuron thresholding for remapping
- What was dropped:
  - none of the core QC logic is formally imported, but the design lessons survive
- Possible failure modes:
  - strong footprint match can still coexist with poor signal comparability

## 3. Geometry mismatch before shared-axis normalization

### `notebooks/NB4_linearization_polyline_qc.ipynb`

- Method tested:
  - compare T1 and T2 shared-arm polylines before normalization
  - inspect endpoint offsets, branch lengths, occupancy balance, residuals
- Exact parameters:
  - manual polyline comparison in pixel and centimeter units
- Outputs/plots:
  - `output/0711_TW1/nb4_tables/linearization_qc_summary.csv`
  - `output/0711_TW1/nb4_tables/arm_endpoint_offsets.csv`
  - `output/0711_TW1/nb4_tables/polyline_length_qc.csv`
  - `output/0711_TW1/nb4_figures/trajectory_overlay.png`
  - `output/0711_TW1/nb4_figures/trajectory_overlay_normalized.png`
  - `output/0711_TW1/nb4_figures/polyline_length_comparison.png`
- Result metrics:
  - stem length mismatch `20.86%`
  - `b1` length mismatch `35.99%`
  - `b2` length mismatch `4.08%`
  - stem tip offset `66.99 cm`
  - `b1` tip offset `111.16 cm`
  - `b2` tip offset `67.34 cm`
- Problem solved:
  - prove that T1 and T2 are not directly comparable in raw image coordinates
- What survived into `NBMASTERFINAL`:
  - the conclusion that shared-axis normalization is necessary
- What was dropped:
  - any idea of directly comparing raw pixel geometry
- Possible failure modes:
  - if the polylines themselves are wrong, the later normalization still rests on bad geometry

## 4. First topological linearization notebook

### `notebooks/NB_topological_linearization.ipynb`

- Method tested:
  - branch-distance coordinates from a shared topological skeleton
  - Methods A, B, C
- Exact parameters:
  - Method A: nearest-branch
  - Method B: junction-aware
  - Method C: stronger smoothing / continuity
- Outputs/plots:
  - `output/0711_TW1/topo_linearization/0711_TW1_T1_methodA_linearized.csv`
  - `output/0711_TW1/topo_linearization/0711_TW1_T2_methodA_linearized.csv`
  - corresponding Method B and C CSVs
  - figures in `output/0711_TW1/topo_linearization/`
- Result metrics:
  - Method A flips: T1 `61`, T2 `160`
  - Method B flips: T1 `59`, T2 `160`
  - Method C flips: T1 `43`, T2 `84`
  - T1 A vs C disagreement: `0.8%` of valid frames
  - T2 A vs C disagreement: `18.7%` of valid frames
- Problem solved:
  - identify junction-related branch assignment as the major Trial 2 issue
- What survived into `NBMASTERFINAL`:
  - the A/B/C branch-assignment framework
  - the idea that branch continuity needs explicit logic
- What was dropped:
  - the exact shared-skeleton implementation
- Possible failure modes:
  - topological simplification can still mis-handle the Trial 2 novel arms

## 5. Main geometry ancestor

### `notebooks/NB_linearization_v3.ipynb`

- Method tested:
  - per-trial native-space polylines with sticky branch assignment
- Exact parameters:
  - Method A: nearest branch
  - Method B: junction hold
  - Method C: sticky / majority-vote smoothing
  - stem physical length fixed to `89 cm`
- Outputs/plots:
  - CSVs:
    - `output/0711_TW1/lin_v3/0711_TW1_T1_methodA.csv`
    - `output/0711_TW1/lin_v3/0711_TW1_T1_methodB.csv`
    - `output/0711_TW1/lin_v3/0711_TW1_T1_methodC.csv`
    - same for T2
  - figures:
    - `01_raw_trajectories.png`
    - `02_branch_polylines_per_trial.png`
    - `03_branch_assignments_all.png`
    - `06_linearized_pos_vs_time.png`
    - `07_stem_normalization.png`
    - `11_cross_trial_cm_comparison.png`
    - `13_flip_count_comparison.png`
    - `viz_trajectories_polylines.png`
    - `viz_branch_assignment.png`
- Result metrics:
  - Method C flips:
    - T1 `43`
    - T2 `122`
  - stem normalization passes:
    - T1 stem `[0.00, 89.00] cm`
    - T2 stem `[0.23, 89.00] cm`
  - Method C projection error medians:
    - T1 `28.8 px`
    - T2 `24.7 px`
  - validation report says T2 `b1` spans `[0.0, 100.7] cm` and T2 `b2` spans `[7.0, 51.9] cm`
- Problem solved:
  - create a practical per-trial geometry that does not assume raw pixel coordinates are shared
- What survived into `NBMASTERFINAL`:
  - almost the entire conceptual geometry path
- What was dropped:
  - very little; this is the main ancestor
- Possible failure modes:
  - still depends on manual branch labeling
  - branch-distance ranges can differ slightly across trials on distal arms

## 6. Transform-only alignment tests

### `notebooks/NB_alignment_optimization.ipynb`

- Method tested:
  - baseline translation band
  - translation-only
  - rigid
  - similarity
  - affine
- Exact parameters:
  - methods:
    - `A_baseline`
    - `B_translation`
    - `C_rigid`
    - `D_similarity`
    - `E_affine`
- Outputs/plots:
  - `output/0711_TW1/nb_align_opt_tables/alignment_method_comparison.csv`
  - `output/0711_TW1/nb_align_opt_figures/`
- Result metrics:
  - every method gave the same summary:
    - median SH T1 `0.1708`
    - median SH T2 `0.1848`
    - median cross-trial `r = -0.0409`
    - reliable-both `111`
    - stable `5`
- Problem solved:
  - ask whether simple transforms can rescue remapping
- What survived into `NBMASTERFINAL`:
  - only the conclusion that these transforms are not the main fix
- What was dropped:
  - the transform-heavy path
- Possible failure modes:
  - transforms can improve geometry while leaving neuron-to-position analysis fundamentally unchanged

## 7. Aggressive alignment-recovery tests

### `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb`

- Method tested:
  - rigid and similarity transforms under alternate arm correspondences
- Exact parameters:
  - methods:
    - `baseline`
    - `rigid_C1`
    - `rigid_C2`
    - `sim_C1`
    - `sim_C2`
  - correspondences C1 and C2 represent different arm matching assumptions
- Outputs/plots:
  - `output/0711_TW1/nb_alignment_tables/remapping_metrics_by_alignment_method.csv`
  - `output/0711_TW1/nb_alignment_tables/geometry_metrics_by_method.csv`
  - `output/0711_TW1/nb_alignment_tables/arm_correspondence_comparison.csv`
  - `output/0711_TW1/nb_alignment_figures/`
- Result metrics:
  - baseline: median `r = -0.0408`, stable `0.0700`
  - `rigid_C1`: stable `0.0375`
  - `rigid_C2`: stable `0.0471`
  - `sim_C1`: stable `0.0350`
  - `sim_C2`: stable `0.1287`
  - geometry examples:
    - baseline `b1` tip offset `555.8 px`
    - `rigid_C1` `b1` tip offset `238.6 px`
    - `rigid_C1` `b2` tip offset `20.1 px`
- Problem solved:
  - test whether better geometry or different arm pairing can restore stable remapping
- What survived into `NBMASTERFINAL`:
  - mainly the lesson that geometry improvement alone does not solve the problem
- What was dropped:
  - this whole recovery path
- Possible failure modes:
  - apparent remapping gains may come from altered correspondence assumptions rather than true biology

## 8. Stress-testing linearization rules

### `notebooks/NB_linearization_stress_test.ipynb`

- Method tested:
  - sticky baseline vs no-sticky vs normalized arc-length vs PCA-based 1D
- Exact parameters:
  - methods:
    - `A_baseline`
    - `B_no_sticky`
    - `C_norm`
    - `D_pca`
- Outputs/plots:
  - `output/0711_TW1/nb_lin_stress_tables/linearization_method_comparison.csv`
  - `output/0711_TW1/nb_lin_stress_tables/projection_error_summary.csv`
  - `output/0711_TW1/nb_lin_stress_figures/`
- Result metrics:
  - baseline:
    - reliable-both `111`
    - stable `5`
  - `B_no_sticky`:
    - reliable-both `123`
    - stable `8`
    - median cross-trial `r = -0.0334`
  - residuals remained `28.83 px` T1 and `55.43 px` T2 across methods
- Problem solved:
  - ask whether branch hysteresis helps or hurts the final downstream metrics
- What survived into `NBMASTERFINAL`:
  - Method C sticky logic survived
- What was dropped:
  - the no-sticky winner was not adopted
- Possible failure modes:
  - branch continuity can look cleaner while still sacrificing some true transitions

## 9. Cell-registration historical experiments

### `notebooks/A_diagnostic.ipynb`

- Method tested:
  - early `A`-matrix registration
- Exact parameters:
  - correlation threshold `0.6`
- Outputs/plots:
  - unclear / not found
- Result metrics:
  - `591` matched pairs
  - median centroid shift `6.9 px`
- Problem solved:
  - establish that footprint-based registration is feasible
- What survived into `NBMASTERFINAL`:
  - footprint registration as the core matching method
- What was dropped:
  - this early lower-quality implementation
- Possible failure modes:
  - raw camera shifts looked larger here than in later notebooks

### `notebooks/Master_Notebook_v4.ipynb`

- Method tested:
  - later integrated registration plus old shared-arm remapping
- Exact parameters:
  - footprint threshold `0.6`
- Outputs/plots:
  - `notebooks/results/summary_full.csv`
  - `notebooks/results/summary_mini.csv`
- Result metrics:
  - matched neurons `958`
  - median overlap `0.872`
  - median centroid distance `2.1 px`
- Problem solved:
  - establish the high-quality registration regime later reused by the final notebook
- What survived into `NBMASTERFINAL`:
  - the registration quality level
- What was dropped:
  - the old remapping implementation

## 10. What clearly survived into the final notebook

The following alignment / linearization ideas clearly survived:
- DLC cleaning with high likelihood filtering and jump removal
- temporal alignment by TIFF start index plus offset
- manual branch polylines
- stem-based centimeter calibration using `89 cm`
- per-trial native pixel coordinates, not a forced shared image warp
- branch assignment methods A/B/C
- Method C as the final default
- shared-axis mapping based on T1 branch offsets for `stem`, `b1`, `b2`
- registration by cosine similarity on `A` footprints with threshold `0.6`

## 11. What was clearly dropped

The following approaches were tested and not retained:
- direct raw-pixel shared-arm comparison
- simple translation-only, rigid, similarity, or affine alignment as the main fix
- early lower-quality registration from `A_diagnostic`
- the idea that T1 and T2 must use exactly identical shared-arm polylines in raw pixel space

## 12. Main remaining failure modes in the geometry pipeline

Even after the current final method, these risks remain:
- manual polylines can be drawn slightly wrong
- branch switching near the T-junction can still happen
- T2 distal arms can differ in apparent scale from T1 despite stem normalization
- `b1` / `b2` semantic matching is assumed by the human-defined labels
- output folders like `lin_v3/` are reused, so provenance can get confusing

## 13. Bottom line

The alignment story in this repository is actually one of its strongest parts.

What the experiment sequence shows is:
- raw T1 and T2 geometry is too different to compare directly
- a branch-distance representation is necessary
- per-trial native-space polylines plus stem-based centimeter calibration work better than simple global image transforms
- neuron registration is solid enough that gross cell-matching error is probably not the main reason place-cell counts are low

The main unresolved alignment question is narrower:
- should the final branch assignment stay with sticky Method C, or switch to the slightly better no-sticky variant from `NB_linearization_stress_test.ipynb`?

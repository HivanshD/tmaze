# Notebook Method Inventory

Scope: every `notebooks/*.ipynb` except `notebooks/NBMASTERFINAL.ipynb`.

Relationship labels used below:
- `kept`: core idea survives in `NBMASTERFINAL.ipynb` with roughly the same role.
- `modified`: idea survives, but major parameters/selection logic changed.
- `dropped`: tested and not used in the final notebook.
- `unresolved`: notebook raises a real alternative or conflict that the final notebook does not fully settle.
- `duplicate/stale`: extra copy or older integrated notebook that is not the main final path.

## Integrated ancestors

### `notebooks/Master_Notebook.ipynb`
- Purpose / question it tests: older end-to-end integrated pipeline for a different session lineage, mainly to prove the full workflow can run from raw DLC/CNMF through remapping figures.
- Main method: single notebook covering DLC cleaning, temporal alignment, S processing, cell registration, manual polylines, linearized occupancy maps, and remapping summary.
- Key parameters: session appears tied to the older `output/0825_Saline` export set; uses Tong-style DLC cleaning figures and early shared-arm remapping logic.
- Main outputs/results files:
  - `output/0825_Saline/figures/01_dlc_cleaning_tong_style.png`
  - `output/0825_Saline/figures/02b_temporal_alignment_trajectories.png`
  - `output/0825_Saline/figures/03_speed_distributions.png`
  - `output/0825_Saline/figures/03_s_processing_validation.png`
  - `output/0825_Saline/figures/04_cell_registration_qc.png`
  - `output/0825_Saline/figures/05_polylines_defined.png`
  - `output/0825_Saline/figures/06_linearized_position.png`
  - `output/0825_Saline/figures/07_occupancy_maps.png`
  - `output/0825_Saline/figures/08_population_heatmaps_MAIN.png`
  - `output/0825_Saline/figures/09_remapping_metrics.png`
  - `output/0825_Saline/matched_pairs.csv`
  - `output/0825_Saline/remapping_metrics.csv`
  - `output/0825_Saline/figures/remapping_metrics_shared_only.csv`
- Important metrics reported:
  - quality components `T1 1522/1685`, `T2 923/983`
  - valid DLC fractions only `41.0%` and `32.2%`
  - trial median speeds `2.14` and `2.97 cm/s`
  - registration/remapping summary around mean correlation `0.802`, median `0.798`, minimum `0.700`
- Short conclusion: full-stack pipeline ran, but behavior quality and the old remapping path were noisy; this notebook is mainly historical context now.
- Relationship to `NBMASTERFINAL.ipynb`: `duplicate/stale`

### `notebooks/Master_Notebook_v4.ipynb`
- Purpose / question it tests: last major integrated ancestor before the project was broken into diagnostic notebooks.
- Main method: matched-cell registration, manual shared-arm comparison, per-arm remapping on the old shared-only workflow.
- Key parameters: Hungarian registration over CNMF footprints, shared-arm remapping by arm, old per-trial map comparison logic.
- Main outputs/results files:
  - `notebooks/results/summary_mini.csv`
  - `notebooks/results/summary_full.csv`
  - notebook saves `remapping_metrics.csv` and `matched_pairs.csv`
- Important metrics reported:
  - matched neurons `958`
  - median overlap/cosine `0.872`
  - median centroid distance `2.1 px`
  - per-arm median remapping `r`: stem `-0.054`, `b1 -0.060`, `b2 -0.042`
  - `summary_mini.csv`: overall median Pearson `-0.053`, stable fraction `4.7%`, remapped `94.5%`
- Short conclusion: registration looked good, but old remapping maps were overwhelmingly unstable/negative across shared arms.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

## Early signal / registration diagnostics

### `notebooks/cnmf_diagnostic.ipynb`
- Purpose / question it tests: what CNMF-E `S` actually looks like, whether it is sparse enough, and what thresholding strategy makes sense.
- Main method: inspect `S`, `C`, sparsity, implied firing rates, and threshold sweeps against an approximate calcium-event-rate target.
- Key parameters:
  - per-neuron amplitude thresholding
  - target rate near `~2 Hz`
- Main outputs/results files: unclear / not found as saved CSV/PNG exports.
- Important metrics reported:
  - `S` classified as "moderately sparse"
  - recommended threshold about `34.8062` for T1 and `20.5155` for T2
  - median run length `1 frame`, `90th percentile 2`
- Short conclusion: use amplitude thresholding on `S`; do not treat `C` or `dF/F` as the default place-map signal without more testing.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/A_diagnostic.ipynb`
- Purpose / question it tests: sparse `A` matrix footprint quality and whether simple footprint matching is viable across trials.
- Main method: inspect `A` sparsity, registration matrix statistics, threshold footprint overlap, then derive matched-cell pairs and simple amplitude-thresholded event matrices.
- Key parameters:
  - registration threshold `0.6`
  - amplitude threshold `50th percentile of positive S`
- Main outputs/results files: unclear / not found as saved CSV/PNG exports.
- Important metrics reported:
  - matched pairs at threshold `0.6`: `591`
  - correlation median `0.7652`
  - centroid shift median `6.9 px`, `90th percentile 16.4 px`, maximum `187.6 px`
- Short conclusion: footprint registration is feasible, but the early version showed larger apparent shift/camera-motion risk than later notebooks.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB1_data_quality_diagnostics.ipynb`
- Purpose / question it tests: after DLC cleanup and neural-time alignment, how much usable behavior is left and how is occupancy distributed across arms.
- Main method: mirror early pipeline cells for DLC filtering, temporal alignment, speed estimation, valid-frame masking, and arm occupancy accounting.
- Key parameters:
  - `FPS=20`
  - `LIK_THRESH=0.9`
  - `MAX_JUMP_PX=50`
  - `MAX_GAP=5`
  - movement mask around `speed >= 2 cm/s`
- Main outputs/results files:
  - `output/0711_TW1/nb1_tables/session_quality_summary.csv`
  - `output/0711_TW1/nb1_tables/occupancy_per_arm.csv`
  - figure folder `output/0711_TW1/nb1_figures/`
- Important metrics reported:
  - final valid-mask fraction `50.5%` in T1 and `54.5%` in T2
  - "good" behavior seconds `746.4 s` in T1 and `844.5 s` in T2
  - T2 occupancy strongly favors novel arms: `b3 321.10 s (38.0%)`, `b4 174.35 s (20.65%)`
- Short conclusion: behavior alignment is usable, but Trial 2 spends a large fraction of time on novel arms, so any shared-arm-only remapping analysis is throwing away a major part of the session.
- Relationship to `NBMASTERFINAL.ipynb`: `kept`

### `notebooks/NB2_single_trial_place_cell_diagnostics.ipynb`
- Purpose / question it tests: can place cells be called reliably within each trial alone, without pooling.
- Main method: matched-cell single-trial maps and split-half reliability per trial/arm.
- Key parameters:
  - registered matched neurons `958`
  - split-half reliability as the main screen
- Main outputs/results files:
  - `output/0711_TW1/nb2_tables/single_trial_placecell_quality.csv`
  - figure folder `output/0711_TW1/nb2_figures/`
- Important metrics reported:
  - T1 median split-half `r`: stem `-0.067`, `b1 -0.064`, `b2 -0.054`
  - T2 median split-half `r`: stem `-0.064`, `b1 -0.089`, `b2 -0.046`
  - reliable place cells: `4/958` in T1, `2/958` in T2, `0/958` reliable in both
- Short conclusion: per-trial place-cell calls are too sparse/noisy to support remapping on their own.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB3_alignment_registration_qc.ipynb`
- Purpose / question it tests: are the temporal offsets and footprint matches believable, and does threshold asymmetry across trials contaminate matched-cell comparisons.
- Main method: offset scans for DLC/neural alignment, footprint-match QC, threshold-ratio analysis, and remapping-vs-registration-confidence diagnostics.
- Key parameters:
  - registration threshold `0.6`
  - offset scan found best shifts per trial
- Main outputs/results files:
  - `output/0711_TW1/nb3_tables/alignment_registration_summary.csv`
  - figure folder `output/0711_TW1/nb3_figures/`
- Important metrics reported:
  - rows/matched cells `958`
  - median overlap `0.872`
  - median centroid distance `2.1 px`
  - median threshold ratio `T2/T1 = 0.810`
  - best temporal deltas reported near `-0.25 s` for T1 and `+0.75 s` for T2
- Short conclusion: registration quality is strong, but trial-specific threshold scaling is asymmetric enough to bias direct T1-vs-T2 signal comparisons.
- Relationship to `NBMASTERFINAL.ipynb`: `kept`

## Linearization / alignment notebooks

### `notebooks/NB4_linearization_polyline_qc.ipynb`
- Purpose / question it tests: how badly raw T1/T2 trajectories and manually drawn polylines disagree before any shared-axis normalization.
- Main method: compare polyline lengths, branch endpoints, occupancy, and projection residuals arm by arm.
- Key parameters:
  - arm-wise manual polyline comparison
  - stem-based px-to-cm readout
- Main outputs/results files:
  - `output/0711_TW1/nb4_tables/linearization_qc_summary.csv`
  - `output/0711_TW1/nb4_tables/arm_endpoint_offsets.csv`
  - `output/0711_TW1/nb4_tables/polyline_length_qc.csv`
  - figure folder `output/0711_TW1/nb4_figures/`
- Important metrics reported:
  - stem endpoint offset `66.99 cm`
  - `b1` endpoint offset `111.16 cm`
  - `b2` endpoint offset `67.34 cm`
  - polyline length mismatch: stem `20.86%`, `b1 35.99%`, `b2 4.08%`
- Short conclusion: raw cross-trial geometry is too mismatched to compare directly in pixel space; some explicit alignment/normalization step is required.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB_topological_linearization.ipynb`
- Purpose / question it tests: first serious branch-topology linearization attempt.
- Main method: shared topological skeleton, stem normalization, and three branch-assignment variants (`A/B/C`) exported as linearized CSVs.
- Key parameters:
  - methods `A`, `B`, `C`
  - stem-based normalization
- Main outputs/results files:
  - `output/0711_TW1/topo_linearization/0711_TW1_T1_methodA_linearized.csv`
  - `output/0711_TW1/topo_linearization/0711_TW1_T1_methodB_linearized.csv`
  - `output/0711_TW1/topo_linearization/0711_TW1_T1_methodC_linearized.csv`
  - `output/0711_TW1/topo_linearization/0711_TW1_T2_methodA_linearized.csv`
  - `output/0711_TW1/topo_linearization/0711_TW1_T2_methodB_linearized.csv`
  - `output/0711_TW1/topo_linearization/0711_TW1_T2_methodC_linearized.csv`
  - figure folder `output/0711_TW1/topo_linearization/`
- Important metrics reported:
  - T1 method A vs C disagreed on only `0.8%` of valid frames
  - T2 method A vs C disagreed on `18.7%` of valid frames
- Short conclusion: branch assignment near the junction matters much more in Trial 2 than Trial 1; linearization needs hysteresis or smoothing.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB_linearization_v3.ipynb`
- Purpose / question it tests: improved per-trial native-space linearization that became the main geometry path.
- Main method: draw separate T1/T2 polylines in each trial's own coordinates, project frames to branches, then compare methods `A/B/C` with sticky/hysteresis logic.
- Key parameters:
  - method `A`: nearest branch
  - method `B`: junction hold
  - method `C`: sticky / majority-vote smoothing
- Main outputs/results files:
  - `output/0711_TW1/lin_v3/0711_TW1_T1_methodA.csv`
  - `output/0711_TW1/lin_v3/0711_TW1_T1_methodB.csv`
  - `output/0711_TW1/lin_v3/0711_TW1_T1_methodC.csv`
  - `output/0711_TW1/lin_v3/0711_TW1_T2_methodA.csv`
  - `output/0711_TW1/lin_v3/0711_TW1_T2_methodB.csv`
  - `output/0711_TW1/lin_v3/0711_TW1_T2_methodC.csv`
  - figure set `output/0711_TW1/lin_v3/01_raw_trajectories.png` through `13_flip_count_comparison.png`
  - supplemental views `event_rates.png`, `reg_quality.png`, `viz_branch_assignment.png`, `viz_cross_trial_occupancy.png`, `viz_linearized_position.png`, `viz_trajectories_polylines.png`
- Important metrics reported:
  - method C residual median about `28.8 px` in T1 and `24.7 px` in T2
  - notebook's validation report highlights reduced branch flipping in method C
- Short conclusion: this is the practical linearization breakthrough; the final notebook's track alignment logic is built on it.
- Relationship to `NBMASTERFINAL.ipynb`: `kept`

### `notebooks/NB_alignment_optimization.ipynb`
- Purpose / question it tests: do simple pixel-space transforms rescue remapping or map quality.
- Main method: compare baseline, translation-only, rigid, similarity, and affine transforms before remapping metrics.
- Key parameters:
  - methods `A_baseline`, `B_translation`, `C_rigid`, `D_similarity`, `E_affine`
- Main outputs/results files:
  - `output/0711_TW1/nb_align_opt_tables/alignment_method_comparison.csv`
  - figure folder `output/0711_TW1/nb_align_opt_figures/`
- Important metrics reported:
  - all methods gave the same key metrics: median split-half `0.1708 / 0.1848`, median cross-trial `r = -0.0409`, `111` reliable-both cells, `5` stable cells
- Short conclusion: basic pixel-space transforms did not matter; the problem was not solved by rigid/affine alignment alone.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb`
- Purpose / question it tests: if geometry is improved more aggressively, can remapping stability be "recovered."
- Main method: compare multiple transform families plus alternate arm correspondences and then quantify both geometry and remapping.
- Key parameters:
  - methods including `baseline`, `rigid_C1`, `rigid_C2`, `sim_C1`, `sim_C2`
  - alternate branch correspondence assumptions
- Main outputs/results files:
  - `output/0711_TW1/nb_alignment_tables/transform_parameters.csv`
  - `output/0711_TW1/nb_alignment_tables/geometry_metrics_by_method.csv`
  - `output/0711_TW1/nb_alignment_tables/place_field_quality_by_alignment_method.csv`
  - `output/0711_TW1/nb_alignment_tables/remapping_metrics_by_alignment_method.csv`
  - `output/0711_TW1/nb_alignment_tables/arm_correspondence_comparison.csv`
  - figure folder `output/0711_TW1/nb_alignment_figures/`
- Important metrics reported:
  - baseline remapping median `r = -0.0408`, stable fraction `0.0700`
  - `sim_C2` reached stable fraction `0.1287`, but with weaker geometry than the best geometry-preserving transforms
  - geometry improved substantially under `rigid_C1` even when remapping did not
- Short conclusion: better geometric overlap did not translate cleanly into better remapping metrics; this pushed the project away from transform-heavy alignment.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB_linearization_stress_test.ipynb`
- Purpose / question it tests: does the final linearization method choice actually maximize map quality.
- Main method: compare sticky baseline, non-sticky nearest-arm, normalized arc-length, and PCA-based 1D methods.
- Key parameters:
  - methods `A_baseline`, `B_no_sticky`, `C_norm`, `D_pca`
- Main outputs/results files:
  - `output/0711_TW1/nb_lin_stress_tables/linearization_method_comparison.csv`
  - `output/0711_TW1/nb_lin_stress_tables/projection_error_summary.csv`
  - figure folder `output/0711_TW1/nb_lin_stress_figures/`
- Important metrics reported:
  - sticky baseline: `111` reliable-both, `5` stable
  - `B_no_sticky`: `123` reliable-both, `8` stable, with the same residual medians
- Short conclusion: non-sticky nearest-arm assignment slightly outperformed the sticky baseline on the notebook's own metrics.
- Relationship to `NBMASTERFINAL.ipynb`: `unresolved`

## Place-cell / signal-processing notebooks

### `notebooks/NB_s_pipeline.ipynb`
- Purpose / question it tests: broad sweep of thresholding, signal variants, speed filters, bins, sigma, and criterion settings for within-trial map quality.
- Main method: rank many signal/map configurations by a combined quality score.
- Key parameters:
  - top rows use `speed_thr=2.0`, `direction=all`, `n_bins=30`, `sigma=1.5`, `pc_crit=SI_and_sh`
  - signal variants include `pthr_50`, `raw_S`, `clip_S`, `pthr_95`, `pthr_90`, `pthr_80`, `pthr_70`, `zthr_*`
- Main outputs/results files:
  - `output/0711_TW1/s_pipeline/tables/all_configs_ranked.csv`
  - figure folder `output/0711_TW1/s_pipeline/figures/`
- Important metrics reported:
  - best exported config: `sv_pthr_50` with quality score `0.183679`
  - baseline `pthr_90` quality score `0.156857`
  - running-frame fractions at `speed >= 5 cm/s` were only `64.0%` of valid T1 and `83.7%` of valid T2
- Short conclusion: liberal percentile thresholding (`pthr_50`) scored better than the stricter baseline in this sweep, and the later `speed>=5` final choice is not supported by this notebook.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB_neural_signal_processing_audit.ipynb`
- Purpose / question it tests: how much the place-map signal depends on using `S`, thresholded `S`, pooled-threshold `S`, or `C`.
- Main method: per-neuron audit of `S` and `C` summary statistics, threshold asymmetry, and activity survival after thresholding.
- Key parameters:
  - baseline `S` thresholding
  - pooled-threshold alternative
  - `C` vs `S` comparison
- Main outputs/results files:
  - `output/0711_TW1/nb_audit_tables/S_threshold_audit.csv`
  - `output/0711_TW1/nb_audit_tables/signal_variant_comparison.csv`
  - `output/0711_TW1/nb_audit_tables/neural_signal_summary.csv`
  - `output/0711_TW1/nb_audit_tables/C_vs_S_comparison.csv`
  - figure folder `output/0711_TW1/nb_audit_figures/`
- Important metrics reported:
  - the exports are per-neuron/per-variant tables rather than one headline score
  - notebook emphasizes trial threshold asymmetry and event-survival fractions
- Short conclusion: the pooled-threshold idea is useful for cross-trial fairness, but the notebook does not justify sticking with hard-thresholded `S` as the best mapping signal.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB_spatial_map_signal_comparison.ipynb`
- Purpose / question it tests: which signal representation yields the most reliable occupancy-normalized spatial maps.
- Main method: compare thresholded `S`, raw positive `S`, smoothed `S`, binary `S`, and rectified `C`.
- Key parameters:
  - variants `A_thr_S`, `B_raw_S`, `C_smooth_S (sigma=3)`, `D_binary_S`, `E_rect_C`
- Main outputs/results files:
  - `output/0711_TW1/nb_signal_map_tables/place_cell_counts_by_variant.csv`
  - `output/0711_TW1/nb_signal_map_tables/split_half_by_signal_variant.csv`
  - `output/0711_TW1/nb_signal_map_tables/SI_by_signal_variant.csv`
  - `output/0711_TW1/nb_signal_map_tables/parameter_sweep_signal_map_quality.csv`
  - `output/0711_TW1/nb_signal_map_tables/occupancy_restricted_summary.csv`
  - figure folder `output/0711_TW1/nb_signal_map_figures/`
- Important metrics reported:
  - thresholded `S`: reliable cells `62` in T1 and `83` in T2
  - smoothed `S`: `146` in T1 and `203` in T2
  - rectified `C`: `248` in T1 and `308` in T2
- Short conclusion: map reliability improved dramatically with smoothed `S` or rectified `C`; the strict thresholded-`S` final path is conservative relative to this result.
- Relationship to `NBMASTERFINAL.ipynb`: `unresolved`

### `notebooks/NB_pooled_placefields.ipynb`
- Purpose / question it tests: whether pooling T1+T2 within session stabilizes place fields, and what bin count is best.
- Main method: pooled place maps with a bin-count sweep.
- Key parameters:
  - bin sweep over `5, 8, 10, 12, 15, 20, 25, 30, 40`
- Main outputs/results files:
  - `output/0711_TW1/pooled_placecells/tables/bin_sweep_results.csv`
  - figure folder `output/0711_TW1/pooled_placecells/figures/`
- Important metrics reported:
  - `5` bins: `123` place cells, `frac_sh03=0.410`, `med_sh=-0.0483`
  - `10` bins: `193` place cells, `frac_sh03=0.340`, `med_sh=-0.0341`
  - notebook's chosen "recommended" bin size: `5`
- Short conclusion: pooling helps, but the choice of bin number changes the place-cell count substantially; the final notebook keeps the pooling idea but not the notebook's preferred `5` bins.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB_placecell_criteria.ipynb`
- Purpose / question it tests: what place-cell criteria and direction handling should be used on pooled shared-arm maps.
- Main method: pooled T1+T2 maps, multiple direction conditions, criterion funnel (`lax`, `mod`, `full`), and decoding summaries.
- Key parameters:
  - `smooth5->thr90`
  - `N_BINS=10`
  - `sigma=1.5`
  - `speed_thr=2.0`
  - direction conditions `all`, `outbound`, `inbound`
- Main outputs/results files:
  - `output/0711_TW1/placecells_final/tables/condition_summary.csv`
  - `output/0711_TW1/placecells_final/tables/decoding.csv`
  - `output/0711_TW1/placecells_final/tables/decoding_results.csv`
  - criterion figures `output/0711_TW1/placecells_final/criteria_comparison/6_criterion_funnel.png`, `6_funnel.png`
  - map exports `output/0711_TW1/placecells_final/maps/9_all_lax.png`, `9_inbound_lax.png`, `9_outbound_lax.png`
  - figure exports `output/0711_TW1/placecells_final/figures/7_direction.png`, `7_direction_comparison.png`, `8_distributions.png`, `10_decoding.png`
- Important metrics reported:
  - all directions: `529` lax, `121` moderate, `74` full
  - inbound scored best on its own criterion table, but all conditions had negative median split-half values in that notebook
  - final export row in `condition_summary.csv` for `all`: `354` `sh>=0.3`, `132` SI-significant, `33` moderate, `16` full, median split-half `0.0438`
- Short conclusion: this notebook effectively created the criterion funnel later used in the final notebook, but the final notebook changes behavior filtering and simplifies away the direction split.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB_map_quality.ipynb`
- Purpose / question it tests: rank map-building settings using a reliability-first score.
- Main method: sweep signal type, direction, bins, sigma, and criterion and summarize factor effects.
- Key parameters:
  - top exported row: `pthr_95`, `direction=all`, `speed=2`, `n_bins=30`, `sigma=1.5`, `pc_crit=SI_and_sh`
- Main outputs/results files:
  - `output/0711_TW1/map_quality/tables/all_configs_ranked.csv`
  - `output/0711_TW1/map_quality/tables/factor_effects.csv`
  - `output/0711_TW1/map_quality/tables/final_ranking.csv`
  - figure folder `output/0711_TW1/map_quality/figures/`
- Important metrics reported:
  - best overall quality score `0.2575762675` for `pthr_95`
  - top row had `58` T1 place cells and `37` T2 place cells
  - factor effects rank signal choice and smoothing as major drivers
- Short conclusion: this notebook would have picked `pthr_95` with finer bins, not the final notebook's `smooth5->thr90` and `10` bins.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB_within_trial_benchmark.ipynb`
- Purpose / question it tests: large within-trial benchmark of place-cell criteria and map settings, including inflation checks.
- Main method: wide configuration sweep with explicit `inflation_flag`.
- Key parameters:
  - signal variants including `thr_S`, `raw_S`, `smooth_C3`
  - `smooth_fr`, percentile thresholds, bins, criteria `lax`, `sh_only`, `SI_only`
- Main outputs/results files:
  - `output/0711_TW1/within_trial_benchmark/tables/all_configs_ranked.csv`
  - `output/0711_TW1/within_trial_benchmark/tables/final_ranking.csv`
  - `output/0711_TW1/within_trial_benchmark/tables/factor_effects.csv`
  - `output/0711_TW1/within_trial_benchmark/tables/decoder_results.csv`
  - figure folder `output/0711_TW1/within_trial_benchmark/figures/`
- Important metrics reported:
  - top rows `pc_lax` and `combo_liberal` are flagged `inflation_flag=True`
  - strongest non-inflated rows include `pc_sh_only`, `combo_C_smooth`, and `bins_20`
- Short conclusion: the benchmark is most useful as a warning about inflated criteria; it does not directly justify the final notebook settings.
- Relationship to `NBMASTERFINAL.ipynb`: `modified`

### `notebooks/NB_final_report.ipynb`
- Purpose / question it tests: final within-trial ranking and root-cause diagnosis before the current master notebook was assembled.
- Main method: rank chosen configurations, summarize root causes, and export the best-scoring map settings.
- Key parameters:
  - top row `dir_outbound`
  - signal `thr90_smooth3`
  - `speed_thr=2.0`
  - `direction=outbound`
  - `n_bins=20`
  - `sigma=1.5`
- Main outputs/results files:
  - `output/0711_TW1/final_report/tables/ranked_configs.csv`
  - figure folder `output/0711_TW1/final_report/figures/`
  - map folder `output/0711_TW1/final_report/maps/`
- Important metrics reported:
  - top quality score `0.2297183563`
  - top row place-cell counts `100` in T1 and `42` in T2
- Short conclusion: if this notebook had been followed literally, the adopted method would be outbound-only `thr90_smooth3` with `20` bins.
- Relationship to `NBMASTERFINAL.ipynb`: `unresolved`

## Population / remapping / decoding notebooks

### `notebooks/NB5_preliminary_population_analyses.ipynb`
- Purpose / question it tests: whether population-level activity shows trial structure even if individual place fields look weak.
- Main method: ensemble overlap, PCA, RSA, and shared-arm population-vector correlation views; notebook explicitly mirrors `Master_Notebook_v4` cells.
- Key parameters: population summaries on matched cells.
- Main outputs/results files:
  - `output/0711_TW1/nb5_tables/preliminary_population_summary.csv`
  - `output/0711_TW1/nb5_tables/pca_summary.csv`
  - `output/0711_TW1/nb5_tables/ensemble_overlap_summary.csv`
  - `output/0711_TW1/nb5_figures/population_vector_correlation_shared_arms.png`
  - figure folder `output/0711_TW1/nb5_figures/`
- Important metrics reported:
  - Jaccard index `1.000`
  - PCA explained variance: PC1 `3.63%`, first 10 PCs `20.12%`
  - notebook hit an RSA print-path error in at least one cell
- Short conclusion: population-level differences are weak-to-moderate and not a strong selector for final place-cell settings.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB6_remapping_diagnostics.ipynb`
- Purpose / question it tests: how much of the cross-trial instability is real versus caused by registration choice, unreliable cells, or parameter settings.
- Main method: baseline shared-arm remapping on all matched cells, then subset by reliability and sweep speed/sigma/min-occupancy.
- Key parameters:
  - comparison set `all matched` vs `reliable (sh_r>=0.3)`
  - parameter sweep over `speed_thr`, `sigma`, and `min_occ`
- Main outputs/results files:
  - `output/0711_TW1/nb6_tables/remapping_metrics_baseline.csv`
  - `output/0711_TW1/nb6_tables/remapping_parameter_sweep.csv`
  - `output/0711_TW1/nb6_tables/remapping_registration_confidence_summary.csv`
  - `output/0711_TW1/nb6_tables/remapping_reliable_only_summary.csv`
  - figure folder `output/0711_TW1/nb6_figures/`
- Important metrics reported:
  - all matched cells: stable fraction `0.1367`, median cross-trial `r = 0.2008`
  - reliable subset `n=117`: stable fraction `0.1795`, median `r = 0.1994`
  - sigma sweep: stability climbs from `0.0564` at `sigma=0.5` to `0.3559` at `sigma=3.0`
- Short conclusion: remapping is modest, and smoothing strongly inflates apparent stability.
- Relationship to `NBMASTERFINAL.ipynb`: `unresolved`

### `notebooks/NB_population_decoding_test.ipynb`
- Purpose / question it tests: can position be decoded better from alternative neural signals even when place maps look noisy.
- Main method: within-trial and cross-trial decoding, confusion matrices, and neuron-count curves for four signal variants.
- Key parameters:
  - `baseline_S`
  - `raw_pos_S`
  - `smooth_S`
  - `rectified_C`
- Main outputs/results files:
  - `output/0711_TW1/nb_decode_tables/decoding_summary.csv`
  - `output/0711_TW1/nb_decode_tables/decoding_by_signal_variant.csv`
  - `output/0711_TW1/nb_decode_figures/decoding_accuracy_by_signal_variant.png`
  - `output/0711_TW1/nb_decode_figures/decoding_error_by_signal_variant.png`
  - `output/0711_TW1/nb_decode_figures/confusion_matrix_best_variant.png`
  - `output/0711_TW1/nb_decode_figures/train_vs_test_decoding_curves.png`
  - `output/0711_TW1/nb_decode_figures/neuron_count_vs_decoding_accuracy.png`
- Important metrics reported:
  - baseline `within_T1_acc = 0.1258`
  - `smooth_S within_T1_acc = 0.2308`, best cross-trial accuracy `0.029`
  - `rectified_C within_T1_acc = 0.2575`, best within-trial decoding
- Short conclusion: alternative signals decode position much better than the baseline thresholded `S`.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

### `notebooks/NB_stable_cell_benchmark (3).ipynb`
- Purpose / question it tests: maximize a "stable cell" yield under many different criteria, including occupancy-matched and decoder summaries.
- Main method: large stability sweep with explicit inflation diagnostics.
- Key parameters:
  - configuration rows such as `occ_0.5`, `pc_lax`, `pc_SI_only`, `min_sh_0.4`, `pthr_95`
- Main outputs/results files:
  - `output/0711_TW1/benchmark/tables/all_configs_full.csv`
  - `output/0711_TW1/benchmark/tables/all_configs_ranked.csv`
  - `output/0711_TW1/benchmark/tables/top_configs.csv`
  - `output/0711_TW1/benchmark/tables/armwise_stability.csv`
  - `output/0711_TW1/benchmark/tables/decoder_summary.csv`
  - `output/0711_TW1/benchmark/tables/rf_decoder_summary.csv`
  - `output/0711_TW1/benchmark/tables/effect_sizes.csv`
  - `output/0711_TW1/benchmark/tables/occ_matched_summary.csv`
  - `output/0711_TW1/benchmark/tables/subgroup_stability.csv`
  - figure folder `output/0711_TW1/benchmark/figures/`
- Important metrics reported:
  - top rows report stable fractions around `0.909` to `1.0`
  - top rows also carry `inflation_flag=True`
  - `median_r_cross` is often near `0.999`, which is not believable as a biological summary
- Short conclusion: excellent as a stress test for metric inflation, not safe as evidence for a final biological claim.
- Relationship to `NBMASTERFINAL.ipynb`: `dropped`

## Duplicate / stale notebook copies

### `notebooks/(1)NB3_alignment_registration_qc.ipynb`
- Purpose / question it tests: appears to be a copy snapshot of `NB3_alignment_registration_qc.ipynb`.
- Main method: likely same alignment/registration QC path.
- Key parameters: unclear / not separately audited.
- Main outputs/results files: unclear / not found as unique exports.
- Important metrics reported: unclear / not separately verified.
- Short conclusion: treat as duplicate/stale unless a future diff shows otherwise.
- Relationship to `NBMASTERFINAL.ipynb`: `duplicate/stale`

### `notebooks/(1)NB5_preliminary_population_analyses.ipynb`
- Purpose / question it tests: appears to be a copy snapshot of `NB5_preliminary_population_analyses.ipynb`.
- Main method: likely same PCA/RSA/population summary path.
- Key parameters: unclear / not separately audited.
- Main outputs/results files: unclear / not found as unique exports.
- Important metrics reported: unclear / not separately verified.
- Short conclusion: treat as duplicate/stale unless a future diff shows otherwise.
- Relationship to `NBMASTERFINAL.ipynb`: `duplicate/stale`

### `notebooks/(1)NB6_remapping_diagnostics.ipynb`
- Purpose / question it tests: appears to be a copy snapshot of `NB6_remapping_diagnostics.ipynb`.
- Main method: likely same baseline/remapping parameter-sweep path.
- Key parameters: unclear / not separately audited.
- Main outputs/results files: unclear / not found as unique exports.
- Important metrics reported: unclear / not separately verified.
- Short conclusion: treat as duplicate/stale unless a future diff shows otherwise.
- Relationship to `NBMASTERFINAL.ipynb`: `duplicate/stale`

# Place-Cell Experiment Log

This file logs every notebook that materially tests place-cell detection, neural signal processing, pooled vs per-trial maps, remapping subset choice, or novelty-arm interpretation.

Rules used here:
- exact numbers are taken from notebook printed output or saved tables when available
- if a result artifact is reused or overwritten by another notebook, that is stated explicitly
- if something is unclear, it is marked `unclear / not found`

## 1. Reference point: current final workflow

### `notebooks/NBMASTERFINAL.ipynb`

- Exact method tested:
  - pooled T1+T2 place-cell detection on shared arms only
  - signal = `smooth5thr90`
  - final comparison set = matched cells with `SH-r >= 0.3` on pooled shared-arm maps
- Exact parameters:
  - matched neurons: `958`
  - speed threshold in final pooled analysis: `5.0 cm/s`
  - `N_BINS = 10`
  - spatial `SIGMA = 1.5`
  - `MIN_OCC_FRAC = 0.25`
  - pooled minimum occupancy: `24.26 s/bin`
  - remapping minimum occupancy: `11.94 s/bin`
  - shuffles: `100`
  - final signal builder: smooth then threshold at per-neuron 90th percentile
- Output/result files:
  - writes to `output/0711_TW1/placecells_final/`
  - note: this folder is also reused by `NB_placecell_criteria.ipynb`, so artifact attribution is mixed
- Reported results:
  - eligible: `958`
  - `SH-r >= 0.3`: `354`
  - `SI shuffle-sig`: `132`
  - `Peak >= 0.3 Hz`: `33`
  - `Traversal >= 20%`: `16`
  - `Contiguous field`: `16`
  - final summary: `Lax = 354 (37.0%)`, `Full = 16 (1.7%)`
  - cross-trial median `r = +0.6546`
  - stable among 354 pooled SH-selected cells: `346`
- Conclusion:
  - the final notebook gets a moderate pooled lax count but a very low strict count
  - it then reports very high shared-arm stability because it evaluates only the pooled SH-selected subset
- Supports or conflicts with itself:
  - this is the current reference method
- What it implies about low place-cell counts:
  - if by "place-cell count" you mean strict cells, the main loss happens after SH filtering, SI significance, peak filtering, and traversal filtering
  - if you mean overall spatial neurons, `b3` and `b4` are being excluded from the final count

## 2. Early CNMF / thresholding experiments

### `notebooks/cnmf_diagnostic.ipynb`

- Exact method tested:
  - inspect `S` value distribution, event-like run lengths, and threshold scans
- Exact parameters:
  - threshold scan targeted roughly `2 Hz` mean event rate
- Output/result files:
  - no unique saved artifact found
- Reported results:
  - Trial 1 positive-value median threshold: `34.8062`
  - Trial 2 positive-value median threshold: `20.5155`
  - `S` labeled "MODERATELY SPARSE"
  - run-length median `1` frame, 90th percentile `2` frames
- Conclusion:
  - `S` looks event-like but still has enough small positive values that thresholding was considered necessary
- Supports or conflicts with `NBMASTERFINAL`:
  - supports thresholding `S`
  - conflicts with a single pooled threshold philosophy because it recommends different thresholds for T1 and T2
- What it implies about low place-cell counts:
  - if those thresholds are too strict, counts will drop
  - if per-trial thresholds differ a lot, T1 vs T2 fairness becomes a problem

### `notebooks/A_diagnostic.ipynb`

- Exact method tested:
  - early `A`-matrix registration and thresholded `S` event matrices
- Exact parameters:
  - registration threshold `0.6`
  - `S` threshold around the `50th percentile` of positive values
- Output/result files:
  - unclear / not found
- Reported results:
  - matched pairs at `thr = 0.6`: `591`
  - median footprint correlation `0.7652`
  - median centroid distance `6.9 px`
  - amplitude thresholds: `T1 = 34.81`, `T2 = 26.92`
  - post-threshold mean rates: `T1 = 1.87 Hz`, `T2 = 1.60 Hz`
- Conclusion:
  - registration is feasible, but this was an early version with fewer matches and larger apparent shifts
- Supports or conflicts with `NBMASTERFINAL`:
  - supports thresholding and footprint-based matching
  - conflicts with later higher-quality registration results
- What it implies about low place-cell counts:
  - moderate thresholding was already pushing the signal toward sparsity

## 3. Session quality and occupancy experiments

### `notebooks/NB1_data_quality_diagnostics.ipynb`

- Exact method tested:
  - DLC cleaning, neural-time alignment, speed filtering, occupancy accounting
- Exact parameters:
  - `FPS = 20`
  - `LIK_THRESH = 0.9`
  - `MAX_JUMP_PX = 50`
  - `MAX_GAP = 5`
  - base movement threshold around `speed >= 2 cm/s`
- Output/result files:
  - `output/0711_TW1/nb1_tables/session_quality_summary.csv`
  - `output/0711_TW1/nb1_tables/occupancy_per_arm.csv`
  - `output/0711_TW1/nb1_figures/`
- Reported results:
  - T1 final mask `50.5%`, usable `746.4 s`
  - T2 final mask `54.5%`, usable `844.5 s`
  - Trial 2 occupancy:
    - `stem = 175.2 s`
    - `b1 = 90.1 s`
    - `b2 = 77.95 s`
    - `b3 = 321.10 s`
    - `b4 = 174.35 s`
- Conclusion:
  - the data are usable, but Trial 2 spends a lot of time on novel arms
- Supports or conflicts with `NBMASTERFINAL`:
  - supports the DLC-cleaning path
  - conflicts with the final shared-arm-only biological summary, because much of Trial 2 behavior is outside the counted branches
- What it implies about low place-cell counts:
  - shared-arm occupancy in Trial 2 is reduced because novelty arms absorb exploration time

## 4. Single-trial place-cell experiments

### `notebooks/NB2_single_trial_place_cell_diagnostics.ipynb`

- Exact method tested:
  - per-trial place-cell calling after matching neurons across trials
- Exact parameters:
  - matched neurons: `958`
  - place-cell labels: `Non-spatial`, `Candidate PC`, `Reliable PC`
  - split-half reliability used as the main within-trial ceiling measure
- Output/result files:
  - `output/0711_TW1/nb2_tables/single_trial_placecell_quality.csv`
  - `output/0711_TW1/nb2_figures/`
- Reported results:
  - T1:
    - `944` non-spatial
    - `10` candidate
    - `4` reliable
  - T2:
    - `951` non-spatial
    - `5` candidate
    - `2` reliable
  - reliable in both trials: `0 / 958`
  - median split-half:
    - stem: T1 `-0.067`, T2 `-0.064`
    - b1: T1 `-0.064`, T2 `-0.089`
    - b2: T1 `-0.054`, T2 `-0.046`
- Conclusion:
  - single-trial place-cell detection is too weak to support remapping by itself
- Supports or conflicts with `NBMASTERFINAL`:
  - supports later pooling across T1 and T2
  - conflicts with any claim that strong place-cell structure is obvious at the single-trial level
- What it implies about low place-cell counts:
  - one main cause is simply low within-trial reliability under strict single-trial analysis

## 5. Threshold asymmetry and signal-audit experiments

### `notebooks/NB_neural_signal_processing_audit.ipynb`

- Exact method tested:
  - compare raw positive `S`, baseline thresholded `S`, pooled-threshold `S`, smoothed `S`, and rectified `C`
  - measure threshold asymmetry and trial consistency
- Exact parameters:
  - baseline thresholding uses per-neuron `p90`
  - pooled-threshold variant uses a shared threshold per matched neuron across T1 and T2
- Output/result files:
  - `output/0711_TW1/nb_audit_tables/S_threshold_audit.csv`
  - `output/0711_TW1/nb_audit_tables/signal_variant_comparison.csv`
  - `output/0711_TW1/nb_audit_tables/neural_signal_summary.csv`
  - `output/0711_TW1/nb_audit_tables/C_vs_S_comparison.csv`
  - `output/0711_TW1/nb_audit_figures/`
- Reported results:
  - median `T2/T1 threshold ratio = 0.810`
  - `S raw+` nonzero fraction: T1 `18.58%`, T2 `15.88%`
  - `S baseline thr`: T1 `1.86%`, T2 `1.59%`
  - `S pooled thr`: T1 `2.22%`, T2 `1.24%`
  - `S smooth`: T1 `86.51%`, T2 `84.11%`
  - `C rectified`: T1 `54.54%`, T2 `54.20%`
- Conclusion:
  - threshold asymmetry is real
  - the notebook gives mixed messages: it says baseline `S` is "adequate" in one summary, but also says signal processing likely explains the low stable-cell fraction
- Supports or conflicts with `NBMASTERFINAL`:
  - supports the final remapping decision to use pooled per-neuron thresholds across T1 and T2
  - conflicts with the continued use of hard-thresholded `S` as the main pooled place-cell signal
- What it implies about low place-cell counts:
  - aggressive thresholding is a likely contributor
  - cross-trial fairness is improved by pooled thresholding but that does not rescue within-trial sparsity

## 6. Broad `S`-pipeline optimization experiments

### `notebooks/NB_s_pipeline.ipynb`

- Exact method tested:
  - large sweep over `S` variants, thresholds, and map settings
- Exact parameters:
  - ranking focused on within-trial metrics
  - top-ranked settings used `speed = 2.0`, `n_bins = 30`, `sigma = 1.5`, `min_occ = 0.1`, `pc_crit = SI_and_sh`
- Output/result files:
  - `output/0711_TW1/s_pipeline/tables/all_configs_ranked.csv`
  - `output/0711_TW1/s_pipeline/figures/`
- Reported results:
  - top config: `sv_pthr_50`, `quality_score = 0.183679`
  - baseline `pthr_90`: `quality_score = 0.156857`
  - `sv_raw_S`: `0.182855`
  - `sv_pthr_95`: `0.163907`
- Conclusion:
  - in this sweep, lower thresholding or raw/clipped `S` outperformed the baseline `pthr_90`
- Supports or conflicts with `NBMASTERFINAL`:
  - conflicts with the final choice of `smooth5thr90`
- What it implies about low place-cell counts:
  - strict high-percentile thresholding probably suppresses recoverable spatial structure

## 7. Direct signal-variant comparison experiments

### `notebooks/NB_spatial_map_signal_comparison.ipynb`

- Exact method tested:
  - thresholded `S` vs raw positive `S` vs smoothed `S` vs binary `S` vs rectified `C`
- Exact parameters:
  - variants:
    - `A_thr_S`
    - `B_raw_S`
    - `C_smooth_S`
    - `D_binary_S`
    - `E_rect_C`
- Output/result files:
  - `output/0711_TW1/nb_signal_map_tables/place_cell_counts_by_variant.csv`
  - `output/0711_TW1/nb_signal_map_tables/split_half_by_signal_variant.csv`
  - `output/0711_TW1/nb_signal_map_tables/SI_by_signal_variant.csv`
  - `output/0711_TW1/nb_signal_map_tables/parameter_sweep_signal_map_quality.csv`
  - `output/0711_TW1/nb_signal_map_tables/occupancy_restricted_summary.csv`
  - `output/0711_TW1/nb_signal_map_figures/`
- Reported results:
  - reliable place-cell counts:
    - thresholded `S`: T1 `62`, T2 `83`
    - raw `S`: T1 `99`, T2 `126`
    - smooth `S`: T1 `146`, T2 `203`
    - binary `S`: T1 `54`, T2 `62`
    - rectified `C`: T1 `248`, T2 `308`
  - signal map quality ranking:
    - best mean split-half: `B: Raw+ S`, mean SH `-0.027`
    - worst: `A: Thr S (baseline)`, mean SH `-0.066`
- Conclusion:
  - thresholded `S` is the weakest major signal variant tested here
- Supports or conflicts with `NBMASTERFINAL`:
  - strongly conflicts with the final main signal choice
- What it implies about low place-cell counts:
  - this is the single strongest repo-based argument that signal construction is lowering counts

## 8. Pooled-vs-single-trial place-field experiments

### `notebooks/NB_pooled_placefields.ipynb`

- Exact method tested:
  - pool T1 and T2 within session and sweep bin counts
- Exact parameters:
  - speed threshold `2.0 cm/s`
  - tested bin counts: `5, 8, 10, 12, 15, 20, 25, 30, 40`
- Output/result files:
  - `output/0711_TW1/pooled_placecells/tables/bin_sweep_results.csv`
  - `output/0711_TW1/pooled_placecells/figures/`
- Reported results:
  - pooled running time: `1591 s`
  - best `frac_sh03`: `0.410` at `5` bins
  - highest `n_pc`: `193` at `10` bins
  - notebook recommendation: `5` bins
  - stated improvement from pooling: about `+0.100` in `frac_sh03` relative to earlier single-trial values
- Conclusion:
  - pooling clearly helps
  - bin choice is a tradeoff between reliability and count
- Supports or conflicts with `NBMASTERFINAL`:
  - supports pooling
  - partially conflicts with final fixed `10` bins, because the notebook itself recommends `5`
- What it implies about low place-cell counts:
  - per-trial analysis is too weak
  - finer shared-axis resolution can reduce counts

## 9. Criterion-funnel experiments

### `notebooks/NB_placecell_criteria.ipynb`

- Exact method tested:
  - literature-style place-cell funnel with `all`, `outbound`, and `inbound` conditions
  - criteria: SH-only lax, SI+SH moderate, full all-criteria
- Exact parameters:
  - output folder: `output/0711_TW1/placecells_final/`
  - conditions: `all`, `outbound`, `inbound`
- Output/result files:
  - printed output confirms save to `output/0711_TW1/placecells_final/`
  - `criteria_comparison/6_funnel.png`
  - maps `9_all_lax.png`, `9_outbound_lax.png`, `9_inbound_lax.png`
  - current `condition_summary.csv` in that folder may have been overwritten later by `NBMASTERFINAL`
- Reported results from notebook output:
  - `all`:
    - run time `1590.8 s`
    - eligible `1281`
    - `SH-r >= 0.3`: `529`
    - `SI shuffle-sig`: `320`
    - moderate `121`
    - full `74`
    - `frac_sh03 = 0.413`
  - `outbound`:
    - `508` lax
    - `109` moderate
    - `31` full
  - `inbound`:
    - `560` lax
    - `118` moderate
    - `41` full
- Conclusion:
  - the criterion funnel was built here
  - direction matters, and `all` is not the only reasonable condition
- Supports or conflicts with `NBMASTERFINAL`:
  - supports the funnel idea
  - conflicts with the final claim that direction splitting is not meaningful
- What it implies about low place-cell counts:
  - changing the criterion stack can radically change the strict count
  - direction pooling may hide directional place fields

## 10. Reliability-first map-quality experiments

### `notebooks/NB_map_quality.ipynb`

- Exact method tested:
  - reliability-first ranking over signal, direction, speed, bins, and criterion variants
- Exact parameters:
  - many configurations, all within-trial
- Output/result files:
  - `output/0711_TW1/map_quality/tables/all_configs_ranked.csv`
  - `output/0711_TW1/map_quality/tables/final_ranking.csv`
  - `output/0711_TW1/map_quality/tables/factor_effects.csv`
  - `output/0711_TW1/map_quality/figures/`
- Reported results:
  - best overall: `pthr_95`, `signal=thr_S`, `direction=all`, `speed=2.0`, `n_bins=30`, `sigma=1.5`, `pc_crit=SI_and_sh`
  - `quality_score = 0.257576`
  - best reliability row included `combo_inbound_smooth` with T1 SH `0.027`
- Conclusion:
  - in this notebook, `pthr_95` looked like the most conservative and defensible within-trial choice
- Supports or conflicts with `NBMASTERFINAL`:
  - conflicts with `smooth5thr90`, `n_bins=10`, `speed=5`
- What it implies about low place-cell counts:
  - the final notebook did not choose the setting this notebook ranked best

## 11. Within-trial benchmark experiments

### `notebooks/NB_within_trial_benchmark.ipynb`

- Exact method tested:
  - wide benchmark with explicit inflation checks
- Exact parameters:
  - many variants across signal, bins, criterion, and direction
- Output/result files:
  - `output/0711_TW1/within_trial_benchmark/tables/all_configs_ranked.csv`
  - `output/0711_TW1/within_trial_benchmark/tables/final_ranking.csv`
  - `output/0711_TW1/within_trial_benchmark/tables/factor_effects.csv`
  - `output/0711_TW1/within_trial_benchmark/tables/decoder_results.csv`
- Reported results:
  - top rows include:
    - `pc_lax`, inflation `True`
    - `combo_liberal`, inflation `True`
    - `pc_sh_only`, inflation `False`
    - `combo_C_smooth`, inflation `False`
    - `bins_20`, inflation `False`
    - `pthr_50`, inflation `False`
- Conclusion:
  - high place-cell yield can be achieved artificially
  - non-inflated alternatives still differ from the final notebook
- Supports or conflicts with `NBMASTERFINAL`:
  - supports caution
  - does not cleanly support the exact final settings
- What it implies about low place-cell counts:
  - some low counts may reflect conservative settings, but some higher counts in the repo are clearly inflated and should not be used

## 12. Final within-trial report

### `notebooks/NB_final_report.ipynb`

- Exact method tested:
  - final within-trial diagnostic shortlist
- Exact parameters:
  - within-trial only, no cross-trial comparison
  - top configs mostly use `20` bins
- Output/result files:
  - `output/0711_TW1/final_report/tables/ranked_configs.csv`
  - `output/0711_TW1/final_report/figures/`
  - `output/0711_TW1/final_report/maps/`
- Reported results:
  - baseline:
    - T1 `74` PCs (`5.8%`), SH `-0.053`, frac0.3 `0.29`, decoding `0.724`
    - T2 `27` PCs (`2.0%`), SH `0.013`
  - best quality pipeline:
    - `dir_outbound`
    - `variant = thr90_smooth3`
    - `speed_thr = 2.0`
    - `direction = outbound`
    - `n_bins = 20`
    - `sigma = 1.5`
    - T1 `100` PCs, T2 `42` PCs
    - `quality_score = 0.229718`
  - highest reliability pipeline:
    - `bins_5`
    - T1 SH `0.039`, frac0.3 `0.48`
- Conclusion:
  - the notebook argues that split-half reliability stays near zero even in the best pipeline
  - it recommends focusing on decoding if coverage is uneven
- Supports or conflicts with `NBMASTERFINAL`:
  - conflicts with the final `speed=5`, `direction=all`, `n_bins=10` pipeline
- What it implies about low place-cell counts:
  - the repo's own report favors milder movement filtering and direction splitting over the current final settings

## 13. Decoding as external validation

### `notebooks/NB_population_decoding_test.ipynb`

- Exact method tested:
  - decode position using different neural signal representations
- Exact parameters:
  - signal variants:
    - `baseline_S`
    - `raw_pos_S`
    - `smooth_S`
    - `rectified_C`
- Output/result files:
  - `output/0711_TW1/nb_decode_tables/decoding_summary.csv`
  - `output/0711_TW1/nb_decode_tables/decoding_by_signal_variant.csv`
  - `output/0711_TW1/nb_decode_figures/`
- Reported results:
  - within-T1 accuracy:
    - baseline `0.1258`
    - raw positive `0.1534`
    - smooth `0.2308`
    - rectified `C` `0.2575`
  - cross-trial accuracy remains weak:
    - best `0.0290` for `smooth_S`
- Conclusion:
  - spatial information exists
  - baseline thresholded `S` is not the best representation for decoding
- Supports or conflicts with `NBMASTERFINAL`:
  - conflicts with the final main signal choice
- What it implies about low place-cell counts:
  - if decoding improves greatly under alternative signals, the low place-cell count is not purely biological

## 14. Remapping-diagnostic experiments relevant to place-cell selection

### `notebooks/NB6_remapping_diagnostics.ipynb`

- Exact method tested:
  - remapping on all matched cells vs reliable-only cells
  - parameter sweep for speed, sigma, minimum occupancy, percentile threshold
- Exact parameters:
  - matched neurons: `958`
  - reliable-only subset from inline `SH-r >= 0.3 in both`: `117`
- Output/result files:
  - `output/0711_TW1/nb6_tables/remapping_metrics_baseline.csv`
  - `output/0711_TW1/nb6_tables/remapping_reliable_only_summary.csv`
  - `output/0711_TW1/nb6_tables/remapping_parameter_sweep.csv`
- Reported results:
  - baseline stable fraction: `13.7%`
  - reliable-only stable fraction: `17.9%`
  - parameter sweep:
    - speed best at `5.0`, stable `14.6%`
    - sigma best at `3.0`, stable `35.6%`
    - min occupancy best at `0.5`, stable `14.5%`
    - threshold best at `95.0`, stable `15.3%`
  - root-cause statement from notebook:
    - single-trial field reliability is the main bottleneck
- Conclusion:
  - most cells do not look stably mapped under broad evaluation
  - smoothing can inflate stability
- Supports or conflicts with `NBMASTERFINAL`:
  - conflicts strongly with the final `97.7%` stable-on-selected-cells result
- What it implies about low place-cell counts:
  - the low stable-cell count is driven more by weak within-trial reliability than by registration failure
  - if only pooled-selected cells are reported, the biological picture changes a lot

## 15. Novel-arm analysis status

### `notebooks/NB1_data_quality_diagnostics.ipynb`

- Exact method tested:
  - occupancy on all arms
- Reported result:
  - Trial 2 spends `58.67%` of valid occupancy on novel arms `b3 + b4`
- Conclusion:
  - novelty behavior is a major component of the session
- Supports or conflicts with `NBMASTERFINAL`:
  - conflicts with the final omission of novel-arm place-cell analysis
- What it implies about low place-cell counts:
  - total Trial 2 spatial coding is being undercounted if novel-arm fields exist

### `notebooks/NBMASTERFINAL.ipynb`

- Exact method tested:
  - novel arms are linearized but not included in final shared-arm place-cell / remapping metrics
- Conclusion:
  - the repo has novelty geometry but not a finished novelty place-cell analysis
- What it implies about low place-cell counts:
  - the final count is a shared-arm count, not a total Trial 2 place-cell count

## 16. Overall interpretation from the experiment log

The most consistent messages across the experimental notebooks are:
- single-trial place-cell counts are genuinely low
- pooling T1 and T2 helps a lot
- thresholded `S` is usually not the best-performing signal representation
- signal choice matters more than simple geometric transforms
- shared-arm-only analysis leaves out a large part of Trial 2
- the final notebook's very high remapping stability depends heavily on evaluating a preselected pooled-stable subset

The strongest notebook-level evidence for low place-cell counts points to:
- aggressive `S` thresholding
- smoothing plus thresholding order
- high speed threshold in the final pooled analysis
- coarse final binning
- strict occupancy and traversal filters
- exclusion of `b3` and `b4` from the final biological count

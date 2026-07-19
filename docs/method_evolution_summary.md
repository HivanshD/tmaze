# Method Evolution Summary

This file answers the high-level "how did the project get here?" questions using the experimental notebooks and exported result tables.

## 1. What method did the project start with?

The project started as an integrated notebook workflow in `notebooks/Master_Notebook.ipynb` and then `notebooks/Master_Notebook_v4.ipynb`. That early method did the whole stack in one place:
- clean DLC trajectories and align them to neural time
- threshold CNMF-E `S`
- register cells across trials with spatial footprints
- draw a shared T-maze geometry by hand
- compare T1 and T2 on shared arms using arm-wise remapping maps

The most concrete artifact of that stage is `notebooks/results/summary_mini.csv`, where the old pipeline reported:
- `958` matched neurons
- median cross-trial Pearson `-0.053`
- stable fraction `4.7%`
- remapped fraction `94.5%`

So the project began from a biologically harsh answer: registration looked fine, but shared-arm remapping looked strongly unstable.

## 2. What problems were discovered?

The later notebooks repeatedly uncovered five problems.

### A. Raw geometry did not align well across trials
- `NB4_linearization_polyline_qc.ipynb` exported `linearization_qc_summary.csv` showing very large endpoint mismatches:
  - stem `66.99 cm`
  - `b1 111.16 cm`
  - `b2 67.34 cm`
- `polyline_length_qc.csv` also showed cross-trial length mismatch, especially `b1 35.99%`.

Interpretation: T1 and T2 could not be compared safely in raw pixel space.

### B. Single-trial place fields were too weak
- `NB2_single_trial_place_cell_diagnostics.ipynb` found only `4/958` reliable T1 cells, `2/958` reliable T2 cells, and `0/958` reliable in both.

Interpretation: a strict per-trial place-cell pipeline did not leave enough cells for remapping.

### C. Trial-specific threshold asymmetry contaminated matched-cell comparisons
- `NB3_alignment_registration_qc.ipynb` exported `alignment_registration_summary.csv`.
- Median footprint overlap was strong (`0.872`) and centroid distance was small (`2.1 px`), but median threshold ratio `T2/T1` was `0.81`.

Interpretation: registration was not the main problem; signal scaling differed across trials.

### D. Smoothing and map construction could inflate apparent stability
- `NB6_remapping_diagnostics.ipynb` exported `remapping_parameter_sweep.csv`.
- Stable fraction changed from `0.0564` at `sigma=0.5` to `0.3559` at `sigma=3.0`.

Interpretation: map smoothness alone could make the same data look much more "stable."

### E. The signal representation mattered more than expected
- `NB_spatial_map_signal_comparison.ipynb` exported `place_cell_counts_by_variant.csv`.
- Reliable-cell counts were much higher for `smooth_S` and especially `rectified_C` than for thresholded `S`.
- `NB_population_decoding_test.ipynb` exported `decoding_summary.csv`, where within-trial decoding improved from `0.1258` for baseline `S` to `0.2308` for `smooth_S` and `0.2575` for `rectified_C`.

Interpretation: the baseline thresholded-`S` path was conservative and may be suppressing real spatial structure.

## 3. What methods were tested to fix them?

The repository tested four main families of fixes.

### A. Better alignment / linearization
- `NB_topological_linearization.ipynb`: first branch-topology approach with methods `A/B/C`
- `NB_linearization_v3.ipynb`: separate native-space T1/T2 polylines plus sticky method `C`
- `NB_alignment_optimization.ipynb`: translation, rigid, similarity, affine transforms
- `NB_alignment_fix_and_remapping_recovery.ipynb`: stronger transforms plus alternate arm correspondences
- `NB_linearization_stress_test.ipynb`: sticky vs non-sticky vs normalized vs PCA 1D linearization

### B. Fairer or more permissive signal processing
- `cnmf_diagnostic.ipynb`: characterize `S`
- `A_diagnostic.ipynb`: early `A`-matrix matching plus simple thresholded `E`
- `NB_s_pipeline.ipynb`: percentile threshold sweeps and map-quality ranking
- `NB_neural_signal_processing_audit.ipynb`: pooled-threshold `S`, `C` vs `S`, event survival
- `NB_spatial_map_signal_comparison.ipynb`: thresholded `S`, raw `S`, smoothed `S`, binary `S`, rectified `C`

### C. Pooling and criteria redesign
- `NB_pooled_placefields.ipynb`: pool T1+T2 within session, sweep bins
- `NB_placecell_criteria.ipynb`: build the `lax/mod/full` funnel and direction conditions
- `NB_map_quality.ipynb`: reliability-first ranking
- `NB_within_trial_benchmark.ipynb`: wide benchmark with `inflation_flag`
- `NB_final_report.ipynb`: shortlist the report-preferred method

### D. Remapping-specific diagnostics
- `NB6_remapping_diagnostics.ipynb`: compare all matched vs reliable-only cells and sweep sigma/speed/min-occ
- `NB_stable_cell_benchmark (3).ipynb`: maximize stable-cell yield, then expose inflated configurations

## 4. Which methods survived into `NBMASTERFINAL.ipynb`?

Three pieces clearly survived.

### A. Geometry from `NB_linearization_v3.ipynb`
The final notebook keeps:
- separate T1 and T2 manual polylines in native trial coordinates
- stem-based px-to-cm calibration
- sticky/hysteresis branch assignment (`linearize_C`)
- a shared 1D position built from `stem`, `b1`, and `b2`

### B. Registration from `NB3_alignment_registration_qc.ipynb`
The final notebook keeps:
- matched-cell registration from CNMF footprints
- the same strong registration regime that produced `958` matches with median overlap `0.872`

### C. The pooled-place-field logic from `NB_pooled_placefields.ipynb` and `NB_placecell_criteria.ipynb`
The final notebook keeps:
- pooled T1+T2 place-field screening on shared arms
- split-half reliability as the main first-pass gate
- the `lax/mod/full` place-cell funnel idea

But it modifies the exact settings:
- `NBMASTERFINAL` uses `speed>=5 cm/s`
- `smooth5 -> threshold 90th percentile`
- `10` shared-axis bins
- all directions pooled

It also adopts one idea from `NB_neural_signal_processing_audit.ipynb`:
- pooled per-neuron thresholds for the later remapping comparison

## 5. Which experimental results conflict with the final notebook?

Several important ones.

### A. `NB_final_report.ipynb` does not pick the final method
- `ranked_configs.csv` chose outbound `thr90_smooth3`, `speed=2`, `20` bins.
- `NBMASTERFINAL` instead uses all directions, `speed=5`, `smooth5->thr90`, `10` bins.

### B. `NB_map_quality.ipynb` would have chosen `pthr_95` with `30` bins
- `final_ranking.csv` ranked `pthr_95` first.
- The final notebook does not use that signal or that binning.

### C. `NB_spatial_map_signal_comparison.ipynb` and `NB_population_decoding_test.ipynb` both favor alternative signals
- `smooth_S` and `rectified_C` consistently outperform thresholded `S`.
- The final notebook still uses thresholded `S`.

### D. `NB_linearization_stress_test.ipynb` slightly favors non-sticky assignment
- `B_no_sticky` gave `123` reliable-both and `8` stable cells vs sticky baseline `111` and `5`.
- The final notebook still uses sticky method `C`.

### E. `NB6_remapping_diagnostics.ipynb` reports only modest stability
- all matched stable fraction `0.1367`
- reliable subset stable fraction `0.1795`
- final notebook reports `346/354 = 97.7%` stable

This is the biggest conflict in the repo. The difference is mostly methodological:
- `NB6` evaluates all matched cells or a trial-defined reliable subset
- `NBMASTERFINAL` first selects cells that are pooled-stable on the shared axis, then asks how stable they are across trials

So the final remapping result is not directly comparable to the earlier diagnostics.

## 6. What should be changed next?

The next changes should preserve the final notebook's strongest part, which is the geometry, while re-testing the weaker part, which is the place-map signal and remapping selection logic.

### Priority 1: keep the current linearization, re-run signal alternatives
Use the `NB_linearization_v3.ipynb` / `NBMASTERFINAL.ipynb` geometry, then compare:
- thresholded `S` (current)
- smoothed positive `S`
- rectified `C`

The best evidence for this comes from:
- `output/0711_TW1/nb_signal_map_tables/place_cell_counts_by_variant.csv`
- `output/0711_TW1/nb_decode_tables/decoding_summary.csv`

### Priority 2: re-evaluate remapping on more than one comparison set
At minimum report:
- all `958` matched cells
- cells significant in either trial
- pooled shared-axis stable cells (the current final subset)

This addresses the biggest interpretability problem in `NBMASTERFINAL`.

### Priority 3: replace or at least sensitivity-test the occupancy rule
`NBMASTERFINAL` uses a very strict pooled occupancy floor (`24.26 s/bin` in the exported final summary). That should be compared against lighter occupancy thresholds already explored in the experimental notebooks.

### Priority 4: explicitly analyze novel arms `b3` and `b4`
`NB1_data_quality_diagnostics.ipynb` shows Trial 2 spends a large amount of time there, but the final notebook excludes those arms from the main remapping/place-cell summary.

### Priority 5: resolve sticky vs non-sticky linearization with the final signal path
`NB_linearization_stress_test.ipynb` left a live alternative open. It should be re-tested under the same exact signal/criteria path as `NBMASTERFINAL`.

## 7. Which method is most defensible for PI / lab meeting?

If the requirement is "present something today from the current repo," the most defensible story is a hybrid:

### Use `NBMASTERFINAL.ipynb` for geometry and matched-cell alignment
This is the strongest part of the repository:
- registration is solid
- linearization is explicit and interpretable
- stem-anchored shared-arm alignment is easy to explain

### Use `NB6_remapping_diagnostics.ipynb` as the caveat notebook
This prevents over-claiming remapping stability:
- it shows what happens on broader comparison sets
- it demonstrates that smoothing can inflate stability

### Present the signal-choice issue openly
Show that:
- thresholded `S` is the current conservative choice
- `smooth_S` and `rectified_C` often perform better in exploratory notebooks
- this is still an unresolved analysis choice, not a settled biological result

So the most defensible PI-meeting method is:
- current `NBMASTERFINAL` geometry and registration
- pooled shared-arm analysis for a first-pass place-cell summary
- remapping presented with explicit sensitivity caveats from `NB6`
- a clear statement that signal choice and novelty-arm analysis are the next method decisions to finalize

That position is stronger than either extreme:
- stronger than the old `Master_Notebook_v4` path, which was too unstable
- safer than taking the `NBMASTERFINAL` remapping percentage at face value without the earlier caveat notebooks

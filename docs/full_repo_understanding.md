# Full Repository Understanding

This file is a repo-grounded orientation guide for the T-maze place-cell project. It is based on the actual folders, notebooks, scripts, and exported artifacts currently present in the repository on 2026-05-02.

## 1. High-level summary

The repository is a notebook-driven CA1 calcium imaging analysis project built around one main session, `0711_TW1`, with additional older or partial material for `0703_Peptide`, `0714_Saline`, and `0825_Saline`.

The central biological problem is:
- detect place cells from CNMF-E / CaImAn outputs (`S`, `C`, `A`)
- align those cells and the animal's position across two T-maze trials
- compare shared-arm spatial coding between Trial 1 and Trial 2
- understand novelty-related activity on Trial 2 novel arms `b3` and `b4`

The current "final" workflow is in `notebooks/NBMASTERFINAL.ipynb`. All other notebooks are method-development notebooks that test pieces of the pipeline.

## 2. Folder structure

```text
tmaze_2/
  config/
    config.yaml
  data/
    raw/
      0703_Peptide/
      0711_TW1/
      0714_Saline/
      0825_Saline/
  docs/
    previous audit markdown files
  logs/
  notebooks/
    NBMASTERFINAL.ipynb
    experimental notebooks
    results/
      summary_full.csv
      summary_mini.csv
  output/
    0703_Peptide/
    0711_TW1/
    0714_Saline/
    0825_Saline/
  results/
    0825_Saline/
  scripts/
    data_loader_enhanced.py
    s_processing_enhanced.py
  README.md
```

## 3. Data and configuration files

### `config/config.yaml`

This is the global parameter file. It contains:
- imaging settings: `fps=20.0`, `frames_per_tiff=1000`
- behavioral QC defaults: `likelihood_threshold=0.9`, `max_jump_px=50`, `max_gap_frames=5`
- analysis defaults: `speed_threshold_cm_s=2.0`, `smooth_sigma_bins=1.0`, `min_occupancy_sec=0.1`, `n_shuffles=200`, `min_field_size_bins=3`
- session-specific timing offsets for `0703_Peptide`, `0711_TW1`, `0714_Saline`, `0825_Saline`

Important note:
- `NBMASTERFINAL.ipynb` starts from this config, but then overrides several analysis settings inside the notebook itself. The final notebook therefore does not strictly follow `config.yaml`.

### `data/raw/0711_TW1`

This is the main session actually used by `NBMASTERFINAL.ipynb`.

Files:
- `0711_trial1_DLC.csv`
- `0711_trial2_DLC.csv`
- `2025-07-11_cnmf.hdf5`
- `2025-07-11_cnmf(1).hdf5`

Meaning:
- Trial 1 = familiar / shared-arm condition
- Trial 2 = novelty condition with additional arms `b3` and `b4`

## 4. Reusable scripts

The repo has only two active reusable Python modules. Most analysis logic still lives inside notebooks.

### `scripts/data_loader_enhanced.py`

Important definitions:
- `load_cnmf_hdf5()` at line 40
- `load_dlc_csv()` at line 127
- `SessionLoader` at line 179
- `load_session()` at line 378
- `verify_data_files()` at line 401

What it does:
- loads CNMF `C`, `S`, and `A`
- loads `idx_components` for accepted neurons
- loads raw DLC `x`, `y`, and likelihood
- keeps loading separate from preprocessing

What it does not do:
- no DLC cleaning
- no temporal alignment
- no place-cell calculation
- no linearization

### `scripts/s_processing_enhanced.py`

Important definitions:
- `get_default_config()` at line 26
- `create_behavior_mask()` at line 57
- `compute_snr_from_continuous()` at line 145
- `temporal_condense()` at line 206
- `temporal_smooth()` at line 222
- `process_s_matrix_complete()` at line 239
- `compute_validation_stats()` at line 353
- `process_s_matrix_simple()` at line 380

What it does:
- clips negative `S`
- optionally computes SNR from continuous `S`
- applies temporal condensing or smoothing
- builds a behavior mask from DLC likelihood, speed, and jumps
- can output amplitude or binary activity matrices

Important limitation:
- `NBMASTERFINAL.ipynb` does not actually call this module for the final place-cell run. It reimplements a simpler inline signal-processing path instead.

## 5. Notebook families

## 5.1 Current final notebook

### `notebooks/NBMASTERFINAL.ipynb`

This is the current main analysis notebook.

What it does:
- loads accepted CNMF components
- cleans and aligns DLC to neural time
- computes speed and behavior masks
- defines manual trial-specific branch polylines
- linearizes T1 and T2 using Method C
- registers neurons across trials using `A` footprints
- pools matched neurons across T1 and T2 on shared arms only
- builds pooled place-cell maps and criteria
- computes cross-trial remapping only on shared arms

Key internal cells:
- config and session setup: cells 3-5
- CNMF loading: cell 7
- DLC cleaning and alignment: cell 9
- branch polyline definitions: cell 14
- linearization methods A/B/C: cells 17-19
- shared global axis: cell 26
- registration: cell 28
- pooled signal setup: cells 30, 32, 36
- place-cell helper functions: cells 37-38
- remapping signal rebuild and trial maps: cell 48
- final remapping summary: cells 49 and 53

Most important final output numbers from the notebook itself:
- matched neurons: `958`
- running frames used for pooled place-cell analysis: `19404` frames = `970 s`
- pooled criterion counts on shared arms:
  - `SH-r >= 0.3`: `354 / 958` = `37.0%`
  - `SI shuffle-sig`: `132 / 958` = `13.8%`
  - `Peak >= 0.3 Hz`: `33`
  - `Traversal >= 20%`: `16`
  - `Contiguous field`: `16`
- final summary:
  - lax pooled place cells: `354`
  - full pooled place cells: `16`
  - remapping median cross-trial `r = +0.6546`
  - stable cells among the 354 pooled SH-selected cells: `346`

Important limitation:
- the final shared-axis place-cell and remapping analysis uses only `['stem','b1','b2']`
- `b3` and `b4` are linearized but excluded from the main final place-cell/remapping count

## 5.2 Historical integrated notebooks

### `notebooks/Master_Notebook.ipynb`

Status:
- historical integrated notebook
- likely older than the current `0711_TW1` method-development sequence

What it does:
- earlier end-to-end pipeline for another session lineage

Evidence:
- older outputs live under `output/0825_Saline/`
- repo root `README.md` is empty, so this notebook appears to be an older narrative entry point

### `notebooks/Master_Notebook_v4.ipynb`

Status:
- last major integrated ancestor before the workflow was split into specialized notebooks

What it does:
- registration
- shared-arm map comparison
- older remapping pipeline

Important outputs:
- `notebooks/results/summary_full.csv`
- `notebooks/results/summary_mini.csv`

Key result:
- `OVERALL`: median Pearson `-0.053`, stable `4.7%`, remapped `94.5%`

Why it matters:
- it is the strongest older counterpoint to the very high stability reported by `NBMASTERFINAL`

## 5.3 Early diagnostics

### `notebooks/cnmf_diagnostic.ipynb`

Purpose:
- inspect raw `S`
- ask whether `S` is already sparse enough or needs thresholding

What it found:
- `S` is "moderately sparse"
- positive-value median thresholds around `34.8062` for T1 and `20.5155` for T2 match about `2 Hz` mean event-rate targets

Why it matters:
- this notebook strongly shaped the later assumption that thresholded `S` should be the default place-cell signal

### `notebooks/A_diagnostic.ipynb`

Purpose:
- inspect sparse `A` footprints
- test early footprint registration and thresholded `S`

What it found:
- at threshold `0.6`, early registration gave `591` pairs
- median centroid shift was `6.9 px`, larger than later notebooks

Why it matters:
- it was an early feasibility notebook, not the final registration method

## 5.4 Session-quality and single-trial diagnostics

### `notebooks/NB1_data_quality_diagnostics.ipynb`

Purpose:
- quantify how much usable behavior remains after DLC cleaning and neural-time alignment

Outputs:
- `output/0711_TW1/nb1_tables/session_quality_summary.csv`
- `output/0711_TW1/nb1_tables/occupancy_per_arm.csv`
- `output/0711_TW1/nb1_figures/`

Why it matters:
- this notebook shows Trial 2 spends substantial time on novel arms

### `notebooks/NB2_single_trial_place_cell_diagnostics.ipynb`

Purpose:
- test whether place cells can be identified within each trial alone

Outputs:
- `output/0711_TW1/nb2_tables/single_trial_placecell_quality.csv`
- `output/0711_TW1/nb2_figures/`

Why it matters:
- this notebook shows single-trial place-cell counts are extremely low

### `notebooks/NB3_alignment_registration_qc.ipynb`

Purpose:
- validate timing offsets, footprint registration, and threshold asymmetry

Outputs:
- `output/0711_TW1/nb3_tables/alignment_registration_summary.csv`
- `output/0711_TW1/nb3_figures/`

Why it matters:
- registration is strong, but trial-specific threshold asymmetry is real

## 5.5 Linearization and alignment notebooks

### `notebooks/NB4_linearization_polyline_qc.ipynb`

Purpose:
- show how mismatched raw T1 and T2 geometry is before shared-axis normalization

### `notebooks/NB_topological_linearization.ipynb`

Purpose:
- first branch-topology linearization notebook
- methods A/B/C on a shared conceptual skeleton

### `notebooks/NB_linearization_v3.ipynb`

Purpose:
- improved per-trial native-space linearization
- this is the main geometric ancestor of `NBMASTERFINAL`

### `notebooks/NB_alignment_optimization.ipynb`

Purpose:
- ask whether rigid, similarity, or affine transforms improve remapping

### `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb`

Purpose:
- more aggressive geometry corrections and alternative arm correspondences

### `notebooks/NB_linearization_stress_test.ipynb`

Purpose:
- compare sticky vs non-sticky vs normalized vs PCA linearization

Why this family matters:
- these notebooks collectively support the current stem-calibrated, per-trial polyline strategy
- they also show that gross pixel-space transforms are not the main reason place-cell / remapping results are weak

## 5.6 Signal-processing notebooks

### `notebooks/NB_s_pipeline.ipynb`

Purpose:
- optimize `S` preprocessing variants and simple within-trial map quality

### `notebooks/NB_neural_signal_processing_audit.ipynb`

Purpose:
- audit threshold asymmetry, sparsity, trial consistency, and `C` vs `S`

### `notebooks/NB_spatial_map_signal_comparison.ipynb`

Purpose:
- compare thresholded `S`, raw positive `S`, smoothed `S`, binary `S`, and rectified `C`

Why this family matters:
- these notebooks give the strongest evidence that the final thresholded `S` signal may be too conservative

## 5.7 Place-cell and map-quality notebooks

### `notebooks/NB_pooled_placefields.ipynb`

Purpose:
- test pooled T1+T2 place-field detection and bin-count sweeps

### `notebooks/NB_placecell_criteria.ipynb`

Purpose:
- build the literature-style criterion funnel
- compare `all`, `outbound`, and `inbound`

Important note:
- this notebook writes to `output/0711_TW1/placecells_final/`
- `NBMASTERFINAL.ipynb` also writes to the same folder
- some artifacts in that directory are therefore mixed or overwritten

### `notebooks/NB_map_quality.ipynb`

Purpose:
- reliability-first ranking of place-cell map settings

### `notebooks/NB_within_trial_benchmark.ipynb`

Purpose:
- benchmark many within-trial settings and flag inflated configurations

### `notebooks/NB_final_report.ipynb`

Purpose:
- final within-trial diagnostic report before the current master notebook

Why this family matters:
- these notebooks show that the final settings in `NBMASTERFINAL` were not the only plausible choice
- several notebooks favor different signal, bin, and direction settings

## 5.8 Remapping, decoding, and population notebooks

### `notebooks/NB5_preliminary_population_analyses.ipynb`

Purpose:
- PCA, RSA, ensemble overlap, population vectors

### `notebooks/NB6_remapping_diagnostics.ipynb`

Purpose:
- diagnose remapping stability directly
- compare all matched cells vs reliable-only subsets
- sweep speed, sigma, occupancy, and threshold choices

### `notebooks/NB_population_decoding_test.ipynb`

Purpose:
- use decoding as an external validation of spatial information

### `notebooks/NB_stable_cell_benchmark (3).ipynb`

Purpose:
- maximize stable-cell yield across many settings
- expose pathological inflation

Why this family matters:
- these notebooks are the main reason to be cautious about reading the final remapping percentage at face value

## 5.9 Duplicate and stale notebooks

Likely duplicates or snapshots:
- `(1)NB3_alignment_registration_qc.ipynb`
- `(1)NB5_preliminary_population_analyses.ipynb`
- `(1)NB6_remapping_diagnostics.ipynb`

Why they are treated as duplicate/stale:
- they are explicit copy-named notebooks
- they do not have clearly unique output directories
- their file hashes differ from the non-`(1)` versions, so they are not byte-identical, but they appear to be alternate saved states rather than separate method branches with their own output structure

Other stale or historical pieces:
- `Master_Notebook.ipynb`
- `Master_Notebook_v4.ipynb`
- `output/0825_Saline/`
- `output/0703_Peptide/`
- `results/0825_Saline/` appears present but empty

## 6. Output and result structure

## 6.1 Main artifact hub: `output/0711_TW1`

This is the real result center of the repository. It contains about `308` files and almost all of the experimental method outputs relevant to the final project.

Main subfolders:
- `nb1_figures/`, `nb1_tables/`
- `nb2_figures/`, `nb2_tables/`
- `nb3_figures/`, `nb3_tables/`
- `nb4_figures/`, `nb4_tables/`
- `nb5_figures/`, `nb5_tables/`
- `nb6_figures/`, `nb6_tables/`
- `nb_audit_figures/`, `nb_audit_tables/`
- `nb_signal_map_figures/`, `nb_signal_map_tables/`
- `nb_decode_figures/`, `nb_decode_tables/`
- `nb_align_opt_figures/`, `nb_align_opt_tables/`
- `nb_alignment_figures/`, `nb_alignment_tables/`
- `nb_lin_stress_figures/`, `nb_lin_stress_tables/`
- `pooled_placecells/`
- `map_quality/`
- `within_trial_benchmark/`
- `final_report/`
- `benchmark/`
- `linearization/`
- `lin_v3/`
- `topo_linearization/`
- `placecells_final/`

Important provenance warning:
- `NBMASTERFINAL.ipynb` writes to `output/0711_TW1/lin_v3/`
- `NB_linearization_v3.ipynb` also writes to `output/0711_TW1/lin_v3/`
- `NBMASTERFINAL.ipynb` writes to `output/0711_TW1/placecells_final/`
- `NB_placecell_criteria.ipynb` also writes to `output/0711_TW1/placecells_final/`

That means:
- some folders are method families, not single-run archives
- some files may have been overwritten by later notebook runs
- notebook printed outputs are sometimes more trustworthy than the current CSV in a reused folder

## 6.2 Older or partial artifact hubs

### `output/0825_Saline`

Contains about `29` files and looks like an older integrated analysis export set with:
- DLC cleaning figures
- temporal alignment figures
- registration QC
- polyline definition
- occupancy maps
- population heatmaps
- remapping metrics

This folder is useful for historical context, not the main current method.

### `output/0703_Peptide`

Contains only:
- `linearized_behavior.npz`
- `matched_pairs.csv`
- `remapping_metrics.csv`

This looks like a partial or older export set, not a full current-session result tree.

### `output/0714_Saline`

Currently empty.

## 6.3 `notebooks/results`

Contains:
- `summary_full.csv`
- `summary_mini.csv`

These are the most important preserved outputs from `Master_Notebook_v4.ipynb`.

## 7. Central files for final analysis

If someone wanted to understand the current project with the fewest files possible, the core set is:

### Primary notebook
- `notebooks/NBMASTERFINAL.ipynb`

### Supporting scripts
- `scripts/data_loader_enhanced.py`
- `scripts/s_processing_enhanced.py`
- `config/config.yaml`

### Main method-development notebooks to read alongside the final notebook
- `notebooks/NB1_data_quality_diagnostics.ipynb`
- `notebooks/NB3_alignment_registration_qc.ipynb`
- `notebooks/NB_linearization_v3.ipynb`
- `notebooks/NB_spatial_map_signal_comparison.ipynb`
- `notebooks/NB_pooled_placefields.ipynb`
- `notebooks/NB_placecell_criteria.ipynb`
- `notebooks/NB6_remapping_diagnostics.ipynb`
- `notebooks/NB_final_report.ipynb`

### Most informative tables and result files
- `output/0711_TW1/nb1_tables/session_quality_summary.csv`
- `output/0711_TW1/nb1_tables/occupancy_per_arm.csv`
- `output/0711_TW1/nb3_tables/alignment_registration_summary.csv`
- `output/0711_TW1/nb4_tables/linearization_qc_summary.csv`
- `output/0711_TW1/nb_signal_map_tables/place_cell_counts_by_variant.csv`
- `output/0711_TW1/pooled_placecells/tables/bin_sweep_results.csv`
- `output/0711_TW1/final_report/tables/ranked_configs.csv`
- `output/0711_TW1/nb6_tables/remapping_parameter_sweep.csv`
- `output/0711_TW1/nb_decode_tables/decoding_summary.csv`
- `notebooks/results/summary_mini.csv`

## 8. What appears experimental, stale, or unresolved

Experimental / method-search parts:
- most `NB_*` notebooks except `NBMASTERFINAL`
- almost all subfolders inside `output/0711_TW1/`

Stale or historical:
- `Master_Notebook.ipynb`
- `Master_Notebook_v4.ipynb`
- `output/0825_Saline/`
- `output/0703_Peptide/`

Unresolved method decisions still visible in the repo:
- whether thresholded `S`, smoothed `S`, or rectified `C` is the best spatial signal
- whether shared-arm place-cell detection should use all directions or split directions
- whether `10` bins is too coarse
- whether `speed >= 5 cm/s` is too strict
- whether sticky branch assignment is better than pure nearest-branch
- how to report remapping fairly without biasing toward already stable cells
- how to bring `b3` and `b4` into the final biological story

## 9. Bottom line

This repo is best understood as:
- one current final notebook (`NBMASTERFINAL.ipynb`)
- a large set of careful method-audit notebooks around it
- one main session with very rich experimental output (`0711_TW1`)
- older integrated workflows preserved mainly for comparison

The strongest parts of the current pipeline are:
- cell registration
- DLC cleaning and alignment
- manual polyline-based linearization
- shared-arm coordinate construction

The least settled parts are:
- neural signal construction from `S` and `C`
- place-cell criteria
- remapping subset definition
- treatment of Trial 2 novel arms `b3` and `b4`

# Current Code State — T-Maze CA1 Remapping Project (audit 2026-07-16)

Read-only audit. Nothing in the repo was modified. This document supersedes the
`docs/*` set dated 2026-05-02/03 for anything touching the **five new notebooks**
(`NB1..NB5`, dated 2026-05-10) and the honest-remapping conclusion. Where the older
docs and these newer notebooks disagree, the newer notebooks win.

---

## 0. At-a-glance status

- **Session in focus:** `0711_TW1` ("Waffles", TW1 drug). It is the only session
  re-analyzed by the new NB1–NB5 pipeline; `0703_Peptide`, `0714_Saline`,
  `0825_Saline` still only have older outputs.
- **Two trials:** T1 = familiar (stem + shared arms b1,b2); T2 = novelty (same
  shared arms + novel arms b3,b4).
- **Matched neurons across trials:** **958** (deterministic: A-footprint cosine
  ≥ 0.6 + Hungarian, seed 42). Stable across every notebook.
- **The headline change vs the old "final":** `NBMASTERFINAL.ipynb` reported
  cross-trial stability of **97.7 %** (346/354 pooled place cells, median r = +0.65).
  The new **NB4** shows that number is a **selection artifact**. On the honest
  reference set (all 958 matched cells) median cross-trial r = **+0.035**, stable
  fraction = **36.8 %**, remapping fraction = **53.3 %**. This is the single most
  important update in the repo.
- **Place coding is genuinely weak, not just under-counted.** Position decoding on
  the shared 1-D axis is only **0.15–0.19** vs chance 0.10; split-half reliability
  medians hover around **0**; the strict ("full") place-cell count is **13–31**
  cells out of 958 across every configuration tried.
- **New biological angle opened:** T2 spends ~20 % of total time (≈33 % of
  *assigned* time) on the novel arms b3/b4, which the old final analysis excluded.
  NB5 provides a first-pass novel-arm analysis (but its counts are inflated — see
  §7/§8).
- **Scripts in `scripts/` are effectively stale**: the new notebooks reimplement
  loading / masking / linearization / registration inline and do **not** import them.

---

## 1. Repository structure & raw data (verified)

```
tmaze_2/
  config/config.yaml            # master config (largely NOT honored by new notebooks)
  data/raw/<session>/           # 0703_Peptide, 0711_TW1, 0714_Saline, 0825_Saline
      <date>_trial1_DLC.csv     # DeepLabCut, ~50 Hz
      <date>_trial2_DLC.csv
      YYYY-MM-DD_cnmf.hdf5       # trial 1 CNMF-E
      YYYY-MM-DD_cnmf(1).hdf5    # trial 2 CNMF-E
  scripts/data_loader_enhanced.py, s_processing_enhanced.py   # legacy helpers
  notebooks/                    # 34 notebooks incl. NB1..NB5 (new) + NBMASTERFINAL
  output/0711_TW1/...           # ~278 PNGs, ~81 CSVs; nbN_* dirs are the new ones
  docs/                         # older understanding docs (May 2-3) + this file
```

### CNMF-E HDF5 contents (0711_TW1, verified by direct read)

Data live under the `estimates/` group. Key datasets:

| Field | Trial 1 (`*_cnmf.hdf5`) | Trial 2 (`*_cnmf(1).hdf5`) |
|---|---|---|
| `C` (calcium) | (1421, 29535) float64 | (1444, 31000) float32/64 |
| `S` (deconv.) | (1421, 29535) float32 | (1444, 31000) float32 |
| `A` (footprints, sparse CSC) | shape (1024000, 1421) | (1024000, 1444) |
| `idx_components` (accepted) | **1281** | **1378** |
| `idx_components_bad` | 140 | 66 |
| `SNR_comp` | finite | mean = **inf** (contains inf) |

- Stored as (neurons × frames). `A` pixel dim 1024000 = 1024×1000 field of view.
- **Accepted-neuron counts used everywhere: T1 = 1281, T2 = 1378.** Registration
  matches these two accepted sets down to 958 pairs.
- Frame counts: **T1 29,535 frames (1477 s), T2 31,000 frames (1550 s)** at 20 Hz.

### DLC CSV (verified)

- Scorer `DLC_resnet50_endoAug25shuffle1_200000`; bodyparts = `bodypart1`,
  `bodypart2`, `bodypart3`, `objectA`; each with x / y / likelihood.
- Row counts (minus 3-row header): **T1 = 90,089, T2 = 54,874** → DLC is ~50 Hz
  (≈2.5–3× the neural 20 Hz) and is resampled onto neural time during alignment.
- Only `bodypart1` is used (config `behavioral.bodypart`).

---

## 2. Reusable code (`scripts/`) — real API and whether it is used

### `data_loader_enhanced.py` (v5.0)
- `load_cnmf_hdf5(path, load_quality_idx=True)` → dict with `C, S` forced to
  (neurons, frames) (auto-transpose if shape[0] > shape[1]), `A` kept as raw h5py
  dataset, and **`idx_components` converted MATLAB→Python by subtracting 1**.
- `load_dlc_csv(path, bodypart)` → x, y, likelihood (skips first row; **no**
  cleaning/interpolation).
- `SessionLoader(date, drug, base_path)` with `_find_hdf5_file` (trial 1 = file
  without `(1)`, trial 2 = file with `(1)`), `load_trial`, `load_both_trials`.
- `load_session(name)`, `verify_data_files()` convenience wrappers.
- **Gotcha:** its `idx_components − 1` convention **differs** from the new
  notebooks' inline loader, which uses `idx_components` as-is (no −1). See §8.

### `s_processing_enhanced.py` (v2.1 "FIXED")
- `get_default_config()`: fps 20, **px_per_cm 5.0**, likelihood 0.9, speed 2.0,
  max_jump_cm 50, SNR filter off, temporal `condense` window 3, output `amplitude`.
- `create_behavior_mask()` (likelihood / finite / speed / jump; jump converted
  cm→px via px_per_cm), `compute_snr_from_continuous()` (MAD-based, off by default),
  `temporal_condense()` / `temporal_smooth()`, `process_s_matrix_complete()`,
  `process_s_matrix_simple()`.
- **Gotcha:** default `px_per_cm = 5.0` is wrong for this data — the polyline
  calibration in the notebooks derives ~9.5–10.7 px/cm. Anyone using this module's
  jump/speed thresholds directly would be off by ~2×.

### Are they used by the frontier notebooks? **No.**
NB1–NB5 and NBMASTERFINAL define their own inline `load_cnmf`, `load_dlc`,
`align_dlc`, `compute_speed`, `build_mask`, polyline geometry, `register_cells`,
`rate_map`, `split_half`, `spatial_info`, `shuffle_timeshift`, `run_funnel`, etc.
The `scripts/` modules are historical and should be treated as reference only.

---

## 3. Config (`config/config.yaml`) vs what the notebooks actually use

Config is a well-structured master file, but the **new notebooks override most
analysis parameters**:

| Parameter | config.yaml | New NB1–NB5 setup | Comment |
|---|---|---|---|
| fps | 20 | 20 | consistent |
| px_per_cm | **5.0** | derived per-trial: **T1 10.67, T2 9.55** | config value unused for calibration |
| likelihood_threshold | 0.9 | 0.9 | consistent (DLC mask) |
| speed | `speed_threshold_cm_s: 2.0` | **two** gates: `SPEED_THRESH=2.0` (DLC) **and** `SPEED_THR=5.0` (neural) | see §8 |
| bin_size_1d_px | 20 | **N_BINS=10 adaptive** on 0→1 axis | config binning ignored |
| min_spatial_info_bits | 0.5 | uses **shuffle percentile** (SI > SI95), not fixed 0.5 | different criterion |
| n_shuffles | 200 | **N_SHUF=500** (100 in NB3 sweep) | |
| min_occupancy_sec | 0.1 | **adaptive** `max(0.05, run_s/N_BINS × MIN_OCC_FRAC)`, MIN_OCC_FRAC=0.25 → ~29.6 s/bin | far stricter than config |
| max_jump_px | 50 | 50 | consistent |

Config also stores per-session alignment metadata (`tiff_start_index`,
`neural_length_sec`, `video_length_sec`, `calculated_offset`) that the notebooks
**do** read and use for DLC→neural alignment.

---

## 4. Shared setup common to all five new notebooks

Cells [0]–[12] are **byte-identical** across NB1–NB5 (they explicitly say so). They
establish the reference pipeline; each notebook's unique analysis starts at cell
[13]. Confirmed constants and results of the shared setup (0711_TW1):

- Loader keeps only accepted rows → **T1 1281 × 29535, T2 1378 × 31000**.
- DLC clean → align to neural time → speed → quality mask. Post-alignment:
  **T1 valid 63.0 %, mask 50.5 %; T2 valid 60.0 %, mask 54.5 %.**
- Linearization = **Method C (sticky / hysteresis)**, `switch_margin_px=20`.
  Hardcoded per-trial polylines (`T1_BRANCHES`, `T2_BRANCHES`) and junctions.
  Branch-assignment counts: T1 stem 15169 / b1 2463 / b2 963; T2 stem 8413 /
  b3 4915 / b1 2916 / b4 1346 / b2 1014.
- px→cm via stem = 89 cm ruler → **T1 10.67 px/cm, T2 9.55 px/cm**. Shared 1-D
  axis = **233.8 cm, 10 bins, 23.4 cm/bin** (stem+b1+b2 with T1 lengths canonical).
- Registration: cosine-sim + Hungarian, threshold 0.6 → **958 matched pairs,
  median cosine 0.872, median centroid distance 5.2 px** (note: older docs say
  2.1 px; the value was recomputed to 5.2 px here).
- Pooled matched signal: **958 × 60,535 frames (3027 s)**; running frames at
  speed ≥ 5 cm/s = **23,695 (1185 s)**; adaptive min-occ = **29.62 s/bin**.
- Default signal `thr90` = smooth5 → per-neuron 90th-pct threshold → nonzero 0.035.

Place-cell "funnel" definitions (used everywhere):
- **eligible** = event rate ≥ 0.05 Hz (all 958 pass).
- **lax** = eligible & split-half r ≥ 0.3.
- **mod** = lax & SI > shuffle-95th-pct (time-shift null, stronger than map-roll).
- **full** = mod & peak ≥ 0.3 Hz & traversal ≥ 0.20 & contiguous field (≥2 bins).

---

## 5. The five newest notebooks (deep dive)

All five are **untracked in git** (uncommitted), dated 2026-05-10, and only write
outputs for `0711_TW1`. Each = shared setup (§4) + a focused analysis.

### NB1 — Signal Variant Comparison
**Purpose:** test whether the baseline `thr90` signal suppresses recoverable
spatial structure vs softer alternatives.
**Sweep:** 4 signal variants under identical geometry/criteria — `thr90`
(smooth5→90th-pct), `smooth_S` (smooth5, no threshold), `raw_pos_S` (positive S),
`rect_C` (rectified calcium). N_SHUF=500.
**Results** (`nb1_signal_variant/funnel_summary.csv`):

| variant | nonzero | lax | mod | full | med SH-r | decoding |
|---|---|---|---|---|---|---|
| thr90 (baseline) | 0.036 | 355 | 16 | 13 | −0.011 | 0.146 |
| smooth_S | 0.352 | 376 | 20 | 20 | +0.053 | 0.160 |
| raw_pos_S | 0.066 | 385 | 18 | 18 | +0.039 | 0.166 |
| rect_C | 0.212 | 393 | **0** | **0** | −0.047 | 0.153 |

**Conclusions / caveats:**
- Softer signals recover slightly more lax/mod/full cells; `thr90` is the weakest
  useful variant. But **all medians ≈ 0 and decoding barely beats chance (0.10)** —
  spatial structure is weak regardless of signal.
- The notebook's automatic "BEST VARIANT" logic picks **rect_C** purely by lax
  count, even though rect_C yields **0 mod and 0 full** and a negative median SH-r.
  This recommendation is **self-contradicted** by the very notebooks downstream,
  which hardcode `ACTIVE_VARIANT='smooth_S'`. Treat NB1's printed recommendation as
  a bug, not guidance.
- Example rate maps (`fig3`) reveal that the high-SH "place cells" are mostly broad
  monotonic **ramps/gradients**, not sharp localized fields (see §6).

### NB2 — Place-Cell Strategy Comparison
**Purpose:** how much does the *detection strategy* (not the signal) move the count
and the remapping interpretation? Signal fixed at `smooth_S`.
**Strategies:** A = pooled T1+T2 detection (NBMASTERFINAL logic); B = per-trial
independent detection then union; C = shuffle-significance + contiguity only.
**Results:**
- A pooled: lax **376**, full **20**.
- B per-trial: T1 lax 450, T2 lax 503, **union 704**, intersection 249.
- C: SI-sig+contiguous 27; +SH gate **20**.
- Overlap: only-A 89, only-B **421**, only-C 0, all-three 16.
- Cross-trial remapping by set: A pooled-lax median +0.454 (62 % stable);
  B union +0.032 (36.7 %); C +0.803 (80 %); **all 958 +0.035 (36.8 %)**.
**Conclusion:** the pooled strategy is **circular** — detecting on pooled T1+T2
pre-selects cells that are similar across trials, so its 62 %/80 % stable fractions
are inflated. The honest anchor (all 958) is 36.8 %.

### NB3 — Speed & Occupancy Threshold Benchmark
**Purpose:** quantify how speed threshold and occupancy floor drive yield. Signal
`smooth_S`, N_BINS=10, N_SHUF=100 for the sweep.
**Sweep:** speed ∈ {2, 3, 5} cm/s × MIN_OCC_FRAC ∈ {0.05, 0.10, 0.25}.
**Results** (`nb3_threshold_benchmark/benchmark_results.csv`):

| speed | occ_frac | run_s | lax | full | decoding |
|---|---|---|---|---|---|
| **2.0** | 0.05/0.10 | 1591 | 357 | **31** | **0.194** |
| 2.0 | 0.25 | 1591 | **447** | 28 | 0.194 |
| 3.0 | 0.25 | 1412 | 389 | 24 | 0.170 |
| 5.0 | 0.25 | 1185 | 376 | 26 | 0.160 | ← current NBMASTERFINAL |

**Conclusion:** current settings (speed 5.0, occ 0.25) are **conservative**.
Lowering the speed gate to 2.0 cm/s retains ~34 % more running time and gives the
best decoding (0.194) and the highest strict count (31). Occupancy floor mostly
affects lax count, not decoding.

### NB4 — Honest Remapping Report (the key notebook)
**Purpose:** correct NBMASTERFINAL's biased 97.7 % stability. Reports remapping on
three comparison sets side by side; adds population-vector correlation (PVC).
Signal `smooth_S` with pooled per-neuron threshold; per-trial rate maps.
**Results** (`nb4_remapping_report/remapping_summary.csv`):

| Comparison set | n | median r | stable (r≥0.3) | remap (r<0.1) | median PVC |
|---|---|---|---|---|---|
| **All 958 matched** | 958 | **+0.035** | **36.8 %** | **53.3 %** | 0.455 |
| Per-trial union (SH≥0.3) | 657 | +0.029 | 37.9 % | 53.4 % | 0.477 |
| Pooled stable (SH≥0.3) | 376 | +0.454 | 62.0 % | 29.3 % | 0.534 |

**Conclusion (stated in notebook):** "The pooled-stable estimate is
methodologically biased. Honest estimate (all matched): stable = 36.8 %." PVC stays
around 0.45–0.53 across bins — i.e., population-level structure is partly preserved
but individual-cell stability is low. **This directly contradicts NBMASTERFINAL's
97.7 %.**

### NB5 — Novel Arm Analysis (b3, b4)
**Purpose:** first-pass spatial analysis on the novel arms the final excluded.
Signal `smooth_S` (no percentile cut), T2 only; liberal novel-arm threshold
SH-r ≥ 0.2 (because b3/b4 are undersampled).
**Results:**
- T2 arm occupancy: stem 420.6 s (27.1 %), b1 145.8 (9.4 %), b2 50.7 (3.3 %),
  b3 245.8 (15.9 %), b4 67.3 (4.3 %), **unassigned 619.8 s (40.0 %)**.
  Shared 617 s (39.8 %), novel 313 s (20.2 %) of total.
- Novel-arm running frames: b3 4319 (216 s), b4 1119 (**only 56 s**).
- Novel-arm "place cells" (SH ≥ 0.2): b3 **390**, b4 **405**, either **621**.
- Cell categories (n=958): shared-only 131 (13.7 %), **novel-only 376 (39.2 %)**,
  both 245 (25.6 %), neither 206 (21.5 %). Total spatially active ≈ 752 (78 %).
**Conclusion (notebook):** the shared-arm-only count misses ~376 novel-arm-only
cells. **Caveat (mine):** the 390/405 counts are almost certainly **inflated** —
SH ≥ 0.2, soft signal with no threshold, and very little data (b4 = 56 s) inflate
split-half reliability; the sorted heatmaps show a diagonal band that is largely a
sort-by-peak artifact across 958 rows (§6). Treat novel-arm coding as
"promising, needs stricter validation," not established.

**Output artifacts written by the new notebooks** (all under `output/0711_TW1/`):
- `nb1_signal_variant/` (funnel_summary.csv, fig1–4) + `nb1_figures/`, `nb1_tables/`
- `nb2_strategy_comparison/` (fig1–3) + `nb2_figures/`, `nb2_tables/`
- `nb3_threshold_benchmark/` (benchmark_results.csv, fig1–3) + `nb3_figures/`, `nb3_tables/`
- `nb4_remapping_report/` (remapping_summary.csv, fig1–4) + `nb4_figures/`, `nb4_tables/`
- `nb5_novel_arm_analysis/` (novel_arm_summary.csv, cell_categories.csv, fig1–4) + `nb5_figures/`, `nb5_tables/`

Note: the `nbN_figures/` and `nbN_tables/` folders contain a **different, larger**
set of QC figures/CSVs (occupancy, trajectory, alignment cross-corr, PCA/RSA,
polyline QC) than the `nbN_*` analysis folders. They appear to be produced by the
older matching NB1–NB6 notebooks, not by the new NB1–NB5. This is a naming
collision (§8).

---

## 6. Figures walkthrough (viewed directly)

1. **`nb4_remapping_report/fig1_remapping_scatter.png`** — three sorted-r curves.
   All-958 and per-trial-union curves cross r=0 near the middle (≈36–38 % above
   0.3); the pooled-stable curve is shifted up (62 %). Visual proof of the
   selection bias.
2. **`nb4_remapping_report/fig2_pvc_per_bin.png`** — PVC per bin stays ≈0.45–0.53
   for all sets, dipping at the far end of b2. Population code is partially
   preserved even though single-cell stability is low.
3. **`heatmap_remapping.png` (NBMASTERFINAL output)** — T1 panels (stem/b1/b2)
   show a clean diagonal **because they are sorted by T1 peak**; the T2 panels for
   the *same* neurons look like **noise with no diagonal**. This is the clearest
   visual demonstration that the 97.7 % "stable" claim does not hold up — the sort
   manufactures the T1 structure and T2 does not follow.
4. **`nb1_signal_variant/fig3_example_ratemaps.png`** — the 6 top "place cells"
   under all four signals are broad **monotonic ramps / single humps** with
   SH ≈ 0.82–1.00. High split-half reliability here reflects smooth, reproducible
   gradients, **not** sharp localized place fields.
5. **`nb1_signal_variant/fig1_funnel_bars.png`** — all 958 eligible; lax collapses
   to 355–393; SI-sig/mod/full collapse to ≤27 (rect_C to 0). Confirms the funnel
   is dominated by the SI-significance step.
6. **`nb2_strategy_comparison/fig1_funnel_strategies.png`** — B (per-trial union)
   towers over A and C at lax (704) and even at "strict" (249, = intersection),
   showing how much the counting convention matters.
7. **`nb3_threshold_benchmark/fig1_threshold_heatmap.png`** — lax/strict/decoding
   grids; blue box marks current (5.0, 0.25). Decoding is highest along the
   speed=2.0 row (0.194).
8. **`nb5_novel_arm_analysis/fig2_novel_arm_heatmaps.png`** — b3 (0–100 cm) and b4
   (0–48 cm) population heatmaps sorted by peak; smooth diagonal band across all
   958 rows — visually a sort artifact, reinforcing the inflation caveat.
9. **`nb5_novel_arm_analysis/fig3_cell_categories.png`** — bar chart: novel-only
   376 (39 %) is the largest category.
10. **`nb5_novel_arm_analysis/fig1_T2_occupancy_pie.png`** — of *assigned* frames:
    stem 45 %, b3 26 %, b1 16 %, b4 7 %, b2 5 %. (Different denominator than the
    "20.2 % of total" text — see §8.)
11. **`nb4_figures/trajectory_overlay.png`** — T1 (blue) vs translated T2 (red) over
    the T1 polyline skeleton (black stem, red b1, blue b2). T2's b1 branch clearly
    diverges from T1's, confirming real cross-trial maze-geometry differences that
    justify the per-trial polyline + cm-normalization approach.

---

## 7. Confirmed key result numbers (single source of truth)

- **Accepted neurons:** T1 1281, T2 1378. **Matched pairs: 958** (cosine 0.872,
  centroid 5.2 px).
- **Frames:** T1 29,535 (1477 s), T2 31,000 (1550 s). Pooled 60,535 (3027 s).
- **Shared axis:** 233.8 cm, 10 bins.
- **Place-cell counts (0711_TW1):**
  - NBMASTERFINAL (thr90-like, pooled): eligible 958, lax 354, SI-sig 132, mod 33,
    **full 16**, median SH-r 0.044.
  - New NB1 by signal: lax 355–393, mod 0–20, **full 0–20**.
  - New NB3 by threshold: lax 350–447, **full 24–31**.
- **Cross-trial remapping (the correction):**
  - **Old (NBMASTERFINAL):** among 354 pooled place cells, median r +0.6546,
    **stable 346 = 97.7 %**, remap 4 = 1.1 %.
  - **New honest (NB4, all 958):** median r **+0.035**, **stable 36.8 %**,
    **remap 53.3 %**; per-trial union (657) 37.9 % stable; pooled subset 62.0 %.
- **Decoding:** 0.146–0.194 across signals/thresholds (chance 0.10).
- **Novel arms (NB5):** b3 246 s / b4 67 s occupancy; "place cells" b3 390 / b4 405
  at SH≥0.2 (inflated); novel-only cells 376.
- **Occupancy per shared arm (nb1_tables/occupancy_per_arm.csv):** T1 stem 76.2 %,
  b1 16.9 %, b2 6.1 %; T2 stem 20.7 %, b1 10.7 %, b2 9.2 %, b3 38.0 %, b4 20.6 %
  (percent of that trial's assigned shared/novel frames — yet another denominator).
- **Linearization QC (nb4_tables):** stem length differs T1↔T2 by 20.9 %, b1 by
  36.0 %, b2 by 4.1 %; arm-tip offsets 67–111 cm — sizable geometry differences.

---

## 8. Quirks & gotchas (must-read before rerunning)

1. **The 97.7 % stability is circular.** It is measured only on cells pre-selected
   for pooled (T1+T2) reliability. NB4's honest number is 36.8 % (all 958). Do not
   quote 97.7 % without the caveat.
2. **"Place cells" here are largely broad ramps, not sharp fields.** Split-half
   reliability rewards smooth, reproducible gradients; the SI-significance and
   contiguity filters are what actually cut the count to ≤31. High lax counts
   overstate genuine spatial tuning (NB1 fig3).
3. **Signal choice is unstable across the repo.** NBMASTERFINAL uses `thr90`
   (nonzero 0.030); NB2/NB4/NB5 hardcode `smooth_S`; NB1's auto-recommendation says
   `rect_C` — which is itself a bug because rect_C yields 0 mod/0 full. No single
   canonical signal is settled.
4. **NB1's "best variant" selector is broken.** It maximizes lax count only and
   ignores mod/full/median-SH, so it prints `rect_C`. Downstream notebooks silently
   ignore it and use `smooth_S`.
5. **Two speed thresholds are easy to confuse.** `SPEED_THRESH = 2.0` cm/s is the
   DLC *quality* gate (build_mask); `SPEED_THR = 5.0` cm/s is the *neural analysis*
   gate (running frames). Config only lists one (2.0). NB3 shows 5.0 is
   conservative vs 2.0.
6. **px/cm mismatch.** config.yaml and `s_processing_enhanced.py` both default
   `px_per_cm = 5.0`, but the notebook polyline calibration derives ~9.5–10.7
   px/cm. Any jump/speed threshold computed with the config value is ~2× off. The
   two trials also have *different* px/cm (T1 10.67, T2 9.55).
7. **idx_components indexing differs between code paths.** `scripts/data_loader`
   does `idx − 1` (MATLAB→Python); the new notebooks' inline `load_cnmf` uses
   `idx_components` **as-is** (no −1). Both currently yield 1281/1378, but this is
   an unresolved off-by-one risk if the two loaders are ever mixed. Verify which is
   correct against `A`'s column count before trusting either.
8. **Multiple novel-arm occupancy numbers exist** — because denominators differ:
   NB5 text "novel = 20.2 % of total" (includes 40 % unassigned frames); NB5 pie
   "b3 26 % + b4 7 % of *assigned* frames"; nb1_tables "b3 38.0 % / b4 20.6 % of
   shared+novel assigned frames"; old docs "b3 321 s / b4 174 s". All refer to the
   same session — reconcile the denominator before quoting.
9. **Output-folder provenance collisions.** `nbN_figures/` and `nbN_tables/` hold a
   different (older) figure set than the new `nbN_*/` analysis folders; top-level
   `matched_pairs.csv`, `remapping_metrics.csv`, `heatmap_remapping.png`,
   `placecells_final/`, `lin_v3/` come from NBMASTERFINAL / older masters. Trust
   the notebook printouts over folder contents for exact counts.
10. **Duplicate / stale notebooks.** There are `(1)NB3/NB5/NB6*` copies, two Master
    notebooks (`Master_Notebook.ipynb`, `Master_Notebook_v4.ipynb`), and two
    families of "NB1–NB6" (the March data-quality/alignment set vs the May 10
    signal/strategy/threshold/remapping/novel-arm set). The **May 10 set is the
    frontier**; the March set is superseded for the questions it overlaps.
11. **Novel-arm place-cell counts are inflated.** SH≥0.2 + soft no-threshold signal
    + tiny samples (b4 = 56 s running) + sort-by-peak on 958 rows. Not reliable.
12. **Manual, session-specific polylines.** `T1_BRANCHES`/`T2_BRANCHES` and
    junction points are hand-placed pixel coordinates for 0711 only. Method C's
    sticky assignment (switch_margin 20 px) leaves ~40 % of T2 frames unassigned
    (NaN). None of this generalizes to the other three sessions without redrawing.
13. **DLC ≈ 50 Hz vs neural 20 Hz.** Alignment uses
    `tiff_start_index × frames_per_tiff / fps + calculated_offset` from config, then
    interpolates onto neural timestamps and masks temporal gaps > 0.75 s.
14. **Only 0711_TW1 has been re-run through NB1–NB5.** The other three sessions
    (0703_Peptide, 0714_Saline, 0825_Saline) have only older outputs.
15. **`SNR_comp` contains inf** (T2). SNR filtering is disabled by default in both
    the scripts and notebooks, so this is currently harmless — but do not enable SNR
    filtering without cleaning inf/NaN.
16. **rect_C gives 0 mod/0 full** because rectified calcium is dense and its Skaggs
    SI cannot beat the time-shift shuffle null — expected, not a data problem.

---

## 9. Open questions / unresolved decisions

1. **Which is the headline remapping number?** The repo now contains both 97.7 %
   (old, biased) and 36.8 % stable / 53.3 % remap (new, honest). NB4 argues for the
   latter; NBMASTERFINAL still prints the former. Needs an explicit decision and a
   corrected final figure/paragraph.
2. **Canonical signal:** thr90 vs smooth_S vs raw_pos_S vs rect_C. NB1 does not
   cleanly resolve this (its selector is buggy), and downstream notebooks just
   assume smooth_S.
3. **Speed threshold:** NB3 shows 2.0 cm/s beats the current 5.0 on decoding and
   strict yield. Should the pipeline adopt 2.0? Not yet decided.
4. **Are the novel-arm (b3/b4) place cells real?** NB5 is a first pass with liberal
   thresholds and thin data (esp. b4). Needs stricter criteria, shuffle controls,
   and more T2 occupancy before claiming novel-arm coding.
5. **Is there genuine place coding at all?** Decoding 0.15–0.19 vs 0.10 chance and
   near-zero median SH-r suggest weak but non-zero spatial information. Whether the
   weak signal is biological (APP/PS1 mouse, single animal) or methodological
   remains the project's central unanswered question (as the old cheatsheet states).
6. **idx_components off-by-one** between the legacy loader and inline loader is
   unverified (§8.7).
7. **Generalization to the other 3 sessions** — none of the NB1–NB5 analyses or
   polylines have been ported; cross-session/drug comparison is not yet possible.
8. **Single mouse, single session for the frontier** — no statistics across animals
   or sessions; all "results" are n=1 descriptive.

---

*Prepared 2026-07-16 by read-only audit. Numbers cited are taken directly from the
notebook cell outputs and CSVs under `output/0711_TW1/`, verified against the raw
HDF5/DLC files. No files were modified.*

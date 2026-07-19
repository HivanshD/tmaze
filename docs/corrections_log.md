# Corrections Log — T-Maze CA1 Place-Cell Pipeline

**Date:** 2026-07-18 · **Author:** methods correction pass on top of the 2026-07-16 audit
and the 2026-07-18 `STATUS.md`.

This logs every problem found in the frontier NB1–NB5 shared helpers, the fix applied, and
the measured before/after effect on `0711_TW1`. All fixes live in the new single-source
module **`scripts/tmaze_methods.py`** (self-tested) and are driven by
**`scripts/run_master_experiment.py`**; the narrative/figures are in
**`notebooks/NB_MASTER_CORRECTED.ipynb`**. Numbers below are from an actual run
(`output/0711_TW1/master_corrected/run_log.txt`).

> **Guiding principle for "good research" here:** the project's central failure was
> *selection bias* — detecting place cells on pooled T1+T2 data and then reporting how
> stable those same cells are (the fake **97.7 %**). Two rules prevent a repeat:
> (1) **optimize configuration on cross-validated decoding accuracy** — an unbiased,
> held-out metric — **never on place-cell counts**; (2) **never select cells on pooled
> data for a stability claim.** Both are enforced in the new pipeline.

---

## Fixes to the shared methods (affect all of NB1–NB5)

### FIX #1 — `spatial_info()` was bits/second, mislabeled bits/spike
- **Bug:** computed `Σ pᵢ·rᵢ·log₂(rᵢ/r̄)` = `r̄ × (bits/spike)`, i.e. bits/**second**, while
  the docstring said "bits/spike" and the `min(·, 5.0)` clip was on the wrong scale.
- **Fix:** divide by mean rate inside the sum → `Σ pᵢ·(rᵢ/r̄)·log₂(rᵢ/r̄)` (true Skaggs
  bits/spike). Clip now optional (default off; the shuffle test handles inflation).
- **Verified:** unit test — uniform occupancy, rate in `k` of `n` bins ⇒ `SI = log₂(n/k)`.
- **Effect on conclusions:** does **not** change significance verdicts (real & shuffle both
  used the function; monotonic), but absolute SI values are now correct and comparable.

### FIX #2 — `compute_speed()` used the wrong (config) calibration
- **Bug:** divided pixel displacement by `PX_PER_CM = 5.0` (config), while the true
  stem-derived calibration is ~9.5–10.8 px/cm ⇒ **every speed ~2× too high**, so the
  nominal "≥5 cm/s" running gate was really ~2.4 cm/s.
- **Fix:** `px_per_cm` is now a **required per-trial argument**, passed the data-derived
  value.
- **Effect:** speeds are now physically correct. Combined with the config search below,
  the recommended gate is an *honest* **2 cm/s** (see FIX #7).

### FIX #3 — `split_half()` was circular on pooled data
- **Bug:** split at the pooled temporal midpoint; on concatenated T1+T2 that made
  first-half ≈ all-T1 and second-half ≈ all-T2, so "reliability" partly measured
  cross-trial stability — a driver of the inflated stable fractions.
- **Fix:** split by **odd/even traversals** (contiguous running epochs alternated between
  the two halves), computed **per trial**. Both halves now sample the whole session.
- **Verified:** unit test — a cell firing at the same location every traversal gives r≈1.

### FIX #4 — `build_E_variant()` thresholded before masking
- **Bug:** the `thr90` per-neuron percentile was computed over *all* frames, then the
  running mask applied afterward — contradicting the docstring ("only running frames used
  for threshold calc").
- **Fix:** apply the mask first, then compute the percentile over running frames only.

### FIX #5 — NB1's "best variant" selector recommended a dead signal
- **Bug:** maximized lax count (subject only to decoding > chance), so it printed `rect_C`,
  which yields 0 mod / 0 full and negative median SH-r; downstream notebooks silently
  ignored it and hardcoded `smooth_S`.
- **Fix:** configuration is now chosen by **cross-validated decoding**, with place-cell
  counts reported as *descriptive only*. No count-maximizing selector exists in the new code.

---

## Geometry / calibration correction (the one that moved the numbers)

### FIX #6 — hand-drawn polylines → data-fit stems
- **Bug:** stems were hand-placed pixel lines. T1's stem sat ~28 px lateral to the real
  path; T2's stem was drawn ~95 px too short at the top. Because px/cm = stem_px / 89, the
  short T2 stem produced a **spurious "T1 vs T2 calibration difference" (10.67 vs 9.55)**
  that the whole pipeline then baked into every cm value.
- **Fix:** `fit_stem_from_data()` recenters the stem to the observed median x and extends it
  to the observed 1–99 % y-range; arm junction/base nodes are re-anchored to the fitted stem.
- **Measured before → after (`0711_TW1`):**

  | | T1 proj-err median | T1 frac >50 px | T2 proj-err median | T2 frac >50 px | px/cm T1 | px/cm T2 | **T1–T2 gap** |
  |---|---|---|---|---|---|---|---|
  | before (hand-drawn) | 28.8 px | 1.8 % | 24.4 px | 28.0 % | 10.67 | 9.55 | **1.12** |
  | after (data-fit) | **7.7 px** | 0.8 % | 19.9 px | 19.5 % | 10.84 | 10.80 | **0.04** |

  **Conclusion:** the between-trial calibration difference was a drawing artifact — corrected,
  both trials are ~10.8 px/cm. T1 now fits tightly; T2 still fits more loosely (the arms,
  not just the stem, are drawn imperfectly — flagged for a full arm re-fit later).

---

## Config search result (unbiased, decoding-ranked)

Swept **signal × speed × bins** on the pooled shared axis, ranked by cross-validated ridge
decoding (`output/0711_TW1/master_corrected/config_sweep_decoding.csv`):

- **Speed gate:** mean decoding 2.0 = **0.128** > 3.0 = 0.108 > 5.0 = 0.104. **2 cm/s wins
  robustly** across every signal (and the old 5 cm/s was already secretly ~2.4 cm/s via FIX #2).
- **Signal (at bins=10):** raw_pos_S **0.162** ≈ smooth_S 0.159 > thr90 0.153 > rect_C 0.147.
  The soft signals (no percentile threshold) beat the `thr90` baseline — confirming NB1's
  intent while discarding its buggy `rect_C` recommendation. raw_pos_S and smooth_S are
  within noise (±0.003); either is defensible.
- **Bins:** fixed at **10** (interpretable ~23.7 cm/bin, matches the shared-axis convention).
  Finer bins have higher *chance-normalized* skill (raw_pos_S/2.0/20 = 2.44× chance) but
  sparser, less reliable maps — reported as a resolution sensitivity, not the headline.

**Chosen config:** `signal=raw_pos_S, speed=2.0 cm/s, bins=10`.

---

## Result at the corrected config (`0711_TW1`, all 958 matched cells)

- Decoding **0.162** vs chance 0.100 (**1.6× chance** — weak but real spatial information).
- Per-trial place cells (honest, per-trial traversal split-half): T1 lax 422 / **full 50**;
  T2 lax 436 / **full 30** (vs the old thr90/speed-5 config's full 13–31 — the corrected
  methods recover more genuine strict cells).
- **Honest cross-trial remapping (no pooled selection):** median r **+0.050**,
  **stable (r≥0.3) = 37.3 %**, **remapping (r<0.1) = 53.1 %**.
- This **independently reproduces** the 2026-07-16 audit's honest estimate (36.8 % / 53.3 %)
  from a fully corrected code path — and remains the opposite of NBMASTERFINAL's biased
  97.7 %.

---

## Still open (not fixed here — flagged, not silently left)

1. **T2 arm polylines** still fit loosely (19.5 % of frames >50 px). Only the stems were
   auto-fit; a full per-arm fit (or spline) is future work. It affects b3/b4 novel-arm
   analysis most.
2. **`STEM_CM = 89` and the TIFF sync offsets** remain unverifiable without the absent raw
   video/TIFF (see `STATUS.md` §0). Everything in cm scales with the 89 cm assumption.
3. **Other 3 sessions** (0703/0714/0825) not yet run — needs per-session stem fitting
   (the fitter is session-agnostic, so this is now mostly mechanical).
4. **`raw_pos_S` vs `smooth_S`** are statistically tied; pick one convention and document it.
5. **Novel-arm (b3/b4) coding** still needs stricter validation (untouched here).

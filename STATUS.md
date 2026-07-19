# STATUS — T-Maze CA1 Place-Cell / Remapping Pipeline

**Written:** 2026-07-18 · read-only inventory + data verification.
Session in focus: `0711_TW1` (mouse "Waffles", APP/PS1). This is the only session run
through the current frontier pipeline.

> **UPDATE 1 (2026-07-18) — the issues below are fixed and re-run.** All five shared-helper
> bugs and the polyline/calibration error are corrected in the tested module
> `scripts/tmaze_methods.py`, and consolidated in `notebooks/NB_MASTER_CORRECTED.ipynb`. Full
> before/after: **`docs/corrections_log.md`**; deeper upstream review (position/cleaning/matrix):
> **`docs/methods_review_2026-07-18.md`**. Headline: geometry fit collapses the spurious T1/T2
> px-per-cm gap (1.12 → 0.04; both ~10.8); best config by *unbiased decoding* is
> `raw_pos_S, 2 cm/s, 10 bins`; honest remapping on all 958 cells = **median r +0.05,
> 37.3% stable / 53.1% remapping** — reproducing the audit's 36.8%/53.3% and burying 97.7%.
>
> **UPDATE 2 (2026-07-19) — packaged for handoff + made reproducible for any date.** The
> pipeline is now session-agnostic: `python scripts/run_master_experiment.py --session <name>`.
> Maze geometry lives as data in `config/geometry/<session>.json` (auto-seeded by
> `scripts/seed_geometry.py` + QC overlay, human-verified). Added `README.md` (handoff),
> `requirements.txt`; archived ~28 stale notebooks to `notebooks/archive/`; removed the
> `docs/render_tmp` junk. Resolved the `idx_components` off-by-one (inline loader correct,
> legacy `scripts/data_loader_enhanced.py` buggy). **Only `0711_TW1` has verified geometry**;
> the auto-seeder flags `0703/0714/0825` as needing a manual geometry pass (rotated / px-cm
> inconsistent) — they run but are stamped `UNVERIFIED`. Still **not committed to git**.
>
> §1's bug list is retained below as the record of what was wrong.

> **Note on the misleading `CLAUDE.md`:** the `CLAUDE.md` that loads into the tooling
> describes a "Pixels to Predictions / SmolVLM" vision-ML competition. That is a
> *different project* and does not apply here. This repo is computational neuroscience
> (1-photon miniscope CNMF-E + DeepLabCut, T-maze place cells / remapping).

---

## 0. Verification scope — read this first

The task asked me to check hardcoded values against the raw video/TIFF files and to
"extract frames and run the tracking pipeline if needed." **That is not possible with
what is in the repo:**

- **There are no TIFF files and no behavioral video files anywhere in the tree** (searched
  `*.tif/tiff/avi/mp4/mkv/mov`). The upstream raw data (miniscope TIFF stacks, behavior
  video) lives elsewhere / was processed off-repo.
- What *is* present per session is the **DeepLabCut output already computed** (`*_DLC.csv`)
  and the **CNMF-E output** (`*_cnmf.hdf5`, `*_cnmf(1).hdf5`). DeepLabCut cannot be re-run
  without the source video, the trained model, and a GPU — none of which are here.

So I verified every hardcoded value against the data that **does** exist: the DLC CSVs,
the HDF5 files, per-session config internal consistency, and a full re-run of the
notebooks' clean→align→linearize pipeline (my re-run reproduces the notebook outputs
**exactly** — `pct_valid` 63.0%/60.0% and every branch-assignment count match to the
frame). Where a value can only be validated against the absent raw media (the TIFF/video
sync offsets), I say so explicitly rather than guessing.

Evidence figure produced: `docs/status_trajectory_vs_polylines_0711.png` (aligned DLC
trajectory overlaid on the hardcoded polylines, both trials).

---

## 1. What's finished, what's stubbed/broken, what's uncommitted

### Git state (important)
Only **one commit** ("Initial commit"). The entire frontier pipeline is **untracked /
uncommitted working-tree state**:

- **Uncommitted:** `notebooks/NB1..NB5_*` (the five 2026-05-10 notebooks) and the whole
  `docs/` directory.
- **Committed (older):** `config.yaml`, `scripts/`, and ~29 older notebooks (March/April
  Master/NB families), plus `data/raw/*/.gitkeep`.

There is **no branch, no history, no backup** of the frontier work beyond the local files.
First recommended action (see §5) is simply to commit them.

### Finished / working
- **CNMF-E + DLC loading** for all 4 sessions (verified: all 8 HDF5 files open; shapes and
  accepted-neuron counts read cleanly).
- **DLC→neural alignment, cleaning, speed, quality mask** — runs and is deterministic.
- **Method-C sticky linearization** + shared 0→1 axis — runs; branch counts reproducible.
- **Cell registration** (footprint cosine + Hungarian, thr 0.6) → **958 matched pairs**.
- **Place-cell funnel + remapping analysis** (NB1–NB5) — all produce outputs under
  `output/0711_TW1/`.
- **The headline scientific correction** is finished and is the real deliverable of the
  recent work: NBMASTERFINAL's **97.7% cross-trial stability is a selection artifact**;
  the honest estimate on all 958 matched cells is **~36.8% stable / 53.3% remapping**
  (median cross-trial r ≈ +0.035). NB4 is the notebook that establishes this.

### Weak / provisional (not broken, but don't trust the numbers yet)
- **Place coding is genuinely weak**: decoding 0.15–0.19 vs 0.10 chance; strict ("full")
  place cells 13–31 of 958 in every configuration; median split-half ≈ 0. Whether this is
  biology (APP/PS1, n=1) or method is the open question.
- **NB5 novel-arm (b3/b4) counts are inflated** — liberal SH≥0.2, soft signal, tiny
  samples (b4 = only ~56 s of running), sort-by-peak on 958 rows. "Promising, not
  established."

### Broken / bugs confirmed by reading + re-running the code
These live in the **byte-identical shared setup (cells 0–12)**, so they affect **all of
NB1–NB5**:

1. **`spatial_info()` computes bits/second, not bits/spike** (cell 11). The Skaggs formula
   is missing the final `/ mr` (divide by mean rate): code returns
   `Σ s·r·log₂(r/mr)` = `mr × (bits/spike)`. Docstring says "bits/spike" — mislabeled, and
   the `min(si_raw, 5.0)` clip is on the wrong scale. **Does not invalidate the shuffle
   test** (real and shuffle use the same function; mean rate ~preserved under time-shift),
   but absolute SI values are wrong by a factor of the mean rate.
2. **`compute_speed()` uses the wrong calibration** (cell 4). It divides pixel displacement
   by `PX_PER_CM = config 5.0`, but the polyline calibration derives ~9.5–10.7 px/cm. So
   **reported speeds are ~2× too high**, and the "≥5 cm/s" running gate is really ~2.4–2.7
   cm/s. (See §3 for the twist: NB3 already shows a ~2.5 cm/s-effective gate is *better*, so
   this "bug" accidentally lands near the good regime — but it's undocumented and per-trial
   miscalibrated.)
3. **`split_half()` is circular on pooled data** (cell 11). It splits at the temporal
   midpoint of pooled T1+T2, so first-half ≈ all-T1 and second-half ≈ all-T2 → pooled
   split-half partly measures cross-trial stability. This is the mechanism behind the
   inflated pooled "stable" fractions.
4. **`build_E_variant()` masks after thresholding** (cell 12). The `thr90` percentile is
   computed over *all* frames, then `E[:, ~mask] = 0` is applied afterward — contradicting
   the docstring ("only running frames used for threshold calc").
5. **NB1's "best variant" selector is broken** (cell 21). It maximizes lax count (subject
   only to decoding > chance), so it prints **`rect_C`** — which yields **0 mod / 0 full**
   and negative median SH-r. Every downstream notebook silently ignores this and hardcodes
   `ACTIVE_VARIANT = 'smooth_S'`. Treat NB1's printed recommendation as a bug.

### Empty / stub
- `data/processed/` is **empty**; `results/` is nearly empty (only `results/0825_Saline`).
  Real outputs all live under `output/0711_TW1/`.
- `README.md` is **empty** (0 bytes).
- `scripts/*.py` are **stale/unused** — the notebooks reimplement everything inline and do
  not import them. Keep as reference only. (They also carry the wrong `px_per_cm = 5.0`
  default and a *different* `idx_components − 1` convention; see §3 / §4.)

---

## 2. Last thing you were working on

- **Most recent code:** the five NB1–NB5 notebooks, last saved **2026-05-10** (NB3/NB4 at
  18:22). These *are* the execution of the plan in `docs/next_code_changes_ranked.md`
  (soften the p90 signal, benchmark speed, benchmark occupancy, time-shift shuffle, broader
  remapping sets, novel-arm analysis = items 1–6 of that ranked list).
- **Most recent activity overall:** **2026-07-16** — a read-only audit
  (`docs/current_code_state_2026-07-16.md`) and a literature doc
  (`docs/remapping_methods_research.md`). No code changed on that date.

**In one line:** you had just finished re-analyzing `0711_TW1` with the NB1–NB5 pipeline,
established the honest ~36.8% remapping number, written it up, and stopped — **without
committing the notebooks/docs, without integrating the fixes into a single canonical
notebook, and without porting any of it to the other three sessions.**

---

## 3. Hardcoded values — full inventory with data verdicts

Per your instruction, **every** hardcoded value is listed, including the ones that are
fine. Verdict key: ✅ correct/consistent · ⚠️ works but wrong/misleading · ❌ wrong ·
🔒 unverifiable without the absent raw media · 🧪 methodological choice (no single "right"
value, but flagged if a benchmark disagrees).

### 3a. Geometry — the T-maze branch polylines (shared cell 6) — the ones you asked about most

| Value | Hardcoded | Data check | Verdict |
|---|---|---|---|
| `T1_BRANCHES` stem | vertical line at **x=1080**, y 1050→100 (950 px) | animal's actual median x on stem = **~1052**; stem-assigned y spans 84→1047 | ⚠️ **~28 px systematic offset** — stem is drawn ~28 px right of the real path (this is exactly the median projection error, 28.8 px). Along-arc length is fine; the offset is why 44% of frames sit >30 px from the line. Should be recentered to x≈1052, ideally **fit from the data**. |
| `T1_BRANCHES` b1, b2 + `T1_JUNCTION` [1080,100] | hand-placed | b1 tip x=1560 ≈ data max 1570; only **1.8%** of frames >50 px from polyline; overlay tracks well | ✅ good fit for T1. |
| `T2_BRANCHES` stem | vertical at **x=950**, y 1050→**200** (850 px) | data median x ≈ 941 (good); but **9.3% of stem frames reach y<200** (above the junction), min y=49 | ❌ **stem drawn ~95 px too short at the top.** True stem ≈ 945 px, not 850. |
| `T2_JUNCTION` [950,200] | hand-placed apex | animal regularly goes ~95 px above it | ❌ junction is ~95 px too low. |
| `T2_BRANCHES` b1/b2/b3/b4 | hand-placed | **28% of assigned frames >50 px** from their polyline (vs 1.8% on T1); data bulges outside the drawn arms (x reaches 1767 vs b1 tip 1450; 391 vs b4 tip 480) | ⚠️❌ **T2 geometry is a visibly loose fit.** See `docs/status_trajectory_vs_polylines_0711.png`. |
| `STEM_CM = 89.0` | physical stem length used as the cm ruler | **cannot be checked from data** — it's a real-world tape measurement | 🔒 external ground truth. Everything in cm depends on it. If it's wrong, all cm numbers scale. |

**Consequence — the "T1 vs T2 px/cm difference" is partly an artifact.** px/cm is derived
as `stem_px / 89`. Because the T2 stem is drawn ~95 px short, T2 px/cm comes out **9.55**
vs T1 **10.67**. If the T2 stem were drawn to its true length (~945 px), T2 px/cm ≈ 10.4 —
nearly matching T1. **The two trials probably do *not* have genuinely different camera
calibration; the difference is largely a polyline-drawing error.** This should be fixed by
fitting the polylines (and thus px/cm) from the DLC cloud rather than hand-placing them.

**Generalization:** all polylines are **0711-only, hand-drawn pixel coordinates.** They do
**not** transfer to 0703 / 0714 / 0825 (different camera framing). Any multi-session work
needs them redrawn — or, better, auto-fit.

### 3b. TIFF / alignment config (`config.yaml`, per session × trial)

| Value | Hardcoded (0711) | Data check | Verdict |
|---|---|---|---|
| `imaging.fps = 20.0` | 20 | HDF5 frames/20 and DLC rows/20 both match config seconds across **all 4 sessions** | ✅ correct globally. |
| `imaging.frames_per_tiff = 1000` | 1000 | only enters via `tiff_start_index × 1000 / fps`; no TIFFs to confirm | 🔒 unverifiable, but internally consistent (see below). |
| `tiff_start_index` (e.g. T1=46, T2=18) | per trial | places the CNMF crop inside the video: T1 → DLC seconds [2306, 3783] of 4504; T2 → [904, 2454] of 2744. Both fit, and the resulting overlay is clean T-maze geometry | 🔒 **cannot be validated without the raw TIFF/video**, but the clean geometry is strong indirect evidence it's ~right **for 0711**. Untested for the other 3 sessions. |
| `calculated_offset` (T1=6.3, T2=3.9 s) | per trial | fine-tunes the sync; ~few-second nudge | 🔒 same — needs raw media to truly validate. |
| `video_length_sec` (T1=4505, T2=2744) | per trial | **= DLC_rows / 20 exactly** for every session/trial | ✅ correct — it's a derived value. **But it's effectively dead code**: `align_dlc` only uses it as a fallback when `calculated_offset is None`, which never happens. |
| `neural_length_sec` (T1=4517.6) | per trial | ≈ video_length + ~8–12 s; this is the **full miniscope recording**, *not* the HDF5 crop (1477 s). Much larger than HDF5 frames/20 | ✅ plausible/consistent, but also **effectively dead** (same fallback-only path). Easy to mistake for the analyzed length — it isn't. |

**Key structural insight:** the CNMF HDF5 is a **cropped analyzed segment** (~1477–1700 s)
of a longer (~4500 s) recording, and `tiff_start_index` is the mechanism that locates that
crop within the behavioral video. The two length fields are not used by the live code path.

### 3c. Spatial calibration & the `px_per_cm` mess

| Value | Where | Data check | Verdict |
|---|---|---|---|
| `spatial.px_per_cm = 5.0` | config | Real calibration from the stem is **~9.5–10.7 px/cm** | ❌ wrong by ~2×. **Still actively used** by `compute_speed()` → speeds ~2× inflated (bug #2). Not used for linearization (that uses the derived per-trial value). |
| `PX_PER_CM_T1 = 10.67`, `PX_PER_CM_T2 = 9.55` | derived in cell 6 from polylines | correct *given* the polylines, but T2 is contaminated by the short-stem error (3a) | ⚠️ derived, not hardcoded — good approach, but inherits the T2 geometry error. |
| `s_processing_enhanced.py` default `px_per_cm = 5.0` | scripts | same wrong value | ⚠️ module unused by notebooks; harmless unless someone imports it. |

### 3d. Analysis constants (shared cell 2) — all methodological choices

| Value | Hardcoded | Verdict |
|---|---|---|
| `N_BINS = 10` (shared axis) | 10 | 🧪 config says `bin_size_1d_px=20` (ignored). No convergence in repo (5/10/15/20 all tried). |
| `SIGMA = 1.5` bins (rate-map smoothing) | 1.5 | 🧪 config says 1.0 (ignored). |
| `MIN_OCC_FRAC = 0.25` (adaptive occ floor) | 0.25 | 🧪 NB3 shows occupancy floor mostly affects lax count, not decoding. |
| `SPEED_THR = 5.0` cm/s (neural gate) | 5.0 | 🧪❌ NB3 shows **2.0 cm/s decodes better (0.194 vs 0.160)** and yields more strict cells. And note bug #2 means the effective gate is already ~2.4 cm/s. Two speed thresholds coexist and are easy to confuse. |
| `SPEED_THRESH = 2.0` cm/s (DLC quality gate, from config) | 2.0 | 🧪 the config's `speed_threshold_cm_s`. |
| `SMOOTH_FR = 5` frames (S smoothing) | 5 | 🧪 |
| `PCTILE = 90` (thr90 per-neuron threshold) | 90 | 🧪 NB1's whole point: this suppresses recoverable structure; `smooth_S` (no threshold) is preferred downstream. |
| `N_SHUF = 500` (SI significance) | 500 | 🧪 (NB3 sweep uses 100). |
| `REG_THR = 0.6` (registration cosine) | 0.6 | 🧪 drives the 958 count; not sensitivity-tested. |
| `np.random.seed(42)` | 42 | ✅ reproducibility, fine. |

### 3e. Funnel / detection thresholds (shared cell 11) and NB-specific constants

| Value | Where | Verdict |
|---|---|---|
| eligible event rate `≥ 0.05 Hz` | cell 11 | 🧪 all 958 pass — non-binding. |
| lax `split-half r ≥ 0.3` | cell 11 / NB2 / NB4 | 🧪 the dominant lax gate. |
| full: `peak ≥ 0.3 Hz`, `traversal ≥ 0.20`, contiguous `≥ 2` bins, `peak_frac 0.25` | cell 11 | 🧪 config says peak 0.5, field 3 bins (ignored). |
| `switch_margin_px = 20` (sticky linearization) | cell 7 | 🧪 leaves ~40% of T2 frames unassigned (NaN); interacts with the loose T2 geometry (3a). |
| DLC gap mask `> 0.75 s`, outlier `1/99 pct + 10% margin`, `max_jump_px = 50`, `max_gap = 5`, `likelihood ≥ 0.9` | cells 2/4 | 🧪 standard cleaning; `max_jump`/`likelihood` from config, consistent. |
| `ACTIVE_VARIANT = 'smooth_S'` | NB2/NB4/NB5 cell 14 | ⚠️ hardcoded, and it **contradicts NB1's own printed recommendation** (`rect_C`). Signal choice is unsettled across the repo (NBMASTERFINAL uses `thr90`). |
| `SH_THR_NOVEL = 0.20` | NB5 cell 17 | ⚠️ liberal; a main driver of the inflated novel-arm counts. |
| `SPEED_SWEEP=[2,3,5]`, `OCC_FRAC_SWEEP=[0.05,0.10,0.25]`, `N_SHUF_SWEEP=100`, `OCC_REF=0.10` | NB3 | 🧪 the benchmark grid itself. |

### 3f. Loader indexing

| Value | Where | Verdict |
|---|---|---|
| `idx_components` used **as-is** (no −1) | inline `load_cnmf` (cell 3) | ⚠️ the legacy `scripts/data_loader_enhanced.py` subtracts 1 (MATLAB→Python). Both currently yield 1281/1378, but this is an **unresolved off-by-one risk** if the two loaders are ever mixed. Verify against `A`'s column count before trusting either. |

---

## 4. Data facts confirmed (single source of truth, 0711_TW1)

- Accepted neurons: **T1 1281, T2 1378**; matched pairs **958** (my re-run reproduces this).
- Frames: T1 **29,535** (1477 s), T2 **31,000** (1550 s), both at 20 Hz.
- DLC: **20 Hz on both trials** (T1 90,089 rows/20 = 4504 s ≈ video 4505; T2 54,874/20 =
  2744 s ≈ video 2744). **The 2026-07-16 audit doc's "DLC ~50 Hz" claim is wrong** — the
  alignment code correctly assumes DLC fps == neural fps == 20.
- Post-alignment valid/mask: **T1 63.0% valid, T2 60.0% valid** (reproduced exactly).
- Branch counts reproduced exactly: T1 stem 15169 / b1 2463 / b2 963; T2 stem 8413 /
  b3 4915 / b1 2916 / b4 1346 / b2 1014.
- All 4 sessions' HDF5 open cleanly; the other 3 sessions have **only older outputs** and
  have **never** been run through NB1–NB5 (nor do their polylines exist).

---

## 5. Prioritized next steps

**P0 — protect the work (minutes)**
1. **Commit** the NB1–NB5 notebooks and `docs/`. Right now the entire frontier pipeline is
   uncommitted with no backup. `git add` them on a branch and commit.

**P1 — the geometry / calibration fixes that change numbers (highest scientific leverage)**
2. **Re-fit the polylines from the DLC cloud** instead of hand-placing them, at minimum for
   T2. Concretely: recenter the T1 stem to the data (x≈1052, removes the 28 px offset) and
   extend the T2 stem to its true top (~y=105, +95 px). This will (a) cut the T2 projection
   error (currently 28% of frames >50 px), and (b) likely **collapse the spurious T1↔T2
   px/cm difference** (10.67 vs 9.55 → both ≈10.4), which propagates into every cm value and
   the shared-axis lengths.
3. **Fix `compute_speed()`** to use the derived per-trial px/cm, not config 5.0 — *and*
   simultaneously **adopt the 2 cm/s neural gate** (NB3 already shows it decodes best,
   0.194). Do these together: today the 5.0-cm/s gate is silently ~2.4 cm/s because of the
   calibration bug; fixing calibration without lowering the nominal gate would *tighten* it
   and lose data. Document that there are two speed gates.
4. **Confirm the `idx_components` −1 convention** against `A.shape[1]` and standardize a
   single loader. Removes the off-by-one risk before any cross-session port.

**P2 — correctness fixes in the shared setup (defensibility, mostly won't move headline)**
5. **`spatial_info()`**: add the `/ mr` and re-label as bits/spike; re-set the clip on the
   correct scale. (Won't change the shuffle-significance verdicts, but stops mislabeling.)
6. **`split_half()` on pooled data is circular** — for any *within-session reliability*
   claim, split by traversal/lap or by odd/even passes, not by the pooled temporal midpoint
   (which straddles the T1→T2 boundary).
7. **Move the mask before the `thr90` percentile** in `build_E_variant()` to match its
   docstring (only matters if you keep using `thr90`; downstream already uses `smooth_S`).
8. **Fix or delete NB1's "best variant" selector** — it recommends `rect_C` (0 mod/0 full).
   Make the criterion mod/full + median-SH, or just hardcode the decision explicitly.

**P3 — science follow-through**
9. **Settle the canonical signal** (`smooth_S` vs `thr90` vs `raw_pos_S`) and write it once,
   then delete the contradictory recommendations.
10. **Re-validate novel-arm (b3/b4) coding** with stricter thresholds and real shuffle
    controls before claiming novel-arm place cells — current NB5 counts are inflated.
11. **Port the pipeline to 0703 / 0714 / 0825** — requires redrawing (or auto-fitting)
    polylines per session and validating each `tiff_start_index`. Only then is the
    drug/saline comparison possible. Everything so far is n=1.
12. **Decide the headline remapping number** and correct NBMASTERFINAL: quote **~36.8%
    stable / 53.3% remapping** (all 958), not the biased 97.7%.

**Blocked / needs you or the raw data**
- Truly validating `tiff_start_index` / `calculated_offset` and `STEM_CM = 89` requires the
  **raw miniscope TIFFs, the behavior video, and the physical maze measurement** — none are
  in the repo. If you have them elsewhere, that's the only way to close the 🔒 items in §3b.

---

*Prepared by read-only inventory + re-execution of the clean→align→linearize pipeline on
`0711_TW1`. No repo files were modified except adding this `STATUS.md` and the evidence
figure `docs/status_trajectory_vs_polylines_0711.png`.*

# T-Maze CA1 Place-Cell / Remapping Analysis

Hippocampal CA1 place-cell and cross-trial **remapping** analysis from 1-photon miniscope
calcium imaging (CaImAn / CNMF-E) + DeepLabCut tracking, in a **T-maze** with two trials per
session (T1 = familiar: stem + shared arms b1,b2; T2 = novelty: adds novel arms b3,b4).
Mouse "Waffles" (APP/PS1). Four sessions: `0703_Peptide`, `0711_TW1`, `0714_Saline`,
`0825_Saline`.

> **Headline result:** cross-trial stability is **~37 % stable / ~53 % remapping** (all 958
> matched cells, `0711_TW1`), **not** the 97.7 % reported by the old `NBMASTERFINAL.ipynb` —
> that number was a selection artifact (cells were picked on pooled T1+T2 data and then tested
> for stability on the same data). See `docs/corrections_log.md`.

---

## Quickstart

```bash
pip install -r requirements.txt

# analyse the verified session end-to-end:
python scripts/run_master_experiment.py --session 0711_TW1

# or open the master notebook (set SESSION at the top):
jupyter notebook notebooks/NB_MASTER_CORRECTED.ipynb
```

Outputs land in `output/<session>/master_corrected/` (summary json, config sweep CSV,
per-cell cross-trial r, figures) and a combined `output/all_sessions_summary.csv`.

## Repository layout

```
config/
  config.yaml                 # fps, per-session TIFF-alignment offsets, mouse metadata
  geometry/<session>.json     # per-session maze polylines (DATA, not code) + QC
scripts/
  tmaze_methods.py            # ** single source of truth for all methods ** (self-tested)
  tmaze_geometry.py           # session-agnostic maze-geometry auto-seeder
  seed_geometry.py            # create/refresh config/geometry/<session>.json + QC overlay
  run_master_experiment.py    # session-agnostic driver: --session <name> | --all
  data_loader_enhanced.py     # LEGACY, do not use (has an idx_components off-by-one bug)
  s_processing_enhanced.py    # LEGACY, do not use (wrong px_per_cm default)
notebooks/
  NB_MASTER_CORRECTED.ipynb   # ** canonical ** analysis notebook
  NBMASTERFINAL.ipynb         # old "final" (biased 97.7 %; kept for reference/audit)
  NB1..NB5_*.ipynb            # frontier analyses (signal/strategy/threshold/remapping/novel-arm)
  archive/                    # ~28 superseded / duplicate notebooks
data/raw/<session>/           # *_trial{1,2}_DLC.csv  +  *_cnmf.hdf5 / *_cnmf(1).hdf5
docs/                         # audit, corrections log, methods review, STATUS
output/, results/, logs/      # generated (gitignored)
```

## The pipeline in one paragraph

For each trial we load the accepted CNMF-E neurons (`S` deconvolved signal), clean + align the
DeepLabCut trajectory to neural time (20 Hz; alignment offset from `config.yaml`), linearize
position onto the maze polylines, register neurons across the two trials by spatial-footprint
cosine similarity + Hungarian matching (→ 958 matched pairs for 0711), and compute per-trial
1-D rate maps. Analysis **configuration** (neural signal, speed gate, bin count) is chosen by
**cross-validated position decoding** — an unbiased metric — never by place-cell count.
Remapping is reported on **all** matched cells (median cross-trial Pearson r, stable/remap
fractions), never on a pooled-selected subset.

## Methods that were corrected (vs the old notebooks)

All in `scripts/tmaze_methods.py`; full before/after in `docs/corrections_log.md`.

1. Skaggs spatial information is now **bits/spike** (was bits/second, mislabeled).
2. Speed uses the **data-derived per-trial px/cm** (was the wrong config default 5.0 → 2× fast).
3. Split-half reliability uses **odd/even traversals per trial** (was the pooled temporal
   midpoint, which measured cross-trial stability by accident).
4. Signal threshold is computed on **running frames only** (mask before percentile).
5. Configuration is chosen by **decoding**, not by maximizing cell counts.
6. Maze polylines are **fit from the trajectory** (the hand-drawn ones invented a spurious
   T1-vs-T2 calibration difference).

Run `python scripts/tmaze_methods.py` to execute the numerical self-tests.

---

## HANDOFF: adding a new recording date

The pipeline is session-agnostic. To analyse a new date `<session>`:

1. **Drop in the raw files** under `data/raw/<session>/`:
   `*_trial1_DLC.csv`, `*_trial2_DLC.csv`, `*_cnmf.hdf5`, `*_cnmf(1).hdf5`.
2. **Add its metadata** to `config/config.yaml` under `sessions:` — importantly the per-trial
   `tiff_start_index` and `calculated_offset` (DLC↔neural alignment).
3. **Seed the maze geometry**: `python scripts/seed_geometry.py --session <session>`.
   This auto-fits the polylines from the trajectory and writes `config/geometry/<session>.json`
   plus a QC overlay at `output/<session>/geometry_qc.png`.
4. **Verify the geometry** (important — it sets the cm calibration): open the QC overlay.
   - If the polylines track the maze and px/cm is ~10–11 on both trials → set
     `"verified": true` in the json.
   - If not (e.g. rotated camera framing, or px/cm inconsistent between trials) → **edit the
     branch coordinates by hand** in the json until the overlay looks right, then verify.
   - The auto-seeder currently only produces reliable geometry for the vertically-framed
     sessions; **only `0711_TW1` is hand-verified.** `0703/0714/0825` are seeded but flagged
     `verified:false` and need a human pass before their numbers can be trusted.
5. **Run:** `python scripts/run_master_experiment.py --session <session>`
   (add `--force` to run un-verified geometry — results are stamped `UNVERIFIED`).

### What still needs the raw video / physical maze (not in this repo)
- `STEM_CM = 89` (physical stem length) — the master cm scale. Everything in cm depends on it.
- The `tiff_start_index` / `calculated_offset` alignment values — only sanity-checkable here.

See `STATUS.md` (inventory), `docs/methods_review_2026-07-18.md` (open methodological levers,
e.g. 2-D remapping, split-half-normalized remapping), and `docs/corrections_log.md`.

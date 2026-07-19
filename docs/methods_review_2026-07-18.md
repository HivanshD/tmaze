# Methods Review — upstream choices (positional data, cleaning, neural matrix)

**Date:** 2026-07-18. Goes beyond the bug-fixes in `docs/corrections_log.md` to interrogate
the *foundational* choices: where position comes from, how hard we clean, and which neural
matrix we take. Every claim below was tested against `0711_TW1` data, not assumed.

Verdict key: ✅ choice is right · ⚠️ defensible but has a caveat · ❗ real limitation ·
💡 opportunity for "better remapping".

---

## 1. Positional data — this is the true quality ceiling

### 1a. DLC tracking confidence is low, but mostly *outside* the recording
Bodypart1 likelihood is only ~0.4 mean, ~38 % of frames ≥ 0.9. **But** the bad frames are
almost all *outside* the neural recording window:

| | full recording ≥0.9 | **inside neural window ≥0.9** | outside window |
|---|---|---|---|
| T1 | 38.1 % | **59.4 %** | 27.8 % |
| T2 | 30.8 % | **53.9 %** | 0.6 % |

So during the actual maze session tracking is ~54–59 % usable, not 38 %. **The ~40–45 %
lost *within* the recording is the real position ceiling** and it directly caps occupancy /
traversal counts for remapping. ⚠️/❗

### 1b. Switching or combining bodyparts will NOT help
All three animal bodyparts (+objectA) have near-identical confidence, and their losses are
**correlated** — when bodypart1 is lost the others usually are too (whole-animal detection
failure, not a bad keypoint):

- best-bodypart-per-frame ≥0.9 = **40.4 %** (T1) vs bodypart1 alone 38.1 % → **+2 % only**.
- "any of 3 ≥0.9" = 40.4 % → same.

✅ bodypart1 is a fine choice; combining bodyparts buys ~2 %. Don't bother.

### 1c. The 0.9 likelihood threshold is fine — likelihood is bimodal
frac≥0.9 ≈ frac≥0.6 (0.381 vs 0.399). Confidence is essentially 0 or 1; there's no
"marginally usable" middle band to rescue. ✅ **Lowering the threshold to 0.6 recovers ~2 %
of frames — not worth it, and it would admit genuine garbage** (the low-lik frames have
x/y at −2 … 1919, i.e. off-frame). Keep 0.9.

### 1d. Interpolation is conservative — and heavier interpolation is dangerous
Current code fills only gaps ≤5 frames (0.25 s). Because tracking is sparse, many gaps are
longer and left NaN (correct). ⚠️ **Do not** add aggressive model-based interpolation
(Kalman/spline) to bridge long gaps for a remapping study — it fabricates position exactly
where the animal's location is unknown, biasing rate maps. The conservative gap fill is the
right call.

### 1e. 💡 The biggest positional lever for *remapping* is representation, not tracking
The pipeline linearizes to a **1-D shared axis = stem + b1 + b2 only**. Two consequences:
- **b3/b4 (novel arms) are excluded from the remapping comparison by construction** — yet
  T2 spends ~20 % of time there. Cross-trial remapping is only ever measured on the shared
  arms.
- Collapsing 2-D position to 1-D throws away within-arm and junction structure that a place
  field could remap in.

**Options that would likely improve remapping sensitivity** (in rough order):
1. **2-D rate maps** (occupancy-normalized (x,y) fields) + 2-D spatial correlation for
   remapping, instead of / alongside the 1-D axis. More sensitive to partial remapping.
2. Distinguish **rate remapping vs global remapping** (correlation of field *location* vs
   change in *rate*), not a single Pearson r → stable/remap bin.
3. Report **population-vector correlation (PVC)** per bin (NB4 already started this) as the
   population-level companion to the single-cell r.

---

## 2. Data cleaning — mostly right

| Step | Setting | Verdict |
|---|---|---|
| likelihood gate | 0.9 | ✅ correct (bimodal; see 1c). |
| jump rejection | >50 px/frame → NaN | ✅ reasonable (~5 cm at 10.8 px/cm; catches teleports). |
| gap fill | ≤5 frames linear | ✅ conservative and correct (see 1d). |
| spatial outlier | outside 1–99 pct + 10 % margin, ×2 | ⚠️ fine, but it's a per-recording percentile — recomputed, not a fixed arena bound. Harmless here. |
| speed smoothing | Gaussian σ=1 frame | ✅ minor. |
| temporal gap mask | >0.75 s DLC gap → NaN | ✅ good — prevents interpolating across long dropouts. |

Nothing here is wrong. The cleaning is appropriately conservative; the limitation is the
*input* tracking (§1), not the cleaning.

---

## 3. Neural matrix — S is the right choice, and the loader is now verified

### 3a. `idx_components` off-by-one — RESOLVED
`idx_components` is **0-based**: min=0, max=1420, K_total=1421 (T1); accepted 1281 + bad 140
= 1421 exactly. **The inline notebook loader (uses idx as-is) is CORRECT.** The legacy
`scripts/data_loader_enhanced.py` subtracts 1 (MATLAB→Python) → min would become −1 and every
neuron shifts by one → **that module is buggy; do not use it.** ✅ (This closes the open
§8.7 question in the audit — current results are unaffected because they use the inline loader.)

### 3b. Which matrix decodes position best? S wins.
Same preprocessing (positive + smooth), matched 958 cells, speed≥2, bins=10:

| matrix | decoding |
|---|---|
| **S** (deconvolved) | **0.159** |
| C (denoised calcium) | 0.157 |
| F_dff (ΔF/F) | 0.145 |

✅ **S is the right matrix** — marginally over C, clearly over ΔF/F. (The signal-variant
search in the master notebook already confirmed `raw_pos_S`/`smooth_S` beat `thr90`/`rect_C`.)

### 3c. SNR / component quality
- `SNR_comp` contains **inf** (finite 97.6–97.8 %). SNR filtering must stay **off** (it is).
  If ever enabled, clean inf/NaN first. ⚠️
- `r_values` (spatial footprint consistency, −0.59…0.99) and `cnn_preds` are available and
  were used by CaImAn to define `idx_components`; we inherit that acceptance. ✅ reasonable —
  no need to re-derive acceptance.

### 3d. Cell registration is robust
Cosine+Hungarian match count degrades smoothly with threshold (no cliff):

| threshold | pairs | median cosine |
|---|---|---|
| 0.4 | 1062 | 0.863 |
| **0.6** | **958** | **0.872** |
| 0.8 | 715 | 0.895 |

✅ 0.6 is a defensible middle; 958 is not a fragile number. One caveat: Hungarian forces
**1-to-1** matching — fine for stable footprints, but it cannot represent a cell that split/merged
between sessions. Acceptable for two same-day trials. Worth a one-line sensitivity note in the paper.

---

## 4. The remapping metric itself

Current: Pearson r between the two per-trial 1-D rate maps, binned into stable (r≥0.3) /
remap (r<0.1). This is standard but coarse:
- ⚠️ A single r conflates **rate** changes and **spatial** changes.
- 💡 Add: (a) 2-D field correlation (§1e-1), (b) rate-vs-global remapping split (§1e-2),
  (c) PVC per bin (§1e-3), (d) a within-trial *reliability ceiling* — a cell can't show
  cross-trial stability above its own odd/even split-half reliability, so **normalize
  cross-trial r by split-half r** to separate "remapped" from "just noisy".

The (d) point is important here: median split-half is low (~+0.1), so many "remapping"
cells may simply be unreliable, not genuinely remapped. Reporting the ratio would make the
53 % remapping figure defensible.

---

## 5. The real ceiling: n = 1

Everything is **one mouse, one session, two trials** — descriptive, no statistics across
animals. The corrected 37 % stable / 53 % remap is a solid *within-session* estimate, but
the scientific claim needs the other 3 sessions (and ideally more animals) run through the
same corrected pipeline. The stem-fitter and methods module are session-agnostic, so this
is now mechanical, not research-blocked.

---

## 6. Ranked recommendations

| # | Action | Why | Effort |
|---|---|---|---|
| 1 | Run the corrected pipeline on **0703/0714/0825** | turns n=1 into n=4 (drug vs saline) — the only thing that makes remapping a *result* | low (mechanical) |
| 2 | Add **2-D rate-map remapping** alongside the 1-D axis | recovers within-arm / novel-arm remapping the 1-D collapse hides | medium |
| 3 | **Normalize cross-trial r by split-half reliability** | separates true remapping from unreliable cells (median SH is only ~0.1) | low |
| 4 | Delete/replace `scripts/data_loader_enhanced.py` (idx−1 bug) | prevents a future off-by-one if anyone imports it | trivial |
| 5 | Fit T2 **arm** polylines from data (stems already done) | 19.5 % of T2 frames still >50 px off; affects b3/b4 | medium |
| 6 | Report registration & threshold **sensitivity** | pre-empts reviewer questions; numbers are already robust | low |

**Not worth doing:** switching/combining DLC bodyparts (§1b), lowering the likelihood
threshold (§1c), heavy trajectory interpolation (§1d), switching off S (§3b). These were
tested and don't help.

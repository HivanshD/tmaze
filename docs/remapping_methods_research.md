# Place-Cell Remapping: Methods Research and Application to the T-Maze Two-Trial Project

This document is a practical reference on how place-cell **remapping** is measured, validated, and reported in the hippocampal literature, mapped onto **this project's** design: miniscope 1-photon CA1 calcium imaging (CNMF-E / CaImAn), DLC tracking of a mouse on a T-maze, two trials per session (Trial 1 familiar shared arms `stem/b1/b2`; Trial 2 adds novel arms `b3/b4`), cells registered across trials by `A` footprint overlap, position linearized and binned into 1D rate maps, remapping currently quantified as cross-trial Pearson correlation of matched cells.

The project's own current headline numbers (from `NBMASTERFINAL.ipynb`) are: **958 matched neurons**, **median cross-trial r ≈ 0.65**, **346/354 ≈ 97.7% "stable"** among the pooled shared-arm place cells (~37% place cells by a lax split-half criterion). There is stated concern this stability is **inflated**. This report explains why that concern is well-founded and what the literature recommends instead.

---

## 1. Types of Remapping

Remapping = a change in the hippocampal spatial representation between two conditions (contexts, trials, environments). The field's vocabulary was built up from three foundational bodies of work:

- **Muller & Kubie (1987)**, *J Neurosci* 7:1951–1968 — the first systematic manipulation study. Rotating a cue card rotated firing fields; other manipulations (scaling the enclosure) moved/rescaled fields. Established that place fields are anchored to controllable sensory cues and can reorganize when cues change. ([JNeurosci](https://www.jneurosci.org/content/7/7/1951/tab-article-info))
- **Leutgeb et al. (2005)**, *Science* 309:619–623 — separated two distinct phenomena and coined the modern terms. ([summary via Frontiers review](https://www.frontiersin.org/articles/10.3389/fnbeh.2017.00253/full))
- **Colgin, Moser & Moser (2008)**, "Understanding memory through hippocampal remapping," *Trends Neurosci* 31:469–477 — the canonical review tying remapping to pattern separation / memory. ([PubMed](https://pubmed.ncbi.nlm.nih.gov/18687478/)); updated by **"Remapping revisited"**, *Nat Rev Neurosci* (2024). ([Nature](https://www.nature.com/articles/s41583-024-00817-x))

### The main categories

| Type | What changes | What stays | Diagnostic signature |
|---|---|---|---|
| **Global remapping** | *Which* cells are active and *where* their fields sit — fields relocate independently, cells turn on/off | Nothing systematic; the map is statistically independent | Rate-map correlation near 0; PV correlation near 0; field centroids scatter randomly; active-cell overlap near chance |
| **Rate remapping** | In-field *firing rate* is scaled up/down | Field *locations* preserved (same cells, same places) | High spatial correlation of *normalized* maps but large mean-rate differences; fields co-localize |
| **Partial remapping** | A *subset* of cells remaps while others stay put | A fraction of the ensemble is coherent | Bimodal distribution of per-cell correlations (a stable mode near +1 and a remapped mode near 0) |

Key mechanistic point from Leutgeb 2005: the hippocampus uses **dual coding** — global remapping selects *which* ensemble represents a context (driven by entorhinal grid realignment), while rate remapping modulates *how strongly* within a fixed ensemble (more prominent in CA3). CA1 tends to show smoother, more graded behavior than CA3.

### How this maps to the project
The T-maze two-trial design is **not** the classic "same environment, changed cue" remapping experiment. It is closer to a **partial-context-change / novel-space** paradigm: the shared arms are physically unchanged, but Trial 2 adds new arms and (likely) a novelty/behavioral-state change. So the biologically interesting questions are:
1. On **shared arms**, is the map **stable** (fields preserved), **rate-remapped** (same fields, different gain), or **globally remapped** (fields relocate)? A single Pearson r conflates the first two — see §2.
2. On **novel arms**, do cells **recruit new fields** (field formation), and do familiar-arm cells change rate when novelty is introduced? See §5.

---

## 2. Metrics for Remapping / Map Similarity

### 2.1 Spatial rate-map correlation (Pearson / Spearman)
**What:** Pearson r between a cell's binned rate-map vector in condition A vs B (the project's current metric). Spearman is the rank-based analogue, robust to monotone nonlinearity and outlier bins.
**Intuition:** r ≈ +1 → same field shape/location; r ≈ 0 → unrelated; r < 0 → anticorrelated fields.
**Failure modes:**
- **Conflates rate remapping with stability.** Pearson is invariant to scale and offset, so a cell whose field doubles in rate but stays put reads r ≈ +1. You cannot detect rate remapping with Pearson alone — you must add a **mean-rate / rate-overlap** metric.
- **Few bins → unstable, discretized r.** With only **10 bins** (this project), r has very few degrees of freedom; one or two bins dominate, and the null distribution is coarse. Literature commonly uses far finer 1D binning (e.g., 2–5 cm bins → 20–50+ bins on a maze arm).
- **Smoothing inflates r.** Spatial smoothing correlates neighboring bins; the project's own `NB6_remapping_diagnostics` shows stable fraction rising from 0.056 (σ=0.5) to 0.356 (σ=3.0) — a factor of ~6 driven purely by smoothing.
- **Occupancy mismatch biases r** (see §3–4).
- **Sensitive to low firing / empty bins** — sparse calcium maps produce many near-zero bins that make r driven by noise.

### 2.2 Population vector (PV) correlation
**What:** For each spatial bin, build a vector across cells of their rates in that bin; correlate the condition-A vector against the condition-B vector, bin by bin (or pool all bins). ([Definition context](https://pmc.ncbi.nlm.nih.gov/articles/PMC10368421/))
**Intuition:** Measures whether the *population* represents each location the same way. Complementary to per-cell correlation: PV is a population-level, location-indexed similarity. Classic benchmark values: same room across trials PV r ≈ 0.65; different rooms PV r ≈ 0.08 (global remapping). ([PNAS "eleven rooms"](https://www.pnas.org/doi/10.1073/pnas.1421056111))
**Failure modes:** Requires the *same registered cells* across conditions (so it inherits registration error, §4). A diagonal-vs-off-diagonal PV matrix (bin i in A vs bin j in B) is more informative than a single number — the diagonal ridge tells you if representations are spatially aligned or shifted.

### 2.3 Spatial information (Skaggs bits/spike)
**What:** Skaggs et al. (1993): `SI = Σ_i p_i (r_i / r̄) log₂(r_i / r̄)`, where `p_i` = occupancy probability of bin i, `r_i` = rate in bin i, `r̄` = mean rate. Units: **bits/spike** (specificity); multiply by `r̄` for bits/second (rate). ([NeurIPS 1992 paper](https://proceedings.neurips.cc/paper/1992/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf))
**Use:** Defines *whether a cell is spatially tuned at all* in a given condition — a prerequisite, not a remapping metric. Compare SI(T1) vs SI(T2) to detect changes in tuning quality (e.g., novelty sharpening).
**Failure modes:**
- **Biased upward by low sample counts and few spikes** — sparse calcium events inflate SI. Use the bias-corrected estimators or (better) always compare to a **shuffle** null (§3). See [Bias-free estimation, PLoS Comp Biol 2022](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009832).
- Coarse binning reduces sensitivity.

### 2.4 Map stability via split-half / odd-even correlation
**What:** Correlate the rate map from one half of a session (first/second half, or odd/even laps) against the other half. This is a *within-condition reliability* measure, not a cross-condition remapping measure.
**Use:** Screens for cells that even *have* a reproducible field before you ask whether it remaps. Odd/even **laps** is preferred over first/second **half** because it controls for within-session drift and coverage changes.
**Failure modes (critical for this project):** First-half/second-half split is biased when the animal covers space unevenly across the session — exactly the T-maze case, where early vs late exploration differ. The project reports single-trial split-half is near-zero and is the biggest gate (958 → 354). Using **odd/even traversals** rather than time-halves would be fairer.

### 2.5 Place-field centroid / center-of-mass (COM) shift
**What:** Distance between the field peak (or COM) in A vs B. A histogram of shifts across cells distinguishes stable (peak near 0), globally remapped (uniform), and directional expansion (systematic backward shift, §5).
**Use:** Intuitive, directly interpretable in cm. Distinguishes *field movement* from *rate change* — the thing Pearson can't do.
**Failure modes:** Only defined for cells with a clear single field; multi-peaked or diffuse maps give unstable COM. Sensitive to binning.

### 2.6 Rate overlap / mean-rate difference
**What:** `rate_overlap = min(r̄_A, r̄_B) / max(r̄_A, r̄_B)` (or the normalized rate difference `|r̄_A − r̄_B| / (r̄_A + r̄_B)`). Standard companion to spatial correlation in the Leutgeb framework.
**Use:** This is the metric that **isolates rate remapping**. High spatial correlation + low rate overlap = rate remapping; high both = full stability; low spatial correlation = global remapping.
**Failure modes:** Confounded by any condition-wide gain difference in the signal — e.g., the project's known **T2/T1 threshold ratio ≈ 0.81** asymmetry, which would masquerade as rate remapping. Must be controlled (§4).

### 2.7 Cosine similarity
**What:** `cos(A,B) = (A·B)/(‖A‖‖B‖)` between rate-map vectors. Like Pearson but *without mean-centering* — so it does not treat the mean rate as noise.
**Use:** Sometimes preferred for sparse non-negative activity (calcium), because it keeps zero as a meaningful baseline. Note the project already uses cosine for **footprint** overlap in registration (median 0.872) — do not confuse footprint cosine with rate-map cosine.
**Failure modes:** Dominated by high-rate bins; still scale-invariant so also cannot see pure rate remapping.

### 2.8 Representational similarity analysis (RSA)
**What:** Build a representational dissimilarity matrix (RDM) over conditions/locations (1 − PV correlation), then compare RDM structure across conditions or to a model RDM.
**Use:** Best when you have *many* conditions/locations and want to ask whether the *geometry* of the representation is preserved. For a 2-trial design it reduces to PV correlation, so RSA is lower priority here — but a **location × location PV similarity matrix** (a mini-RDM over maze bins) is a very useful figure.

### Comparison table

| Metric | Measures | Sees rate remapping? | Pros | Cons / failure modes | When to use |
|---|---|---|---|---|---|
| **Pearson rate-map r** (current) | Per-cell field-shape similarity | **No** (scale-invariant) | Simple, standard | Conflates rate & stability; smoothing/bin/occupancy sensitive | First pass, but never alone |
| **Spearman r** | Rank field similarity | No | Robust to outliers/nonlinearity | Same conflation; less power with few bins | Sparse/skewed maps |
| **PV correlation** | Population coding of each location | Partially | Population-level; benchmarkable | Needs registration; single number hides structure | Cross-trial population claim |
| **Skaggs SI (bits/spike)** | Spatial tuning strength | n/a | Standard "is it a place cell" | Upward bias at low counts; needs shuffle | Define place cells per trial |
| **Split-half / odd-even r** | Within-condition reliability | n/a | Screens for reproducible fields | Time-half biased by coverage; use odd/even laps | Gate before remapping |
| **Centroid / COM shift** | Field *movement* (cm) | No (it's the complement) | Interpretable; separates move vs gain | Needs single clear field | Distinguish global vs rate |
| **Rate overlap / mean-rate diff** | In-field gain change | **Yes (this is its job)** | Isolates rate remapping | Confounded by signal-scale asymmetry (T2/T1=0.81) | Always pair with spatial r |
| **Cosine similarity** | Non-centered map similarity | No | Keeps zero meaningful (calcium) | High-rate-bin dominated | Sparse non-negative maps |
| **RSA / PV RDM** | Representational geometry | Via PV | Scales to many conditions | Overkill for 2 trials | Location×location matrix figure |

**Headline recommendation:** replace the single Pearson r with the **Leutgeb pair — {spatial correlation, rate overlap}** — plus **centroid shift**. That trio distinguishes stability vs rate remapping vs global remapping, which one number cannot.

---

## 3. Statistical Validation: Nulls, Shuffles, and Multiple Comparisons

### 3.1 The gold-standard within-cell shuffle: circular time-shift
The standard significance test for spatial tuning (SI, field reliability) is to **circularly shift the activity trace relative to the position track** by a random offset, recompute the metric, repeat ~500–1000×, and call the cell significant if the true value exceeds the **95th percentile** of the shuffle distribution. The shift is drawn from e.g. **±(60 s … session−60 s)** so it never trivially re-aligns. ([Method described in miniscope PC studies](https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2021.640350/full))

**Why circular time-shift, not map-roll:** it destroys the temporal activity–position relationship *while preserving the autocorrelation structure of both the activity and the trajectory*. This is the correct null for "is this cell's spatial tuning better than chance given its own bursty statistics." The project's own notes flag that `NBMASTERFINAL` uses a **map-roll / bin-shift** shuffle instead — that is weaker: rolling a 10-bin map has only ~10 distinct outcomes and does not respect the temporal/behavioral coupling. **This should be replaced with a circular time-shift on the raw activity vs. linearized position.**

### 3.2 Nulls specifically for remapping / stability
"Is this cell stable or remapped across trials?" needs a **cross-condition null**, distinct from the within-condition SI null:
- **Trial-shuffle / session-swap null:** recompute the cross-trial correlation after shuffling the trial-to-trial cell identity (pair cell *i* in T1 with a random cell *j* in T2). This gives the distribution of correlations expected if the two maps were unrelated → a **remapping threshold**. A cell is "stable" only if its true cross-trial r exceeds e.g. the 95th percentile of this null.
- **Circular-shift null within each trial**, then correlate the two shifted maps, to get a per-cell chance correlation baseline.
- **Cell-ID shuffle for population metrics (PV):** permute cell identities between conditions to get the null PV correlation.

The crucial discipline: **"stable" and "remapped" must be defined against an explicit null, not against an arbitrary fixed cutoff** like r ≥ 0.3 or r ≥ 0.5. The project currently uses fixed cutoffs (0.3, 0.5), which are not anchored to chance and vary in meaning with bin count and smoothing.

### 3.3 Multiple comparisons
Testing hundreds of cells inflates false positives. Options: FDR (Benjamini–Hochberg) across cells; or, better for this design, report the **distribution / fraction** of stable cells and compare *that fraction* to the shuffle-expected fraction, rather than counting individually "significant" cells. A binomial test on "N stable of M" vs the shuffle false-positive rate is a clean population statement.

### 3.4 How occupancy differences bias correlations (the core statistical trap here)
If the animal samples the shared arms **differently in T1 vs T2** (it does — Trial 2 shifts most time to novel arms), then:
- Bins with poor coverage in one trial have noisy rate estimates → **deflate** correlation, or get dropped by occupancy thresholds, shrinking the compared vector.
- Selecting only well-covered bins that *happen* to be well-covered in both trials **biases toward the maze regions the animal treated similarly**, which are the regions most likely to look stable → **inflate** stability.
This is why occupancy must be explicitly matched (§4.1), and why the current 97.7% stable figure is suspect: it is computed on a doubly-selected set (pooled-stable cells × well-covered shared bins).

---

## 4. Confounds Specific to This Design (and Literature Controls)

### 4.1 Occupancy / coverage mismatch between trials
**Problem:** T2 spends ~59% of time on novel arms; shared-arm occupancy (stem 175 s, b1 90 s, b2 78 s in T2) is far lower and unevenly distributed vs T1.
**Literature control:** **occupancy/speed matching by subsampling.** Studies that compare pre- vs post-event maps subsample frames so the occupancy (and speed) distributions match across conditions before computing any map correlation. ([Aversive-remapping eLife study uses exactly this](https://elifesciences.org/articles/80661)) Concretely: for each shared-arm bin, subsample the higher-occupancy trial down to the lower trial's dwell time (bootstrap-averaged over many draws). Report correlations on the *matched* maps.

### 4.2 Running-direction (inbound vs outbound) mixing
**Problem:** On a linearized maze, place fields are **directional** — a cell can have a field running outbound but not inbound. Pooling both directions into one rate map blurs and *deflates* apparent reliability and cross-trial correlation. Literature detects fields **separately per direction**. ([Directional fields on linear tracks](https://www.frontiersin.org/journals/neural-circuits/articles/10.3389/fncir.2012.00006/full))
**Control:** Split each arm's traversals into inbound and outbound, build direction-specific maps, and do remapping analysis **within direction**. The project's own `NB_final_report` preferred outbound-only; `NBMASTERFINAL` pools all directions — a likely source of artificially low within-trial reliability.

### 4.3 Speed thresholding
**Problem:** Immobility produces position-independent activity (and calcium "off" periods) that corrupt rate maps. But too high a threshold discards data and reduces per-bin sampling.
**Literature norm:** ~1–5 cm/s (commonly 2–3 cm/s for hippocampal maze work). The project's `5 cm/s` in the final notebook is at the strict end and drops more frames than its own exploratory notebooks (2 cm/s). Sensitivity-test 2 vs 3 vs 5.

### 4.4 Number of bins and smoothing
**Problem:** Coarse bins (10 over 234 cm ≈ 23 cm/bin) flatten fields and give correlation few degrees of freedom; heavy smoothing (σ=1.5 bins) artificially couples neighbors and **inflates** both stability and split-half. The project directly measured this inflation (σ sweep 0.056 → 0.356).
**Control:** Use finer bins (target ~2–5 cm/bin, i.e. dozens of bins) and **report the σ/bin sensitivity curve** rather than a single value. Smooth *occupancy and activity with the same kernel*, and never smooth then hard-threshold (the project's smooth→90th-pctile order can smear a transient then keep the smeared tail).

### 4.5 Cell-registration errors
**Problem:** False matches (cell *i* in T1 paired with a different cell in T2) inject random maps → **deflate** stability. Conversely, only analyzing very high-overlap matches can **bias toward** cells whose footprints (and possibly tuning) are most stable. Registration error rates of <5% are typical for good footprint-overlap methods (e.g. CellReg). ([CellReg, Neuron 2017](https://pubmed.ncbi.nlm.nih.gov/29069591/))
**Status here:** Registration looks strong (958 matches, median footprint cosine 0.872, centroid 2.1 px), and the project showed rigid/affine transforms didn't change remapping metrics — so registration is *not* the main confound. But: (a) report remapping as a function of registration confidence quartile (the project has this in `NB3`), and (b) beware that requiring high overlap can pre-select stable cells.

### 4.6 Low firing rates in calcium data
Sparse events make SI biased-high and correlations noisy. Use event-count-aware SI estimators or shuffle nulls, and set a minimum number of transients/events per cell for inclusion.

### 4.7 Deconvolved `S` vs denoised `C` as the activity signal
**Trade-off:** `S` (deconvolved events) is closer to spikes and sparser — most faithful to the "firing rate map" concept, but hard-thresholding it (the project's smooth→90th percentile → ~3% nonzero) discards weak-but-real events. `C` (denoised trace) is denser, decodes position better, but blurs discrete events and can inflate apparent field width/stability. ([CNMF-E / OASIS deconvolution background](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005423))
**Project evidence:** thresholded `S` gives the *fewest* reliable cells (T1 62/T2 83) vs smoothed `S` (146/203) and rectified `C` (248/308); decoding rises 0.126 → 0.231 (smooth S) → 0.258 (rectified C). **The current thresholded-`S` path is the most conservative choice and likely suppresses real structure.** Best practice: pick one principled signal (e.g. lightly-smoothed non-negative `S`, or z-scored `C` for decoding), and **hold it fixed** while reporting sensitivity to the alternative.

**Signal-scale asymmetry caution:** the T2/T1 per-neuron threshold ratio ≈ 0.81 means the *same* thresholding rule keeps different fractions of events per trial → a spurious rate difference. Use **pooled per-neuron thresholds** (the project already does this in `build_E_remapping`) or match event rates before comparing maps.

---

## 5. Novel-Arm / Novelty Analysis

The novel arms `b3`/`b4` (≈59% of Trial-2 time) are currently linearized but **excluded** from the place-cell / remapping summary. The literature treats newly available space as a first-class phenomenon:

- **Field formation on first exposure.** Cells recruit new place fields rapidly (often within the first few passes) in novel space; the *fraction* of cells with novel-arm fields and the *lap of first firing* are standard readouts.
- **Backward shift / expansion with experience.** In novel environments CA1 fields show a **backward shift of the center of mass** across laps (NMDA-receptor/LTP-dependent), though the classic field *expansion* seen in familiar environments is attenuated in novel ones. CA3 shows little expansion. ([Dong et al., PLoS ONE 2012](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0036035); [Dong et al., Nat Commun 2021 CA1 vs CA3](https://www.nature.com/articles/s41467-021-23260-3)) → On `b3/b4`, quantify **per-lap COM shift** and **field skewness** as novelty signatures.
- **Rate changes on familiar arms during novelty.** Introducing novel space can drive **rate remapping on the unchanged (shared) arms** and transient global instability, often via disinhibition (VIP interneurons) in novel contexts. ([VIP disinhibition preprint](https://www.biorxiv.org/content/10.1101/2025.02.01.636072.full.pdf)) → This is a positive prediction for the shared-arm analysis: expect *rate* changes even if fields stay put — measurable only with the rate-overlap metric, not Pearson.
- **Novelty sharpens spatial information with experience.** SI increases over exposure. → Compare SI on `b3/b4` early vs late in Trial 2.

**Concrete novel-arm analyses to add:**
1. Count/fraction of registered cells that fire selectively on `b3`/`b4` with significant SI (circular-shift null).
2. Per-lap COM trajectory on novel arms (test for backward shift).
3. Shared-arm **rate overlap** T1 vs T2 (test for novelty-induced rate remapping).
4. Are novel-arm cells drawn from previously silent cells or from shared-arm cells that "moved"? (registration lets you ask this directly).

---

## 6. Best-Practice Recommendations for Reporting Remapping on a Small Dataset

One mouse, few sessions, sparse calcium — the reporting must be conservative *and* unbiased. Field consensus:

1. **Report distributions, not just medians/fractions.** Show the full histogram of per-cell cross-trial correlations. Partial remapping appears as bimodality that a median hides.
2. **Define stability against an explicit shuffle null**, not a fixed r cutoff. Report the stable *fraction above chance* and its confidence interval (bootstrap over cells).
3. **Do not pre-select on the variable you then measure.** Selecting pooled-stable cells and *then* reporting their cross-trial stability is **circular** — it is the central flaw in the current 97.7% figure. Choose the analysis population by a criterion **independent of cross-trial similarity** (e.g., significant SI in *either* trial, or split-half reliability *within a single trial*), then measure remapping on that fixed set.
4. **Report multiple cell definitions side by side** (all matched; SI-significant in either trial; single-trial reliable) so the reader sees how conclusions depend on the gate.
5. **Occupancy/speed-match** the two trials by subsampling before any correlation.
6. **Give the sensitivity curves** (bins, σ, speed threshold, signal choice) as supplementary — the project already has most of these; surfacing them is more honest than hiding one setting.
7. **Bootstrap confidence intervals** over cells (and, where possible, over laps) instead of relying on n = 1 animal p-values. State clearly that inference is at the cell/lap level within one animal.
8. **Separate rate remapping from global remapping explicitly** using {spatial correlation × rate overlap}.

---

## 7. Recommendations for THIS Project

### What the current pipeline gets RIGHT
- **Cross-trial cell registration by footprint overlap** is solid (958 matches, cosine 0.872, centroid 2.1 px; robust to transform choice). Not the bottleneck.
- **Linearization + branch-distance alignment** of shared arms is explicit and defensible; better than forcing pixel-space alignment.
- **Pooled per-neuron thresholds** for the remapping rebuild correctly address the T2/T1 = 0.81 signal-scale asymmetry — keep this.
- **Occupancy-normalized rate maps** and a shuffle-based SI test exist — the scaffolding is right.

### What the current pipeline likely gets WRONG (in priority order)
1. **Circular selection bias in the remapping claim (biggest issue).** Median r ≈ 0.65 / 97.7% stable is computed on cells *pre-selected for pooled shared-arm split-half reliability* — i.e., cells already chosen for being stable. This inflates stability, exactly as the project's own `NB6` (13.7–17.9% stable on broader sets) and `Master_Notebook_v4` (4.7% stable on all matched cells) reveal. **Fix:** define the analysis set by a cross-trial-independent criterion (SI-significant in *either* trial), then report remapping on all such cells, with the full correlation histogram.
2. **Pearson-only metric conflates rate remapping with stability.** Given the novelty design predicts *rate* changes on shared arms, this is a real interpretive loss. **Fix:** add **rate overlap** and **centroid shift**; report the Leutgeb {spatial-corr, rate-overlap} plane.
3. **No explicit remapping null.** "Stable" uses fixed cutoffs (0.3/0.5) unanchored to chance. **Fix:** trial-identity–shuffle null → data-driven stability threshold; report stable fraction above chance with bootstrap CI.
4. **Weak SI shuffle (map-roll, not circular time-shift; only 100 shuffles; 10 bins).** **Fix:** circular time-shift of activity vs linearized position, ≥500 shuffles, finer bins.
5. **Occupancy mismatch between trials not matched.** T2 shared-arm coverage is low and uneven. **Fix:** subsample-match occupancy per shared bin before correlating; report on matched maps.
6. **Directions pooled.** Likely deflates within-trial reliability and cross-trial r. **Fix:** split inbound/outbound, analyze within direction (at least as a sensitivity check).
7. **Coarse 10-bin maps + σ=1.5 smoothing.** Few DoF for r; smoothing demonstrably inflates stability (0.056→0.356). **Fix:** finer bins (~2–5 cm/bin), report σ sensitivity, and separate smoothing from thresholding order.
8. **Thresholded-`S` signal is the most conservative option and suppresses cells.** **Fix:** hold geometry fixed, re-run with lightly-smoothed non-negative `S` (and rectified `C` as a check); the project's own evidence (62/83 vs 146/203 vs 248/308 reliable cells) strongly favors a less aggressive signal.
9. **Novel arms excluded from the biology.** ~59% of Trial-2 experience is unanalyzed. **Fix:** add the §5 novel-arm analyses (field recruitment, per-lap COM/backward shift, SI early-vs-late), and test for novelty-induced **rate** remapping on shared arms.
10. **Speed threshold 5 cm/s at the strict end.** **Fix:** sensitivity-test 2/3/5 cm/s.

### A concrete, unbiased remapping protocol for this dataset
1. Signal: lightly-smoothed non-negative `S`, pooled per-neuron threshold; report rectified-`C` as sensitivity.
2. Behavior: speed ≥ 2–3 cm/s; split inbound/outbound; **occupancy-match** shared arms T1 vs T2 by subsampling.
3. Maps: ~2–5 cm/bin; fixed modest smoothing; report σ/bin sensitivity.
4. Place-cell definition (per trial): Skaggs SI vs **circular-shift null** (≥500 shuffles, 95th pctile). Analysis set = cells SI-significant in **either** trial (independent of cross-trial similarity).
5. Remapping metrics on that fixed set: per-cell **spatial correlation**, **rate overlap**, **centroid shift**; population **PV correlation** and a location×location PV matrix.
6. Stability call: trial-identity–shuffle **null**; report stable fraction above chance + bootstrap CI; show the **full correlation histogram** (look for bimodality = partial remapping).
7. Novel arms: field-recruitment fraction, per-lap COM/backward shift, SI early-vs-late on `b3/b4`.
8. Report **all matched / SI-either-trial / single-trial-reliable** side by side so no single gate drives the story.

---

## Key References
- Muller RU, Kubie JL (1987). *J Neurosci* 7:1951–1968. [link](https://www.jneurosci.org/content/7/7/1951/tab-article-info)
- Skaggs WE, McNaughton BL, Gothard KM, Markus EJ (1993). "An information-theoretic approach to deciphering the hippocampal code." *NeurIPS*. [PDF](https://proceedings.neurips.cc/paper/1992/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf)
- Leutgeb S, Leutgeb JK, Barnes CA, Moser EI, McNaughton BL, Moser MB (2005). "Independent codes for spatial and episodic memory..." *Science* 309:619–623. [review context](https://www.frontiersin.org/articles/10.3389/fnbeh.2017.00253/full)
- Colgin LL, Moser EI, Moser MB (2008). "Understanding memory through hippocampal remapping." *Trends Neurosci* 31:469–477. [PubMed](https://pubmed.ncbi.nlm.nih.gov/18687478/)
- "Remapping revisited: how the hippocampus represents different spaces." *Nat Rev Neurosci* (2024). [Nature](https://www.nature.com/articles/s41583-024-00817-x)
- Alme CB et al. (2014). "Place cells... eleven maps for eleven rooms." *PNAS*. [link](https://www.pnas.org/doi/10.1073/pnas.1421056111)
- Dong C, Madar AD, Sheffield MEJ (2021). "Distinct place cell dynamics in CA1 and CA3 encode experience in new environments." *Nat Commun*. [link](https://www.nature.com/articles/s41467-021-23260-3)
- Dong/Wu et al. (2012). "Functional differences in backward shifts of CA1 and CA3 place fields in novel and familiar environments." *PLoS ONE*. [link](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0036035)
- Sheintuch L et al. (2017). CellReg: "Tracking the same neurons across multiple days." *Cell Reports* / [Neuron PubMed](https://pubmed.ncbi.nlm.nih.gov/29069591/)
- Bias-free spatial information estimation. *PLoS Comput Biol* (2022). [link](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009832)
- Aversive-experience remapping with occupancy/speed matching. *eLife* (2022). [link](https://elifesciences.org/articles/80661)
- OASIS fast deconvolution. *PLoS Comput Biol* (2017). [link](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005423)

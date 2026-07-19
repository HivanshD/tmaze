# Next Code Changes Ranked

This is a practical ranking of the next method changes to try after the audit. It is not a request to edit code now. It is a planning document for the first implementation pass.

## Ranking principle

- Higher priority means: likely to change the scientific conclusion, strongly supported by the experimental notebooks, and relatively easy to validate.
- Lower priority means: useful, but either more interpretive, more invasive, or less directly tied to the low-count problem.

| Priority | Change | Where to change it | Why it matters | Expected effect on place-cell count | Risk | How to validate |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reduce or remove per-neuron `p90` thresholding on `S` for the main pooled map pipeline. Compare `raw+ S`, `smooth-only S`, `thr-only S`, and `smooth->thr`. | `NBMASTERFINAL.ipynb` signal-builder cells `32` and `36`; future modular version should also map onto `scripts/s_processing_enhanced.py`. | Signal-comparison notebooks are the strongest repo-wide evidence that current thresholded `S` is suppressing recoverable spatial structure. | High increase in lax count; moderate to high increase in strict count if weak fields are currently being zeroed out. | Can inflate noisy cells if no replacement quality control is added. | Rerun the exact final geometry with only the signal variant changed. Compare funnel counts, split-half distributions, SI, and example maps for the same matched-cell set. |
| 2 | Relax pooled-analysis speed threshold from `5 cm/s` to at least benchmark `2`, `3`, and `5 cm/s`. | `NBMASTERFINAL.ipynb` pooled-analysis mask block around cell `30`; any hard-coded speed override should be removed or made explicit. | Many experimental notebooks use `2 cm/s`, while the final notebook is stricter. This likely reduces occupancy and traversal count. | Moderate increase in both lax and strict counts, especially if occupancy is currently the bottleneck. | Can admit immobility or grooming frames if set too low. | Compare frame counts, occupancy-per-bin, split-half, and place-cell funnel under identical signal processing. |
| 3 | Lower the minimum occupancy rule to a fixed interpretable value such as `0.25` to `0.5 s/bin`, or at least benchmark against the current adaptive rule. | `NBMASTERFINAL.ipynb` map-building cells `37` and `48`, where occupancy masking is set for pooled and remapping maps. | Current final thresholds `24.26 s/bin` pooled and `11.94 s/bin` remap are likely harsh for a dataset where Trial 2 time is split onto novelty arms. | Moderate increase, mostly by rescuing bins and stabilizing map estimates for partially sampled cells. | Too-low occupancy can create noisy maps and false positives. | Plot occupancy-per-bin with threshold lines, then compare funnel counts and map smoothness. |
| 4 | Replace the current map-roll shuffle with a true time-shift shuffle of neural activity relative to position. | `NBMASTERFINAL.ipynb` helper function cell `37`, especially `shuffle_95()`. | The present shuffle is weak because it rolls already-computed maps across bins; it does not fully test whether activity-position coupling is meaningful. | Count may go up or down depending on current false-positive and false-negative balance; main benefit is defensibility, not guaranteed inflation. | More compute time; may lower SI-significant counts if current shuffle is too permissive. | Recompute SI significance for the same cells using `500` to `1000` circular time shifts, then compare which neurons change label. |
| 5 | Report remapping on broader comparison sets: all matched cells, `pc_t1 | pc_t2`, and pooled-stable cells, instead of only the pooled shared-arm stable subset. | `NBMASTERFINAL.ipynb` remapping selection block around cell `49`. | Current remapping stability is hard to interpret because the notebook pre-selects pooled reliable shared-arm cells. Broader reporting will make the story scientifically fairer. | Does not directly increase the final place-cell count, but it will likely reduce the apparent stable fraction and better expose remapping. | Makes the final story look less clean because stability will probably drop. | Export three side-by-side remapping summaries with the same metric and binning. |
| 6 | Add a dedicated T2-only novelty analysis for `b3` and `b4`. | `NBMASTERFINAL.ipynb` shared-axis and remapping sections around cells `26`, `38`, and `48`; likely requires a parallel novelty-axis block rather than reusing shared-arm-only logic. | Trial 2 spends major occupancy on novel arms, and those fields are currently invisible in the final count. This is the clearest biology gap in the repo. | High increase in total "spatially active in experiment" cell count, though not directly in shared-arm count. | Novel-arm results are not directly comparable to T1 shared-arm remapping; needs separate framing. | Produce novelty-arm occupancy plots, T2-only rate maps, and counts of cells significant on `b3` or `b4` but not on shared arms. |
| 7 | Test `15` and `20` bins under the final geometry instead of fixing `10` only. | `NBMASTERFINAL.ipynb` shared-map construction and rate-map helper cells `37` and `48`. | The repo never converged on one stable bin count. Some notebooks prefer `5` bins for reliability, others prefer `20` for quality, while final uses `10`. | Moderate change; could raise or lower counts depending on whether current maps are too coarse or too fragmented. | Too many bins can worsen sparsity; too few can blur peaks and inflate apparent stability. | Benchmark `10`, `15`, and `20` bins with the same signal and occupancy rule, then compare funnel counts, map examples, and remapping correlation. |
| 8 | Separate place-cell calling by trial first, then optionally use pooled data as a sensitivity analysis rather than the primary gate. | `NBMASTERFINAL.ipynb` pooled selection block around cells `30`, `38`, `48`, and `49`. | This addresses the concern that pooled criteria bias the result toward cells already stable across pooled shared arms. | Lax pooled count may fall, but per-trial candidate sets and remapping interpretation should become more honest. | Because single-trial reliability is weak, this may produce very low counts unless other signal settings are also relaxed. | Compare `pc_t1`, `pc_t2`, pooled PCs, and their overlaps under a signal path that has already been softened. |
| 9 | Add traversal- or lap-based reliability in addition to simple temporal split-half. | `NBMASTERFINAL.ipynb` helper function cell `37`; likely needs explicit branch-pass extraction from linearized position and branch IDs. | Several notebooks suggest temporal split-half is harsh when space coverage is uneven between first and second halves of a trial. | Could moderately increase strict counts if current split-half is rejecting cells with real but unevenly sampled fields. | More implementation complexity and some ambiguity about how to define a traversal near branch junctions. | Compare temporal split-half versus odd-even traversal reliability on the same cells. |
| 10 | Consider rectified `C` as a formal benchmark alongside `S`, even if `S` remains the preferred final signal. | New benchmark path parallel to current `S` pipeline; probably easiest to prototype in a clean copy of the final logic before any refactor. | Rectified `C` gave the largest reliable counts in this repo and improved decoding in several notebooks. | Potentially high increase, especially for lax counts and decoding accuracy. | Biological interpretation changes because `C` is denser and less event-like than deconvolved `S`. | Run the exact same geometry, occupancy, and criteria with rectified `C`, then compare maps and decoding, not just counts. |

## Recommended first implementation order

1. Keep geometry fixed.
2. Re-run the final notebook logic with a softer signal path.
3. Re-benchmark speed threshold.
4. Re-benchmark occupancy threshold.
5. Re-run counts at `10`, `15`, and `20` bins.
6. Replace the shuffle method.
7. Expand remapping reporting subsets.
8. Add novelty-arm analysis.

## Best first-pass package if time is limited

If you can only change three things first, the most informative package is:

1. Remove or soften `p90` thresholding.
2. Lower speed threshold from `5` to `2` or `3 cm/s`.
3. Report remapping on all matched cells and `pc_t1 | pc_t2`, not just pooled stable cells.

That package gives the fastest answer to the main question:

Is the low count mostly coming from signal sparsification and selection logic, or is it still low even after those are relaxed?

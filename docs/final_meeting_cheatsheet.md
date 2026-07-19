# Final Meeting Cheatsheet

This is a short pre-meeting refresher. It is written to be scanned quickly.

## 1. Five-sentence project summary

1. This project asks whether the same CA1 neurons keep or change their spatial firing patterns across two T-maze trials.
2. Trial 1 contains the stem and familiar shared arms `b1` and `b2`, while Trial 2 contains those same shared arms plus novel arms `b3` and `b4`.
3. The pipeline combines CNMF-E calcium outputs with DeepLabCut tracking, cleans and time-aligns behavior, linearizes the maze into 1D branch-distance coordinates, and registers the same neurons across trials using their `A` footprints.
4. The current final notebook detects place cells mainly on the shared arms, then compares Trial 1 and Trial 2 shared-arm maps for remapping.
5. The main open question is whether the low strict place-cell count is mostly biological, mostly methodological, or a mix of both.

## 2. Five-sentence place-cell diagnosis

1. In the current final notebook, the strict place-cell count is low because the pipeline is conservative at several steps rather than failing at one single step.
2. The biggest drop is the split-half reliability gate, where the matched-cell set falls from `958` eligible cells to `354` passing `SH-r >= 0.3`.
3. The count then drops further through SI significance, peak filtering, traversal filtering, and contiguous-field filtering until only `16` strict full cells remain.
4. The strongest notebook evidence points to aggressive signal sparsification, especially smoothed and thresholded `S`, as one major contributor.
5. Trial 2 also spends a lot of time on the novel arms, so the final shared-arm-only count ignores a large part of the available spatial behavior.

## 3. Five-sentence alignment explanation

1. I do not try to force Trial 2 pixels directly onto Trial 1 pixels, because the raw maze geometry differs too much across trials.
2. Instead, I draw manual branch polylines separately for each trial, project each DLC position onto the nearest branch, and convert branch distance from pixels to centimeters.
3. I use the stem as the common physical ruler because it has a known real length of `89 cm`.
4. After that, I place the shared branches onto one common 1D axis so the same distance into `stem`, `b1`, or `b2` means the same location across trials.
5. Cross-trial neuron identity is handled separately by matching `A` footprints, which looks strong in the registration QC.

## 4. Five most important results from the experiments

1. `NBMASTERFINAL.ipynb` gives `958` matched neurons, `354` pooled lax cells, and only `16` strict full cells.
2. `NB2_single_trial_place_cell_diagnostics.ipynb` shows single-trial place-cell detection is extremely weak, with only `4` reliable T1 cells, `2` reliable T2 cells, and `0` reliable in both.
3. `NB_spatial_map_signal_comparison.ipynb` shows thresholded `S` is the weakest major tested signal variant, while raw `S`, smoothed `S`, and rectified `C` all recover more reliable cells.
4. `NB3_alignment_registration_qc.ipynb` shows neuron registration is relatively strong, with `958` matches, median overlap `0.872`, and median centroid distance `2.1 px`.
5. `NB1_data_quality_diagnostics.ipynb` shows Trial 2 spends substantial occupancy on `b3` and `b4`, meaning the final shared-arm-only summary leaves out a large novelty component.

## 5. Five most important caveats

1. Some export folders are reused by multiple notebooks, especially `placecells_final/` and `lin_v3/`, so notebook printouts are more trustworthy than folder contents for exact counts.
2. The final remapping stability looks high partly because the notebook evaluates only a pooled shared-arm reliable subset rather than all matched cells.
3. The final signal path is likely stricter than necessary, but that conclusion is still based on comparisons across notebooks rather than one perfectly controlled rerun.
4. Manual polyline placement is still a residual risk, even though the alignment notebooks suggest geometry is not the main bottleneck.
5. The final notebook does not yet provide a dedicated novelty-arm place-cell analysis for `b3` and `b4`.

## 6. Five next steps

1. Keep the current geometry fixed and first re-test the neural signal path with softer `S` processing.
2. Benchmark pooled-analysis speed thresholds of `2`, `3`, and `5 cm/s` under the same final geometry.
3. Lower or benchmark the occupancy threshold and directly plot occupancy per bin with the threshold line.
4. Report remapping on all matched cells and on `pc_t1 | pc_t2`, not only the pooled-stable subset.
5. Add a dedicated Trial 2 novelty analysis for `b3` and `b4`.

## One-paragraph version to say out loud

The current pipeline is probably undercounting strict place cells because it is conservative in several ways at once: it sparsifies `S`, uses a high speed threshold, applies a strict occupancy rule, and then stacks multiple filters after split-half reliability. I do not think the main problem is gross registration failure, because the cross-trial footprint matching looks strong. I also do not think simple pixel-space alignment transforms are the main fix, because several alignment notebooks tested those without improving remapping much. The stronger evidence points to signal processing and selection logic as the main methodological bottlenecks. At the same time, Trial 2 spends a lot of time on novelty arms that are currently excluded from the final shared-arm place-cell count, so part of the biological story is simply missing from the current final summary.

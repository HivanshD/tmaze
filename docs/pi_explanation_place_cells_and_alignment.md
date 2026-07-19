# PI Explanation: Place Cells and Alignment

This is written as something you can say out loud in a meeting.

## 1. 60-second explanation of the whole project

This project asks whether the same CA1 neurons keep or change their spatial firing patterns across two T-maze trials. Trial 1 has the stem and familiar shared arms `b1` and `b2`. Trial 2 has those same shared arms plus novel arms `b3` and `b4`. I combine calcium imaging outputs from CNMF-E with DeepLabCut behavior tracking, clean and align the behavior to neural time, linearize the maze into branch-distance coordinates, register the same neurons across trials using their spatial footprints, and then measure place fields and remapping on the shared arms. The main question now is why the strict place-cell count is low, and whether that comes from the biology, the signal processing, or the place-cell criteria.

## 2. How I calculate place cells

I start from the CNMF-E `S` matrix, which is the deconvolved activity estimate for each neuron. In the current final notebook I clip negative values, smooth the signal over time, then threshold each neuron at its 90th percentile so only larger events remain. I then align that activity to the animal's linearized position on the shared maze axis. For each neuron I build an occupancy-normalized rate map, split the data in half to measure split-half reliability, calculate spatial information with a shuffle-based significance test, and then apply stricter filters for peak activity, repeated traversal activity, and field contiguity. In the final notebook that gives me `354` pooled lax cells but only `16` strict full cells out of `958` matched neurons.

## 3. Why the count may be low

The most likely reason is that the current pipeline is very conservative at several steps. The final notebook uses smoothed and thresholded `S`, a relatively high speed threshold of `5 cm/s`, only `10` large spatial bins, and a high minimum occupancy requirement of about `24 s` per bin. On top of that, Trial 2 spends a lot of time on the novel arms, so shared-arm occupancy is reduced. The result is that many neurons never survive the split-half reliability gate, and only a small number survive all later filters.

## 4. What experiments I ran to test that

I tested several alternatives in the experimental notebooks. `NB_spatial_map_signal_comparison.ipynb` compared thresholded `S`, raw positive `S`, smoothed `S`, binary `S`, and rectified `C`, and thresholded `S` gave the fewest reliable cells. `NB_s_pipeline.ipynb`, `NB_map_quality.ipynb`, and `NB_final_report.ipynb` also explored different thresholds, speed filters, bin counts, and direction splits. `NB2_single_trial_place_cell_diagnostics.ipynb` showed that single-trial place-cell counts are extremely low, which is why later notebooks moved to pooled analyses. `NB6_remapping_diagnostics.ipynb` then showed that remapping looks much weaker when I evaluate broader cell sets instead of only the final pooled-stable subset.

## 5. How I linearize the track

I draw branch polylines by hand for each trial, directly in that trial's own pixel coordinate system. Then for each frame I project the tracked position onto the nearest branch and measure how far along that branch the animal is. I convert those distances from pixels to centimeters using the stem, because the stem has a known real length of `89 cm`. After that, I place the shared branches onto one common 1D axis so that, for example, `40 cm` into `b1` means the same location in both trials.

## 6. How I align and synchronize Trial 1 and Trial 2

There are two different kinds of alignment. First, I align behavior to neural time within each trial using the TIFF start index and an offset from the config file, then interpolate the behavioral coordinates onto the neural timestamps. Second, I align space across trials by converting each trial into branch-distance coordinates rather than trying to force the raw pixels to match. I also register the same neurons across trials using their `A` spatial footprints, which gives `958` matched pairs with strong overlap quality.

## 7. What assumptions the method makes

The method assumes the manually drawn branch polylines are correct, that the stem really is the best physical ruler for centimeter calibration, and that a branch labeled `b1` in Trial 1 corresponds to the same physical shared arm as `b1` in Trial 2. It also assumes that pooled split-half reliability is a fair first-pass way to define a place cell and that the final thresholded `S` signal is a good representation of spatial firing.

## 8. What failure modes remain

The biggest remaining risks are not gross registration failure or complete tracking failure. The bigger risks are that the neural signal may be thresholded too aggressively, the final speed and occupancy filters may be too strict, the split-half criterion may be hard to satisfy because the animal does not cover space evenly in both halves of the trial, and the final remapping analysis may be biased because it only evaluates cells already selected as pooled-stable on the shared arms. There is also a biological gap in the final story because the novel arms `b3` and `b4` are linearized but not included in the main place-cell count.

## 9. What I want to change next

The next step I want is not to rewrite the geometry pipeline, because the alignment and registration look relatively solid. I want to hold the current linearization fixed and re-test the neural signal path more carefully. Specifically, I want to compare thresholded `S`, raw positive `S`, smoothed `S`, and rectified `C` under the same final geometry. I also want to test lower speed thresholds, lighter occupancy thresholds, and a separate Trial 2 novelty analysis on `b3` and `b4`. That would tell us whether the low count is mainly methodological or mainly biological.

## 10. Likely PI questions and answers

### Q: Are the place-cell counts low because the same neurons are not being matched correctly across trials?

A: Probably not as the main reason. Later registration QC gives `958` matched pairs with median cosine overlap `0.872` and median centroid distance `2.1 px`, so the cross-trial cell matching itself looks strong.

### Q: Is the problem just bad alignment of the maze across trials?

A: Probably not the main cause. Several notebooks tested rigid, similarity, and affine transforms, and those did not meaningfully improve the remapping metrics. The bigger issue seems to be signal processing and within-trial map reliability.

### Q: Why did you pool T1 and T2 to call place cells?

A: Because the single-trial analysis was too weak. In `NB2_single_trial_place_cell_diagnostics.ipynb` I found only `4` reliable T1 cells and `2` reliable T2 cells, with `0` reliable in both trials. Pooling improved the first-pass reliability enough to analyze something meaningful.

### Q: Then why is the final remapping stability so high?

A: Because the final notebook measures remapping only inside the subset of cells that already pass pooled shared-arm split-half reliability. Earlier remapping notebooks that evaluated broader matched-cell sets found much lower stability, around `13.7%` to `17.9%`.

### Q: Why not just use `C` instead of `S`?

A: The repo tested that. `C` often improves decoding and increases reliable counts, but it is denser and changes the biological interpretation of the signal. Right now the repo has not fully settled that choice, which is why I want to compare the signal options directly under the final geometry.

### Q: Are novel arms important here or just extra behavior?

A: They are definitely important. In `NB1_data_quality_diagnostics.ipynb`, Trial 2 spends more time on `b3` and `b4` combined than on any shared-arm combination except the full shared set. So if novelty fields exist there, the current shared-arm-only summary is missing a major part of the biology.

### Q: What is your current best interpretation?

A: I think the low strict place-cell count is real in the sense that single-trial fields are weak, but I also think the current final pipeline is conservative enough to suppress additional real spatial structure. So the best answer is probably a mix of biology and method, not just one or the other.

# Low Place-Cell Diagnosis

This file is written for a reader who does not need to know the code. The goal is to answer one question clearly:

Why might the project be seeing low place-cell counts, and which parts of the methodology are most likely responsible?

## A. What the pipeline currently does

The current final workflow is `notebooks/NBMASTERFINAL.ipynb`.

In simple terms, it does this:
- load accepted CNMF-E neurons from Trial 1 and Trial 2
- clean the DeepLabCut tracking
- align position to neural time
- keep only good movement frames
- draw the T-maze branches by hand
- turn 2D position into 1D distance along the maze
- match the same cells across trials using their spatial footprints
- keep only the shared arms: `stem`, `b1`, `b2`
- pool T1 and T2 together to detect place cells
- then compare T1 and T2 maps for remapping

The most important final settings are:
- matched neurons: `958`
- final pooled running time used for place-cell analysis: `970 s`
- speed threshold in final pooled analysis: `5.0 cm/s`
- signal: positive `S`, then temporal smoothing with `SMOOTH_FR = 5`, then per-neuron `90th percentile` thresholding
- map resolution: `10` bins over `233.8 cm`, or about `23.4 cm/bin`
- spatial smoothing: `sigma = 1.5`
- pooled minimum occupancy: `24.26 s/bin`
- remapping minimum occupancy per trial: `11.94 s/bin`

The final place-cell funnel in the notebook is:
- eligible neurons: `958`
- pass split-half `SH-r >= 0.3`: `354`
- pass shuffle-based spatial information: `132`
- pass peak filter: `33`
- pass traversal filter: `16`
- pass contiguous-field filter: `16`

So there are really three different "counts" in the repo:
- raw matched neurons: `958`
- pooled lax spatial cells: `354`
- pooled strict full place cells: `16`

If someone says "the place-cell count is low," it is important to ask which of those three numbers they mean.

## B. Where cells are lost in the pipeline

Cells are lost at multiple stages.

### Stage 1: Trial coverage and occupancy

The animal does not spend all of Trial 2 on the shared arms.

From `NB1_data_quality_diagnostics.ipynb`:
- Trial 2 occupancy on shared arms:
  - stem: `175.2 s`
  - b1: `90.1 s`
  - b2: `77.95 s`
- Trial 2 occupancy on novel arms:
  - b3: `321.10 s`
  - b4: `174.35 s`

That means about `58.67%` of Trial 2 occupancy is on novel arms that are not included in the final shared-arm place-cell count.

### Stage 2: Signal sparsification

In the final notebook, the signal is made much sparser by:
- clipping negatives
- smoothing in time
- then zeroing everything below the per-neuron `90th percentile`

That pushes the final pooled signal to only about `3.0%` nonzero entries.

Earlier signal-audit notebooks show:
- raw positive `S` is much denser than final thresholded `S`
- thresholded `S` usually gives fewer reliable spatial cells than smoothed `S` or rectified `C`

### Stage 3: High movement threshold

The final notebook uses `speed >= 5.0 cm/s` for the pooled place-cell analysis.

Most experimental notebooks used `2.0 cm/s`.

A higher speed threshold:
- removes more frames
- lowers occupancy
- reduces the number of traversals through each bin

### Stage 4: Coarse spatial binning plus smoothing

The final notebook uses:
- `10` bins across `233.8 cm`
- about `23.4 cm/bin`
- `sigma = 1.5` bins

That is a coarse map. It can:
- blur narrow place fields
- flatten peaks
- make some cells fail peak or field-shape tests

### Stage 5: Strict occupancy rule

The final pooled minimum occupancy is `24.26 s/bin`.

That is much stricter than the `0.1 s` style values used in many earlier within-trial sweeps.

A strict occupancy rule does not just remove empty bins. It can make large parts of the map unusable, especially when Trial 2 time is spread across `b1`, `b2`, `b3`, and `b4`.

### Stage 6: Split-half reliability gate

This is the biggest single drop.

In the final notebook:
- `958` eligible neurons
- only `354` pass `SH-r >= 0.3`

That means more than half of the neurons are lost before the SI, peak, and field-shape tests even start.

### Stage 7: Peak and traversal filters

After the SI filter there are `132` cells left, but:
- peak filter reduces that to `33`
- traversal filter reduces that to `16`

So the strict final count is low not because of one filter, but because several conservative filters are stacked on top of each other.

## C. Most likely causes of low place-cell count

These are the most likely causes, in order of how strongly the repo supports them.

### 1. Thresholded `S` is probably too aggressive

Why this is likely:
- `NB_spatial_map_signal_comparison.ipynb` shows thresholded `S` is the weakest major signal variant
- reliable counts:
  - thresholded `S`: T1 `62`, T2 `83`
  - smoothed `S`: T1 `146`, T2 `203`
  - rectified `C`: T1 `248`, T2 `308`

Interpretation:
- the final signal may be throwing away too many weak but real spatial events

### 2. Smoothing plus thresholding may remove weak fields

Why this is likely:
- in `NBMASTERFINAL`, smoothing happens before thresholding
- that can smear a transient over nearby frames and then apply a high cutoff to the smeared trace

Interpretation:
- some neurons may end up with activity that is too sparse to pass peak or traversal criteria

### 3. The final speed threshold may be too high

Why this is likely:
- many notebooks used `2.0 cm/s`
- the final notebook uses `5.0 cm/s`

Interpretation:
- fewer usable frames means fewer events per bin and fewer reliable traversals

### 4. The final occupancy rule may be too strict

Why this is likely:
- `NBMASTERFINAL` uses `24.26 s/bin` pooled
- remapping uses `11.94 s/bin` per trial

Interpretation:
- this makes sense if you want only very well-sampled bins, but it can be harsh in a dataset where Trial 2 time is spread over new arms

### 5. The final strict count uses a long filter chain

Why this is likely:
- `958 -> 354 -> 132 -> 33 -> 16`

Interpretation:
- the place-cell count is not low because there are zero spatially structured neurons
- it is low because the final strict definition is very conservative

### 6. The final analysis ignores novel-arm place fields

Why this is likely:
- `b3` and `b4` take up most of Trial 2 exploration
- they are linearized but excluded from the final shared-arm place-cell and remapping summary

Interpretation:
- a neuron with a clean field on a novel arm does not increase the final shared-arm count

### 7. Pooled criteria bias the final remapping set toward stable cells

Why this matters:
- `NBMASTERFINAL` first selects cells with pooled shared-arm `SH-r >= 0.3`
- then it measures T1 vs T2 remapping only inside that subset

Interpretation:
- this does not directly lower the pooled lax count
- but it makes the final "stable cell" story much more selective than older notebooks

### 8. Split-half reliability may be too harsh for this dataset

Why this is likely:
- `NB_final_report.ipynb` says split-half reliability stays near zero even under improved pipelines
- `NB2_single_trial_place_cell_diagnostics.ipynb` found almost no reliable single-trial PCs

Interpretation:
- the mouse may not cover the same space evenly in the first and second halves of the trial
- that makes split-half a difficult gate to pass

### 9. Binning may be mismatched to the dataset

Why this is likely:
- `NB_pooled_placefields` recommended `5` bins for reliability
- `NB_final_report` often preferred `20` bins in quality ranking
- `NBMASTERFINAL` fixed `10` bins

Interpretation:
- the repo never fully converged on one defensible shared bin choice

### 10. Alignment and branch assignment are probably a smaller contributor to low count

Why this is lower on the list:
- registration quality is strong
- simple transform optimization did not help much
- geometry is better in `NB_linearization_v3` and `NBMASTERFINAL`

Interpretation:
- alignment issues may affect remapping estimates more than basic place-cell count

## D. Evidence from experimental notebooks and results

### Evidence that signal processing is a major cause

`NB_spatial_map_signal_comparison.ipynb`
- thresholded `S` has the fewest reliable cells among major continuous signal choices
- raw positive `S`, smoothed `S`, and rectified `C` all do better

`NB_population_decoding_test.ipynb`
- within-T1 decoding:
  - baseline `S`: `0.1258`
  - smooth `S`: `0.2308`
  - rectified `C`: `0.2575`

Interpretation:
- the data contain more spatial information than the baseline thresholded `S` map suggests

`NB_s_pipeline.ipynb`
- best quality score came from `pthr_50`, not the baseline `pthr_90`

### Evidence that single-trial reliability is weak

`NB2_single_trial_place_cell_diagnostics.ipynb`
- reliable T1 cells: `4`
- reliable T2 cells: `2`
- reliable in both: `0`

`NB6_remapping_diagnostics.ipynb`
- baseline stable fraction only `13.7%`
- reliable-only stable fraction only `17.9%`

Interpretation:
- the dataset really does have weak single-trial place-map reliability

### Evidence that occupancy and novelty matter

`NB1_data_quality_diagnostics.ipynb`
- Trial 2 novelty arms:
  - `b3 = 321.10 s`
  - `b4 = 174.35 s`

Interpretation:
- shared-arm analyses are leaving out a large part of Trial 2 experience

### Evidence that the final notebook is more conservative than other notebook candidates

`NB_final_report.ipynb`
- recommended:
  - `thr90_smooth3`
  - `speed = 2.0`
  - `direction = outbound`
  - `20` bins

`NB_map_quality.ipynb`
- top conservative choice:
  - `pthr_95`
  - `30` bins

Interpretation:
- the repo's own method-development notebooks did not converge on the current final settings

## E. What is probably not the issue

These things do not look like the main reason counts are low.

### 1. Gross cell-registration failure

Why not:
- later registration is strong:
  - `958` matched cells
  - median cosine `0.872`
  - median centroid distance `2.1 px`

### 2. Simple rigid or affine alignment not being applied

Why not:
- `NB_alignment_optimization.ipynb` showed translation, rigid, similarity, and affine transforms made almost no difference to the core remapping metrics

### 3. Complete failure of DLC cleaning

Why not:
- usable behavior remains after cleaning
- there are hundreds of seconds of valid data in both trials

### 4. Lack of any spatial information in the population

Why not:
- decoding is above chance even for baseline `S`
- alternative signals decode much better

## F. What should be tested next

These are the next tests that would most directly answer the low-count question.

### 1. Hold geometry fixed and compare signal variants

Use the same final linearization and registration, then compare:
- thresholded `S`
- raw positive `S`
- smoothed `S`
- rectified `C`

This is the cleanest test because it changes only the neural signal, not the track geometry.

### 2. Re-run the final funnel with lower speed thresholds

Test:
- `2.0`
- `3.0`
- `5.0 cm/s`

Question answered:
- how much of the low count is simply due to discarding too much behavior?

### 3. Re-run the final funnel with a lighter occupancy threshold

Question answered:
- is `24.26 s/bin` excluding too much of the maze?

### 4. Compare bin counts directly under the final geometry

Test:
- `5`
- `10`
- `20` bins

Question answered:
- is the current resolution too coarse or too sparse for this dataset?

### 5. Report multiple place-cell definitions, not one

At minimum report:
- lax pooled SH count
- SI-significant count
- full strict count
- Trial 2 novel-arm count

Question answered:
- are counts low because of biology or because of where the threshold is placed in the funnel?

### 6. Add a T2 novelty analysis

Question answered:
- are many spatial neurons being missed because they fire primarily on `b3` and `b4`?

### 7. Re-test sticky vs no-sticky branch assignment using the final signal path

Question answered:
- does the branch-assignment rule make a meaningful difference once the signal pipeline is fixed?

## G. What figures would prove each hypothesis

### Hypothesis: thresholded `S` is too aggressive

Figure:
- side-by-side map and count comparison for thresholded `S`, raw `S`, smoothed `S`, rectified `C`

Proof pattern:
- if counts and within-trial reliability jump under alternative signals, the current signal path is suppressing fields

### Hypothesis: speed threshold is too high

Figure:
- count funnel at `2`, `3`, and `5 cm/s`

Proof pattern:
- if counts increase sharply at lower speed while map quality remains reasonable, `5 cm/s` is too restrictive

### Hypothesis: occupancy threshold is too strict

Figure:
- occupancy per bin with the final `24.26 s/bin` threshold line drawn

Proof pattern:
- if many bins sit below the line even on visited arms, the threshold is too harsh

### Hypothesis: bin choice is mismatched

Figure:
- pooled heatmaps and criterion counts at `5`, `10`, and `20` bins

Proof pattern:
- if the same cells appear spatial at one resolution but disappear at another, binning is a major driver

### Hypothesis: novel arms are hiding Trial 2 spatial coding

Figure:
- Trial 2 occupancy and example rate maps on `b3` and `b4`

Proof pattern:
- if clear fields exist on the novel arms, the shared-arm-only count underestimates total spatial coding

### Hypothesis: alignment is the problem

Figure:
- raw trajectory plus polylines, branch assignments, and cross-trial shared-arm occupancy overlays

Proof pattern:
- if branch assignment is clean and occupancy is sensible, alignment is less likely to be the main cause

## Bottom line

The most likely explanation for low strict place-cell counts in this repository is not one catastrophic bug. It is a stack of conservative choices:
- hard thresholded `S`
- smoothing before thresholding
- high final speed threshold
- coarse binning
- strict occupancy and traversal filters
- shared-arm-only restriction

The strongest direct evidence points to the neural signal path as the first thing to question, with occupancy coverage and shared-arm-only analysis as the next most important contributors.

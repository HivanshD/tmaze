# Place-Cell Concepts and Methods

This file explains the main neuroscience and computation concepts used in the repository, in plain English, and ties each one to the actual notebooks, helper functions, parameters, and possible failure modes in this codebase.

## 1. How to read this file

For each concept I answer:
- what it means biologically or computationally
- how this repo implements it
- where it appears
- the main parameters used
- failure modes
- whether it could lower place-cell count

## 2. CaImAn / CNMF-E `S` matrix

### What it means

`S` is the deconvolved neural activity estimate from CNMF-E / CaImAn. In plain English, it is a frame-by-frame estimate of when each imaged neuron was active.

Biologically:
- it is not a direct spike train
- it is a calcium-derived estimate of event-like neural activity

Computationally:
- each row is one neuron
- each column is one time frame
- values are continuous amplitudes, not just 0 or 1

### How this repo implements it

Main loading:
- `scripts/data_loader_enhanced.py`, `load_cnmf_hdf5()`
- `NBMASTERFINAL.ipynb`, cell 7 uses its own `load_cnmf()` helper and loads only accepted components

Important final behavior:
- negatives are clipped with `np.maximum(S, 0.)`
- `S` is then smoothed and thresholded in the final notebook

### Where it appears

Main places:
- `notebooks/cnmf_diagnostic.ipynb`
- `notebooks/NB_s_pipeline.ipynb`
- `notebooks/NB_neural_signal_processing_audit.ipynb`
- `notebooks/NB_spatial_map_signal_comparison.ipynb`
- `notebooks/NBMASTERFINAL.ipynb`, cells 30, 32, 36, 48

### Parameters used in this repo

Observed values:
- `NBMASTERFINAL`: `SMOOTH_FR = 5`, `PCTILE = 90`
- `NB_s_pipeline`: tested `pthr_50`, `pthr_80`, `pthr_90`, `pthr_95`, raw `S`, clipped `S`, z-threshold variants
- `cnmf_diagnostic`: suggested trial-specific thresholds around `34.8062` for T1 and `20.5155` for T2

### Failure modes

Possible problems:
- low-amplitude but real place-related events get removed
- per-trial thresholds differ, making T1 and T2 unfairly compared
- smoothing before thresholding can spread events across nearby frames

### Could this lower place-cell count?

Yes. This is one of the strongest candidates in the repo.

Evidence:
- `output/0711_TW1/nb_signal_map_tables/place_cell_counts_by_variant.csv`
- thresholded `S` gives far fewer reliable cells than smoothed `S` or rectified `C`

## 3. `C` trace

### What it means

`C` is the denoised calcium trace for each neuron. It is smoother and denser than `S`.

Biologically:
- closer to the calcium fluorescence time course

Computationally:
- often easier to decode with
- may preserve weaker but consistent structure that hard-thresholded `S` loses

### How this repo implements it

It is mainly tested as an alternative signal, usually after rectification.

### Where it appears

Main places:
- `notebooks/cnmf_diagnostic.ipynb`
- `notebooks/NB_neural_signal_processing_audit.ipynb`
- `notebooks/NB_spatial_map_signal_comparison.ipynb`
- `notebooks/NB_population_decoding_test.ipynb`

### Parameters used

Common variant labels:
- `rectified_C`
- `raw_C`
- `smooth_C3`

### Failure modes

Possible problems:
- can be too dense
- may blur distinct transient events
- may improve decoding but not necessarily make place-field maps cleaner

### Could this lower place-cell count?

Using `C` itself usually increases counts in this repo, not decreases them.

Evidence:
- `rectified_C` gives `248` reliable T1 cells and `308` reliable T2 cells in `NB_spatial_map_signal_comparison`

## 4. Neural activity thresholding

### What it means

Thresholding means deciding that values below a cutoff do not count as meaningful activity.

Biologically:
- intended to remove background and tiny non-event fluctuations

Computationally:
- reduces noise
- also risks deleting weak but real place-related activity

### How this repo implements it

There are several versions:
- fixed percentile thresholds on positive `S`
- pooled thresholds across T1 and T2
- per-trial thresholds
- no thresholding

Final notebook:
- `NBMASTERFINAL` pooled place-cell analysis uses per-neuron 90th percentile thresholding after smoothing
- remapping rebuild uses pooled T1+T2 thresholds per neuron in `build_E_remapping()`

### Where it appears

Main places:
- `cnmf_diagnostic.ipynb`
- `A_diagnostic.ipynb`
- `NB_s_pipeline.ipynb`
- `NB_neural_signal_processing_audit.ipynb`
- `NBMASTERFINAL.ipynb`, cells 32, 36, 48

### Parameters used

Observed choices:
- `50th`, `80th`, `90th`, `95th` percentile
- pooled threshold vs per-trial threshold

### Failure modes

Possible problems:
- T1 threshold and T2 threshold can differ too much
- if threshold is high, real fields disappear
- if threshold is low, maps become noisy

### Could this lower place-cell count?

Yes. Very likely.

Direct repo evidence:
- `NB_neural_signal_processing_audit` found median `T2/T1 threshold ratio = 0.810`
- `NB_spatial_map_signal_comparison` shows thresholded `S` performs worst among major tested variants

## 5. Smoothing

### What it means

Smoothing averages signal across nearby frames or nearby spatial bins.

Biologically:
- it assumes nearby samples should resemble each other

Computationally:
- reduces noise
- increases apparent continuity

### How this repo implements it

Temporal smoothing:
- `NBMASTERFINAL`: Gaussian smoothing of `S` over time with `SMOOTH_FR = 5`
- `scripts/s_processing_enhanced.py`: `temporal_smooth()`

Spatial smoothing:
- rate maps are smoothed across bins with `SIGMA`

### Where it appears

Main places:
- `scripts/s_processing_enhanced.py`
- `NB_s_pipeline.ipynb`
- `NB_spatial_map_signal_comparison.ipynb`
- `NB6_remapping_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`, cells 32, 36, 37, 48

### Parameters used

Observed:
- temporal smoothing: `3`, `5`, `7` frame variants
- spatial smoothing: `sigma = 0.5`, `1.0`, `1.5`, `2.0`, `3.0`
- final notebook uses `SIGMA = 1.5`

### Failure modes

Possible problems:
- too much temporal smoothing can inflate event duration
- too much spatial smoothing can merge neighboring bins and make fields look broader and more stable than they are

### Could this lower place-cell count?

Mixed effect:
- moderate smoothing can help counts
- excessive smoothing can make stability look artificially strong

Repo evidence:
- `NB_spatial_map_signal_comparison`: smoothed `S` improves reliable counts
- `NB6_remapping_diagnostics`: increasing spatial `sigma` from `0.5` to `3.0` raises stable fraction from `0.0564` to `0.3559`

## 6. Binarization vs continuous activity

### What it means

Binarization means replacing activity amplitudes with just "off" or "on".

Continuous mode:
- keeps event size

Binary mode:
- ignores event amplitude

### How this repo implements it

In scripts:
- `scripts/s_processing_enhanced.py` supports `output_mode = 'amplitude'` or `'binary'`

In notebooks:
- `NB_spatial_map_signal_comparison` explicitly compares binary `S` to continuous alternatives
- `NBMASTERFINAL` final path keeps continuous amplitudes after thresholding

### Failure modes

Possible problems:
- binarization can lose graded information
- amplitude mode can overweight rare large events

### Could this lower place-cell count?

Yes, if binary mode removes useful amplitude structure.

Repo evidence:
- binary `S` performs worse than raw or smoothed continuous `S`

## 7. DLC tracking

### What it means

DeepLabCut provides the animal's tracked body position in video frames.

Biologically:
- this is where the mouse was

Computationally:
- this is the position stream that neural activity is linked to

### How this repo implements it

Raw DLC loading:
- `scripts/data_loader_enhanced.py`, `load_dlc_csv()`

Final notebook cleaning:
- `NBMASTERFINAL`, cell 9, `load_dlc()`

### Where it appears

Main places:
- `NB1_data_quality_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`, cell 9
- older integrated notebooks

### Parameters used

Final defaults:
- `LIK_THRESH = 0.9`
- `MAX_JUMP_PX = 50`
- `MAX_GAP = 5`

### Failure modes

Possible problems:
- tracking dropouts
- large jumps
- missing time alignment
- wrong body part

### Could this lower place-cell count?

Yes, indirectly:
- bad position reduces usable frames
- poorer occupancy makes maps noisier

## 8. Likelihood filtering

### What it means

DLC assigns a confidence score to each tracked point. Low-likelihood frames are treated as unreliable.

### How this repo implements it

In `NBMASTERFINAL`, cell 9:
- frames with `likelihood < 0.9` are set to `NaN`

### Where it appears

Main places:
- `config/config.yaml`
- `NB1_data_quality_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`
- `scripts/s_processing_enhanced.py`, `create_behavior_mask()`

### Parameters used

- `likelihood_threshold = 0.9`

### Failure modes

Possible problems:
- if the threshold is too strict, too many frames disappear
- if too lax, noisy positions remain

### Could this lower place-cell count?

Yes, by reducing usable behavior.

Repo evidence:
- `NB1` reports only `39.0%` raw DLC-valid frames in T1 and `32.9%` in T2 before further alignment logic

## 9. Speed filtering

### What it means

Speed filtering means using only frames when the mouse is moving above a threshold.

Biologically:
- place coding is often cleaner during movement than during immobility

Computationally:
- removes stationary occupancy and low-movement noise

### How this repo implements it

In config:
- default `speed_threshold_cm_s = 2.0`

In final notebook:
- initial base mask uses config speed threshold
- pooled final place-cell analysis overrides to `speed >= 5.0 cm/s`

### Where it appears

Main places:
- `config/config.yaml`
- `NB1_data_quality_diagnostics.ipynb`
- `NB_s_pipeline.ipynb`
- `NB_map_quality.ipynb`
- `NB6_remapping_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`, cells 30 and 53

### Parameters used

Observed sweep values:
- `0.0`, `1.0`, `2.0`, `3.0`, `5.0 cm/s`

### Failure modes

Possible problems:
- too high a threshold removes too much data
- too low a threshold includes stationary frames and noisy occupancy

### Could this lower place-cell count?

Yes.

Repo evidence:
- many exploratory notebooks preferred `2.0 cm/s`
- `NBMASTERFINAL` uses `5.0 cm/s` in the final pooled analysis

## 10. Temporal alignment

### What it means

Temporal alignment means matching each neural frame to the correct behavioral frame.

Biologically:
- if the timestamps are shifted, the right neuron activity gets paired with the wrong place

### How this repo implements it

In `NBMASTERFINAL`, cell 9:
- DLC time is shifted using `tiff_start_index`, `frames_per_tiff`, `fps`, and `calculated_offset`
- aligned positions are interpolated onto neural time

### Where it appears

Main places:
- `config/config.yaml`
- `NB1_data_quality_diagnostics.ipynb`
- `NB3_alignment_registration_qc.ipynb`
- `NBMASTERFINAL.ipynb`, cell 9

### Parameters used

Session-specific values for `0711_TW1`:
- Trial 1: `tiff_start_index = 46`, `calculated_offset = 6.3`
- Trial 2: `tiff_start_index = 18`, `calculated_offset = 3.9`

### Failure modes

Possible problems:
- wrong offset gives false remapping or low spatial information
- interpolation across long gaps can smear position

### Could this lower place-cell count?

Yes, but current repo evidence suggests timing is not the main bottleneck.

## 11. Track linearization

### What it means

Linearization turns a 2D maze path into a 1D distance coordinate along each branch.

Biologically:
- it lets you ask where along the maze a neuron fires

Computationally:
- it makes occupancy and rate maps much easier to compare

### How this repo implements it

Final geometry path:
- manual branch polylines per trial
- projection of each `(x,y)` frame onto the nearest branch
- branch-wise distance in centimeters

### Where it appears

Main places:
- `NB4_linearization_polyline_qc.ipynb`
- `NB_topological_linearization.ipynb`
- `NB_linearization_v3.ipynb`
- `NB_linearization_stress_test.ipynb`
- `NBMASTERFINAL.ipynb`, cells 14, 17-19, 26

### Parameters used

Final method:
- Method C
- `JUNC_RADIUS_FRAC = 0.1`
- `STICKY_FACTOR = 2.5`
- `JUNC_BAND_FRAC = 0.15`
- `SMOOTH_WIN = 9`

### Failure modes

Possible problems:
- wrong polyline placement
- wrong branch assignment near the choice point
- mismatched shared arms across trials

### Could this lower place-cell count?

Yes, but probably less than signal processing does.

It is more likely to distort remapping than to erase place fields completely.

## 12. Occupancy

### What it means

Occupancy is how much time the animal spends in each spatial bin.

Biologically:
- you can only estimate firing at locations the animal actually visits

Computationally:
- occupancy is the denominator in occupancy-normalized rate maps

### How this repo implements it

In `rate_map()`:
- position is binned
- per-bin dwell time is computed as `frames * dt`
- occupancy can be spatially smoothed
- bins below minimum occupancy are invalid

### Where it appears

Main places:
- `NB1_data_quality_diagnostics.ipynb`
- `NB_pooled_placefields.ipynb`
- `NB_map_quality.ipynb`
- `NBMASTERFINAL.ipynb`, cells 24, 32, 36, 37, 48

### Parameters used

Final notebook:
- `N_BINS = 10`
- pooled run time `970 s`
- `MIN_OCC_FRAC = 0.25`
- `MIN_OCC_ALL = 24.26 s/bin`
- trial remapping min occupancy `11.94 s/bin`

### Failure modes

Possible problems:
- too little coverage in some bins
- one trial covers a branch far more than the other
- novel arms steal time from shared arms

### Could this lower place-cell count?

Yes, strongly.

Repo evidence:
- T2 spends only `175.2 s` on stem but `321.1 s` on `b3`
- high minimum occupancy can invalidate many shared-arm bins

## 13. Rate maps

### What it means

A rate map says how much a neuron fires in each spatial bin.

Biologically:
- it is the place field summary

Computationally:
- activity in a bin divided by time spent in that bin

### How this repo implements it

In `NBMASTERFINAL`, cell 37:
- `rate_map(E, pos, mask, n_bins, sigma, min_occ, dt)`
- activity and occupancy are binned
- both can be smoothed
- rate is `activity / occupancy`

### Where it appears

Main places:
- `NB2_single_trial_place_cell_diagnostics.ipynb`
- `NB_spatial_map_signal_comparison.ipynb`
- `NB_pooled_placefields.ipynb`
- `NBMASTERFINAL.ipynb`

### Parameters used

Final notebook:
- `10` bins over `233.8 cm`
- about `23.4 cm/bin`
- `SIGMA = 1.5`

### Failure modes

Possible problems:
- very coarse bins flatten fields
- too fine bins become sparse
- excessive smoothing broadens fields

### Could this lower place-cell count?

Yes.

Repo evidence:
- `NB_pooled_placefields` shows large differences across bin counts

## 14. Spatial information

### What it means

Spatial information asks whether a neuron's activity depends on position more than expected by chance.

Biologically:
- higher spatial information means the neuron carries more location-specific information

Computationally:
- usually based on Skaggs-style information across bins

### How this repo implements it

In `NBMASTERFINAL`, cell 37:
- helper `spatial_info()`
- significance estimated by `shuffle_95()`

### Where it appears

Main places:
- `NB2_single_trial_place_cell_diagnostics.ipynb`
- `NB_placecell_criteria.ipynb`
- `NB_spatial_map_signal_comparison.ipynb`
- `NBMASTERFINAL.ipynb`, cells 37-38

### Parameters used

Final notebook:
- `N_SHUF = 100`

### Failure modes

Possible problems:
- coarse maps make information less sensitive
- weak shuffle method can misestimate significance
- shared-arm-only analysis ignores novel-arm information

### Could this lower place-cell count?

Yes, especially when used as part of a strict multi-step funnel.

## 15. Split-half reliability

### What it means

Split-half reliability compares a neuron's map from one half of the data to its map from the other half.

Biologically:
- a true place cell should fire in roughly the same place across repeated samples within the trial or pooled session

Computationally:
- often Pearson correlation between two rate maps

### How this repo implements it

In `NBMASTERFINAL`, cell 37:
- helper `split_half()`

In several notebooks:
- `SH-r >= 0.3` is a major decision threshold

### Where it appears

Main places:
- `NB2_single_trial_place_cell_diagnostics.ipynb`
- `NB_pooled_placefields.ipynb`
- `NB_placecell_criteria.ipynb`
- `NB6_remapping_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`

### Parameters used

Common threshold:
- `SH-r >= 0.3`

### Failure modes

Possible problems:
- if the animal does not cover the maze similarly in both halves, split-half reliability looks low even for real spatial coding
- the metric depends strongly on binning and smoothing

### Could this lower place-cell count?

Yes. In the final notebook it is the biggest single gate:
- `958` eligible neurons
- `354` survive `SH-r >= 0.3`

## 16. Shuffle significance

### What it means

Shuffle significance asks whether the observed spatial structure is stronger than expected if activity and position were unrelated.

### How this repo implements it

In `NBMASTERFINAL`, `shuffle_95()` exists in cell 37.

Important repo-specific detail:
- the final notebook's shuffle is a map-roll / bin-shift style helper, not a full circular time-shift recomputation of activity relative to behavior

### Where it appears

Main places:
- `NB_placecell_criteria.ipynb`
- `NBMASTERFINAL.ipynb`

### Parameters used

Final notebook:
- `N_SHUF = 100`

### Failure modes

Possible problems:
- too few shuffles
- shifting the rate map rather than time-shifting raw activity may be weaker than the standard method
- coarse 10-bin maps have few distinct cyclic shifts

### Could this lower place-cell count?

Possibly. The bigger concern in this repo is not that the shuffle is too strict, but that it may be too weak or not standard enough.

## 17. Peak rate

### What it means

Peak rate is the highest value in the rate map.

Biologically:
- place fields are often expected to have a clear high-activity peak

### How this repo implements it

In `NBMASTERFINAL`, cell 37:
- helper `peak_rate()`

Final funnel:
- after SI significance, a peak threshold is applied

### Parameters used

Final notebook:
- `Peak >= 0.3 Hz` style threshold shown in output

### Failure modes

Possible problems:
- if activity has already been heavily thresholded, peaks shrink
- coarse binning can flatten the highest bin

### Could this lower place-cell count?

Yes. In the final pooled funnel:
- `132` SI-significant cells become only `33` after peak filtering

## 18. Traversal or visit reliability

### What it means

Traversal reliability asks whether the neuron fires consistently across actual passes through the field, not just across arbitrary halves of time.

Biologically:
- a place cell should usually fire on repeated traversals of the same location

### How this repo implements it

In `NBMASTERFINAL`, cell 37:
- helper `traversal_activity()`
- used as part of the strict funnel

### Where it appears

Main places:
- `NB_placecell_criteria.ipynb`
- `NBMASTERFINAL.ipynb`

### Parameters used

Final notebook:
- traversal threshold shown as `Traversal >= 20%`

### Failure modes

Possible problems:
- if there are few valid traversals, good cells fail
- shared-arm-only restriction reduces available traversals in Trial 2

### Could this lower place-cell count?

Yes. In the final pooled funnel:
- `33` peak-passing cells drop to `16`

## 19. Field contiguity

### What it means

Field contiguity asks whether the active bins form one spatially coherent patch instead of scattered isolated bins.

Biologically:
- place fields should look like spatial clusters, not random speckles

### How this repo implements it

In `NBMASTERFINAL`, cell 37:
- helper `field_contiguity()`

### Failure modes

Possible problems:
- too much thresholding can fragment the field
- too coarse bins can hide fragmentation

### Could this lower place-cell count?

Yes, but in the final notebook it is the last gate and does not reduce the count further beyond traversal in the printed result.

## 20. Remapping

### What it means

Remapping means a neuron's spatial firing pattern changes between contexts or trials.

Biologically:
- CA1 cells can keep the same place field, shift it, lose it, gain a new one, or reorganize strongly

Computationally:
- often measured by comparing T1 and T2 rate maps for the same neuron

### How this repo implements it

There are two very different remapping traditions in the repo:
- older / broader remapping across all matched cells: `Master_Notebook_v4`, `NB6_remapping_diagnostics`
- final restricted remapping on pooled SH-selected shared-arm cells: `NBMASTERFINAL`

### Where it appears

Main places:
- `Master_Notebook_v4.ipynb`
- `NB6_remapping_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`, cells 48-53

### Failure modes

Possible problems:
- comparing different subsets gives very different remapping fractions
- if only already stable pooled cells are evaluated, remapping looks artificially rare

### Could this lower place-cell count?

Not directly, but it changes which cells are counted as meaningful for cross-trial comparison.

## 21. Cross-trial map correlation

### What it means

Cross-trial map correlation is usually Pearson correlation between a neuron's T1 and T2 maps.

### How this repo implements it

In `NBMASTERFINAL`, the final remapping stage:
- builds separate T1 and T2 shared-arm maps
- computes Pearson `r`

In older notebooks:
- similar idea, but applied to broader cell sets

### Where it appears

Main places:
- `Master_Notebook_v4.ipynb`
- `NB6_remapping_diagnostics.ipynb`
- `NBMASTERFINAL.ipynb`, cells 49 and 53

### Failure modes

Possible problems:
- map correlation depends strongly on binning and smoothing
- if branches are misassigned, correlation falls
- if only pooled SH-selected cells are tested, correlation rises

### Could this lower place-cell count?

Indirectly. It can make the project appear to have few stable place cells even if within-trial structure exists.

## 22. Stable cells

### What it means

Stable cells are neurons whose spatial coding is similar across the two trials on the shared arms.

### How this repo implements it

Older notebooks:
- stable fraction on all matched cells is modest

Final notebook:
- stable fraction is computed after restricting to pooled SH-selected place cells

### Where it appears

Main places:
- `NB6_remapping_diagnostics.ipynb`
- `NB_stable_cell_benchmark (3).ipynb`
- `NBMASTERFINAL.ipynb`

### Parameters used

Examples:
- `NB6`: baseline stable threshold around `r >= 0.5` for one summary
- `NBMASTERFINAL`: printed stable label `r >= 0.3`

### Failure modes

Possible problems:
- stability can be inflated by over-smoothing or restrictive preselection
- stability can be deflated by weak single-trial reliability

### Could this lower place-cell count?

Yes, if the project is judged by "cells stable in both trials" rather than by "cells spatial in either trial."

## 23. Novel-arm activity

### What it means

Novel-arm activity refers to neural coding on Trial 2-only arms `b3` and `b4`.

Biologically:
- these arms are the novelty part of the experiment
- neurons may show new fields there that are not present in Trial 1

### How this repo implements it

What is implemented:
- `b3` and `b4` are explicitly defined in Trial 2 branch polylines
- they are included in linearization and branch assignment

What is not fully implemented:
- they are not part of the final shared-arm place-cell / remapping count in `NBMASTERFINAL`

### Where it appears

Main places:
- `NB1_data_quality_diagnostics.ipynb`
- `NB_linearization_v3.ipynb`
- `NBMASTERFINAL.ipynb`, cells 14, 19, 22, 23

### Parameters used

Observed occupancy from `NB1`:
- `b3 = 321.10 s` = `38.0%` of Trial 2
- `b4 = 174.35 s` = `20.65%` of Trial 2

### Failure modes

Possible problems:
- excluding `b3` and `b4` underestimates how many spatial neurons exist in Trial 2
- novelty-driven place fields are not counted in the final summary

### Could this lower place-cell count?

Yes. It does not lower shared-arm count directly, but it lowers the overall biological count of Trial 2 place-related neurons.

## 24. Final concept map of the current pipeline

In plain English, the current final notebook does this:
- load accepted neurons from CNMF
- clean DLC and align it to neural time
- keep only valid movement frames
- draw T-maze branches by hand in each trial
- convert 2D track positions into 1D branch distances
- match the same cells across trials using `A` footprints
- keep only shared arms `stem`, `b1`, `b2`
- build pooled T1+T2 maps using smoothed then thresholded `S`
- call place cells mostly from pooled split-half reliability
- rebuild T1 and T2 maps with pooled thresholds
- measure remapping on the shared arms

The concepts most likely to reduce place-cell count in this repo are:
- hard thresholding of `S`
- smoothing plus thresholding before map construction
- `speed >= 5.0 cm/s` in the final pooled analysis
- coarse `10`-bin shared-axis maps
- very high occupancy requirement (`24.26 s/bin` pooled)
- shared-arm-only restriction
- traversal and contiguity filters after already strict early filters

The concepts most likely to distort remapping rather than place-cell count are:
- branch misassignment near the junction
- mismatched shared-arm geometry
- preselecting only pooled-stable cells before cross-trial comparison
- spatial over-smoothing

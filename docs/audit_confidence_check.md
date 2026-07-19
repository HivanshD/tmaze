# Audit Confidence Check

This file is a verification pass over the audit docs created on 2026-05-02. It is meant to answer one practical question:

Which conclusions are solid enough to present now, and which ones still need manual checking?

## Confidence scale

- High confidence: directly confirmed from notebook text, printed notebook output, or clearly named saved artifacts.
- Medium confidence: supported by multiple notebooks or artifacts, but still partly interpretive or affected by export-folder reuse.
- Low confidence: plausible, but not directly confirmed in a way that cleanly separates method from artifact reuse or interpretation.

## 1. Final notebook parameters and outputs

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| `NBMASTERFINAL.ipynb` is the current final workflow. | High | Repo structure and notebook name; final-method logic summarized in [full_repo_understanding.md](C:/Users/hivan/Downloads/tmaze_2/docs/full_repo_understanding.md). | None beyond confirming this is still the notebook you actively use. |
| Final shared-arm analysis uses `stem`, `b1`, `b2` only. | High | `NBMASTERFINAL.ipynb` text includes `SHARED_BRANCHES = ['stem','b1','b2']`; notebook banner explicitly says novel arms `b3 + b4 excluded from axis`. | Open the notebook and confirm no later cell re-includes `b3` or `b4` downstream. |
| `b3` and `b4` are still defined and linearized in the final notebook. | High | `NBMASTERFINAL.ipynb` contains T2 branch definitions for `b3` and `b4`, plus branch counts printed for those branches. | Confirm those branches are not used in any hidden manual step outside the notebook. |
| Final notebook uses `N_BINS = 10`. | High | `NBMASTERFINAL.ipynb` contains `N_BINS_FIXED = 10` and printed checklist line `N_BINS = 10`. | Confirm no later cell changes bin count after the summary print. |
| Final notebook uses `N_SHUF = 100`. | High | `NBMASTERFINAL.ipynb` printed checklist line `N_SHUF = 100`. | Confirm no later remapping cell overrides shuffle count. |
| Final notebook reports strict funnel `958 -> 354 -> 132 -> 33 -> 16`. | High | Printed notebook output quoted in [low_place_cell_diagnosis.md](C:/Users/hivan/Downloads/tmaze_2/docs/low_place_cell_diagnosis.md) and [place_cell_experiment_log.md](C:/Users/hivan/Downloads/tmaze_2/docs/place_cell_experiment_log.md). | Open the notebook and visually confirm those printed counts in the output cell. |
| Final notebook reports cross-trial median `r = +0.6546` for the selected shared-arm subset. | High | Printed notebook summary extracted into [full_repo_understanding.md](C:/Users/hivan/Downloads/tmaze_2/docs/full_repo_understanding.md). | Confirm this value comes from the final summary cell and not an earlier exploratory print. |
| Final pooled running time is `19404` frames or `970 s`. | High | Printed final-notebook output already extracted in prior audit. | Confirm the exact output cell in the notebook if you need a screenshot for meeting slides. |
| Final pooled minimum occupancy is `24.26 s/bin` and remapping minimum occupancy is `11.94 s/bin`. | High | Printed values in `NBMASTERFINAL.ipynb`; documented in [low_place_cell_diagnosis.md](C:/Users/hivan/Downloads/tmaze_2/docs/low_place_cell_diagnosis.md). | Confirm the formula used in the notebook if you want to defend the derivation, not just the value. |
| Final signal path is positive `S`, temporal smoothing, then per-neuron percentile thresholding. | High | `NBMASTERFINAL.ipynb` helper cells and printed summary; see [place_cell_concepts_and_methods.md](C:/Users/hivan/Downloads/tmaze_2/docs/place_cell_concepts_and_methods.md). | Confirm exact smoothing implementation if you want code-level language beyond the conceptual summary. |
| Final spatial smoothing is `sigma = 1.5`, and final signal settings are effectively `smooth5 -> thr90`. | High | `NBMASTERFINAL.ipynb` printed checklist for sigma; prior extraction from helper-cell variables for `SMOOTH_FR = 5` and `PCTILE = 90`. | Open the helper cells to capture the exact variable definitions for a methods section. |

## 2. Why the place-cell count is low

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| The low strict count is not because there are zero spatial neurons; the main issue is a steep multi-step funnel. | High | Final funnel `958 -> 354 -> 132 -> 33 -> 16` from `NBMASTERFINAL.ipynb`. | None. This is directly visible from final output. |
| The biggest single drop in the final notebook is the split-half reliability gate. | High | `958` eligible to `354` passing `SH-r >= 0.3` in final output. | None. |
| Peak and traversal filters are the last steps that collapse the strict count from `132` to `16`. | High | Final funnel counts in `NBMASTERFINAL.ipynb`. | None. |
| Trial 2 novelty occupancy reduces the amount of Trial 2 time available on shared arms. | High | `NB1_data_quality_diagnostics.ipynb`; `occupancy_per_arm.csv` shows Trial 2 `b3 = 321.10 s` and `b4 = 174.35 s`, which is substantial. | If needed, manually total shared-arm versus novel-arm occupancy from the CSV in one slide-ready table. |
| Excluding `b3` and `b4` lowers the reported final place-cell count by construction. | High | Final analysis only counts shared arms; novelty arms are linearized but excluded. | The exact amount by which the count would rise is not known until a dedicated novelty-arm analysis is run. |
| Aggressive thresholding of `S` is a likely contributor to low counts. | High | `NB_spatial_map_signal_comparison.ipynb` shows thresholded `S` has fewer reliable cells than raw `S`, smoothed `S`, and rectified `C`; `NB_s_pipeline.ipynb` also ranks lower-threshold variants above baseline `pthr_90`. | To present this as a final methods conclusion, rerun those signal variants under the exact final geometry and export one side-by-side table. |
| Smoothing before thresholding may suppress weak but real spatial signals. | Medium | Mechanistically plausible from final signal path; supported indirectly by signal-comparison notebooks where thresholded `S` performs worst. | A direct ablation inside the final geometry is still needed: smooth-only, threshold-only, smooth-then-threshold. |
| Final speed filtering may be too strict. | Medium | `NBMASTERFINAL` final pooled analysis uses `5 cm/s`, while many experimental notebooks use `2 cm/s`; `NB_final_report.ipynb` and `NB_map_quality.ipynb` often rank `2 cm/s` favorably. | Confirm the exact cell where pooled analysis switches from config-driven speed to `5 cm/s`, and quantify how many frames are lost relative to `2 cm/s`. |
| Final occupancy threshold may be too strict for this dataset. | Medium-high | Final pooled threshold `24.26 s/bin` is much harsher than the `0.1 s` style defaults in config and many sweeps; shared-arm occupancy in Trial 2 is limited because novelty arms absorb exploration time. | Generate a direct occupancy-per-bin plot with the threshold line to show how many bins are masked. |
| Final remapping/stability may look artificially high because the notebook evaluates only the pooled shared-arm reliable subset. | Medium-high | `NBMASTERFINAL` selects pooled `SH-r >= 0.3` cells first; older remapping notebooks on broader cell sets report much lower stable fractions. | Manual verification should check the exact remapping-selection mask in the final notebook and compare it to `pc_t1 | pc_t2` and all matched cells. |
| The strict final place-cell count reflects both biology and conservative methodology, not just one or the other. | Medium-high | Single-trial reliability is weak in `NB2_single_trial_place_cell_diagnostics.ipynb`, but signal and parameter sweeps also suggest the method is suppressing recoverable structure. | A controlled rerun with only one variable changed at a time would make this stronger. |

## 3. Which notebooks support or conflict with the final method

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| `NB2_single_trial_place_cell_diagnostics.ipynb` supports moving away from single-trial-only place-cell calling. | High | It reports only `4` reliable T1 cells, `2` reliable T2 cells, and `0` reliable in both. | None. |
| `NB_spatial_map_signal_comparison.ipynb` conflicts with the final choice of thresholded `S` as the main signal. | High | Thresholded `S` has the fewest reliable cells among major variants in that notebook. | A direct rerun under final geometry would strengthen the claim from "conflict" to "should change." |
| `NB_s_pipeline.ipynb` conflicts with the final `pthr_90` style signal choice. | High | Ranked table places `sv_pthr_50` and `sv_raw_S` above baseline `pthr_90`. | Verify whether those ranked configs stayed valid after removing NaN or failed variants. |
| `NB_map_quality.ipynb` conflicts with the final choice of 10 bins and speed `5 cm/s`. | Medium-high | Top quality config there uses `direction=all`, `speed=2.0`, `n_bins=30`, `sigma=1.5`, `pthr_95`. | Confirm whether those metrics are directly comparable to pooled shared-arm analysis in the final notebook. |
| `NB_final_report.ipynb` conflicts with several final choices and often favors `thr90_smooth3`, `speed=2.0`, `outbound`, and `20` bins. | High | Ranked summary in that notebook. | Confirm whether its evaluation target is exactly the same biological question as `NBMASTERFINAL`. |
| `NB_placecell_criteria.ipynb` partly supports the final idea that `SH-r >= 0.3` is the strongest broad filter, but conflicts with the final way strict criteria are stacked. | Medium-high | It explicitly frames lax `SH-r >= 0.3` as primary output and reports many more lax cells than full cells. | Folder reuse in `placecells_final/` means artifact provenance is mixed; rely on notebook printouts rather than current CSV names alone. |
| `NB6_remapping_diagnostics.ipynb` conflicts with the very high stability impression of the final notebook. | High | Broader remapping summaries there are around `13.7%` to `17.9%`, much lower than the final pooled-selected subset. | Confirm the exact denominator and cell selection in each remapping summary before showing them side by side. |
| `NB_alignment_optimization.ipynb` supports the conclusion that simple transforms are not the main fix. | High | Baseline, translation, rigid, similarity, and affine methods give effectively identical summary metrics. | None. |
| `NB_linearization_stress_test.ipynb` suggests a small conflict with the final sticky Method C because `B_no_sticky` slightly outperforms it on some metrics. | Medium | Existing audit extracted `reliable-both 123 vs 111` and `stable 8 vs 5`, but this is not the same as a full end-to-end final comparison. | Open the stress-test table and confirm the exact method names and metric columns before presenting. |

## 4. S-processing conclusions

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| Threshold asymmetry between T1 and T2 is real. | High | `NB_neural_signal_processing_audit.ipynb` reports median `T2/T1 threshold ratio = 0.810`; `NB3_alignment_registration_qc.ipynb` reports similar asymmetry. | None. |
| Pooled per-neuron thresholding is fairer than per-trial thresholding for remapping. | Medium-high | Supported conceptually by threshold-asymmetry results and used in final remapping builder. | A direct side-by-side remapping comparison should be rerun if this becomes a published claim. |
| Thresholded `S` is the weakest of the major tested signal variants for reliable place-cell detection in this repo. | High | Directly reported in `NB_spatial_map_signal_comparison.ipynb`. | None for the notebook claim; rerun under final geometry for a future methods decision. |
| Rectified `C` dramatically increases reliable counts relative to thresholded `S`. | High | `NB_spatial_map_signal_comparison.ipynb` reliable counts: thresholded `S` T1 `62`, T2 `83`; rectified `C` T1 `248`, T2 `308`. | Confirm whether those counts reflect the same place-cell definition and occupancy restriction. |
| The repo has not fully settled whether `S` or `C` is the most defensible final signal. | High | Experimental notebooks disagree; final notebook still uses thresholded `S`, but several audits favor alternatives. | None. This is a repo-state conclusion. |

## 5. Linearization and alignment conclusions

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| Registration quality across trials is strong enough that it is unlikely to be the main cause of low place-cell count. | High | `NB3_alignment_registration_qc.ipynb` gives `958` matched pairs, median overlap `0.872`, median centroid distance `2.1 px`. | None, unless you want to inspect example mismatches manually. |
| Raw T1 and T2 maze geometry is not directly comparable in pixel space. | High | `NB4_linearization_polyline_qc.ipynb` shows large shared-arm length mismatch and tip offsets before normalization. | None. |
| Shared-axis linearization is necessary. | High | Supported by `NB4_linearization_polyline_qc.ipynb`, `NB_topological_linearization.ipynb`, and `NB_linearization_v3.ipynb`. | None. |
| Branch switching near the junction is a real issue that Method C was designed to reduce. | High | `NB_topological_linearization.ipynb` and `NB_linearization_v3.ipynb` both compare A/B/C and report fewer flips with Method C. | None. |
| Method C is a reasonable final branch-assignment choice, but not perfectly settled. | Medium-high | It reduces flips, but `NB_linearization_stress_test.ipynb` reportedly gives a slight edge to `B_no_sticky` on some downstream metrics. | Re-open the stress-test table before presenting this nuance. |
| Transform-heavy T1/T2 alignment is not the main bottleneck in this repo. | High | `NB_alignment_optimization.ipynb` and `NB_alignment_fix_and_remapping_recovery.ipynb` show weak improvement in spatial/remapping metrics. | None. |
| Manual polyline placement remains a real residual risk. | Medium | All final geometry depends on hand-drawn branch paths; no notebook proves the drawings are optimal. | Manual visualization of branch overlays and branch assignments is still needed for each session. |

## 6. Artifact provenance and export-folder reuse

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| `output/0711_TW1/placecells_final/` is reused by more than one notebook. | High | Prior audit traced both `NB_placecell_criteria.ipynb` and `NBMASTERFINAL.ipynb` to that folder. | If you need exact overwrite order, inspect notebook save cells and file modification times together. |
| `output/0711_TW1/lin_v3/` is reused by more than one notebook. | High | Prior audit traced both `NB_linearization_v3.ipynb` and `NBMASTERFINAL.ipynb` to that folder. | Same as above. |
| Some current CSVs and PNGs in reused folders may reflect whichever notebook was run last, not a unique notebook of origin. | High | Folder reuse plus notebook-driven exports make this unavoidable. | Check file timestamps or rerun a notebook into a clean subfolder if exact provenance is required. |
| Notebook printed outputs are more trustworthy than reused-folder artifacts for exact counts. | High | This is the safest method when folders are shared. | None. |
| Top-level files like `heatmap_place_fields_(pooled_t1+t2,_lax_criterion).png` and `heatmap_remapping.png` have unclear notebook provenance. | Medium-high | They exist in `output/0711_TW1/`, but not in a notebook-specific subfolder. | Match them to notebook save commands or file timestamps before using them in a presentation. |

## 7. Practical bottom line

| Claim | Confidence | Evidence source | What would need manual verification |
| --- | --- | --- | --- |
| Safest PI-facing statement: the final strict count is low because the current pipeline is conservative at multiple stages, especially reliability, occupancy, and signal sparsification. | High | Direct final funnel plus supporting parameter sweeps and signal audits. | None. |
| Safest "probably not the issue" statement: gross cell-registration failure is not the main bottleneck. | High | Registration QC metrics are strong. | None. |
| Safest next-step statement: keep current geometry fixed first, then re-test signal processing and cell-selection logic. | High | Geometry notebooks are relatively converged; signal notebooks remain conflicting. | None. |
| Strong but still somewhat interpretive statement: final remapping stability is inflated by selecting pooled shared-arm reliable cells first. | Medium-high | Supported by selection logic and older broader remapping notebooks. | Reproduce side-by-side subsets inside one clean notebook run if you need publication-level certainty. |
| Strong but still somewhat interpretive statement: `b3` and `b4` likely hide additional novelty-related place coding that the final summary misses. | Medium-high | Novel arms absorb major Trial 2 occupancy and are excluded from final counts. | Only a dedicated T2-only novelty analysis can quantify how much is being missed. |

## Manual checks worth doing before a formal talk

1. Open `NBMASTERFINAL.ipynb` and screenshot the final summary cell showing the strict funnel and cross-trial `r`.
2. Open `output/0711_TW1/nb1_tables/occupancy_per_arm.csv` and calculate exact shared-arm versus novel-arm occupancy percentages for Trial 2.
3. Confirm the exact pooled-analysis speed-threshold override inside `NBMASTERFINAL.ipynb`.
4. Check one or two representative files in `placecells_final/` and `lin_v3/` against timestamps if you want to cite them by notebook of origin.
5. If you need one slide that is maximally defensible, use notebook printouts and notebook-specific subfolders first, and treat reused folders as supporting visuals rather than the primary source of exact numbers.

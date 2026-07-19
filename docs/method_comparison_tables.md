# Method Comparison Tables

The tables below compare the main experimental alternatives against the method that eventually landed in `notebooks/NBMASTERFINAL.ipynb`.

## A. Linearization / Alignment Methods

| notebook | method | alignment strategy | branch assignment strategy | key metric | result | decision |
| --- | --- | --- | --- | --- | --- | --- |
| `NB4_linearization_polyline_qc.ipynb` | raw polyline QC | compare T1 vs T2 in native pixel geometry | not yet stabilized | endpoint offset / length mismatch | stem offset `66.99 cm`, `b1 111.16 cm`, `b1` length mismatch `35.99%` | modified; motivates shared-axis normalization |
| `NB_topological_linearization.ipynb` | topo methods `A/B/C` | shared topology + stem normalization | three method variants around junction handling | method disagreement | T1 `A` vs `C` disagreed on `0.8%` of valid frames; T2 on `18.7%` | modified; branch-topology idea kept, exact implementation replaced |
| `NB_linearization_v3.ipynb` | v3 methods `A/B/C` | separate T1/T2 native polylines, then compare in cm | `A` nearest branch, `B` hold, `C` sticky/hysteresis | projection residual and flip count | method `C` residual medians about `28.8 px` T1 and `24.7 px` T2 with fewer flips | kept; direct ancestor of final geometry |
| `NB_alignment_optimization.ipynb` | baseline / translation / rigid / similarity / affine | pixel-space transform sweep | inherited baseline branch labels | cross-trial `r`, reliable-both, stable count | all methods identical: median cross-trial `r=-0.0409`, reliable-both `111`, stable `5` | dropped |
| `NB_alignment_fix_and_remapping_recovery.ipynb` | `baseline`, `rigid_C1/C2`, `sim_C1/C2` | more aggressive transforms plus alternate arm correspondence | correspondence variants `b1<->b1` vs `b1<->b2` | stable fraction + geometry | best stable fraction only `0.1287`; best geometry did not best improve remapping | dropped |
| `NB_linearization_stress_test.ipynb` | sticky vs non-sticky vs normalized vs PCA | same native geometry, different 1D reduction rules | `A_baseline`, `B_no_sticky`, `C_norm`, `D_pca` | reliable-both / stable count | `B_no_sticky` gave `123` reliable-both and `8` stable vs sticky baseline `111` and `5` | unresolved |
| `NBMASTERFINAL.ipynb` | adopted shared-axis path | separate T1/T2 native polylines, stem-anchored cm conversion, T1-referenced shared offsets | method `C` sticky/hysteresis, then shared-branch global position | branch continuity and downstream map stability | final geometry uses `stem`, `b1`, `b2` only and aligns by branch-distance cm | current final |

## B. Neural Signal Processing Methods

| notebook | signal variant | smoothing | thresholding | binning | place-cell count / reliability | result | decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `cnmf_diagnostic.ipynb` | raw CNMF `S` inspection | none | per-neuron amplitude threshold from rate target | map binning not central | `S` judged "moderately sparse"; threshold about `34.81` T1 and `20.52` T2 | use thresholded `S`; do not blindly use `C`/`dF/F` | modified |
| `A_diagnostic.ipynb` | matched-cell `S` with simple event matrix `E` | none | positive `S` `50th percentile` threshold | map binning not central | `591` matched pairs at threshold `0.6` | usable early prototype, but later registration was better and signal logic changed | dropped |
| `NB_s_pipeline.ipynb` | `pthr_50`, `raw_S`, `clip_S`, `pthr_95`, `pthr_90`, `pthr_80`, `pthr_70`, `zthr_*` | `sigma=1.5` | multiple percentile and z-threshold variants | `30` bins in top rows | best quality score was `sv_pthr_50 = 0.183679`; baseline `pthr_90 = 0.156857` | liberal thresholding scored best in that sweep | dropped |
| `NB_neural_signal_processing_audit.ipynb` | baseline `S`, pooled-threshold `S`, `C` comparison | notebook-specific | threshold asymmetry audit, pooled-threshold alternative | not the main variable | export is per-neuron, not one headline count | pooled-thresholding improves T1/T2 fairness; hard-threshold `S` is not obviously optimal | modified |
| `NB_spatial_map_signal_comparison.ipynb` | `A_thr_S`, `B_raw_S`, `C_smooth_S`, `D_binary_S`, `E_rect_C` | `smooth_S` uses `sigma=3` frames | thresholded vs amplitude-preserving alternatives | notebook map bins fixed during comparison | reliable cells: thresholded `S` `62/83`, smoothed `S` `146/203`, rectified `C` `248/308` | alternative signals preserve much more spatial structure | unresolved |
| `NB_population_decoding_test.ipynb` | `baseline_S`, `raw_pos_S`, `smooth_S`, `rectified_C` | variant-specific | variant-specific | decoder bins, not place-map bins | within-T1 accuracy rises from `0.1258` baseline to `0.2308` `smooth_S` and `0.2575` `rectified_C` | alternative signals decode position much better | dropped as formal selector, but argues final signal is conservative |
| `NBMASTERFINAL.ipynb` | matched-cell `S` processed into `E` | `SMOOTH_FR=5` | positive `S`, then `90th percentile` threshold | `10` bins on shared axis | `354` lax (`sh>=0.3`), `33` moderate, `16` full out of `958` | conservative final path; strong on selectivity, weak on cell yield | current final |

## C. Place-Cell Criteria Methods

| notebook | criterion | occupancy rule | reliability metric | shuffle method | place-cell count | issue found | decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `NB2_single_trial_place_cell_diagnostics.ipynb` | single-trial reliable cells | per-trial occupancy on each arm | split-half `r` within each trial | unclear / not central | T1 `4/958`, T2 `2/958`, both `0/958` | within-trial ceiling is too poor | dropped |
| `NB_pooled_placefields.ipynb` | pooled place-cell call after bin sweep | occupancy coverage `1.0` across tested bin counts | split-half fractions `sh02/sh03/sh04` | not emphasized in export | `5` bins gave `123` PCs; `10` bins gave `193` PCs | notebook prefers `5` bins, but higher bins give many more cells | modified |
| `NB_placecell_criteria.ipynb` | `lax`, `mod`, `full` across `all`, `outbound`, `inbound` | pooled shared-arm occupancy; later exported `run_s=970.2` in `all` condition | split-half `r` plus SI and extra filters | roll-map style SI significance inherited from master logic | all-direction counts `529` lax, `121` mod, `74` full in the notebook's broader analysis | direction dependence remains unresolved; many median SH values are weak/negative | modified |
| `NB_map_quality.ipynb` | `SI_and_sh` ranking | `min_occ=0.1` in top rows | split-half + SI quality score | not explicit in export | top row `pthr_95` gives `58` T1 PCs and `37` T2 PCs | best-ranked config does not match final | dropped |
| `NB_within_trial_benchmark.ipynb` | `lax`, `sh_only`, `SI_only`, combo criteria | top non-inflated rows around `40/30/20` bins | benchmark quality score plus `inflation_flag` | unclear / not central | `pc_lax` and `combo_liberal` rank high but are flagged inflated | useful for rejecting criteria, not selecting the final one | modified |
| `NB_final_report.ipynb` | report-shortlist criteria | `min_occ=0.1` in top rows | quality score combining split-half/SI/decoding | not explicit in export | top row `dir_outbound`: `100` T1 PCs, `42` T2 PCs | strongest report-preferred setting conflicts with final | unresolved |
| `NBMASTERFINAL.ipynb` | pooled shared-arm `sh>=0.3`, SI-sig, `mod`, `full` | `MIN_OCC_ALL=24.26 s/bin` on pooled run time | split-half `r` on pooled shared-axis maps | map-roll SI threshold (`shuffle_95`) | `354` lax, `132` SI-significant, `33` mod, `16` full | conservative occupancy rule and coarse bins likely suppress cell count | current final |

## D. Remapping / Stability Methods

| notebook | comparison set | trial handling | shared arms only? | metric | result | caveat | decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `Master_Notebook_v4.ipynb` | all `958` matched cells | T1 vs T2 maps compared arm-wise | yes | median Pearson, stable/remapped fractions | overall median Pearson `-0.053`, stable `4.7%`, remapped `94.5%` | old integrated pipeline; very unstable maps | modified / historical baseline |
| `NB3_alignment_registration_qc.ipynb` | all matched cells, sometimes broken into registration quartiles | cross-trial comparisons after alignment/registration QC | effectively yes | remapping vs overlap/centroid confidence | better registration confidence only modestly improved median `r` | threshold asymmetry still contaminates the comparison | modified |
| `NB6_remapping_diagnostics.ipynb` | all matched vs reliable subset (`sh_r>=0.3`) | separate T1/T2 maps, then compare | yes | stable fraction and median cross-trial `r` | all matched `0.1367` stable, reliable subset `0.1795` stable | sigma inflation is large (`0.0564` to `0.3559`) | unresolved |
| `NB_alignment_fix_and_remapping_recovery.ipynb` | transform-specific matched pairs | separate T1/T2 maps under each transform | yes | median `r`, stable fraction, remapped fraction, PVC | stable fraction ranges `0.035` to `0.1287` | best stability did not coincide with best geometry | dropped |
| `NB_stable_cell_benchmark (3).ipynb` | many config-defined eligible/reliable subsets | separate trials compared under each config | mostly yes | stable fraction, cross-trial `r`, PVC, decoder summaries | many top rows show stable fraction `~0.91-1.0` and `median_r_cross ~0.999` | clearly inflated/pathological | dropped |
| `NBMASTERFINAL.ipynb` | only pooled shared-arm lax PCs (`354`, i.e. pooled `sh>=0.3`) | T1 and T2 remapping maps rebuilt separately but with pooled per-neuron thresholds | yes | median cross-trial `r`, stable/remapped counts | median `r = 0.6546`; stable `346/354 = 97.7%` | comparison set is preselected for pooled stability, so remapping claim is biased high | current final |

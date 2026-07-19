# Experimental Results Index

Notes:
- I indexed all exported CSVs individually.
- For PNG-heavy folders, I index the named figure set that the notebook clearly exports and summarize what that figure family covers.
- `NBMASTERFINAL.ipynb` outputs are intentionally not the focus here except where needed to label whether an experimental artifact supports the final method or points to an alternative.

## Historical integrated exports

| Artifact path | Likely source notebook | What it contains | What it shows | Final-method signal |
| --- | --- | --- | --- | --- |
| `notebooks/results/summary_mini.csv` | `notebooks/Master_Notebook_v4.ipynb` | overall remapping summary | old shared-arm workflow gives median Pearson `-0.053`, stable `4.7%`, remapped `94.5%` | suggests alternative / conflicts with final remapping claim |
| `notebooks/results/summary_full.csv` | `notebooks/Master_Notebook_v4.ipynb` | arm-wise remapping summary | old stem/`b1`/`b2` stable fractions stay around `4-6%` | conflicts with final remapping claim |
| `output/0825_Saline/matched_pairs.csv` | `notebooks/Master_Notebook.ipynb` or older integrated pipeline | historical registration pairs | old integrated matched-cell output | historical / stale |
| `output/0825_Saline/remapping_metrics.csv` | `notebooks/Master_Notebook.ipynb` or older integrated pipeline | historical remapping metrics | old integrated remapping table | historical / stale |
| `output/0825_Saline/linearized_behavior.npz` | `notebooks/Master_Notebook.ipynb` or older integrated pipeline | serialized linearized behavior | saved older linearization state | historical / stale |
| `output/0825_Saline/figures/remapping_metrics_shared_only.csv` | `notebooks/Master_Notebook.ipynb` | shared-arm-only remapping CSV | old shared-arm summary before later diagnostics | historical / stale |
| `output/0825_Saline/figures/remapping_outputs_shared_only.npz` | `notebooks/Master_Notebook.ipynb` | shared-only remapping arrays | serialized old shared-arm outputs | historical / stale |
| `output/0825_Saline/figures/01_dlc_cleaning.png`, `01_dlc_cleaning_no_interp.png`, `01_dlc_cleaning_safe.png`, `01_dlc_cleaning_tong_style.png` | `notebooks/Master_Notebook.ipynb` | DLC cleaning figure family | compare early cleaning variants | historical / stale |
| `output/0825_Saline/figures/02_temporal_alignment.png`, `02b_temporal_alignment_trajectories.png`, `02d_alignment_overlay.png` | `notebooks/Master_Notebook.ipynb` | alignment figure family | old neural/behavior alignment checks | historical / stale |
| `output/0825_Saline/figures/03_camera_stability.png`, `03_speed_distributions.png`, `03_s_processing_validation.png`, `03_trajectories_nocrop.png` | `notebooks/Master_Notebook.ipynb` | camera/speed/S-processing figures | older QC stack | historical / stale |
| `output/0825_Saline/figures/04_cell_registration_qc.png`, `04_polylines_overlay.png`, `04_polylines_overlay_correspondence_fixed.png`, `04_trajectories_for_cropping.png`, `04_trajectories_for_polylines.png` | `notebooks/Master_Notebook.ipynb` | registration/polyline figures | early geometry workflow | historical / stale |
| `output/0825_Saline/figures/05_polylines_defined.png`, `05_population_heatmaps.png`, `06_linearized_position.png`, `07_occupancy_maps.png`, `08_population_heatmaps_MAIN.png`, `09_remapping_metrics.png`, `tong_style_heatmaps_shared.png`, `tong_style_population_heatmaps.png` | `notebooks/Master_Notebook.ipynb` | older map/remapping figure family | integrated end-stage outputs | historical / stale |

## Session-quality and registration diagnostics

| Artifact path | Likely source notebook | What it contains | What it shows | Final-method signal |
| --- | --- | --- | --- | --- |
| `output/0711_TW1/nb1_tables/session_quality_summary.csv` | `notebooks/NB1_data_quality_diagnostics.ipynb` | DLC/alignment summary by trial | final valid-mask fractions and usable seconds after cleanup | supports final DLC-cleaning path |
| `output/0711_TW1/nb1_tables/occupancy_per_arm.csv` | `notebooks/NB1_data_quality_diagnostics.ipynb` | occupancy seconds and proportions per arm | T2 spends substantial time on `b3`/`b4`, arguing novelty analysis matters | suggests missing analysis in final notebook |
| `output/0711_TW1/nb1_figures/` | `notebooks/NB1_data_quality_diagnostics.ipynb` | DLC QC figures | likelihood, jump, trajectory, speed, and occupancy checks | supports final behavior preprocessing |
| `output/0711_TW1/nb2_tables/single_trial_placecell_quality.csv` | `notebooks/NB2_single_trial_place_cell_diagnostics.ipynb` | single-trial arm-wise place-cell quality | within-trial split-half values are mostly negative and reliable-cell counts are tiny | supports dropping single-trial-only detection |
| `output/0711_TW1/nb2_figures/` | `notebooks/NB2_single_trial_place_cell_diagnostics.ipynb` | split-half and SI figures | visual ceiling on single-trial place-field reliability | supports pooled analysis instead of per-trial-only calling |
| `output/0711_TW1/nb3_tables/alignment_registration_summary.csv` | `notebooks/NB3_alignment_registration_qc.ipynb` | per-matched-neuron registration/alignment table | registration is strong overall but threshold ratios vary across trials | supports final registration; suggests pooled-threshold fix |
| `output/0711_TW1/nb3_figures/alignment_crosscorr.png`, `alignment_offset_scan.png`, `registration_diagnostics.png`, `remapping_vs_registration_confidence.png`, `threshold_asymmetry.png`, `event_rate_scatter.png` | `notebooks/NB3_alignment_registration_qc.ipynb` | alignment and threshold-asymmetry figure family | good footprint matches coexist with threshold asymmetry and modest remapping | supports final registration; suggests cross-trial fairness changes |
| `output/0711_TW1/nb4_tables/linearization_qc_summary.csv` | `notebooks/NB4_linearization_polyline_qc.ipynb` | arm-wise cross-trial polyline mismatch summary | stem and shared arms are poorly aligned in raw pixel geometry | supports need for shared-axis linearization |
| `output/0711_TW1/nb4_tables/arm_endpoint_offsets.csv` | `notebooks/NB4_linearization_polyline_qc.ipynb` | endpoint distance table | very large endpoint offsets, especially `b1` | supports stem-anchored normalization |
| `output/0711_TW1/nb4_tables/polyline_length_qc.csv` | `notebooks/NB4_linearization_polyline_qc.ipynb` | T1/T2 branch-length comparison | major length mismatch before normalization | supports per-trial native polylines + cm normalization |
| `output/0711_TW1/nb4_figures/` | `notebooks/NB4_linearization_polyline_qc.ipynb` | polyline/occupancy/residual figure family | raw geometry mismatch is visible | supports final linearization design |

## Linearization and alignment method tests

| Artifact path | Likely source notebook | What it contains | What it shows | Final-method signal |
| --- | --- | --- | --- | --- |
| `output/0711_TW1/topo_linearization/0711_TW1_T1_methodA_linearized.csv`, `0711_TW1_T1_methodB_linearized.csv`, `0711_TW1_T1_methodC_linearized.csv`, `0711_TW1_T2_methodA_linearized.csv`, `0711_TW1_T2_methodB_linearized.csv`, `0711_TW1_T2_methodC_linearized.csv` | `notebooks/NB_topological_linearization.ipynb` | first exported linearized coordinates | the branch-topology concept is workable and method choice matters more in T2 | supports the topological approach, not the old exact implementation |
| `output/0711_TW1/topo_linearization/raw_trajectories.png`, `topology_overlay.png`, `projection_snapping.png`, `projection_error.png`, `linearized_pos_vs_time.png`, `stem_normalization_check.png`, `branch_occupancy_cm.png`, `junction_zoom_all_methods.png`, `branch_assignment_over_time.png`, `cross_trial_cm_comparison.png`, `branch_assignments_all_methods.png` | `notebooks/NB_topological_linearization.ipynb` | topological linearization figure family | first visualization that branch assignment near the junction is the main failure mode | supports later sticky/hysteresis logic |
| `output/0711_TW1/lin_v3/0711_TW1_T1_methodA.csv`, `0711_TW1_T1_methodB.csv`, `0711_TW1_T1_methodC.csv`, `0711_TW1_T2_methodA.csv`, `0711_TW1_T2_methodB.csv`, `0711_TW1_T2_methodC.csv` | `notebooks/NB_linearization_v3.ipynb` | final-ancestor linearized coordinates | per-trial native-space linearization with methods `A/B/C` | directly supports final geometry path |
| `output/0711_TW1/lin_v3/01_raw_trajectories.png`, `02_branch_polylines_per_trial.png`, `03_branch_assignments_all.png`, `04_projection_snapping.png`, `05_projection_error.png`, `06_linearized_pos_vs_time.png`, `07_stem_normalization.png`, `08_branch_occupancy_cm.png`, `09_junction_zoom.png`, `10_branch_assignment_time.png`, `11_cross_trial_cm_comparison.png`, `12_method_comparison_stem.png`, `13_flip_count_comparison.png`, `event_rates.png`, `reg_quality.png`, `viz_branch_assignment.png`, `viz_cross_trial_occupancy.png`, `viz_linearized_position.png`, `viz_trajectories_polylines.png` | `notebooks/NB_linearization_v3.ipynb` | full v3 visual QC set | method C is visually the cleanest and branch flips are explicitly counted | strongly supports final linearization |
| `output/0711_TW1/nb_align_opt_tables/alignment_method_comparison.csv` | `notebooks/NB_alignment_optimization.ipynb` | transform comparison table | translation/rigid/similarity/affine do not change remapping metrics | supports dropping transform-only optimization |
| `output/0711_TW1/nb_align_opt_figures/` | `notebooks/NB_alignment_optimization.ipynb` | alignment-method figures | no transform clearly improves map quality | supports final choice to stop pursuing simple transforms |
| `output/0711_TW1/nb_alignment_tables/transform_parameters.csv` | `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb` | exact transform parameters | records fitted rigid/similarity transforms | historical detail; not adopted |
| `output/0711_TW1/nb_alignment_tables/geometry_metrics_by_method.csv` | `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb` | arm-tip/geometry metrics by transform | some transforms improve geometry a lot | suggests geometry can improve without improving remapping |
| `output/0711_TW1/nb_alignment_tables/place_field_quality_by_alignment_method.csv` | `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb` | map-quality summary by transform | place-field metrics do not track geometry cleanly | argues against transform-heavy recovery claims |
| `output/0711_TW1/nb_alignment_tables/remapping_metrics_by_alignment_method.csv` | `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb` | remapping summary by transform | best stable fraction is still modest and geometry-stability tradeoffs are awkward | suggests alternative, not final |
| `output/0711_TW1/nb_alignment_tables/arm_correspondence_comparison.csv` | `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb` | correspondence assumption test | alternate arm correspondence can change apparent stability | warns against overconfident shared-arm mapping |
| `output/0711_TW1/nb_alignment_figures/` | `notebooks/NB_alignment_fix_and_remapping_recovery.ipynb` | transform and correspondence figures | geometry improvements are real, remapping rescue is limited | supports final move away from this path |
| `output/0711_TW1/nb_lin_stress_tables/linearization_method_comparison.csv` | `notebooks/NB_linearization_stress_test.ipynb` | side-by-side linearization benchmark | `B_no_sticky` slightly beats sticky baseline on the notebook's own metrics | suggests unresolved alternative |
| `output/0711_TW1/nb_lin_stress_tables/projection_error_summary.csv` | `notebooks/NB_linearization_stress_test.ipynb` | residual summary | residuals stay similar despite metric differences | suggests branch-assignment logic, not projection accuracy, is the main lever |
| `output/0711_TW1/nb_lin_stress_figures/` | `notebooks/NB_linearization_stress_test.ipynb` | stress-test figure family | visual comparison of sticky vs non-sticky and alternatives | suggests unresolved alternative |

## Signal, place-map, and place-cell criteria artifacts

| Artifact path | Likely source notebook | What it contains | What it shows | Final-method signal |
| --- | --- | --- | --- | --- |
| `output/0711_TW1/nb_audit_tables/S_threshold_audit.csv` | `notebooks/NB_neural_signal_processing_audit.ipynb` | per-neuron threshold audit | trial threshold asymmetry is measurable | supports pooled-threshold fairness fix |
| `output/0711_TW1/nb_audit_tables/signal_variant_comparison.csv` | `notebooks/NB_neural_signal_processing_audit.ipynb` | signal-variant summary | compares baseline thresholded `S` against alternatives | suggests alternative signal choices |
| `output/0711_TW1/nb_audit_tables/neural_signal_summary.csv` | `notebooks/NB_neural_signal_processing_audit.ipynb` | detailed per-neuron `S`/`E`/`C` statistics | event survival, activity rates, and threshold ratios | supports critique of hard-threshold `S` |
| `output/0711_TW1/nb_audit_tables/C_vs_S_comparison.csv` | `notebooks/NB_neural_signal_processing_audit.ipynb` | direct `C` vs `S` summary | whether `C` may preserve more usable structure | suggests alternative |
| `output/0711_TW1/nb_audit_figures/` | `notebooks/NB_neural_signal_processing_audit.ipynb` | audit figure family | visualizes threshold survival and trial asymmetry | supports critique of current signal path |
| `output/0711_TW1/nb_signal_map_tables/place_cell_counts_by_variant.csv` | `notebooks/NB_spatial_map_signal_comparison.ipynb` | place-cell counts by signal | smoothed `S` and rectified `C` retain many more reliable cells than thresholded `S` | suggests alternative signal path |
| `output/0711_TW1/nb_signal_map_tables/split_half_by_signal_variant.csv` | `notebooks/NB_spatial_map_signal_comparison.ipynb` | split-half summary by signal | reliability depends strongly on signal choice | suggests alternative signal path |
| `output/0711_TW1/nb_signal_map_tables/SI_by_signal_variant.csv` | `notebooks/NB_spatial_map_signal_comparison.ipynb` | spatial information by signal | SI also shifts with signal choice | suggests alternative signal path |
| `output/0711_TW1/nb_signal_map_tables/parameter_sweep_signal_map_quality.csv` | `notebooks/NB_spatial_map_signal_comparison.ipynb` | map-quality sweep | summarizes interaction between signal and map parameters | suggests alternative |
| `output/0711_TW1/nb_signal_map_tables/occupancy_restricted_summary.csv` | `notebooks/NB_spatial_map_signal_comparison.ipynb` | occupancy-restriction summary | occupancy restriction alone does not explain the signal differences | supports signal-method critique |
| `output/0711_TW1/nb_signal_map_figures/` | `notebooks/NB_spatial_map_signal_comparison.ipynb` | signal-comparison figure family | visual place-map examples across variants | suggests alternative signal path |
| `output/0711_TW1/s_pipeline/tables/all_configs_ranked.csv` | `notebooks/NB_s_pipeline.ipynb` | broad within-trial configuration ranking | best row is `pthr_50`, not the later strict threshold/speed path | suggests alternative |
| `output/0711_TW1/s_pipeline/figures/` | `notebooks/NB_s_pipeline.ipynb` | signal-pipeline figures | ranking and distributions across threshold and map settings | suggests alternative |
| `output/0711_TW1/pooled_placecells/tables/bin_sweep_results.csv` | `notebooks/NB_pooled_placefields.ipynb` | pooled bin-count sweep | the notebook's preferred bin choice is `5`, while `10` yields more cells but lower reliability fraction | supports pooling; suggests alternative binning |
| `output/0711_TW1/pooled_placecells/figures/` | `notebooks/NB_pooled_placefields.ipynb` | pooled place-field figures | visual comparison of pooled maps across bin choices | supports pooling |
| `output/0711_TW1/placecells_final/tables/condition_summary.csv` | `notebooks/NB_placecell_criteria.ipynb` | summary by direction/criterion condition | records lax/mod/full counts and median split-half for the place-cell funnel | strongly informs final criteria |
| `output/0711_TW1/placecells_final/tables/decoding.csv` | `notebooks/NB_placecell_criteria.ipynb` | decoding table | decoding by condition | supports criterion comparison |
| `output/0711_TW1/placecells_final/tables/decoding_results.csv` | `notebooks/NB_placecell_criteria.ipynb` | final decoding export | downstream performance of each condition | supports criterion comparison |
| `output/0711_TW1/placecells_final/criteria_comparison/6_criterion_funnel.png`, `6_funnel.png` | `notebooks/NB_placecell_criteria.ipynb` | criterion-funnel figures | visual funnel from candidate to stricter place-cell sets | strongly informs final criteria |
| `output/0711_TW1/placecells_final/maps/9_all_lax.png`, `9_inbound_lax.png`, `9_outbound_lax.png` | `notebooks/NB_placecell_criteria.ipynb` | map examples by direction | direct view of direction-specific pooled maps | supports final criterion development but final notebook drops direction split |
| `output/0711_TW1/placecells_final/figures/7_direction.png`, `7_direction_comparison.png`, `8_distributions.png`, `10_decoding.png` | `notebooks/NB_placecell_criteria.ipynb` | direction/distribution/decoding figure family | direction-specific summaries that later conflict with the final all-direction choice | suggests unresolved direction question |
| `output/0711_TW1/map_quality/tables/all_configs_ranked.csv` | `notebooks/NB_map_quality.ipynb` | raw ranking table | best quality score comes from `pthr_95` with `30` bins | suggests alternative |
| `output/0711_TW1/map_quality/tables/factor_effects.csv` | `notebooks/NB_map_quality.ipynb` | factor-effect summary | signal and smoothing dominate the quality score | supports signal-method critique |
| `output/0711_TW1/map_quality/tables/final_ranking.csv` | `notebooks/NB_map_quality.ipynb` | top-ranked condensed table | final ranked shortlist does not match `NBMASTERFINAL` | suggests alternative |
| `output/0711_TW1/map_quality/figures/` | `notebooks/NB_map_quality.ipynb` | map-quality figure family | sweeping view of signal/bins/direction effects | suggests alternative |
| `output/0711_TW1/within_trial_benchmark/tables/all_configs_ranked.csv` | `notebooks/NB_within_trial_benchmark.ipynb` | full benchmark ranking | many top rows are inflated | supports rejecting lax criteria |
| `output/0711_TW1/within_trial_benchmark/tables/final_ranking.csv` | `notebooks/NB_within_trial_benchmark.ipynb` | condensed ranking | helps identify non-inflated alternatives such as `bins_20` and `combo_C_smooth` | supports caution, not a direct final pick |
| `output/0711_TW1/within_trial_benchmark/tables/factor_effects.csv` | `notebooks/NB_within_trial_benchmark.ipynb` | factor effects | signal and criterion dominate benchmark score | supports caution |
| `output/0711_TW1/within_trial_benchmark/tables/decoder_results.csv` | `notebooks/NB_within_trial_benchmark.ipynb` | decoder summary | downstream benchmark view | secondary support |
| `output/0711_TW1/within_trial_benchmark/figures/` | `notebooks/NB_within_trial_benchmark.ipynb` | within-trial benchmark figures | visual evidence of inflation vs stricter criteria | supports caution |
| `output/0711_TW1/final_report/tables/ranked_configs.csv` | `notebooks/NB_final_report.ipynb` | ranked final-report shortlist | the report's best method is outbound `thr90_smooth3` with `20` bins | suggests unresolved conflict with final notebook |
| `output/0711_TW1/final_report/figures/` | `notebooks/NB_final_report.ipynb` | root-cause and sweep figures | interpretable summary of why place fields are weak | suggests alternative |
| `output/0711_TW1/final_report/maps/` | `notebooks/NB_final_report.ipynb` | exported map panels | shows the report-preferred outbound maps | suggests alternative |

## Remapping, population, and decoder artifacts

| Artifact path | Likely source notebook | What it contains | What it shows | Final-method signal |
| --- | --- | --- | --- | --- |
| `output/0711_TW1/nb5_tables/preliminary_population_summary.csv` | `notebooks/NB5_preliminary_population_analyses.ipynb` | coarse population summary | ensemble overlap is trivially high and not very diagnostic | mostly dropped |
| `output/0711_TW1/nb5_tables/pca_summary.csv` | `notebooks/NB5_preliminary_population_analyses.ipynb` | PCA variance explained | first 10 PCs explain only `20.12%` | mostly dropped |
| `output/0711_TW1/nb5_tables/ensemble_overlap_summary.csv` | `notebooks/NB5_preliminary_population_analyses.ipynb` | overlap summary | Jaccard `1.000` is not biologically informative by itself | mostly dropped |
| `output/0711_TW1/nb5_figures/population_vector_correlation_shared_arms.png` and the rest of `output/0711_TW1/nb5_figures/` | `notebooks/NB5_preliminary_population_analyses.ipynb` | PCA/RSA/population-vector figure family | population state is only weakly separated | mostly dropped |
| `output/0711_TW1/nb6_tables/remapping_metrics_baseline.csv` | `notebooks/NB6_remapping_diagnostics.ipynb` | baseline remapping table | all matched cells have modest stability | conflicts with final remapping claim |
| `output/0711_TW1/nb6_tables/remapping_parameter_sweep.csv` | `notebooks/NB6_remapping_diagnostics.ipynb` | remapping sensitivity to `speed`, `sigma`, `min_occ` | smoothing strongly inflates stability | key caveat against over-reading final remapping |
| `output/0711_TW1/nb6_tables/remapping_registration_confidence_summary.csv` | `notebooks/NB6_remapping_diagnostics.ipynb` | registration-confidence summary | better footprint overlap only modestly tracks remapping | supports registration not being the whole explanation |
| `output/0711_TW1/nb6_tables/remapping_reliable_only_summary.csv` | `notebooks/NB6_remapping_diagnostics.ipynb` | reliable-subset remapping table | reliability filtering raises stability slightly but not dramatically | conflicts with final near-total stability |
| `output/0711_TW1/nb6_figures/` | `notebooks/NB6_remapping_diagnostics.ipynb` | remapping-diagnostic figure family | visual comparison of within-vs-across-trial correlation and parameter sweep | key caveat notebook |
| `output/0711_TW1/nb_decode_tables/decoding_summary.csv` | `notebooks/NB_population_decoding_test.ipynb` | main decoding summary | smoothed `S` and rectified `C` decode much better than baseline | suggests alternative signal path |
| `output/0711_TW1/nb_decode_tables/decoding_by_signal_variant.csv` | `notebooks/NB_population_decoding_test.ipynb` | variant-level decoding table | detailed accuracy/error by signal | suggests alternative signal path |
| `output/0711_TW1/nb_decode_figures/decoding_accuracy_by_signal_variant.png`, `decoding_error_by_signal_variant.png`, `confusion_matrix_best_variant.png`, `train_vs_test_decoding_curves.png`, `neuron_count_vs_decoding_accuracy.png` | `notebooks/NB_population_decoding_test.ipynb` | decoder figure family | better within-trial structure exists under alternative signals; cross-trial decoding remains weak | suggests alternative signal path and cautions remapping |
| `output/0711_TW1/benchmark/tables/all_configs_full.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | full stability sweep | raw stability landscape including pathological rows | supports inflation warning |
| `output/0711_TW1/benchmark/tables/all_configs_ranked.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | ranked stability sweep | top-ranked rows are inflated | supports inflation warning |
| `output/0711_TW1/benchmark/tables/top_configs.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | short top-config list | stable fractions near `0.91-1.0` are clearly unrealistic | supports inflation warning |
| `output/0711_TW1/benchmark/tables/armwise_stability.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | per-arm stability breakdown | arm-wise stability also inflates under lax settings | supports inflation warning |
| `output/0711_TW1/benchmark/tables/decoder_summary.csv`, `rf_decoder_summary.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | decoder summaries inside the stability sweep | alternative signals again look stronger than baseline | suggests alternative signal path |
| `output/0711_TW1/benchmark/tables/effect_sizes.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | factor effects on stability | threshold and signal dominate stability inflation | supports critique of the metric |
| `output/0711_TW1/benchmark/tables/occ_matched_summary.csv`, `subgroup_stability.csv` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | occupancy-matched and subgroup summaries | inflation persists under many views | supports inflation warning |
| `output/0711_TW1/benchmark/figures/` | `notebooks/NB_stable_cell_benchmark (3).ipynb` | benchmark figure family | visual proof that some "best" stability rows are pathological | supports inflation warning |

## Artifacts with unclear or no notebook-local exports

| Artifact path | Likely source notebook | What it contains | What it shows | Final-method signal |
| --- | --- | --- | --- | --- |
| no unique saved artifact found | `notebooks/cnmf_diagnostic.ipynb` | interactive diagnostic notebook | thresholding rationale comes from printed cells, not saved exports | conceptual support only |
| no unique saved artifact found | `notebooks/A_diagnostic.ipynb` | interactive sparse-footprint registration diagnostic | early registration evidence comes from printed cells, not saved exports | conceptual support only |
| no unique saved artifact found | duplicate notebooks `(1)NB3...`, `(1)NB5...`, `(1)NB6...` | likely copied notebook states | no unique exports were obvious in `output/` | duplicate/stale |

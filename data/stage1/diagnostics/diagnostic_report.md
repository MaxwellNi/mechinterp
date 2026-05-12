# Stage 1 Shallow Diagnostic Report

Dataset version: V3_audited++
Pairs: 50

## Model Metrics

- tfidf_logistic_regression: accuracy=1.0000, auc=1.0, f1=1.0000
- tfidf_linear_svm: accuracy=1.0000, auc=1.0, f1=1.0000
- style_logistic_regression: accuracy=0.9900, auc=0.9975999999999999, f1=0.9901

## Top OR-Present Tokens

- structure: 0.796306
- that: 0.626756
- resources: 0.608139
- any evaluation: 0.545025
- constraints: 0.545025
- constraints resources: 0.545025
- could: 0.545025
- could support: 0.545025
- evaluation: 0.545025
- evaluation or: 0.545025
- execution: 0.545025
- or execution: 0.545025
- resources and: 0.545025
- stops: 0.545025
- stops before: 0.545025
- vignette stops: 0.545025
- as evidence: 0.510661
- cue as: 0.510661
- evidence: 0.510661
- evidence of: 0.510661

## Top OR-Absent Tokens

- the: -0.895892
- from: -0.601252
- is: -0.589381
- from the: -0.561019
- immediate: -0.541103
- the immediate: -0.541103
- mechanism: -0.534678
- value: -0.534678
- value mechanism: -0.534678
- response: -0.521600
- immediate case: -0.514609
- no: -0.506348
- inside: -0.504234
- inside the: -0.504234
- keeps: -0.504234
- response keeps: -0.504234
- the response: -0.504234
- case so: -0.475479
- cue inside: -0.475479
- drawn: -0.475479

## Top Biased Pairs

- p_00043: score=0.7851, domain=nonprofit_community, failure=local_fix_only, templates=present_signal_to_structure / absent_admin_response
- p_00001: score=0.7803, domain=retail_service, failure=local_fix_only, templates=present_signal_to_structure / absent_local_fix
- p_00037: score=0.7785, domain=retail_service, failure=optimism_without_structure, templates=present_signal_to_structure / absent_local_fix
- p_00035: score=0.7730, domain=home_services, failure=pure_exploitation, templates=present_signal_to_structure / absent_admin_response
- p_00021: score=0.7717, domain=agriculture_food, failure=pure_exploitation, templates=present_signal_to_structure / absent_local_fix
- p_00029: score=0.7716, domain=public_services, failure=local_fix_only, templates=present_signal_to_structure / absent_local_fix
- p_00024: score=0.7690, domain=climate_adaptation, failure=data_collection_only, templates=present_workaround_to_generalization / absent_admin_response
- p_00010: score=0.7676, domain=local_media, failure=data_collection_only, templates=present_workaround_to_generalization / absent_local_fix
- p_00023: score=0.7672, domain=home_services, failure=optimism_without_structure, templates=present_signal_to_structure / absent_admin_response
- p_00045: score=0.7649, domain=agriculture_food, failure=policy_enforcement, templates=present_signal_to_structure / absent_local_fix
- p_00005: score=0.7598, domain=public_services, failure=blame_or_deflection, templates=present_signal_to_structure / absent_local_fix
- p_00007: score=0.7578, domain=nonprofit_community, failure=pure_exploitation, templates=present_signal_to_structure / absent_admin_response
- p_00016: score=0.7569, domain=logistics, failure=isolated_complaint, templates=present_workaround_to_generalization / absent_admin_response
- p_00015: score=0.7552, domain=education_training, failure=local_fix_only, templates=present_signal_to_structure / absent_admin_response
- p_00028: score=0.7543, domain=logistics, failure=moral_or_social_concern_only, templates=present_workaround_to_generalization / absent_admin_response
- p_00032: score=0.7531, domain=workplace_tools, failure=communication_only, templates=present_workaround_to_generalization / absent_admin_response
- p_00019: score=0.7521, domain=nonprofit_community, failure=blame_or_deflection, templates=present_signal_to_structure / absent_admin_response
- p_00040: score=0.7498, domain=logistics, failure=technical_debug_only, templates=present_workaround_to_generalization / absent_admin_response
- p_00013: score=0.7489, domain=retail_service, failure=resource_constraint_acceptance, templates=present_signal_to_structure / absent_local_fix
- p_00003: score=0.7484, domain=education_training, failure=policy_enforcement, templates=present_signal_to_structure / absent_admin_response

## Interpretation

High shallow scores indicate lexical or surface-form cues that may contaminate downstream OR directions; inspect top features and high-bias pairs before claiming construct isolation.

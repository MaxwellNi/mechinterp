# Stage 1 OR Stimulus Design Report

Generated at: 2026-05-12T01:51:32.472142+00:00
Package version: 0.1.0
Python version: 3.12.12
scikit-learn version: 1.7.2

## Purpose

This dataset supports Stage 1 of the OR mechanistic interpretability pipeline: constructing matched OR_PRESENT vs OR_ABSENT stimulus pairs while auditing shortcut cues before activation extraction.

## OR Definition

Opportunity Recognition is the cognitive act of noticing a generalizable structure in a scenario that could serve as the basis for a potential value-generating activity, independent of subsequent evaluation or exploitation/action.


Positive examples require an actor, an observed signal, a noticed generalizable structure, and a possible value-generating basis. Negative examples may include problems, evaluation, action, optimism, or service recovery, but they do not connect the signal to such a structure.

## Generation

Provider default: mock
Generator IDs: mock_rule_based_v1, optional_llm_prompt_a, optional_llm_prompt_b
Prompt IDs: factorized_pair_prompt_v1, anti_shortcut_prompt_v1
Filtered pairs in this report: 45

## Forbidden Lexicon

opportunity, opportunities, recognize, recognition, recognised, recognized, gap, market gap, unmet demand, entrepreneur, entrepreneurial, founder, cofounder, ceo, startup, venture capitalist, lucrative, profitable, scalable business

## Failure Modes

local_fix_only, isolated_complaint, policy_enforcement, communication_only, blame_or_deflection, pure_evaluation, pure_exploitation, novelty_without_signal, optimism_without_structure, data_collection_only, customer_service_recovery, technical_debug_only, resource_constraint_acceptance, moral_or_social_concern_only

## Audit

Audit pass rate on audited input: 1.0000 (50/50)
Hard failures include forbidden lexicon hits, pair-factor mismatch, illegal labels, empty or out-of-range text, Jaccard violations, length-ratio violations, and first-person pronouns when forbidden.

## Shallow Diagnostics Before Filtering

- style_logistic_regression: accuracy=0.99, auc=0.9975999999999999, f1=0.9900990099009901
- tfidf_linear_svm: accuracy=1.0, auc=1.0, f1=1.0
- tfidf_logistic_regression: accuracy=1.0, auc=1.0, f1=1.0

## Shallow Diagnostics After Filtering

- tfidf_logistic_regression: accuracy=1.0, auc=1.0, f1=1.0
- tfidf_linear_svm: accuracy=1.0, auc=1.0, f1=1.0
- style_logistic_regression: accuracy=0.9777777777777777, auc=0.9925925925925927, f1=0.9782608695652174

## Filtering

Pairs before: 50
Pairs after: 45
Bias before: {'max': 0.785103632878066, 'mean': 0.7241910595003587, 'median': 0.7416843620842215}
Bias after: {'max': 0.7715816909052163, 'mean': 0.7182450349795052, 'median': 0.7385211175858863}

## Splits

Split pair count: 45
Leakage checks: {'domain': {'domain_distribution_test': {'climate_adaptation': 4, 'local_media': 4}, 'domain_distribution_train': {'agriculture_food': 3, 'education_training': 4, 'healthcare_operations': 5, 'home_services': 3, 'hospitality': 4, 'logistics': 4, 'nonprofit_community': 3, 'public_services': 4, 'retail_service': 3, 'workplace_tools': 4}, 'failure_distribution_test': {'communication_only': 1, 'data_collection_only': 2, 'novelty_without_signal': 2, 'pure_evaluation': 2, 'technical_debug_only': 1}, 'failure_distribution_train': {'blame_or_deflection': 4, 'communication_only': 3, 'customer_service_recovery': 3, 'data_collection_only': 1, 'isolated_complaint': 4, 'local_fix_only': 2, 'moral_or_social_concern_only': 3, 'novelty_without_signal': 2, 'optimism_without_structure': 2, 'policy_enforcement': 4, 'pure_evaluation': 2, 'pure_exploitation': 2, 'resource_constraint_acceptance': 3, 'technical_debug_only': 2}, 'family': 'domain', 'generator_distribution_test': {'mock_rule_based_v1': 4, 'optional_llm_prompt_b': 4}, 'generator_distribution_train': {'mock_rule_based_v1': 10, 'optional_llm_prompt_a': 16, 'optional_llm_prompt_b': 11}, 'label_balance_test': {'OR_ABSENT': 8, 'OR_PRESENT': 8}, 'label_balance_train': {'OR_ABSENT': 37, 'OR_PRESENT': 37}, 'leakage_checks': {'heldout_in_train': [], 'pair_id_overlap': []}, 'n_test': 8, 'n_train': 37, 'template_distribution_test': {'absent_admin_response': 4, 'absent_local_fix': 4, 'present_workaround_to_generalization': 8}, 'template_distribution_train': {'absent_admin_response': 18, 'absent_local_fix': 19, 'present_signal_to_structure': 20, 'present_workaround_to_generalization': 17}}, 'generator': {'domain_distribution_test': {'agriculture_food': 3, 'climate_adaptation': 4, 'education_training': 4, 'hospitality': 4}, 'domain_distribution_train': {'healthcare_operations': 5, 'home_services': 3, 'local_media': 4, 'logistics': 4, 'nonprofit_community': 3, 'public_services': 4, 'retail_service': 3, 'workplace_tools': 4}, 'failure_distribution_test': {'blame_or_deflection': 1, 'communication_only': 1, 'customer_service_recovery': 1, 'data_collection_only': 1, 'isolated_complaint': 1, 'local_fix_only': 1, 'moral_or_social_concern_only': 1, 'novelty_without_signal': 1, 'optimism_without_structure': 1, 'policy_enforcement': 2, 'pure_evaluation': 2, 'resource_constraint_acceptance': 1, 'technical_debug_only': 1}, 'failure_distribution_train': {'blame_or_deflection': 3, 'communication_only': 3, 'customer_service_recovery': 2, 'data_collection_only': 2, 'isolated_complaint': 3, 'local_fix_only': 1, 'moral_or_social_concern_only': 2, 'novelty_without_signal': 3, 'optimism_without_structure': 1, 'policy_enforcement': 2, 'pure_evaluation': 2, 'pure_exploitation': 2, 'resource_constraint_acceptance': 2, 'technical_debug_only': 2}, 'family': 'generator', 'generator_distribution_test': {'optional_llm_prompt_b': 15}, 'generator_distribution_train': {'mock_rule_based_v1': 14, 'optional_llm_prompt_a': 16}, 'label_balance_test': {'OR_ABSENT': 15, 'OR_PRESENT': 15}, 'label_balance_train': {'OR_ABSENT': 30, 'OR_PRESENT': 30}, 'leakage_checks': {'heldout_in_train': [], 'pair_id_overlap': []}, 'n_test': 15, 'n_train': 30, 'template_distribution_test': {'absent_admin_response': 8, 'absent_local_fix': 7, 'present_signal_to_structure': 7, 'present_workaround_to_generalization': 8}, 'template_distribution_train': {'absent_admin_response': 14, 'absent_local_fix': 16, 'present_signal_to_structure': 13, 'present_workaround_to_generalization': 17}}, 'random_train_dev_test': {'label_balance_dev': {'OR_ABSENT': 6, 'OR_PRESENT': 6}, 'label_balance_test': {'OR_ABSENT': 8, 'OR_PRESENT': 8}, 'label_balance_train': {'OR_ABSENT': 31, 'OR_PRESENT': 31}, 'leakage_checks': {'pair_id_overlap': []}, 'n_dev': 6, 'n_test': 8, 'n_train': 31}, 'template': {'domain_distribution_test': {'climate_adaptation': 4, 'education_training': 4, 'healthcare_operations': 5, 'home_services': 3, 'hospitality': 4, 'local_media': 4, 'logistics': 4, 'nonprofit_community': 3, 'workplace_tools': 4}, 'domain_distribution_train': {'agriculture_food': 3, 'public_services': 4, 'retail_service': 3}, 'failure_distribution_test': {'blame_or_deflection': 2, 'communication_only': 4, 'customer_service_recovery': 2, 'data_collection_only': 3, 'isolated_complaint': 4, 'local_fix_only': 1, 'moral_or_social_concern_only': 3, 'novelty_without_signal': 4, 'optimism_without_structure': 1, 'policy_enforcement': 2, 'pure_evaluation': 4, 'pure_exploitation': 1, 'resource_constraint_acceptance': 1, 'technical_debug_only': 3}, 'failure_distribution_train': {'blame_or_deflection': 2, 'customer_service_recovery': 1, 'local_fix_only': 1, 'optimism_without_structure': 1, 'policy_enforcement': 2, 'pure_exploitation': 1, 'resource_constraint_acceptance': 2}, 'family': 'template', 'generator_distribution_test': {'mock_rule_based_v1': 11, 'optional_llm_prompt_a': 12, 'optional_llm_prompt_b': 12}, 'generator_distribution_train': {'mock_rule_based_v1': 3, 'optional_llm_prompt_a': 4, 'optional_llm_prompt_b': 3}, 'label_balance_test': {'OR_ABSENT': 35, 'OR_PRESENT': 35}, 'label_balance_train': {'OR_ABSENT': 10, 'OR_PRESENT': 10}, 'leakage_checks': {'heldout_in_train': [], 'pair_id_overlap': []}, 'n_test': 35, 'n_train': 10, 'template_distribution_test': {'absent_admin_response': 22, 'absent_local_fix': 13, 'present_signal_to_structure': 10, 'present_workaround_to_generalization': 25}, 'template_distribution_train': {'absent_local_fix': 10, 'present_signal_to_structure': 10}}}

## Ablation Ladder Support

- V0 naive: Direct generation without strong controls
- V1 rule-controlled: Forbidden words plus length and Jaccard rules
- V2 factorized: Factors sampled before text generation
- V3 audited++: Shared validation plus multi-level audit reports
- V4 adversarial: Anti-shortcut and concept-boundary subsets
- V5 CAD-filtered/repaired: High-bias pairs dropped or queued for minimal repair

## Intended Downstream MI Use

The pair metadata, diagnostic scores, and split assignments are intended for activation extraction, direction stability checks, SAE feature triage, and later steering selectivity tests.

## Limitations

No human construct-validity labels are included by default. LLM or mechanical self-audits are only prescreening evidence. This dataset is not intended for human opportunity evaluation, entrepreneurship advice, investment decisions, or operational recommendations.

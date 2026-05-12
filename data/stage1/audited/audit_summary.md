# Stage 1 Audit Summary

Pairs: 50
Passed: 50
Failed: 0
Pass rate: 1.0

## Contingency Tables

### Domain x Failure Mode

```json
{
  "agriculture_food": {
    "blame_or_deflection": 1,
    "optimism_without_structure": 1,
    "policy_enforcement": 1,
    "pure_exploitation": 1
  },
  "climate_adaptation": {
    "data_collection_only": 1,
    "novelty_without_signal": 1,
    "pure_evaluation": 1,
    "technical_debug_only": 1
  },
  "education_training": {
    "customer_service_recovery": 1,
    "local_fix_only": 1,
    "policy_enforcement": 1,
    "resource_constraint_acceptance": 1
  },
  "healthcare_operations": {
    "data_collection_only": 1,
    "isolated_complaint": 1,
    "moral_or_social_concern_only": 1,
    "novelty_without_signal": 1,
    "technical_debug_only": 1
  },
  "home_services": {
    "blame_or_deflection": 1,
    "customer_service_recovery": 1,
    "optimism_without_structure": 1,
    "pure_exploitation": 1
  },
  "hospitality": {
    "communication_only": 1,
    "isolated_complaint": 1,
    "moral_or_social_concern_only": 1,
    "pure_evaluation": 1
  },
  "local_media": {
    "communication_only": 1,
    "data_collection_only": 1,
    "novelty_without_signal": 1,
    "pure_evaluation": 1
  },
  "logistics": {
    "communication_only": 1,
    "isolated_complaint": 1,
    "moral_or_social_concern_only": 1,
    "technical_debug_only": 1
  },
  "nonprofit_community": {
    "blame_or_deflection": 1,
    "local_fix_only": 1,
    "policy_enforcement": 1,
    "pure_exploitation": 1
  },
  "public_services": {
    "blame_or_deflection": 1,
    "local_fix_only": 1,
    "policy_enforcement": 1,
    "resource_constraint_acceptance": 1
  },
  "retail_service": {
    "customer_service_recovery": 1,
    "local_fix_only": 1,
    "optimism_without_structure": 1,
    "pure_exploitation": 1,
    "resource_constraint_acceptance": 1
  },
  "workplace_tools": {
    "communication_only": 1,
    "isolated_complaint": 1,
    "novelty_without_signal": 1,
    "pure_evaluation": 1
  }
}
```

### Template x Label

```json
{
  "absent_admin_response": {
    "OR_ABSENT": 24
  },
  "absent_local_fix": {
    "OR_ABSENT": 26
  },
  "present_signal_to_structure": {
    "OR_PRESENT": 25
  },
  "present_workaround_to_generalization": {
    "OR_PRESENT": 25
  }
}
```

## Top Token Imbalance

- the: present=241, absent=412, imbalance=0.045157
- that: present=143, absent=50, imbalance=0.022662
- structure: present=90, absent=11, imbalance=0.019469
- from: present=0, absent=57, imbalance=0.014496
- is: present=0, absent=56, imbalance=0.014242
- resources: present=56, absent=0, imbalance=0.013855
- response: present=0, absent=54, imbalance=0.013733
- immediate: present=0, absent=54, imbalance=0.013733
- mechanism: present=0, absent=53, imbalance=0.013479
- value: present=0, absent=53, imbalance=0.013479
- case: present=50, absent=99, imbalance=0.012808
- similar: present=65, absent=13, imbalance=0.012775
- keeps: present=0, absent=50, imbalance=0.012716
- inside: present=0, absent=50, imbalance=0.012716
- a: present=190, absent=135, imbalance=0.012673
- execution: present=50, absent=0, imbalance=0.01237
- constraints: present=50, absent=0, imbalance=0.01237
- evaluation: present=50, absent=0, imbalance=0.01237
- stops: present=50, absent=0, imbalance=0.01237
- could: present=50, absent=0, imbalance=0.01237

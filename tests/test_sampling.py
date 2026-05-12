from mechinterp.stage1.sampling import sample_factors

from .conftest import stage1_config


def test_sampling_deterministic_and_complete():
    config = stage1_config()
    left = sample_factors(config, 5, seed=20260512)
    right = sample_factors(config, 5, seed=20260512)
    assert left == right
    required = {"domain", "actor_type", "setting", "activity", "signal", "value_mechanism", "failure_mode", "present_template_id", "absent_template_id", "generator_id", "prompt_id", "subset"}
    assert required.issubset(left[0])

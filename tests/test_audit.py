from mechinterp.stage1.audit import audit_pairs

from .conftest import sample_pairs, stage1_config


def test_audit_outputs_metrics():
    results = audit_pairs(sample_pairs(4), stage1_config())
    assert results
    result = results[0]
    assert "token_count" in result.present_metrics
    assert "jaccard" in result.pair_metrics
    assert isinstance(result.errors, list)
    assert "domain_x_failure_mode" in result.batch_metrics

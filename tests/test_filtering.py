from mechinterp.stage1.audit import audit_pairs
from mechinterp.stage1.filtering import run_filter
from mechinterp.stage1.io import read_pairs_jsonl, write_jsonl, write_pairs_jsonl

from .conftest import CONFIG_PATH, sample_pairs, stage1_config


def test_filtering_removes_top_bias(tmp_path):
    config = stage1_config()
    pairs = sample_pairs(6)
    for pair in pairs:
        pair.present.domain = "retail_service"
        pair.absent.domain = "retail_service"
        pair.absent.failure_mode = "local_fix_only"
        pair.present.template_id = "present_signal_to_structure"
        pair.absent.template_id = "absent_local_fix"
        pair.present.generator_id = "mock_rule_based_v1"
        pair.absent.generator_id = "mock_rule_based_v1"
    input_path = tmp_path / "pairs.jsonl"
    audit_path = tmp_path / "audit.jsonl"
    bias_path = tmp_path / "bias.jsonl"
    output_path = tmp_path / "filtered" / "pairs_filtered.jsonl"
    write_pairs_jsonl(pairs, input_path)
    write_jsonl(audit_pairs(pairs, config), audit_path)
    bias_rows = [{"pair_id": pair.pair_id, "combined_bias_score": 1.0 if index == 0 else 0.1, "lexical_bias_score": 0.1, "style_bias_score": 0.1} for index, pair in enumerate(pairs)]
    write_jsonl(bias_rows, bias_path)
    report = run_filter(CONFIG_PATH, input_path, audit_path, bias_path, output_path, method="drop", drop_top_fraction=1 / 6)
    filtered = read_pairs_jsonl(output_path)
    assert report["bias_removed"] == 1
    assert pairs[0].pair_id not in {pair.pair_id for pair in filtered}

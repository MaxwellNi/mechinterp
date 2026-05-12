from mechinterp.stage1.diagnostics import evaluate_models, run_diagnostics
from mechinterp.stage1.io import read_jsonl, write_pairs_jsonl

from .conftest import CONFIG_PATH, sample_pairs, stage1_config


def test_diagnostics_smoke(tmp_path):
    pairs = sample_pairs(12)
    output_dir = tmp_path / "diagnostics"
    input_path = tmp_path / "pairs.jsonl"
    write_pairs_jsonl(pairs, input_path)
    summary = run_diagnostics(CONFIG_PATH, input_path, output_dir=output_dir)
    assert summary["n_pairs"] == 12
    assert (output_dir / "diagnostic_summary.json").exists()
    assert (output_dir / "pair_bias_scores.jsonl").exists()
    assert read_jsonl(output_dir / "pair_bias_scores.jsonl")


def test_bias_scores_range():
    summary = evaluate_models(sample_pairs(12), stage1_config())
    scores = summary["pair_bias_scores"]
    assert scores
    for row in scores:
        assert 0.0 <= row["lexical_bias_score"] <= 1.0
        assert 0.0 <= row["style_bias_score"] <= 1.0
        assert 0.0 <= row["combined_bias_score"] <= 1.0

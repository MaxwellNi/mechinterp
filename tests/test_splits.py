from mechinterp.stage1.io import read_json, read_pairs_jsonl, write_pairs_jsonl
from mechinterp.stage1.splits import run_splits

from .conftest import CONFIG_PATH, sample_pairs


def test_splits_pair_integrity(tmp_path):
    input_path = tmp_path / "pairs.jsonl"
    output_dir = tmp_path / "splits"
    write_pairs_jsonl(sample_pairs(30), input_path)
    run_splits(CONFIG_PATH, input_path, output_dir)
    train_ids = {pair.pair_id for pair in read_pairs_jsonl(output_dir / "random_train.jsonl")}
    dev_ids = {pair.pair_id for pair in read_pairs_jsonl(output_dir / "random_dev.jsonl")}
    test_ids = {pair.pair_id for pair in read_pairs_jsonl(output_dir / "random_test.jsonl")}
    assert not (train_ids & dev_ids)
    assert not (train_ids & test_ids)
    assert not (dev_ids & test_ids)


def test_heldout_no_leakage(tmp_path):
    input_path = tmp_path / "pairs.jsonl"
    output_dir = tmp_path / "splits"
    write_pairs_jsonl(sample_pairs(30), input_path)
    summary = run_splits(CONFIG_PATH, input_path, output_dir)
    assert summary["splits"]["domain"]["leakage_checks"]["heldout_in_train"] == []
    assert summary["splits"]["template"]["leakage_checks"]["heldout_in_train"] == []
    assert summary["splits"]["generator"]["leakage_checks"]["heldout_in_train"] == []
    saved = read_json(output_dir / "split_summary.json")
    assert saved["pair_integrity"] is True

from mechinterp.stage1.validation import validate_pair

from .conftest import sample_pairs, stage1_config


def test_validation_forbidden_words():
    config = stage1_config()
    pair = sample_pairs(1)[0]
    pair.present.text = pair.present.text + " This is an opportunity."
    result = validate_pair(pair, config)
    assert not result.passed
    assert any("forbidden lexicon" in error for error in result.errors)


def test_validation_jaccard_bounds():
    config = stage1_config()
    pair = sample_pairs(1)[0]
    pair.absent.text = " ".join(f"separateword{i}" for i in range(75)) + "."
    result = validate_pair(pair, config)
    assert not result.passed
    assert any("jaccard" in error for error in result.errors)


def test_validation_pair_factor_match():
    config = stage1_config()
    pair = sample_pairs(1)[0]
    pair.absent.domain = "different_domain"
    result = validate_pair(pair, config)
    assert not result.passed
    assert any("pair factor mismatch" in error for error in result.errors)

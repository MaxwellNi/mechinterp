from mechinterp.stage1.schemas import to_dict

from .conftest import sample_pairs


def test_mock_generation_deterministic():
    left = [to_dict(pair) for pair in sample_pairs(4)]
    right = [to_dict(pair) for pair in sample_pairs(4)]
    assert left == right

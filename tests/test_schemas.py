from mechinterp.stage1.schemas import pair_from_dict, to_dict

from .conftest import sample_pairs


def test_pair_schema_roundtrip():
    pair = sample_pairs(1)[0]
    restored = pair_from_dict(to_dict(pair))
    assert restored.pair_id == pair.pair_id
    assert restored.present.label == "OR_PRESENT"
    assert restored.absent.label == "OR_ABSENT"
    assert restored.subset == pair.subset

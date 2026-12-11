from app.services.token_metrics import normalize_usage

def test_normalizes_usage():
    assert normalize_usage({"input_tokens": 100, "output_tokens": 25, "total_tokens": 125}) == {
        "input_tokens": 100, "output_tokens": 25, "total_tokens": 125
    }

def test_missing_usage_is_not_estimated():
    assert normalize_usage(None) is None

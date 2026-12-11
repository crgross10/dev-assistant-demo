from types import SimpleNamespace

from app.services.token_metrics import aggregate_message_usage, normalize_usage


def test_normalize_usage():
    assert normalize_usage({"input_tokens": 10, "output_tokens": 5}) == {
        "input_tokens": 10,
        "output_tokens": 5,
        "total_tokens": 15,
    }


def test_normalize_usage_keeps_call_counts():
    assert normalize_usage({
        "input_tokens": 10,
        "output_tokens": 5,
        "total_tokens": 15,
        "model_calls": 2,
        "usage_reported_calls": 2,
    })["model_calls"] == 2


def test_aggregate_message_usage_sums_all_model_responses():
    messages = [
        SimpleNamespace(usage_metadata={"input_tokens": 100, "output_tokens": 20, "total_tokens": 120}),
        SimpleNamespace(usage_metadata=None, response_metadata={}),
        SimpleNamespace(usage_metadata={"input_tokens": 50, "output_tokens": 10, "total_tokens": 60}),
    ]
    assert aggregate_message_usage(messages) == {
        "input_tokens": 150,
        "output_tokens": 30,
        "total_tokens": 180,
        "usage_reported_calls": 2,
    }


def test_aggregate_message_usage_returns_none_when_provider_has_no_metrics():
    assert aggregate_message_usage([SimpleNamespace(usage_metadata=None, response_metadata={})]) is None

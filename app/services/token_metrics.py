from typing import Any


def _message_usage(message: Any) -> dict[str, Any]:
    usage = getattr(message, "usage_metadata", None)
    if usage:
        return dict(usage)
    metadata = getattr(message, "response_metadata", None) or {}
    usage = metadata.get("usage_metadata") or metadata.get("token_usage")
    return dict(usage) if usage else {}


def aggregate_message_usage(messages: list[Any]) -> dict[str, int] | None:
    """Soma o uso reportado em cada resposta do modelo durante uma execução."""
    totals = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    reported_calls = 0

    for message in messages:
        usage = _message_usage(message)
        if not usage:
            continue

        input_tokens = usage.get("input_tokens", usage.get("prompt_tokens"))
        output_tokens = usage.get("output_tokens", usage.get("completion_tokens"))
        total_tokens = usage.get("total_tokens")

        if input_tokens is None and output_tokens is None and total_tokens is None:
            continue

        reported_calls += 1
        if input_tokens is not None:
            totals["input_tokens"] += int(input_tokens)
        if output_tokens is not None:
            totals["output_tokens"] += int(output_tokens)
        if total_tokens is not None:
            totals["total_tokens"] += int(total_tokens)
        elif input_tokens is not None and output_tokens is not None:
            totals["total_tokens"] += int(input_tokens) + int(output_tokens)

    if not reported_calls:
        return None

    totals["usage_reported_calls"] = reported_calls
    return totals


def normalize_usage(usage: dict[str, Any] | None) -> dict[str, int] | None:
    """Normaliza métricas reportadas pelo provedor; não inventa estimativas."""
    if not usage:
        return None

    result: dict[str, int] = {}
    for key in (
        "input_tokens",
        "output_tokens",
        "total_tokens",
        "model_calls",
        "usage_reported_calls",
    ):
        if usage.get(key) is not None:
            result[key] = int(usage[key])

    if "total_tokens" not in result:
        if "input_tokens" in result and "output_tokens" in result:
            result["total_tokens"] = result["input_tokens"] + result["output_tokens"]

    return result or None

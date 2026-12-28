from types import SimpleNamespace

from evaluation.metrics import (
    measure,
    record_groq_start,
    record_groq_response
)


def test_groq_metrics():

    response = SimpleNamespace(
        usage=SimpleNamespace(
            prompt_tokens=100,
            completion_tokens=50
        )
    )

    with measure() as tracker:

        record_groq_start()

        record_groq_response(response)

    result = tracker.summary()

    assert result["llm_calls"] == 1
    assert result["input_tokens"] == 100
    assert result["output_tokens"] == 50
    assert result["total_tokens"] == 150
    assert result["usage_complete"] is True


def test_no_llm_call():

    with measure() as tracker:

        pass

    result = tracker.summary()

    assert result["llm_calls"] == 0
    assert result["total_tokens"] == 0


def test_missing_token_usage():

    with measure() as tracker:

        record_groq_start()

        record_groq_response(
            SimpleNamespace(usage=None)
        )

    assert tracker.summary()["usage_complete"] is False
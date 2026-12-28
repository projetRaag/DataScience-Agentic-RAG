import json

from evaluation.benchmark_agentic import (
    make_row,
    save_results
)


def test_make_row():

    case = {

        "id": "T01",

        "category": "document",

        "question": "Question de test",

        "expected": "Réponse attendue"
    }

    result = {

        "answer": "Réponse générée [S1]",

        "status": "verified",

        "selected_agents": ["document"],

        "sources": [
            {"id": "S1"}
        ]
    }

    metrics = {

        "duration_seconds": 5.0,

        "llm_calls": 2,

        "total_tokens": 100,

        "usage_complete": True
    }

    row = make_row(
        case,
        "document",
        result,
        metrics,
        None
    )

    assert row["id"] == "T01"

    assert row["status"] == "verified"

    assert row["allowed_agents"] == [
        "document"
    ]

    assert row["metrics"]["total_tokens"] == 100

    assert row["evaluation"] is None


def test_error_preserved():

    case = {

        "id": "T01",

        "category": "document",

        "question": "Question"
    }

    row = make_row(

        case,

        "full",

        {},

        {},

        "APIConnectionError"
    )

    assert row["status"] == "error"

    assert row["error"] == (
        "APIConnectionError"
    )


def test_save_results(tmp_path):

    output = tmp_path / "results.json"

    rows = [
        {"id": "T01", "answer": "test"}
    ]

    save_results(
        rows,
        output
    )

    loaded = json.loads(
        output.read_text(
            encoding="utf-8"
        )
    )

    assert loaded == rows
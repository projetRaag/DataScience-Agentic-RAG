
from workflow.advanced_graph import (
    build_advanced_graph,
    run_advanced
)


def fake_retrieve(
    question,
    allowed_agents,
    forced_agent=None
):

    return {
        "selected_agents": ["document"],

        "observations": [
            {
                "agent": "document",

                "evidence": [
                    {
                        "tool": "search_documents",

                        "data": {
                            "status": "ok",

                            "results": [
                                {
                                    "source": "fermin.pdf",
                                    "page": 7,
                                    "content": (
                                        "Supervised learning "
                                        "uses labeled data."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        ],

        "trace": [],

        "errors": []
    }


def fake_synthesis(question, sources, feedback):

    return "Apprentissage supervisé sur données étiquetées [S1]."


def fake_rewrite(question, history):

    return question


def test_reflection_approved():

    def reviewer(question, answer, sources, allowed):

        return {
            "approved": True,
            "feedback": "Réponse correcte",
            "retry_agent": "none",
            "retry_query": ""
        }

    graph = build_advanced_graph(
        retrieve_fn=fake_retrieve,
        synth_fn=fake_synthesis,
        review_fn=reviewer,
        rewrite_fn=fake_rewrite
    )

    result = run_advanced(
        "Qu'est-ce que l'apprentissage supervisé ?",
        graph=graph
    )

    assert result["status"] == "verified"

    assert result["retry_count"] == 0


def test_reflection_retry():

    calls = {"count": 0}

    def reviewer(question, answer, sources, allowed):

        calls["count"] += 1

        if calls["count"] == 1:

            return {
                "approved": False,
                "feedback": "Information insuffisante",
                "retry_agent": "document",
                "retry_query": "Définition supervised learning"
            }

        return {
            "approved": True,
            "feedback": "Réponse vérifiée",
            "retry_agent": "none",
            "retry_query": ""
        }

    graph = build_advanced_graph(
        retrieve_fn=fake_retrieve,
        synth_fn=fake_synthesis,
        review_fn=reviewer,
        rewrite_fn=fake_rewrite
    )

    result = run_advanced(
        "Explique le Machine Learning.",
        graph=graph
    )

    assert result["retry_count"] == 1

    assert len(result["observations"]) == 2

    assert result["status"] == "verified"


def test_retry_limit():

    def reviewer(question, answer, sources, allowed):

        return {
            "approved": False,
            "feedback": "Réponse insuffisante",
            "retry_agent": "document",
            "retry_query": "Nouvelle recherche"
        }

    graph = build_advanced_graph(
        retrieve_fn=fake_retrieve,
        synth_fn=fake_synthesis,
        review_fn=reviewer,
        rewrite_fn=fake_rewrite
    )

    result = run_advanced(
        "Question complexe",
        max_retries=2,
        graph=graph
    )

    assert result["retry_count"] == 2

    assert result["status"] == "unverified"

    assert len(result["observations"]) == 3


def test_invalid_citation():

    def wrong_synthesis(question, sources, feedback):

        return "Réponse non justifiée [S99]."

    def reviewer(question, answer, sources, allowed):

        return {
            "approved": True,
            "feedback": "Validé par le LLM",
            "retry_agent": "none",
            "retry_query": ""
        }

    graph = build_advanced_graph(
        retrieve_fn=fake_retrieve,
        synth_fn=wrong_synthesis,
        review_fn=reviewer,
        rewrite_fn=fake_rewrite
    )

    result = run_advanced(
        "Explique le Machine Learning.",
        graph=graph
    )

    assert result["status"] == "unverified"

    assert "[S99]" not in result["answer"]

from workflow.citations import (
    collect_sources,
    validate_citations
)


def test_collect_document_sources():

    observations = [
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
                                "content": "Test supervised learning"
                            }
                        ]
                    }
                }
            ]
        }
    ]

    sources = collect_sources(observations)

    assert len(sources) == 1

    assert sources[0]["id"] == "S1"

    assert sources[0]["page"] == 7


def test_valid_citations():

    sources = [{"id": "S1"}]

    valid, message = validate_citations(
        "Réponse documentaire [S1].",
        sources
    )

    assert valid is True


def test_unknown_citations():

    sources = [{"id": "S1"}]

    valid, message = validate_citations(
        "Réponse avec référence inventée [S99].",
        sources
    )

    assert valid is False


def test_missing_citations():

    valid, message = validate_citations(
        "Réponse sans référence.",
        [{"id": "S1"}]
    )

    assert valid is False
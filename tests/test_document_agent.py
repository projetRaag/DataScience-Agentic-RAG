from tools import document_tool


def test_document_tool(monkeypatch):

    monkeypatch.setattr(
        document_tool,
        "get_document_index",
        lambda: ([], None)
    )

    monkeypatch.setattr(
        document_tool,
        "retrieve_chunks",
        lambda *args, **kwargs: [
            {
                "text": "Supervised learning uses labeled data.",
                "source": "test.pdf",
                "page": 4,
                "url": "https://example.com/test.pdf",
                "score": 0.85
            }
        ]
    )

    result = document_tool.search_documents.invoke({
        "query": "Qu'est-ce que le Machine Learning ?"
    })

    assert result["status"] == "ok"
    assert len(result["results"]) == 1
    assert result["results"][0]["page"] == 4


def test_document_tool_empty(monkeypatch):

    monkeypatch.setattr(
        document_tool,
        "get_document_index",
        lambda: ([], None)
    )

    monkeypatch.setattr(
        document_tool,
        "retrieve_chunks",
        lambda *args, **kwargs: []
    )

    result = document_tool.search_documents.invoke({
        "query": "Question inconnue"
    })

    assert result["status"] == "empty"
    assert result["results"] == []
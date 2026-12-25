
import requests

from tools import web_tool


class FakeResponse:

    def raise_for_status(self):

        pass

    def json(self):

        return {
            "results": [
                {
                    "title": "Test documentation",
                    "content": "Documentation example",
                    "url": "https://example.com/docs",
                    "score": 0.95
                }
            ]
        }


def test_web_search(monkeypatch):

    monkeypatch.setattr(
        web_tool,
        "TAVILY_API_KEY",
        "fake-test-key"
    )

    monkeypatch.setattr(
        web_tool.requests,
        "post",
        lambda *args, **kwargs: FakeResponse()
    )

    result = web_tool.search_web.invoke({
        "query": "Machine Learning"
    })

    assert result["status"] == "ok"

    assert len(result["results"]) == 1

    assert result["results"][0]["url"] == (
        "https://example.com/docs"
    )


def test_missing_api_key(monkeypatch):

    monkeypatch.setattr(
        web_tool,
        "TAVILY_API_KEY",
        None
    )

    result = web_tool.search_web.invoke({
        "query": "Machine Learning"
    })

    assert result["status"] == "error"


def test_web_timeout(monkeypatch):

    monkeypatch.setattr(
        web_tool,
        "TAVILY_API_KEY",
        "fake-test-key"
    )

    def simulate_timeout(*args, **kwargs):

        raise requests.Timeout("Timeout")

    monkeypatch.setattr(
        web_tool.requests,
        "post",
        simulate_timeout
    )

    result = web_tool.search_web.invoke({
        "query": "Machine Learning"
    })

    assert result["status"] == "error"

    assert result["results"] == []

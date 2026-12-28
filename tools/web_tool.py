
import requests

from langchain.tools import tool

from config_agentic import (
    TAVILY_API_KEY,
    WEB_MAX_RESULTS
)


@tool
def search_web(query: str) -> dict:
    """
    Recherche des informations actualisées sur
    Internet concernant la Data Science,
    le Machine Learning et les technologies IA.
    Retourne les contenus et URL des sources.
    """

    if not TAVILY_API_KEY:

        return {
            "status": "error",
            "message": "TAVILY_API_KEY non configuree",
            "results": []
        }

    if not query.strip():

        return {
            "status": "empty",
            "results": []
        }

    try:

        response = requests.post(
            "https://api.tavily.com/search",

            headers={
                "Authorization": f"Bearer {TAVILY_API_KEY}",
                "Content-Type": "application/json"
            },

            json={
                "query": query,
                "search_depth": "basic",
                "max_results": WEB_MAX_RESULTS,
                "include_answer": False
            },

            timeout=30
        )

        response.raise_for_status()

        data = response.json()

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Service Web indisponible",
            "results": []
        }

    except ValueError:

        return {
            "status": "error",
            "message": "Reponse Web invalide",
            "results": []
        }

    results = []

    for item in data.get("results", []):

        results.append({
            "title": item.get("title", ""),
            "content": item.get("content", ""),
            "url": item.get("url", ""),
            "score": item.get("score", 0)
        })

    return {
        "status": "ok" if results else "empty",
        "query": query,
        "results": results
    }

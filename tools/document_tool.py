
from functools import lru_cache

from langchain.tools import tool

from config import TOP_K, MIN_SCORE
from src.pipeline import initialize
from src.retriever import retrieve_chunks


@lru_cache(maxsize=1)
def get_document_index():

    pages, chunks, index = initialize()

    return chunks, index


@tool
def search_documents(query: str) -> dict:
    """
    Recherche des informations théoriques sur le
    Machine Learning dans le corpus documentaire local.
    Retourne les passages, scores, pages et sources.
    """

    chunks, index = get_document_index()

    hits = retrieve_chunks(
        query,
        index,
        chunks,
        k=TOP_K
    )

    results = []

    for hit in hits:

        if hit["score"] >= MIN_SCORE:

            results.append({
                "content": hit["text"],
                "source": hit["source"],
                "page": hit["page"],
                "url": hit["url"],
                "score": float(hit["score"])
            })

    return {
        "status": "ok" if results else "empty",
        "query": query,
        "results": results
    }

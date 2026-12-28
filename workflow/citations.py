
import re


EXPECTED_TOOLS = {
    "document": "search_documents",
    "sql": "query_database",
    "web": "search_web"
}


def collect_sources(observations):

    sources = []

    for observation in observations:

        agent = observation.get("agent")

        for evidence in observation.get("evidence", []):

            if evidence.get("tool") != EXPECTED_TOOLS.get(agent):
                continue

            data = evidence.get("data")

            if not isinstance(data, dict):
                continue

            status = data.get("status")

            if agent == "sql" and status in {"ok", "empty"}:

                if not data.get("sql"):
                    continue

                sources.append({
                    "agent": "sql",
                    "source": "datascience.db",
                    "query": data["sql"],
                    "results": data.get("results", []),
                    "truncated": data.get("truncated", False)
                })

            elif status == "ok":

                for item in data.get("results", []):

                    if not isinstance(item, dict):
                        continue

                    if agent == "document":

                        if not all(
                            key in item
                            for key in ["source", "page", "content"]
                        ):
                            continue

                        sources.append({
                            "agent": "document",
                            "source": item["source"],
                            "page": item["page"],
                            "url": item.get("url"),
                            "content": item["content"]
                        })

                    elif agent == "web":

                        url = item.get("url", "")

                        if not url.startswith(
                            ("https://", "http://")
                        ):
                            continue

                        sources.append({
                            "agent": "web",
                            "title": item.get("title", ""),
                            "url": url,
                            "content": item.get("content", "")
                        })

    for i, source in enumerate(sources, 1):

        source["id"] = f"S{i}"

    return sources


def validate_citations(answer, sources):

    citations = re.findall(
        r"\[(S\d+)\]",
        answer
    )

    valid_ids = {
        source["id"]
        for source in sources
    }

    if not citations:

        return False, "Aucune citation présente."

    unknown = set(citations) - valid_ids

    if unknown:

        return False, (
            "Citations inconnues : "
            + ", ".join(sorted(unknown))
        )

    return True, ""

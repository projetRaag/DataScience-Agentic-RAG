
import json

from pathlib import Path

from config import LLM
from src.pipeline import initialize, ask
from src.embeddings import generate_embeddings

from evaluation.metrics import measure


BASE_DIR = Path(__file__).resolve().parent


def main():

    questions = json.loads(
        (BASE_DIR / "questions.json").read_text(
            encoding="utf-8"
        )
    )

    pages, chunks, index = initialize()

    # Chargement préalable hors mesure
    generate_embeddings(["warm-up"])

    results = []

    for item in questions:

        print("\n" + "=" * 60)

        print(item["id"], item["question"])

        response = ""

        sources = []

        error = None

        with measure() as tracker:

            try:

                result = ask(
                    item["question"],
                    index,
                    chunks
                )

                response = result["answer"]

                sources = result.get("sources", [])

            except Exception as exc:

                error = type(exc).__name__

        metrics = tracker.summary()

        row = {
            "id": item["id"],

            "category": item["category"],

            "question": item["question"],

            "expected": item["expected"],

            "reference": item["reference"],

            "answer": response,

            "sources": [
                {
                    "source": s.get("source"),
                    "page": s.get("page"),
                    "url": s.get("url")
                }
                for s in sources
            ],

            "error": error,

            "model": LLM,

            "metrics": metrics,

            "evaluation": None
        }

        results.append(row)

        print("Réponse :", response)

        print("Erreur :", error)

        print("Métriques :", metrics)

    output = (
        BASE_DIR
        / "results"
        / "classic_results.json"
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output.write_text(
        json.dumps(
            results,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("\nRésultats :", output)

    print("Nombre de tests :", len(results))


if __name__ == "__main__":

    main()

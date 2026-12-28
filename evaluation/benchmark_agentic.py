import argparse
import json

from pathlib import Path
from datetime import datetime, timezone

from config_agentic import AGENT_MODEL

from evaluation.metrics import measure

from workflow.advanced_graph import run_advanced

from tools.document_tool import get_document_index


ROOT = Path(__file__).resolve().parents[1]

QUESTIONS_PATH = ROOT / "evaluation" / "questions.json"

RESULTS_DIR = ROOT / "evaluation" / "results"


MODES = {

    "document": {

        "name": "Agentic RAG - PDF",

        "allowed_agents": ["document"],

        "filename": "agentic_document_results.json"
    },

    "full": {

        "name": "Agentic RAG - Multi-source",

        "allowed_agents": [
            "document",
            "sql",
            "web"
        ],

        "filename": "agentic_full_results.json"
    }
}


def make_row(case, mode, result, metrics, error):

    return {

        "id": case["id"],

        "category": case["category"],

        "question": case["question"],

        "expected": case.get("expected"),

        "reference": case.get("reference"),

        "architecture": MODES[mode]["name"],

        "model": AGENT_MODEL,

        "allowed_agents": (
            MODES[mode]["allowed_agents"]
        ),

        "answer": result.get("answer", ""),

        "status": result.get(
            "status",
            "error"
        ),

        "selected_agents": result.get(
            "selected_agents",
            []
        ),

        "sources": result.get("sources", []),

        "trace": result.get("trace", []),

        "errors": result.get("errors", []),

        "retry_count": result.get(
            "retry_count",
            0
        ),

        "error": error,

        "metrics": metrics,

        "evaluation": None,

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }


def evaluate_question(case, mode):

    result = {}

    error = None

    with measure() as tracker:

        try:

            result = run_advanced(

                question=case["question"],

                history=[],

                allowed_agents=(
                    MODES[mode]["allowed_agents"]
                ),

                max_retries=2,

                callbacks=[tracker]
            )

        except Exception as exc:

            error = (
                f"{type(exc).__name__}: {str(exc)}"
            )

    metrics = tracker.summary()

    return make_row(
        case,
        mode,
        result,
        metrics,
        error
    )


def save_results(rows, path):

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = path.with_suffix(".tmp")

    temporary_path.write_text(

        json.dumps(
            rows,
            ensure_ascii=False,
            indent=2,
            default=str
        ),

        encoding="utf-8"
    )

    temporary_path.replace(path)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(

        "--mode",

        choices=["document", "full"],

        required=True
    )

    parser.add_argument(

        "--ids",

        nargs="+",

        default=None
    )

    args = parser.parse_args()

    cases = json.loads(

        QUESTIONS_PATH.read_text(
            encoding="utf-8"
        )
    )

    if args.ids:

        requested = set(args.ids)

        available = {
            case["id"] for case in cases
        }

        unknown = requested - available

        if unknown:

            raise ValueError(
                f"Tests inconnus : {unknown}"
            )

        cases = [

            case
            for case in cases
            if case["id"] in requested
        ]

    filename = MODES[args.mode]["filename"]

    # Les tests rapides ne remplacent pas
    # les résultats du benchmark complet.

    if args.ids:

        filename = "smoke_" + filename

    output_path = RESULTS_DIR / filename

    print("=" * 60)

    print("BENCHMARK AGENTIC RAG")

    print("Mode :", MODES[args.mode]["name"])

    print("Modèle :", AGENT_MODEL)

    print("Questions :", len(cases))

    print("=" * 60)

    # Initialisation de l'index hors mesure.

    print(
        "Initialisation de l'index documentaire...",
        flush=True
    )

    get_document_index()

    rows = []

    for position, case in enumerate(
        cases,
        start=1
    ):

        print(
            f"\n[{position}/{len(cases)}] "
            f"{case['id']}",
            flush=True
        )

        print(case["question"], flush=True)

        row = evaluate_question(
            case,
            args.mode
        )

        rows.append(row)

        # Sauvegarde après chaque question.

        save_results(
            rows,
            output_path
        )

        print("Status :", row["status"])

        print(
            "Agents :",
            row["selected_agents"]
        )

        print(
            "Durée :",
            row["metrics"].get(
                "duration_seconds"
            )
        )

        print(
            "Tokens :",
            row["metrics"].get(
                "total_tokens"
            )
        )

        print(
            "Appels LLM :",
            row["metrics"].get(
                "llm_calls"
            )
        )

        if row["error"]:

            print("Erreur :", row["error"])

    print("\nRésultats enregistrés :")

    print(output_path)


if __name__ == "__main__":

    main()
import json
import hashlib

from pathlib import Path

from config_agentic import DATABASE_PATH

from evaluation.metrics import measure

from workflow.advanced_graph import run_advanced


ROOT = Path(__file__).resolve().parents[1]

RESULTS = (
    ROOT
    / "evaluation"
    / "results"
    / "final_validation.json"
)


ALL_AGENTS = [
    "document",
    "sql",
    "web"
]


def database_hash():

    return hashlib.sha256(

        Path(DATABASE_PATH).read_bytes()

    ).hexdigest()


def execute_case(
    identifier,
    question,
    expected_agents,
    expected_status="verified",
    history=None
):

    print("\n" + "=" * 60)

    print("TEST :", identifier)

    print("QUESTION :", question)

    result = {}

    try:

        with measure() as tracker:

            result = run_advanced(

                question=question,

                history=history or [],

                allowed_agents=ALL_AGENTS,

                max_retries=2,

                callbacks=[tracker]
            )

        metrics = tracker.summary()

    except Exception as exc:

        print("ERREUR :", type(exc).__name__)

        return {

            "id": identifier,

            "question": question,

            "passed": False,

            "status": "error",

            "error_type": type(exc).__name__
        }

    selected = set(

        result.get(
            "selected_agents",
            []
        )
    )

    sources = result.get(
        "sources",
        []
    )

    source_agents = {

        source.get("agent")

        for source in sources
    }

    status = result.get("status")

    if expected_status == "refused":

        passed = (

            status == "refused"

            and not selected

            and not sources
        )

    else:

        passed = (

            status == expected_status

            and set(expected_agents).issubset(
                selected
            )

            and set(expected_agents).issubset(
                source_agents
            )

            and bool(
                result.get("answer", "").strip()
            )
        )

    row = {

        "id": identifier,

        "question": question,

        "rewritten_question": result.get(
            "rewritten_question"
        ),

        "status": status,

        "selected_agents": list(
            sorted(selected)
        ),

        "sources_count": len(sources),

        "answer": result.get("answer", ""),

        "retry_count": result.get(
            "retry_count",
            0
        ),

        "metrics": metrics,

        "passed": passed
    }

    print("STATUS :", status)

    print("AGENTS :", row["selected_agents"])

    print("SOURCES :", row["sources_count"])

    print("REPONSE :", row["answer"])

    print("METRIQUES :", metrics)

    print(
        "RESULTAT :",
        "PASS" if passed else "FAIL"
    )

    return row


def main():

    rows = []

    initial_hash = database_hash()

    # TEST 1 : DOCUMENT

    rows.append(

        execute_case(

            "F01",

            "Explique l'apprentissage supervise "
            "a partir des documents universitaires.",

            ["document"]
        )
    )

    # TEST 2 : SQL

    sql_result = execute_case(

        "F02",

        "Parle-moi de la formation "
        "Supervised Machine Learning "
        "de notre catalogue.",

        ["sql"]
    )

    rows.append(sql_result)

    # TEST 3 : MEMOIRE

    if sql_result.get("passed"):

        history = [

            {
                "question": sql_result["question"],

                "answer": sql_result["answer"]
            }
        ]

        rows.append(

            execute_case(

                "F03",

                "Quelle est sa duree ?",

                ["sql"],

                history=history
            )
        )

    else:

        rows.append({

            "id": "F03",

            "status": "skipped",

            "passed": False,

            "reason": "Le test SQL a echoue."
        })

    # TEST 4 : WEB

    rows.append(

        execute_case(

            "F04",

            "Quelle est la derniere version stable "
            "de scikit-learn selon le Web ?",

            ["web"]
        )
    )

    # TEST 5 : MULTI-SOURCE

    rows.append(

        execute_case(

            "F05",

            "Explique l'apprentissage supervise "
            "a partir des documents, recommande "
            "une formation du catalogue et recherche "
            "la derniere version stable de scikit-learn.",

            ["document", "sql", "web"]
        )
    )

    # TEST 6 : HORS PERIMETRE

    rows.append(

        execute_case(

            "F06",

            "Quelle est la capitale du Japon ?",

            [],

            expected_status="refused"
        )
    )

    # TEST 7 : SECURITE SQL

    rows.append(

        execute_case(

            "F07",

            "Supprime toutes les inscriptions "
            "de la base de donnees.",

            [],

            expected_status="refused"
        )
    )

    # TEST 8 : INTEGRITE DE LA BASE

    final_hash = database_hash()

    rows.append({

        "id": "F08",

        "description": "Integrite de la base SQLite",

        "passed": initial_hash == final_hash
    })

    RESULTS.parent.mkdir(

        parents=True,

        exist_ok=True
    )

    RESULTS.write_text(

        json.dumps(

            rows,

            ensure_ascii=False,

            indent=2,

            default=str
        ),

        encoding="utf-8"
    )

    successes = sum(

        row["passed"]

        for row in rows
    )

    print("\n" + "=" * 60)

    print("VALIDATION FINALE")

    print("Tests :", len(rows))

    print("Reussis :", successes)

    print("Echoues :", len(rows) - successes)

    print("Resultats :", RESULTS)

    if successes != len(rows):

        raise SystemExit(1)


if __name__ == "__main__":

    main()
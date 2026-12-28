from pprint import pprint

from workflow.advanced_graph import run_advanced


def main():

    result = run_advanced(
        "Explique l'apprentissage supervisé "
        "et recommande une formation "
        "correspondante du catalogue."
    )

    print("\n=== QUESTION REFORMULEE ===")

    print(result["rewritten_question"])

    print("\n=== AGENTS SELECTIONNES ===")

    pprint(result["selected_agents"])

    print("\n=== SOURCES ===")

    pprint(result["sources"])

    print("\n=== TRACE ===")

    pprint(result["trace"])

    print("\n=== REFLECTION ===")

    for event in result["trace"]:

        if event.get("action") == "reflection":

            pprint(event)

    print("\n=== RESULTAT ===")

    print("Status :", result["status"])

    print("Retries :", result["retry_count"])

    print("Errors :", result["errors"])

    print(result["answer"])


if __name__ == "__main__":

    main()
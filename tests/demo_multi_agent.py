
from pprint import pprint

from workflow.graph import run_agentic


def main():

    questions = [
        "Qu'est-ce que l'apprentissage supervisé ?",

        "Combien de formations sont disponibles par niveau ?",

        "Quelle est la dernière version stable de scikit-learn ?",

        "Explique l'apprentissage supervisé "
        "et recommande une formation correspondante "
        "de notre catalogue.",

        "Explique l'apprentissage supervisé, "
        "propose une formation du catalogue "
        "et indique la dernière version stable "
        "de scikit-learn."
    ]

    for i, question in enumerate(questions, 1):

        print("\n" + "=" * 70)

        print("TEST :", i)

        print("QUESTION :", question)

        result = run_agentic(question)

        print("\n=== AGENTS SELECTIONNES ===")

        pprint(result["selected_agents"])

        print("\n=== OBSERVATIONS ===")

        pprint(result["observations"])

        print("\n=== TRACE D'EXECUTION ===")

        pprint(result["trace"])

        print("\n=== ERREURS ===")

        pprint(result["errors"])

        print("\n=== REPONSE FINALE ===")

        print(result["answer"])


if __name__ == "__main__":

    main()

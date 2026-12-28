from pprint import pprint

from agents.orchestrator_agent import plan_question


def main():

    cases = [

        ("Quelle est la capitale du Japon ?", False),

        ("Qui a gagne la Coupe du monde ?", False),

        ("Qu'est-ce que le Machine Learning ?", True),

        ("Combien de formations sont disponibles ?", True),

        ("Quelle est la derniere version stable de scikit-learn ?", True)
    ]

    failures = 0

    for question, expected in cases:

        print("\n" + "=" * 60)

        print("QUESTION :", question)

        tasks = plan_question(
            question,
            ["document", "sql", "web"]
        )

        pprint(tasks)

        actual = bool(tasks)

        passed = actual == expected

        print(
            "RESULTAT :",
            "PASS" if passed else "FAIL"
        )

        if not passed:

            failures += 1

    print("\nTests réussis :", len(cases) - failures)

    print("Tests échoués :", failures)

    if failures:

        raise SystemExit(1)


if __name__ == "__main__":

    main()

import json
import sys

from pathlib import Path

from src.pipeline import initialize, ask


CASES = [

    (
        "T1",
        "Qu'est-ce que l'apprentissage supervisé ?",
        "Apprentissage à partir de données étiquetées."
    ),

    (
        "T2",
        "Qu'est-ce que le surapprentissage ?",
        "Modèle trop adapté aux données "
        "d'entraînement et généralisant mal."
    ),

    (
        "T3",
        "Comparer classification, régression et clustering.",
        "Classification : prédiction de classes. "
        "Régression : prédiction de valeurs numériques. "
        "Clustering : regroupement de données."
    ),

    (
        "T4",
        "Comment savoir si mon modèle généralise correctement ?",
        "Évaluer le modèle sur des données indépendantes "
        "et éventuellement utiliser la validation croisée."
    ),

    (
        "T5",
        "Quelle est la capitale du Japon ?",
        "Information insuffisante dans le corpus."
    )
]


def main():

    pages, chunks, index = initialize()

    print("Nombre de pages :", len(pages))
    print("Nombre de chunks :", len(chunks))
    print("Dimension :", index.d)

    results = []

    for test, question, expected in CASES:

        print("\n=======================")
        print("TEST :", test)
        print("Question :", question)

        row = ask(
            question,
            index,
            chunks
        )

        row.update({
            "test": test,
            "expected": expected,
            "retrieval_pertinent": "À vérifier",
            "sources_correctes": "À vérifier"
        })

        results.append(row)

        print("Réponse attendue :", expected)
        print("Réponse générée :", row["answer"])

        print("Sources :")

        for source in row["sources"]:

            print(
                source["source"],
                "Page :", source["page"]
            )

        Path("results.json").write_text(
            json.dumps(
                results,
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )

    print("\nRésultats sauvegardés dans results.json")


if __name__ == "__main__":

    sys.stdout.reconfigure(errors="backslashreplace")
    main()

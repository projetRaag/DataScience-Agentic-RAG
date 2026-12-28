from pathlib import Path

import pandas as pd

from evaluation.analyze_results import (
    load_results,
    build_dataframe,
    summarize,
    COMMON_IDS,
    MULTI_SOURCE_IDS
)


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "docs" / "results_summary.md"

EXPECTED_IDS = {
    f"T{i:02d}"
    for i in range(1, 13)
}


def validate_results(rows):

    problems = []

    for architecture in ["A", "B", "C"]:

        selected = [

            row

            for row in rows

            if row["architecture"] == architecture
        ]

        identifiers = [
            row["id"] for row in selected
        ]

        missing = EXPECTED_IDS - set(identifiers)

        unexpected = set(identifiers) - EXPECTED_IDS

        if missing:

            problems.append(
                f"{architecture}: tests manquants {missing}"
            )

        if unexpected:

            problems.append(
                f"{architecture}: tests inconnus {unexpected}"
            )

        if len(identifiers) != len(set(identifiers)):

            problems.append(
                f"{architecture}: identifiants dupliques"
            )

    models = {
        str(row.get("model"))
        for row in rows
    }

    if len(models) != 1 or "None" in models or "" in models:

        problems.append(
            "Les modeles LLM ne sont pas identiques "
            "ou ne sont pas renseignes."
        )

    return problems


def format_number(value):

    if pd.isna(value):

        return "N/D"

    return f"{float(value):.2f}"


def format_percent(value):

    if pd.isna(value):

        return "N/D"

    return f"{float(value) * 100:.2f} %"


def create_comparison(
    data,
    architectures,
    identifiers
):

    subset = data[

        data["architecture"].isin(architectures)

        & data["id"].isin(identifiers)
    ]

    summary = summarize(subset)

    lines = [

        "| Metrique | "
        + " | ".join(architectures)
        + " |",

        "|---|"
        + "---|" * len(architectures)
    ]

    metrics = [

        (
            "Questions",
            "questions",
            False
        ),

        (
            "Questions evaluees",
            "evaluated",
            False
        ),

        (
            "Exactitude",
            "accuracy",
            True
        ),

        (
            "Pertinence",
            "relevance",
            True
        ),

        (
            "Qualite des sources",
            "source_quality",
            True
        ),

        (
            "Taux d'hallucinations",
            "hallucination_rate",
            True
        ),

        (
            "Temps moyen (s)",
            "mean_duration",
            False
        ),

        (
            "Appels LLM moyens",
            "mean_llm_calls",
            False
        ),

        (
            "Tokens entree moyens",
            "mean_input_tokens",
            False
        ),

        (
            "Tokens sortie moyens",
            "mean_output_tokens",
            False
        ),

        (
            "Tokens totaux moyens",
            "mean_total_tokens",
            False
        ),

        (
            "Mesures de tokens completes",
            "token_measurements",
            False
        )
    ]

    for label, metric, percentage in metrics:

        values = []

        for architecture in architectures:

            if architecture not in summary.index:

                values.append("N/D")

                continue

            value = summary.loc[
                architecture,
                metric
            ]

            if percentage:

                values.append(
                    format_percent(value)
                )

            else:

                values.append(
                    format_number(value)
                )

        lines.append(

            "| "
            + label
            + " | "
            + " | ".join(values)
            + " |"
        )

    return "\n".join(lines)


def main():

    rows = load_results()

    problems = validate_results(rows)

    if problems:

        print("BENCHMARK NON VALIDE")

        for problem in problems:

            print("-", problem)

        raise SystemExit(1)

    data = build_dataframe()

    grade_columns = [

        "accuracy",

        "relevance",

        "source_quality",

        "hallucination"
    ]

    missing_grades = data[
        grade_columns
    ].isna().any(axis=1)

    if missing_grades.any():

        print(
            "Evaluation manuelle incomplete :"
        )

        print(
            data.loc[
                missing_grades,
                ["architecture", "id"]
            ]
        )

        raise SystemExit(1)

    lines = [

        "# Resultats experimentaux",

        "",

        "## Configurations",

        "- A : RAG classique documentaire.",

        "- B : Agentic RAG documentaire.",

        "- C : Agentic RAG multi-source.",

        "",

        f"Modele commun : {rows[0]['model']}",

        "",

        "## Comparaison A / B",

        "",

        create_comparison(
            data,
            ["A", "B"],
            COMMON_IDS
        ),

        "",

        "## Comparaison B / C",

        "",

        create_comparison(
            data,
            ["B", "C"],
            MULTI_SOURCE_IDS
        ),

        "",

        "## Erreurs d'execution"
    ]

    failed = data[
        data["status"] == "error"
    ]

    if failed.empty:

        lines.append(
            "Aucune erreur d'execution enregistree."
        )

    else:

        for _, row in failed.iterrows():

            lines.append(
                f"- {row['architecture']} : {row['id']}"
            )

    lines.extend([

        "",

        "## Limites",

        "- Les notes sont des evaluations manuelles.",

        "- Un statut verified ne garantit pas "
        "l'exactitude factuelle.",

        "- N/D signifie mesure indisponible.",

        "- Les temps incluent les appels "
        "aux services externes.",

        "- Les erreurs restent incluses dans "
        "les resultats experimentaux."
    ])

    OUTPUT.parent.mkdir(

        parents=True,

        exist_ok=True
    )

    OUTPUT.write_text(

        "\n".join(lines),

        encoding="utf-8"
    )

    print("RAPPORT GENERE")

    print(OUTPUT)


if __name__ == "__main__":

    main()
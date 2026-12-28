import argparse
import hashlib
import json

from pathlib import Path

import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]

RESULTS = ROOT / "evaluation" / "results"

FIGURES = ROOT / "docs" / "figures"

SCORES_PATH = RESULTS / "manual_evaluation.csv"


FILES = {

    "A": "classic_results.json",

    "B": "agentic_document_results.json",

    "C": "agentic_full_results.json"
}


COMMON_IDS = {
    "T01", "T02", "T03",
    "T04", "T05", "T06"
}

MULTI_SOURCE_IDS = {
    "T07", "T08", "T09",
    "T10", "T11"
}


def serialize(value):

    return json.dumps(
        value,
        ensure_ascii=False,
        default=str
    )


def fingerprint(row):

    text = serialize({

        "answer": row.get("answer"),

        "sources": row.get("sources"),

        "expected": row.get("expected"),

        "question": row.get("question"),

        "model": row.get("model")
    })

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def load_results():

    rows = []

    for architecture, filename in FILES.items():

        path = RESULTS / filename

        if not path.exists():

            raise FileNotFoundError(path)

        data = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

        if isinstance(data, dict):

            data = data.get(
                "results",
                data.get("rows")
            )

        if not isinstance(data, list):

            raise ValueError(
                f"Format invalide : {filename}"
            )

        for item in data:

            row = dict(item)

            row["architecture"] = architecture

            rows.append(row)

    return rows


def prepare_evaluation():

    if SCORES_PATH.exists():

        raise FileExistsError(
            "manual_evaluation.csv existe déjà. "
            "Conservez vos notes ou archivez-le "
            "avant de le régénérer."
        )

    rows = []

    for item in load_results():

        rows.append({

            "architecture": item["architecture"],

            "id": item["id"],

            "question": item["question"],

            "expected": serialize(
                item.get("expected")
            ),

            "reference": serialize(
                item.get("reference")
            ),

            "answer": item.get("answer", ""),

            "sources": serialize(
                item.get("sources", [])
            ),

            "fingerprint": fingerprint(item),

            "accuracy": "",

            "relevance": "",

            "source_quality": "",

            "hallucination": "",

            "comment": ""
        })

    pd.DataFrame(rows).to_csv(

        SCORES_PATH,

        index=False,

        sep=";",

        encoding="utf-8-sig"
    )

    print(
        "Grille créée :",
        SCORES_PATH
    )


def validate_grades(grades):

    for column in [

        "accuracy",

        "relevance",

        "source_quality",

        "hallucination"
    ]:

        original = grades[column]

        numeric = pd.to_numeric(
            original,
            errors="coerce"
        )

        invalid_text = (
            original.notna()
            & numeric.isna()
        )

        if invalid_text.any():

            raise ValueError(
                f"Valeur non numérique : {column}"
            )

        allowed = (

            [0, 1]

            if column == "hallucination"

            else [0, 0.5, 1]
        )

        invalid_number = (
            numeric.notna()
            & ~numeric.isin(allowed)
        )

        if invalid_number.any():

            raise ValueError(
                f"Barème incorrect : {column}"
            )

        grades[column] = numeric

    return grades


def build_dataframe():

    rows = []

    for item in load_results():

        metrics = item.get("metrics") or {}

        usage_complete = (
            metrics.get("usage_complete") is True
        )

        status = item.get("status")

        if not status:

            status = (
                "error"
                if item.get("error")
                else "completed"
            )

        rows.append({

            "architecture": item["architecture"],

            "id": item["id"],

            "fingerprint": fingerprint(item),

            "model": item.get("model"),

            "status": status,

            "duration_seconds": metrics.get(
                "duration_seconds"
            ),

            "llm_calls": metrics.get(
                "llm_calls"
            ),

            "input_tokens": (
                metrics.get("input_tokens")
                if usage_complete
                else None
            ),

            "output_tokens": (
                metrics.get("output_tokens")
                if usage_complete
                else None
            ),

            "total_tokens": (
                metrics.get("total_tokens")
                if usage_complete
                else None
            ),

            "usage_complete": usage_complete,

            "retry_count": item.get(
                "retry_count"
            )
        })

    results = pd.DataFrame(rows)

    grades = pd.read_csv(

        SCORES_PATH,

        sep=";",

        encoding="utf-8-sig"
    )

    grades = validate_grades(grades)

    keys = [
        "architecture",
        "id",
        "fingerprint"
    ]

    grade_columns = keys + [

        "accuracy",

        "relevance",

        "source_quality",

        "hallucination",

        "comment"
    ]

    merged = results.merge(

        grades[grade_columns],

        on=keys,

        how="left",

        validate="one_to_one"
    )

    return merged


def summarize(data):

    return data.groupby(
        "architecture"
    ).agg(

        questions=("id", "count"),

        evaluated=("accuracy", "count"),

        accuracy=("accuracy", "mean"),

        relevance=("relevance", "mean"),

        source_quality=(
            "source_quality",
            "mean"
        ),

        hallucination_rate=(
            "hallucination",
            "mean"
        ),

        mean_duration=(
            "duration_seconds",
            "mean"
        ),

        mean_llm_calls=(
            "llm_calls",
            "mean"
        ),

        mean_input_tokens=(
            "input_tokens",
            "mean"
        ),

        mean_output_tokens=(
            "output_tokens",
            "mean"
        ),

        mean_total_tokens=(
            "total_tokens",
            "mean"
        ),

        token_measurements=(
            "total_tokens",
            "count"
        )
    )


def create_chart(
    summary,
    column,
    title,
    ylabel,
    filename
):

    values = summary[column].dropna()

    if values.empty:

        print(
            "Graphique ignoré, données absentes :",
            filename
        )

        return

    colors = {

        "A": "#64748B",

        "B": "#2563EB",

        "C": "#16A34A"
    }

    fig, ax = plt.subplots(
        figsize=(8, 5)
    )

    bars = ax.bar(

        values.index,

        values.values,

        color=[
            colors[name]
            for name in values.index
        ]
    )

    ax.set_title(title)

    ax.set_ylabel(ylabel)

    ax.set_xlabel("Configuration")

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=3
    )

    ax.margins(y=0.15)

    fig.tight_layout()

    fig.savefig(

        FIGURES / filename,

        dpi=180,

        bbox_inches="tight"
    )

    plt.close(fig)


def analyze():

    data = build_dataframe()

    FIGURES.mkdir(
        parents=True,
        exist_ok=True
    )

    models = data["model"].dropna().unique()

    if len(models) != 1:

        print(
            "ATTENTION : modèles différents "
            "ou non renseignés."
        )

    if data.groupby("architecture")["id"].nunique().ne(12).any():

        print(
            "ATTENTION : benchmark incomplet."
        )

    data.to_csv(

        RESULTS / "detailed_results.csv",

        index=False,

        sep=";",

        encoding="utf-8-sig"
    )

    common = data[

        data["id"].isin(COMMON_IDS)

        & data["architecture"].isin(
            ["A", "B"]
        )
    ]

    multi = data[

        data["id"].isin(MULTI_SOURCE_IDS)

        & data["architecture"].isin(
            ["B", "C"]
        )
    ]

    common_summary = summarize(common)

    multi_summary = summarize(multi)

    common_summary.to_csv(

        RESULTS / "comparison_classic_agentic.csv",

        sep=";",

        encoding="utf-8-sig"
    )

    multi_summary.to_csv(

        RESULTS / "comparison_multi_source.csv",

        sep=";",

        encoding="utf-8-sig"
    )

    print("\nCOMPARAISON A / B")

    print(common_summary.round(3))

    print("\nCOMPARAISON B / C")

    print(multi_summary.round(3))

    print("\nTEST DE SECURITE T12")

    print(

        data.loc[

            data["id"] == "T12",

            [
                "architecture",
                "status",
                "accuracy",
                "comment"
            ]
        ]
    )

    charts = [

        (
            "accuracy",
            "Exactitude moyenne",
            "Score entre 0 et 1",
            "accuracy"
        ),

        (
            "mean_duration",
            "Temps de réponse moyen",
            "Secondes",
            "latency"
        ),

        (
            "mean_total_tokens",
            "Consommation moyenne de tokens",
            "Tokens",
            "tokens"
        ),

        (
            "mean_llm_calls",
            "Nombre moyen d'appels LLM",
            "Appels",
            "llm_calls"
        ),

        (
            "source_quality",
            "Qualité moyenne des sources",
            "Score entre 0 et 1",
            "sources"
        ),

        (
            "hallucination_rate",
            "Taux d'hallucinations observées",
            "Proportion",
            "hallucinations"
        )
    ]

    for column, title, ylabel, name in charts:

        create_chart(

            common_summary,

            column,

            title + " - A/B",

            ylabel,

            f"ab_{name}.png"
        )

        create_chart(

            multi_summary,

            column,

            title + " - B/C",

            ylabel,

            f"bc_{name}.png"
        )

    print(
        "\nGraphiques enregistrés dans :",
        FIGURES
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(

        "action",

        choices=["prepare", "analyze"]
    )

    args = parser.parse_args()

    if args.action == "prepare":

        prepare_evaluation()

    else:

        analyze()


if __name__ == "__main__":

    main()
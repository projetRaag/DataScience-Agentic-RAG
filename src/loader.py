import json
import warnings
import pymupdf

from config import DATA
from src.preprocessing import clean_text


def load_documents():

    pages = []

    sources = json.loads(
        (DATA / "sources.json").read_text(
            encoding="utf-8"
        )
    )

    for item in sources:

        path = DATA / item["file"]

        if not path.exists():
            raise FileNotFoundError(
                f"{path.name} absent"
            )

        with pymupdf.open(path) as pdf:
            if any(n < 1 or n > len(pdf) for n in item["pages"]):
                warnings.warn(
                    f"{path.name} ignoré ({len(pdf)} pages, sélection "
                    f"{item['pages']}). Corpus partiel. Vérifiez sources.json "
                    "ou relancez python download_corpus.py.",
                    stacklevel=2,
                )
                continue

            for number in item["pages"]:

                raw = pdf[number - 1].get_text(
                    sort=True
                )

                pages.append({
                    "source": item["file"],
                    "page": number,
                    "url": item["url"],
                    "raw": raw,
                    "text": clean_text(raw)
                })

    if not pages:
        raise ValueError("Aucune page disponible pour l'indexation.")
    return pages

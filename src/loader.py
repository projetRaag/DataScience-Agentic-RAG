import json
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

    return pages
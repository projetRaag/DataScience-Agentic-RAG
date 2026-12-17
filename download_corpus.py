import json
import requests
import pymupdf

from config import DATA


def download_corpus():

    sources = json.loads(
        (DATA / "sources.json").read_text(
            encoding="utf-8"
        )
    )

    for item in sources:

        target = DATA / item["file"]

        if not target.exists():

            response = requests.get(
                item["url"],
                timeout=90,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            response.raise_for_status()

            with pymupdf.open(
                stream=response.content,
                filetype="pdf"
            ) as pdf:

                if len(pdf) < max(item["pages"]):
                    raise ValueError(
                        "PDF incomplet : " + item["file"]
                    )

            target.write_bytes(response.content)

        print(
            item["file"],
            "—",
            len(item["pages"]),
            "pages sélectionnées"
        )


if __name__ == "__main__":
    download_corpus()
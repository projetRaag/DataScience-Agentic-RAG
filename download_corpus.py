import json
import requests
import pymupdf
import time

from config import DATA


def _download_pdf(url, file_name):
    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            response = requests.get(
                url,
                timeout=90,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            response.raise_for_status()
            return response.content
        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout
        ) as exc:
            if attempt == max_attempts - 1:
                raise RuntimeError(
                    f"Échec du téléchargement de {file_name} "
                    f"après {max_attempts} tentatives : {url}"
                ) from exc

            time.sleep(2 ** attempt)


def download_corpus():

    sources = json.loads(
        (DATA / "sources.json").read_text(
            encoding="utf-8"
        )
    )

    for item in sources:

        target = DATA / item["file"]

        required = max(item["pages"])
        needs_download = not target.exists()
        if not needs_download:
            with pymupdf.open(target) as pdf:
                needs_download = len(pdf) < required

        if needs_download:
            content = _download_pdf(
                item["url"],
                item["file"]
            )

            with pymupdf.open(
                stream=content,
                filetype="pdf"
            ) as pdf:

                if len(pdf) < required:
                    raise ValueError(
                        "PDF incomplet : " + item["file"]
                    )

            target.write_bytes(content)

        print(
            item["file"],
            "—",
            len(item["pages"]),
            "pages sélectionnées"
        )


if __name__ == "__main__":
    download_corpus()

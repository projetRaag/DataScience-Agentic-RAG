import json
import faiss

from config import STORE


def build_index(vectors, chunks):

    if not chunks:
        raise ValueError("Aucun chunk indexable")

    index = faiss.IndexFlatIP(
        vectors.shape[1]
    )

    index.add(vectors)

    STORE.mkdir(exist_ok=True)

    faiss.write_index(
        index,
        str(STORE / "index.faiss")
    )

    (STORE / "chunks.json").write_text(
        json.dumps(
            chunks,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    return index
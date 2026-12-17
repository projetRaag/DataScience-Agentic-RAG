import sys
import importlib
from types import SimpleNamespace

import faiss
import numpy as np


def test_retrieve_chunks(monkeypatch):

    fake_embeddings = SimpleNamespace(
        generate_embeddings=lambda texts: np.array(
            [[1.0, 0.0]],
            dtype="float32"
        )
    )

    monkeypatch.setitem(
        sys.modules,
        "src.embeddings",
        fake_embeddings
    )

    monkeypatch.delitem(
        sys.modules,
        "src.retriever",
        raising=False
    )

    try:

        retriever = importlib.import_module(
            "src.retriever"
        )

        index = faiss.IndexFlatIP(2)

        index.add(
            np.array(
                [[1, 0], [0, 1]],
                dtype="float32"
            )
        )

        chunks = [
            {"text": "Machine Learning"},
            {"text": "Tourisme"}
        ]

        hits = retriever.retrieve_chunks(
            "Machine Learning",
            index,
            chunks,
            k=1
        )

        assert len(hits) == 1

        assert hits[0]["text"] == "Machine Learning"

    finally:

        sys.modules.pop(
            "src.retriever",
            None
        )
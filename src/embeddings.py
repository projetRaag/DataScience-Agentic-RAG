from functools import lru_cache

from sentence_transformers import (
    SentenceTransformer
)

from config import MODEL


@lru_cache(maxsize=1)
def get_model():

    return SentenceTransformer(MODEL)


def generate_embeddings(texts):

    model = get_model()

    vectors = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return vectors.astype("float32")
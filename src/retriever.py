from src.embeddings import generate_embeddings
from config import TOP_K


def retrieve_chunks(
    question,
    index,
    chunks,
    k=TOP_K
):

    question_vector = generate_embeddings(
        [question]
    )

    scores, ids = index.search(
        question_vector,
        min(k, index.ntotal)
    )

    results = []

    for chunk_id, score in zip(
        ids[0],
        scores[0]
    ):

        if chunk_id >= 0:

            chunk = chunks[chunk_id]

            results.append(
                dict(
                    chunk,
                    score=float(score)
                )
            )

    return results
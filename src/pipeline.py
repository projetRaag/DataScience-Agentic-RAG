from src.loader import load_documents
from src.chunking import create_chunks
from src.embeddings import generate_embeddings
from src.vector_store import build_index
from src.retriever import retrieve_chunks
from src.generator import generate_answer


def initialize():

    # Loading et preprocessing
    pages = load_documents()

    # Chunking
    chunks = create_chunks(pages)

    # Embeddings
    vectors = generate_embeddings(
        [c["text"] for c in chunks]
    )

    # Indexation
    index = build_index(vectors, chunks)

    return pages, chunks, index


def ask(question, index, chunks):

    # Retrieval
    hits = retrieve_chunks(
        question,
        index,
        chunks
    )

    # Génération
    answer, sources = generate_answer(
        question,
        hits
    )

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "hits": hits
    }
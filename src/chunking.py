from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from config import CHUNK_SIZE, CHUNK_OVERLAP


def create_chunks(pages):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = []

    for page in pages:

        texts = splitter.split_text(page["text"])

        for i, text in enumerate(texts):

            chunks.append({
                "text": text,
                "source": page["source"],
                "page": page["page"],
                "url": page["url"],
                "id": (
                    f"{page['source']}:"
                    f"{page['page']}:{i + 1}"
                )
            })

    return chunks
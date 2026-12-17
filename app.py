
import streamlit as st

from src.pipeline import initialize, ask
from config import MODEL, LLM, TOP_K


st.set_page_config(
    page_title="DataScience Assistant",
    page_icon="📚",
    layout="wide"
)


@st.cache_resource
def setup():

    return initialize()


st.title("📚 DataScience Assistant")

st.caption(
    "Assistant documentaire — Machine Learning"
)


# Initialisation du pipeline

try:

    pages, chunks, index = setup()

except Exception as exc:

    st.error(str(exc))
    st.stop()


# Historique des conversations

if "history" not in st.session_state:

    st.session_state.history = []


# Barre latérale

with st.sidebar:

    st.header("Corpus documentaire")

    documents = sorted({
        p["source"] for p in pages
    })

    st.write(documents)

    st.metric("Pages", len(pages))
    st.metric("Chunks", len(chunks))
    st.metric("Vecteurs", index.ntotal)
    st.metric("Dimension", index.d)

    st.header("Configuration")

    st.write("Embedding :", MODEL)
    st.write("LLM :", LLM)
    st.write("Top-k :", TOP_K)

    diagnostic = st.checkbox(
        "Mode diagnostic",
        value=True
    )

    if st.button("Nouvelle conversation"):

        st.session_state.history = []


# Diagnostic du corpus

if diagnostic:

    with st.expander(
        "Diagnostic du corpus et de l'index"
    ):

        st.subheader("Documents chargés")

        st.write(documents)

        pages_vides = [
            f"{p['source']} p.{p['page']}"
            for p in pages
            if not p["text"]
        ]

        st.write("Pages sans texte :", pages_vides)

        example = next(
            (p for p in pages if p["text"]),
            None
        )

        if example:

            st.subheader("Texte avant nettoyage")
            st.write(example["raw"])

            st.subheader("Texte après nettoyage")
            st.write(example["text"])

        st.subheader("Exemples de chunks")

        st.json(chunks[:2])

        st.subheader("Index vectoriel")

        st.write({
            "vecteurs": index.ntotal,
            "dimension": index.d
        })


# Saisie de la question

question = st.chat_input(
    "Posez votre question..."
)


# Exécution du RAG

if question and question.strip():

    try:

        with st.spinner(
            "Recherche documentaire en cours..."
        ):

            result = ask(
                question,
                index,
                chunks
            )

            st.session_state.history.append(
                result
            )

    except Exception as exc:

        st.error(
            f"Exécution impossible : {exc}"
        )


# Affichage de l'historique

for item in st.session_state.history:

    with st.chat_message("user"):

        st.write(item["question"])

    with st.chat_message("assistant"):

        st.write(item["answer"])

        if item["sources"]:

            st.markdown("### Sources")

            for source in item["sources"]:

                st.markdown(
                    f"[{source['numero']}] "
                    f"[{source['source']} — "
                    f"page {source['page']}]"
                    f"({source['url']}#page={source['page']})"
                )

        if diagnostic:

            with st.expander(
                "Top-k chunks récupérés"
            ):

                for hit in item["hits"]:

                    st.write(
                        f"Document : {hit['source']}"
                    )

                    st.write(
                        f"Page : {hit['page']}"
                    )

                    st.write(
                        f"Score : {hit['score']:.3f}"
                    )

                    st.write(hit["text"])

                    st.divider()

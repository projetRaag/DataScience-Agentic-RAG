import streamlit as st


st.set_page_config(
    page_title="DataScience Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 DataScience Assistant")

st.caption(
    "Assistant documentaire — Machine Learning"
)

with st.sidebar:

    st.header("Configuration")

    st.write("Top-k : 5")

    diagnostic = st.checkbox(
        "Mode diagnostic",
        value=True
    )

question = st.chat_input(
    "Posez une question sur le Machine Learning"
)

if question:

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        st.write(
            "Le pipeline RAG sera connecté "
            "pendant l'intégration."
        )
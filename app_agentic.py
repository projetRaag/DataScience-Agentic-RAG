import streamlit as st

from config_agentic import AGENT_MODEL

from evaluation.metrics import measure

from workflow.advanced_graph import run_advanced

from ui.chat_state import verified_history


st.set_page_config(

    page_title="DataScience Assistant",

    page_icon="🤖",

    layout="wide"
)


AGENT_LABELS = {

    "document": "Document Agent",

    "sql": "SQL Agent",

    "web": "Web Agent"
}


STATUS_LABELS = {

    "verified": "Réponse vérifiée",

    "refused": "Demande refusée",

    "unverified": "Réponse non vérifiée",

    "error": "Erreur pendant la recherche"
}


# ==============================================
# INITIALISATION DE LA SESSION
# ==============================================

if "agentic_messages" not in st.session_state:

    st.session_state.agentic_messages = []


# ==============================================
# BARRE LATERALE
# ==============================================

with st.sidebar:

    st.title("Configuration")

    st.caption("Architecture 2 — Multi-Agent")

    st.write("**Modèle LLM**")

    st.code(AGENT_MODEL)

    st.divider()

    st.subheader("Sources autorisées")

    use_document = st.checkbox(

        "Documents PDF",

        value=True
    )

    use_sql = st.checkbox(

        "Base SQLite",

        value=True
    )

    use_web = st.checkbox(

        "Recherche Web",

        value=True
    )

    allowed_agents = []

    if use_document:

        allowed_agents.append("document")

    if use_sql:

        allowed_agents.append("sql")

    if use_web:

        allowed_agents.append("web")

    st.divider()

    use_memory = st.checkbox(

        "Mémoire conversationnelle",

        value=True
    )

    max_history = st.slider(

        "Nombre de conversations mémorisées",

        min_value=1,

        max_value=10,

        value=5,

        disabled=not use_memory
    )

    max_retries = st.slider(

        "Nombre maximal de corrections",

        min_value=0,

        max_value=2,

        value=2
    )

    show_trace = st.checkbox(

        "Afficher les traces d'exécution",

        value=True
    )

    if st.button(

        "Nouvelle conversation",

        width="stretch"
    ):

        st.session_state.agentic_messages = []

        st.rerun()

    st.divider()

    st.caption(
        "Projet réalisé par :"
    )

    st.write("Manar Lhouel")

    st.write("Oumayma Bayar")


# ==============================================
# FONCTIONS D'AFFICHAGE
# ==============================================

def safe_url(url):

    return (

        isinstance(url, str)

        and url.startswith(
            ("https://", "http://")
        )
    )


def render_sources(sources):

    if not sources:

        st.info(
            "Aucune source disponible."
        )

        return

    grouped = {

        "document": [],

        "sql": [],

        "web": []
    }

    for source in sources:

        agent = source.get("agent")

        if agent in grouped:

            grouped[agent].append(source)

    document_tab, sql_tab, web_tab = st.tabs([

        f"Documents ({len(grouped['document'])})",

        f"SQL ({len(grouped['sql'])})",

        f"Web ({len(grouped['web'])})"
    ])

    with document_tab:

        for source in grouped["document"]:

            identifier = source.get(
                "id",
                "?"
            )

            st.markdown(

                f"**[{identifier}] "
                f"{source.get('source', 'PDF')} "
                f"— page {source.get('page', '?')}**"
            )

            with st.expander(
                f"Afficher le passage {identifier}"
            ):

                st.write(
                    source.get("content", "")
                )

                url = source.get("url")

                if safe_url(url):

                    st.markdown(
                        f"[Ouvrir la source {identifier}]"
                        f"({url})"
                    )

        if not grouped["document"]:

            st.caption(
                "Aucune source documentaire."
            )

    with sql_tab:

        for source in grouped["sql"]:

            identifier = source.get(
                "id",
                "?"
            )

            st.markdown(

                f"**[{identifier}] "
                f"{source.get('source', 'SQLite')}**"
            )

            st.code(

                source.get("query", ""),

                language="sql"
            )

            rows = source.get("results", [])

            if isinstance(rows, list) and rows:

                st.dataframe(

                    rows,

                    width="stretch"
                )

            else:

                st.caption(
                    "Aucune ligne retournée."
                )

            if source.get("truncated"):

                st.warning(
                    "Résultats SQL tronqués."
                )

        if not grouped["sql"]:

            st.caption(
                "Aucune source SQL."
            )

    with web_tab:

        for source in grouped["web"]:

            identifier = source.get(
                "id",
                "?"
            )

            st.markdown(

                f"**[{identifier}] "
                f"{source.get('title', 'Résultat Web')}**"
            )

            st.write(
                source.get("content", "")
            )

            url = source.get("url")

            if safe_url(url):

                st.markdown(
                    f"[Consulter la source {identifier}]"
                    f"({url})"
                )

        if not grouped["web"]:

            st.caption(
                "Aucune source Web."
            )


def render_trace(trace):

    if not trace:

        st.caption(
            "Aucune trace disponible."
        )

        return

    for index, event in enumerate(
        trace,
        start=1
    ):

        action = event.get(
            "action",
            "unknown"
        )

        if action == "rewrite":

            st.write(
                f"{index}. Reformulation"
            )

            st.write(
                event.get("rewritten", "")
            )

        elif action == "planning":

            st.write(
                f"{index}. Planification"
            )

            for task in event.get(
                "tasks",
                []
            ):

                agent = task.get("agent")

                st.markdown(

                    f"- **{AGENT_LABELS.get(agent, agent)}**"
                    f" : {task.get('question', '')}"
                )

        elif action == "agent_execution":

            agent = event.get("agent")

            label = AGENT_LABELS.get(
                agent,
                agent
            )

            duration = event.get(
                "duration_seconds",
                "N/D"
            )

            event_status = event.get(
                "status",
                "unknown"
            )

            text = (

                f"{index}. {label} — "

                f"{duration} s — "

                f"{event_status}"
            )

            if event_status == "ok":

                st.success(text)

            elif event_status == "empty":

                st.info(text)

            else:

                st.warning(text)

        elif action == "reflection":

            approved = event.get("approved")

            st.write(
                f"{index}. Reflection Agent"
            )

            if approved is True:

                st.success(
                    "Réponse approuvée."
                )

            else:

                st.warning(
                    "Correction demandée."
                )

            st.write(

                "Tentative :",

                event.get("retry", 0)
            )

            st.write(

                "Citations valides :",

                event.get("citations_valid")
            )

            st.write(
                event.get("feedback", "")
            )

        elif action in {

            "planning_error",

            "synthesis_error"
        }:

            st.error(

                f"{index}. Erreur : {action}. "

                "Consulter le terminal "
                "pour le diagnostic."
            )

        else:

            st.caption(
                f"{index}. {action}"
            )


def render_metrics(metrics, result):

    duration = metrics.get(
        "duration_seconds"
    )

    calls = metrics.get(
        "llm_calls"
    )

    tokens = metrics.get(
        "total_tokens"
    )

    usage_complete = (

        metrics.get("usage_complete") is True
    )

    columns = st.columns(4)

    columns[0].metric(

        "Temps de réponse",

        f"{duration:.2f} s"
        if isinstance(duration, (int, float))
        else "N/D"
    )

    columns[1].metric(

        "Appels LLM observés",

        calls if calls is not None else "N/D"
    )

    columns[2].metric(

        "Tokens",

        tokens

        if usage_complete and tokens is not None

        else "N/D"
    )

    columns[3].metric(

        "Corrections",

        result.get("retry_count", 0)
    )

    if not usage_complete:

        st.caption(

            "Les données de consommation LLM "
            "sont incomplètes."
        )


def render_assistant(message):

    result = message.get(
        "result",
        {}
    )

    metrics = message.get(
        "metrics",
        {}
    )

    st.markdown(

        result.get("answer")

        or "Aucune réponse disponible."
    )

    status = result.get(
        "status",
        "error"
    )

    label = STATUS_LABELS.get(
        status,
        status
    )

    if status == "verified":

        st.success(label)

    elif status in {
        "refused",
        "unverified"
    }:

        st.warning(label)

    else:

        st.error(label)

    selected_agents = result.get(
        "selected_agents",
        []
    )

    if selected_agents:

        labels = [

            AGENT_LABELS.get(agent, agent)

            for agent in selected_agents
        ]

        st.caption(
            "Agents utilisés : "
            + " → ".join(labels)
        )

    if result.get("errors"):

        st.warning(

            "Une ou plusieurs étapes du "
            "workflow ont rencontré une erreur. "
            "Consultez le terminal."
        )

        for error in result["errors"]:

            st.code(error)

    render_metrics(
        metrics,
        result
    )

    sources = result.get(
        "sources",
        []
    )

    with st.expander(
        f"Sources et citations ({len(sources)})"
    ):

        render_sources(sources)

    if show_trace:

        with st.expander(
            "Traces et Reflection"
        ):

            render_trace(

                result.get(
                    "trace",
                    []
                )
            )


# ==============================================
# PAGE PRINCIPALE
# ==============================================

st.title("DataScience Assistant")

st.caption(

    "Assistant intelligent spécialisé "
    "en Machine Learning et Data Science."
)

if not allowed_agents:

    st.warning(
        "Activez au moins une source de recherche."
    )


st.divider()


# ==============================================
# HISTORIQUE DE CONVERSATION
# ==============================================

for message in st.session_state.agentic_messages:

    if message["role"] == "user":

        with st.chat_message("user"):

            st.write(
                message["content"]
            )

    elif message["role"] == "assistant":

        with st.chat_message("assistant"):

            render_assistant(message)


# ==============================================
# NOUVELLE QUESTION
# ==============================================

question = st.chat_input(

    "Posez votre question sur le Machine Learning...",

    disabled=not allowed_agents
)


if question:

    history = (

        verified_history(

            st.session_state.agentic_messages,

            max_history=max_history
        )

        if use_memory

        else []
    )

    st.session_state.agentic_messages.append({

        "role": "user",

        "content": question
    })

    with st.chat_message("user"):

        st.write(question)

    with st.chat_message("assistant"):

        result = {}

        with st.spinner(

            "Les agents analysent votre question. "
            "Cette opération peut prendre du temps..."
        ):

            with measure() as tracker:

                try:

                    result = run_advanced(

                        question=question,

                        history=history,

                        allowed_agents=allowed_agents,

                        max_retries=max_retries,

                        callbacks=[tracker]
                    )

                except Exception as exc:

                    print(
                        f"Erreur workflow : "
                        f"{type(exc).__name__} - {exc}"
                    )

                    result = {

                        "answer": (

                            "Une erreur est survenue "
                            "pendant la recherche."
                        ),

                        "status": "error",

                        "selected_agents": [],

                        "sources": [],

                        "trace": [],

                        "errors": [
                            type(exc).__name__
                        ],

                        "retry_count": 0
                    }

            metrics = tracker.summary()

        assistant_message = {

            "role": "assistant",

            "question": question,

            "result": result,

            "metrics": metrics
        }

        st.session_state.agentic_messages.append(
            assistant_message
        )

        render_assistant(
            assistant_message
        )

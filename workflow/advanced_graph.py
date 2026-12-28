
from langgraph.graph import (
    StateGraph,
    START,
    END
)

from workflow.advanced_state import AdvancedState

from workflow.graph import (
    build_graph,
    run_agentic
)

from workflow.guardrails import validate_question

from workflow.citations import (
    collect_sources,
    validate_citations
)

from workflow.memory import rewrite_question

from workflow.reflection import review_answer

from workflow.synthesis import generate_grounded_answer


REFUS = (
    "Information insuffisante dans le corpus "
    "et les sources disponibles."
)


def retrieve_with_agents(
    question,
    allowed_agents,
    forced_agent=None
):

    planner = None

    if forced_agent:

        planner = lambda q, allowed: [
            {
                "agent": forced_agent,
                "question": q
            }
        ]

    graph = build_graph(
        planner=planner,

        # Le graphe J2 effectue seulement les recherches.
        # La synthèse sera faite après la collecte des preuves.
        synthesizer=lambda question, observations: ""
    )

    return run_agentic(
        question,
        allowed_agents=allowed_agents,
        graph=graph
    )


def build_advanced_graph(
    retrieve_fn=None,
    synth_fn=None,
    review_fn=None,
    rewrite_fn=None
):

    retrieve_fn = (
        retrieve_fn or retrieve_with_agents
    )

    synth_fn = (
        synth_fn or generate_grounded_answer
    )

    review_fn = (
        review_fn or review_answer
    )

    rewrite_fn = (
        rewrite_fn or rewrite_question
    )


    # 1. Guardrails et reformulation

    def prepare_node(state: AdvancedState):

        valid, message = validate_question(
            state["question"]
        )

        if not valid:

            return {
                "answer": message,
                "status": "blocked",
                "done": True
            }

        errors = list(state["errors"])

        try:

            rewritten = rewrite_fn(
                state["question"],
                state["history"]
            )

        except Exception as exc:

            rewritten = state["question"]

            errors.append(
                "Reformulation : " + type(exc).__name__
            )

        valid, message = validate_question(
            rewritten
        )

        if not valid:

            return {
                "answer": message,
                "status": "blocked",
                "done": True
            }

        return {
            "rewritten_question": rewritten,

            "errors": errors,

            "trace": state["trace"] + [{
                "action": "rewrite",
                "original": state["question"],
                "rewritten": rewritten
            }]
        }


    # 2. Recherche multi-agents

    def retrieve_node(state: AdvancedState):

        agent = state["retry_agent"]

        query = (
            state["retry_query"]
            or state["rewritten_question"]
        )

        allowed = (
            [agent]
            if agent
            else state["allowed_agents"]
        )

        try:

            result = retrieve_fn(
                query,
                allowed,
                agent or None
            )

        except Exception as exc:

            return {
                "observations": state["observations"],

                "errors": state["errors"] + [
                    "Retrieval : " + type(exc).__name__
                ]
            }

        selected = list(dict.fromkeys(
            state["selected_agents"]
            + result.get("selected_agents", [])
        ))

        errors = (
            state["errors"]
            + result.get("errors", [])
        )

        observations = (
            state["observations"]
            + result.get("observations", [])
        )

        if not selected and not observations:

            if errors:

                return {
                    "answer": "Recherche indisponible.",
                    "errors": errors,
                    "status": "error",
                    "done": True
                }

            return {
                "answer": (
                    "Demande hors du périmètre autorisé."
                ),
                "status": "refused",
                "done": True
            }

        return {
            "selected_agents": selected,

            "observations": observations,

            "trace": (
                state["trace"]
                + result.get("trace", [])
            ),

            "errors": errors,

            "retry_agent": "",

            "retry_query": ""
        }


    # 3. Construction des preuves et synthèse

    def synthesis_node(state: AdvancedState):

        sources = collect_sources(
            state["observations"]
        )

        if not sources:

            return {
                "sources": [],
                "answer": REFUS
            }

        try:

            answer = synth_fn(
                state["rewritten_question"],
                sources,
                state["feedback"]
            )

            return {
                "sources": sources,
                "answer": answer
            }

        except Exception as exc:

            return {
                "sources": sources,
                "answer": REFUS,

                "errors": state["errors"] + [
                    "Synthèse : " + type(exc).__name__
                ]
            }


    # 4. Reflection

    def reflection_node(state: AdvancedState):

        answer = state["answer"]

        sources = state["sources"]

        if not sources:

            citations_ok = (
                answer == REFUS
            )

            citation_error = ""

        else:

            citations_ok, citation_error = (
                validate_citations(answer, sources)
            )

        try:

            decision = review_fn(
                state["rewritten_question"],
                answer,
                sources,
                state["allowed_agents"]
            )

        except Exception as exc:

            return {
                "answer": REFUS,
                "status": "unverified",
                "done": True,

                "errors": state["errors"] + [
                    "Reflection : " + type(exc).__name__
                ]
            }

        trace = state["trace"] + [{
            "action": "reflection",
            "approved": decision["approved"],
            "citations_valid": citations_ok,
            "feedback": decision["feedback"],
            "retry_agent": decision["retry_agent"],
            "retry": state["retry_count"]
        }]

        if decision["approved"] and citations_ok:

            return {
                "trace": trace,
                "status": (
                    "verified"
                    if sources
                    else "refused"
                ),
                "done": True
            }

        if state["retry_count"] >= state["max_retries"]:

            return {
                "answer": REFUS,
                "trace": trace,
                "status": "unverified",
                "done": True
            }

        agent = decision["retry_agent"]

        query = decision["retry_query"]

        if (
            agent not in state["allowed_agents"]
            or not query.strip()
        ):

            agent = ""
            query = ""

        else:

            valid, message = validate_question(query)

            if not valid:

                agent = ""
                query = ""

        feedback = (
            decision["feedback"]
            + " "
            + citation_error
        ).strip()

        return {
            "retry_agent": agent,

            "retry_query": query,

            "retry_count": (
                state["retry_count"] + 1
            ),

            "feedback": feedback,

            "trace": trace
        }


    # Conditions de transition

    def after_prepare(state):

        return (
            "end"
            if state["done"]
            else "retrieve"
        )


    def after_retrieval(state):

        return (
            "end"
            if state["done"]
            else "synthesis"
        )


    def after_reflection(state):

        if state["done"]:

            return "end"

        if state["retry_agent"]:

            return "retrieve"

        return "synthesis"


    # Construction du workflow

    builder = StateGraph(AdvancedState)

    builder.add_node("prepare", prepare_node)

    builder.add_node("retrieve", retrieve_node)

    builder.add_node("synthesis", synthesis_node)

    builder.add_node("reflection", reflection_node)

    builder.add_edge(START, "prepare")

    builder.add_conditional_edges(
        "prepare",
        after_prepare,
        {
            "retrieve": "retrieve",
            "end": END
        }
    )

    builder.add_conditional_edges(
        "retrieve",
        after_retrieval,
        {
            "synthesis": "synthesis",
            "end": END
        }
    )

    builder.add_edge(
        "synthesis",
        "reflection"
    )

    builder.add_conditional_edges(
        "reflection",
        after_reflection,
        {
            "retrieve": "retrieve",
            "synthesis": "synthesis",
            "end": END
        }
    )

    return builder.compile()


def run_advanced(
    question,
    history=None,
    allowed_agents=None,
    max_retries=2,
    graph=None,
    callbacks=None
):

    if allowed_agents is None:

        allowed_agents = [
            "document",
            "sql",
            "web"
        ]

    if graph is None:

        graph = build_advanced_graph()

    initial_state = {
        "question": question,

        "rewritten_question": "",

        "history": history or [],

        "allowed_agents": allowed_agents,

        "selected_agents": [],

        "observations": [],

        "sources": [],

        "trace": [],

        "errors": [],

        "answer": "",

        "feedback": "",

        "retry_agent": "",

        "retry_query": "",

        "retry_count": 0,

        "max_retries": min(
            max(max_retries, 0),
            2
        ),

        "status": "running",

        "done": False
    }

    return graph.invoke(
        initial_state,
        config={
            "recursion_limit": 30,
            "callbacks": callbacks or []
        }
    )

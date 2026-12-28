from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)


class GraphState(TypedDict):

    question: str
    answer: str


def verification_node(state: GraphState):

    return {
        "answer": "LangGraph fonctionne"
    }


def test_graph():

    builder = StateGraph(GraphState)

    builder.add_node(
        "verification",
        verification_node
    )

    builder.add_edge(
        START,
        "verification"
    )

    builder.add_edge(
        "verification",
        END
    )

    graph = builder.compile()

    result = graph.invoke({
        "question": "Test LangGraph",
        "answer": ""
    })

    assert result["answer"] == (
        "LangGraph fonctionne"
    )

    print("\nLangGraph fonctionne correctement")
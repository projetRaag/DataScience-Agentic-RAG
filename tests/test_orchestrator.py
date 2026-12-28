
import json

from langchain_core.messages import (
    AIMessage,
    ToolMessage
)

from workflow.graph import (
    build_graph,
    run_agentic
)


def fake_planner(question, allowed_agents):

    return [
        {
            "agent": agent,
            "question": question
        }
        for agent in allowed_agents
    ]


def make_fake_runner(name):

    def runner(question):

        return {
            "messages": [
                ToolMessage(
                    content=json.dumps({
                        "status": "ok",
                        "results": [
                            {"source": name}
                        ]
                    }),
                    tool_call_id=name + "_01",
                    name=name + "_tool"
                ),

                AIMessage(
                    content=name + " response"
                )
            ]
        }

    return runner


def fake_synthesis(question, observations):

    return " | ".join(
        observation["agent"]
        for observation in observations
    )


def create_test_graph(planner=fake_planner):

    return build_graph(
        planner=planner,
        runners={
            "document": make_fake_runner("document"),
            "sql": make_fake_runner("sql"),
            "web": make_fake_runner("web")
        },
        synthesizer=fake_synthesis
    )


def test_document_only():

    graph = create_test_graph()

    result = run_agentic(
        "Question documentaire",
        allowed_agents=["document"],
        graph=graph
    )

    assert result["selected_agents"] == [
        "document"
    ]

    assert len(result["observations"]) == 1

    assert result["answer"] == "document"


def test_two_agents():

    graph = create_test_graph()

    result = run_agentic(
        "Question multi-sources",
        allowed_agents=["document", "sql"],
        graph=graph
    )

    assert len(result["observations"]) == 2

    assert result["answer"] == "document | sql"


def test_three_agents():

    graph = create_test_graph()

    result = run_agentic(
        "Question complexe",
        graph=graph
    )

    assert len(result["observations"]) == 3

    assert result["answer"] == (
        "document | sql | web"
    )


def test_out_of_scope():

    graph = create_test_graph(
        planner=lambda question, allowed: []
    )

    result = run_agentic(
        "Question hors périmètre",
        graph=graph
    )

    assert result["selected_agents"] == []

    assert result["observations"] == []


def test_agent_failure():

    def failing_runner(question):

        raise RuntimeError("Service unavailable")

    graph = build_graph(
        planner=fake_planner,
        runners={
            "document": make_fake_runner("document"),
            "sql": make_fake_runner("sql"),
            "web": failing_runner
        },
        synthesizer=fake_synthesis
    )

    result = run_agentic(
        "Question complexe",
        graph=graph
    )

    assert len(result["observations"]) == 3

    assert len(result["errors"]) == 1

    assert "document | sql" in result["answer"]

    assert result["observations"][-1]["status"] == "error"

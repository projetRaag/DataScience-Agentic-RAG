
import json
import time

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langchain_core.messages import ToolMessage

from workflow.state import AgenticState

from agents.orchestrator_agent import (
    plan_question,
    synthesize_answer
)


def default_runners():

    # Imports locaux pour faciliter le développement parallèle.

    from agents.document_agent import run_document_agent

    from agents.sql_agent import run_sql_agent

    from agents.web_agent import run_web_agent

    return {
        "document": run_document_agent,
        "sql": run_sql_agent,
        "web": run_web_agent
    }


def parse_tool_content(content):

    if isinstance(content, str):

        try:

            return json.loads(content)

        except json.JSONDecodeError:

            return {
                "status": "unknown",
                "content": content
            }

    if isinstance(content, dict):

        return content

    return {
        "status": "unknown",
        "content": content
    }


def build_graph(
    planner=None,
    runners=None,
    synthesizer=None
):

    planner = planner or plan_question

    runners = runners or default_runners()

    synthesizer = synthesizer or synthesize_answer


    # Noeud 1 : planification dynamique

    def planning_node(state: AgenticState):

        try:

            tasks = planner(
                state["question"],
                state["allowed_agents"]
            )

            valid_tasks = []

            used_agents = set()

            for task in tasks:

                name = task["agent"]

                if (
                    name in runners
                    and name in state["allowed_agents"]
                    and name not in used_agents
                ):

                    valid_tasks.append(task)

                    used_agents.add(name)

                if len(valid_tasks) == 3:
                    break

            selected = [
                task["agent"]
                for task in valid_tasks
            ]

            return {
                "pending": valid_tasks,
                "selected_agents": selected,
                "trace": state["trace"] + [{
                    "action": "planning",
                    "agents": selected,
                    "tasks": valid_tasks
                }]
            }

        except Exception as exc:

            return {
                "pending": [],
                "errors": state["errors"] + [
                    "Planning : " + type(exc).__name__
                ]
            }


    # Choix du prochain noeud

    def next_node(state: AgenticState):

        if state["pending"]:

            return state["pending"][0]["agent"]

        return "synthesis"


    # Noeuds specialises

    def make_worker(agent_name):

        def worker(state: AgenticState):

            task = state["pending"][0]

            start_time = time.perf_counter()

            observation = {
                "agent": agent_name,
                "question": task["question"],
                "answer": "",
                "evidence": [],
                "status": "error"
            }

            errors = list(state["errors"])

            try:

                result = runners[agent_name](
                    task["question"]
                )

                for message in result["messages"]:

                    if isinstance(message, ToolMessage):

                        observation["evidence"].append({
                            "tool": message.name,
                            "data": parse_tool_content(
                                message.content
                            )
                        })

                observation["answer"] = (
                    result["messages"][-1].content
                )

                statuses = [
                    evidence["data"].get("status")
                    for evidence in observation["evidence"]
                    if isinstance(evidence["data"], dict)
                ]

                if "ok" in statuses:

                    observation["status"] = "ok"

                elif "empty" in statuses:

                    observation["status"] = "empty"

                else:

                    errors.append(
                        agent_name + ": aucune preuve exploitable"
                    )

            except Exception as exc:

                errors.append(
                    agent_name + ": " + type(exc).__name__
                )

            duration = (
                time.perf_counter() - start_time
            )

            return {
                "pending": state["pending"][1:],

                "observations": (
                    state["observations"] + [observation]
                ),

                "trace": state["trace"] + [{
                    "action": "agent_execution",
                    "agent": agent_name,
                    "status": observation["status"],
                    "duration_seconds": round(duration, 3)
                }],

                "errors": errors
            }

        return worker


    # Noeud de synthese

    def synthesis_node(state: AgenticState):

        useful = [
            observation
            for observation in state["observations"]
            if observation["status"] in {"ok", "empty"}
        ]

        if not state["selected_agents"]:

            if state["errors"]:

                answer = (
                    "Impossible de planifier la recherche."
                )

            else:

                answer = (
                    "Je ne peux pas traiter cette demande "
                    "dans le périmètre autorisé."
                )

            return {"answer": answer}

        if not useful:

            return {
                "answer": (
                    "Information insuffisante ou sources "
                    "indisponibles."
                )
            }

        try:

            answer = synthesizer(
                state["question"],
                useful
            )

            if state["errors"]:

                answer += (
                    "\n\nCertaines recherches ont échoué."
                )

            return {"answer": answer}

        except Exception as exc:

            return {
                "answer": "Erreur pendant la synthèse.",
                "errors": state["errors"] + [
                    type(exc).__name__
                ]
            }


    # Construction du graphe

    builder = StateGraph(AgenticState)

    builder.add_node(
        "planning",
        planning_node
    )

    for name in ["document", "sql", "web"]:

        builder.add_node(
            name,
            make_worker(name)
        )

    builder.add_node(
        "synthesis",
        synthesis_node
    )

    routes = {
        "document": "document",
        "sql": "sql",
        "web": "web",
        "synthesis": "synthesis"
    }

    builder.add_edge(
        START,
        "planning"
    )

    builder.add_conditional_edges(
        "planning",
        next_node,
        routes
    )

    for name in ["document", "sql", "web"]:

        builder.add_conditional_edges(
            name,
            next_node,
            routes
        )

    builder.add_edge(
        "synthesis",
        END
    )

    return builder.compile()


def run_agentic(
    question,
    allowed_agents=None,
    graph=None
):

    if allowed_agents is None:

        allowed_agents = [
            "document",
            "sql",
            "web"
        ]

    if graph is None:

        graph = build_graph()

    initial_state = {
        "question": question,
        "allowed_agents": allowed_agents,
        "pending": [],
        "selected_agents": [],
        "observations": [],
        "trace": [],
        "errors": [],
        "answer": ""
    }

    return graph.invoke(
        initial_state,
        config={
            "recursion_limit": 15
        }
    )

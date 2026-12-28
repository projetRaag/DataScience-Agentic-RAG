from typing import TypedDict, Literal


AgentName = Literal[
    "document",
    "sql",
    "web"
]


class AgentTask(TypedDict):

    agent: AgentName
    question: str


class AgenticState(TypedDict):

    question: str

    allowed_agents: list[str]

    pending: list[AgentTask]

    selected_agents: list[str]

    observations: list[dict]

    trace: list[dict]

    errors: list[str]

    answer: str
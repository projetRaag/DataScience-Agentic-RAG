from typing import TypedDict


class AdvancedState(TypedDict):

    question: str

    rewritten_question: str

    history: list[dict]

    allowed_agents: list[str]

    selected_agents: list[str]

    observations: list[dict]

    sources: list[dict]

    trace: list[dict]

    errors: list[str]

    answer: str

    feedback: str

    retry_agent: str

    retry_query: str

    retry_count: int

    max_retries: int

    status: str

    done: bool
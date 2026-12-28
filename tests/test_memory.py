from workflow.memory import ConversationMemory


def test_memory_add():

    memory = ConversationMemory()

    memory.add(
        "Question 1",
        "Réponse 1"
    )

    history = memory.get_history()

    assert len(history) == 1

    assert history[0]["question"] == "Question 1"


def test_memory_limit():

    memory = ConversationMemory(
        max_history=2
    )

    for i in range(5):

        memory.add(
            f"Question {i}",
            f"Réponse {i}"
        )

    history = memory.get_history()

    assert len(history) == 2

    assert history[0]["question"] == "Question 3"

    assert history[1]["question"] == "Question 4"


def test_memory_clear():

    memory = ConversationMemory()

    memory.add("Test", "Réponse")

    memory.clear()

    assert memory.get_history() == []
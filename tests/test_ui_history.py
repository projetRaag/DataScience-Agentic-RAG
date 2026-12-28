from ui.chat_state import verified_history


def test_verified_history():

    messages = [

        {
            "role": "user",
            "content": "Question 1"
        },

        {
            "role": "assistant",

            "question": "Question 1",

            "result": {

                "status": "verified",

                "answer": "Réponse 1"
            }
        }
    ]

    history = verified_history(messages)

    assert history == [

        {
            "question": "Question 1",
            "answer": "Réponse 1"
        }
    ]


def test_failed_answer_excluded():

    messages = [

        {
            "role": "assistant",

            "question": "Question",

            "result": {

                "status": "error",

                "answer": "Erreur"
            }
        }
    ]

    assert verified_history(messages) == []


def test_history_limit():

    messages = []

    for number in range(10):

        messages.append({

            "role": "assistant",

            "question": f"Question {number}",

            "result": {

                "status": "verified",

                "answer": f"Réponse {number}"
            }
        })

    history = verified_history(

        messages,

        max_history=5
    )

    assert len(history) == 5

    assert history[0]["question"] == "Question 5"


def test_disabled_history():

    messages = [

        {
            "role": "assistant",

            "question": "Question",

            "result": {

                "status": "verified",

                "answer": "Réponse"
            }
        }
    ]

    assert verified_history(
        messages,
        max_history=0
    ) == []
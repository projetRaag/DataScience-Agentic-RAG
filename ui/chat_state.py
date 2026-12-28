def verified_history(
    messages,
    max_history=5
):

    history = []

    for message in messages:

        if message.get("role") != "assistant":

            continue

        result = message.get("result", {})

        if result.get("status") != "verified":

            continue

        question = message.get("question")

        answer = result.get("answer")

        if question and answer:

            history.append({

                "question": question,

                "answer": answer
            })

    if max_history <= 0:

        return []

    return history[-max_history:]
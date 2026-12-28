from workflow.memory import ConversationMemory


def main():

    memory = ConversationMemory()

    questions = [
        "Parle-moi de la formation Supervised Machine Learning de notre catalogue.",
        "Quelle est sa durée ?",
        "Combien de personnes y sont inscrites avec un statut confirmé ?"
    ]

    for question in questions:

        result = memory.ask(question)

        print("\n" + "=" * 60)

        print("QUESTION :", question)

        print(
            "REFORMULATION :",
            result["rewritten_question"]
        )

        print("REPONSE :", result["answer"])

        print("STATUT :", result["status"])

    print("\n=== HISTORIQUE ===")

    print(memory.get_history())


if __name__ == "__main__":

    main()
from agents.document_agent import run_document_agent

from langchain_core.messages import ToolMessage


def main():

    question = "Qu'est-ce que l'apprentissage supervisé ?"

    result = run_document_agent(question)

    print("\n=== QUESTION ===")
    print(question)

    print("\n=== OBSERVATIONS DOCUMENTAIRES ===")

    for message in result["messages"]:

        if isinstance(message, ToolMessage):

            print("Outil :", message.name)
            print(message.content)

    print("\n=== REPONSE DU DOCUMENT AGENT ===")

    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
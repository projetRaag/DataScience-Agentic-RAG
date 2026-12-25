from agents.web_agent import run_web_agent

from langchain_core.messages import ToolMessage


def main():

    question = (
        "Quelle est la dernière version "
        "stable de scikit-learn ?"
    )

    result = run_web_agent(question)

    print("\n=== QUESTION ===")
    print(question)

    print("\n=== WEB OBSERVATIONS ===")

    for message in result["messages"]:

        if isinstance(message, ToolMessage):

            print("Outil :", message.name)
            print(message.content)

    print("\n=== WEB AGENT RESPONSE ===")

    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
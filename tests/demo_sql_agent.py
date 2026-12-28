from agents.sql_agent import run_sql_agent

from langchain_core.messages import ToolMessage


def main():

    questions = [
        "Combien de formations sont disponibles par niveau ?",

        "Quelle formation compte le plus "
        "d'inscriptions confirmées ?",

        "Quelles formations avancées ont "
        "une durée supérieure à 30 heures ?"
    ]

    for question in questions:

        print("\n" + "=" * 60)

        print("QUESTION :", question)

        result = run_sql_agent(question)

        print("\nOBSERVATIONS SQL :")

        for message in result["messages"]:

            if isinstance(message, ToolMessage):

                print("Outil :", message.name)
                print(message.content)

        print("\nREPONSE :")

        print(result["messages"][-1].content)


if __name__ == "__main__":

    main()
from pprint import pprint

from config_agentic import AGENT_MODEL
from agents.orchestrator_agent import plan_question


def main():

    question = (
        "Explique l'apprentissage supervisé "
        "et recommande une formation "
        "correspondante du catalogue."
    )

    allowed_agents = [
        "document",
        "sql",
        "web"
    ]

    print("=" * 60)
    print("TEST DE L'ORCHESTRATEUR")
    print("=" * 60)

    print("Modèle :", AGENT_MODEL)
    print("Question :", question)
    print("Agents autorisés :", allowed_agents)

    try:

        result = plan_question(
            question,
            allowed_agents
        )

        print("\n=== PLAN GENERE ===")

        pprint(result)

        print("\nORCHESTRATEUR : OK")

    except Exception as e:

        print("\nORCHESTRATEUR : ECHEC")

        print("Type :", type(e).__name__)

        print("Message :", str(e))

        print(
            "Code HTTP :",
            getattr(e, "status_code", None)
        )

        print("\nDETAIL DE L'ERREUR GROQ :")

        pprint(getattr(e, "body", None))

        raise SystemExit(1)


if __name__ == "__main__":
    main()
import os
import time

from dotenv import load_dotenv
from groq import Groq
from langchain_groq import ChatGroq

from config_agentic import AGENT_MODEL


def main():

    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY absente du fichier .env"
        )

    print("=" * 60)
    print("DIAGNOSTIC DE CONNEXION GROQ")
    print("=" * 60)

    print("Clé API : configurée")
    print("Modèle :", AGENT_MODEL)

    client = Groq(
        api_key=api_key,
        timeout=20.0,
        max_retries=0
    )

    print("\n1. Vérification des modèles disponibles...")

    models = client.models.list()

    available_models = [
        model.id for model in models.data
    ]

    for model in available_models:
        print("-", model)

    if AGENT_MODEL not in available_models:

        raise RuntimeError(
            f"Modèle indisponible : {AGENT_MODEL}"
        )

    print("\n2. Test de génération...")

    model = ChatGroq(
        model=AGENT_MODEL,
        temperature=0,
        timeout=30.0,
        max_retries=0
    )

    start = time.perf_counter()

    response = model.invoke(
        "Explique l'apprentissage supervisé "
        "en une seule phrase."
    )

    duration = time.perf_counter() - start

    print("\nRéponse :", response.content)
    print("Durée :", round(duration, 2), "secondes")

    print("\nCONNEXION GROQ : OK")


if __name__ == "__main__":

    try:
        main()

    except Exception as e:

        print("\nCONNEXION GROQ : ECHEC")
        print("Type :", type(e).__name__)
        print("Erreur :", str(e))

        raise SystemExit(1)
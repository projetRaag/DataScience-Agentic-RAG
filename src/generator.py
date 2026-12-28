
import json
import os
import re

from groq import Groq

from config import LLM, MIN_SCORE
from src.prompts import SYSTEM, build_prompt
from evaluation.metrics import (
    record_groq_start,
    record_groq_failure,
    record_groq_response
)
REFUS = "Information insuffisante dans le corpus."


def generate_answer(question, hits):

    # 1. Vérification du Retrieval

    if not hits:
        print("DEBUG : Aucun chunk récupéré")
        return REFUS, []

    print("DEBUG : Question =", question)
    print("DEBUG : Meilleur score =", hits[0]["score"])
    print("DEBUG : Seuil =", MIN_SCORE)

    if hits[0]["score"] < MIN_SCORE:
        print("DEBUG : Score insuffisant")
        return REFUS, []

    # 2. Configuration de Groq

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Configurer GROQ_API_KEY dans .env"
        )

    client = Groq(api_key=api_key)

    # 3. Génération de la réponse

    record_groq_start()

    try:
        response = client.chat.completions.create(
            model=LLM,
            temperature=0,

            response_format={
                "type": "json_object"
            },

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM
                },
                {
                    "role": "user",
                    "content": build_prompt(
                        question,
                        hits
                    )
                }
            ]
        )
    except Exception:
        record_groq_failure()
        raise

    record_groq_response(response)

    raw_response = response.choices[0].message.content

    print("DEBUG : Réponse brute du LLM")
    print(raw_response)

    # 4. Conversion de la réponse JSON

    try:
        result = json.loads(raw_response)

    except (json.JSONDecodeError, TypeError):
        print("DEBUG : JSON invalide")
        return REFUS, []

    if not isinstance(result, dict):
        return REFUS, []

    answer = result.get("answer", "")

    if not isinstance(answer, str):
        return REFUS, []

    answer = answer.strip()

    if not answer:
        print("DEBUG : Réponse vide")
        return REFUS, []

    # 5. Vérification du refus documentaire

    if answer.rstrip(".").lower() == REFUS.rstrip(".").lower():

        print("DEBUG : Refus généré par le LLM")
        return REFUS, []

    # 6. Extraction des citations du texte

    text_citations = [
        int(n)
        for n in re.findall(r"\[(\d+)\]", answer)
    ]

    # 7. Extraction des citations du JSON

    json_citations = result.get("citations", [])

    if not isinstance(json_citations, list):
        print("DEBUG : Format des citations invalide")
        return REFUS, []

    if any(type(n) is not int for n in json_citations):
        print("DEBUG : Identifiants invalides")
        return REFUS, []

    # 8. Vérification des citations

    all_citations = text_citations + json_citations

    if not all_citations:
        print("DEBUG : Aucune citation disponible")
        return REFUS, []

    if any(
        n < 1 or n > len(hits)
        for n in all_citations
    ):
        print("DEBUG : Citation hors limites")
        return REFUS, []

    if (
        text_citations
        and json_citations
        and set(text_citations) != set(json_citations)
    ):
        print("DEBUG : Citations incohérentes")
        return REFUS, []

    citations = list(dict.fromkeys(
        text_citations or json_citations
    ))

    # 9. Ajouter les citations si elles sont
    # uniquement présentes dans le JSON

    if not text_citations:

        answer += " " + " ".join(
            f"[{n}]" for n in citations
        )

    # 10. Récupération des sources documentaires

    sources = [
        dict(hits[n - 1], numero=n)
        for n in citations
    ]

    print("DEBUG : Citations validées =", citations)
    print("DEBUG : Génération réussie")

    return answer, sources

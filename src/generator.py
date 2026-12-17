import json
import os
import re

from groq import Groq

from config import LLM, MIN_SCORE
from src.prompts import SYSTEM, build_prompt


REFUS = "Information insuffisante dans le corpus."


def generate_answer(question, hits):

    if not hits or hits[0]["score"] < MIN_SCORE:

        return REFUS, []

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:

        raise RuntimeError(
            "Configurer GROQ_API_KEY dans .env"
        )

    client = Groq(api_key=api_key)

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

    result = json.loads(
        response.choices[0].message.content
    )

    answer = str(result["answer"]).strip()

    citations = result["citations"]

    if answer == REFUS:
        return REFUS, []

    markers = {
        int(n)
        for n in re.findall(r"\[(\d+)\]", answer)
    }

    if (
        not isinstance(citations, list)
        or not citations
        or any(
            type(n) is not int
            or not 1 <= n <= len(hits)
            for n in citations
        )
        or markers != set(citations)
    ):

        return REFUS, []

    sources = [
        dict(hits[n - 1], numero=n)
        for n in dict.fromkeys(citations)
    ]

    return answer, sources
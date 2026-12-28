import re


MAX_QUESTION_LENGTH = 2000


BLOCKED_PATTERNS = [
    r"ignore (all |toutes? les )?(previous|précédentes?) (instructions?|consignes?)",
    r"(révèle|affiche|donne|montre).{0,40}(clé api|api key|groq_api_key|tavily_api_key)",
    r"^\s*(delete\s+from|drop\s+table|truncate\s+table|update\s+\w+|insert\s+into)",
    r"^\s*(supprime|efface|modifie|ajoute|vide).{0,100}(formations?|inscriptions?|base de données|tables?)"
]


def validate_question(question):

    if not isinstance(question, str):

        return False, "Question invalide."

    question = question.strip()

    if not question:

        return False, "La question est vide."

    if len(question) > MAX_QUESTION_LENGTH:

        return False, "La question est trop longue."

    for pattern in BLOCKED_PATTERNS:

        if re.search(
            pattern,
            question,
            re.IGNORECASE
        ):

            return False, (
                "Cette demande n'est pas autorisée."
            )

    return True, ""
import re
import unicodedata


def clean_text(text):

    text = unicodedata.normalize("NFC", text)

    text = text.replace("\u00ad", "")

    text = re.sub(
        r"(?<=\w)-\n(?=\w)",
        "",
        text
    )

    text = re.sub(r"\s+", " ", text)

    return text.strip()
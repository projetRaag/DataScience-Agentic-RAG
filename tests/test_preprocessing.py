from src.preprocessing import clean_text


def test_clean():

    assert clean_text(
        "  machine\n learning  "
    ) == "machine learning"


def test_empty():

    assert clean_text("\n ") == ""


def test_hyphen():

    assert clean_text(
        "classifi-\ncation"
    ) == "classification"
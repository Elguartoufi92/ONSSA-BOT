from app.chat.response import is_off_topic


def test_off_topic_diagnostic():
    assert is_off_topic("Quel est le diagnostic pour cette maladie ?")


def test_off_topic_prescription():
    assert is_off_topic("Quel médicament donner à mon animal ?")


def test_off_topic_symptoms():
    assert is_off_topic("Les symptômes de la grippe aviaire ?")


def test_on_topic_missions():
    assert not is_off_topic("Quelles sont les missions de l'ONSSA ?")


def test_on_topic_organization():
    assert not is_off_topic("Comment est organisée l'ONSSA ?")

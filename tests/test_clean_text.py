from scripts.clean_text import clean_text, chunk_text


def test_clean_text_removes_urls():
    text = "Visitez https://example.com pour plus d'infos"
    result = clean_text(text)
    assert "https://example.com" not in result


def test_clean_text_removes_boilerplate():
    text = "Menu: Accueil Contact\nContenu utile ici\nSuivez-nous"
    result = clean_text(text)
    assert "Suivez-nous" not in result


def test_clean_text_collapses_whitespace():
    text = "Bonjour    le    monde\n\n\n\n\nTest"
    result = clean_text(text)
    assert "\n\n\n" not in result
    assert "    " not in result


def test_chunk_text_short():
    text = "Un court texte de test pour vérifier le chunking."
    chunks = chunk_text(text, "Test", "http://test.com", "test")
    assert len(chunks) == 1
    assert chunks[0]["source"] == "http://test.com"
    assert chunks[0]["title"] == "Test"


def test_chunk_text_long():
    words = ["mot"] * 2000
    text = " ".join(words)
    chunks = chunk_text(text, "Long", "http://long.com", "long")
    assert len(chunks) > 1
    for chunk in chunks:
        assert "source" in chunk
        assert "text" in chunk

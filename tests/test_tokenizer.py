from app.tokenizer import Tokenizer


def test_tokenizer_normalizes_case_and_punctuation() -> None:
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize("Offline, DOCUMENT-search!")

    assert tokens == ["offline", "document", "search"]


def test_tokenizer_handles_english_text() -> None:
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize("Offline document search works locally.")

    assert tokens == [
        "offline",
        "document",
        "search",
        "works",
        "locally",
    ]


def test_tokenizer_handles_indonesian_text() -> None:
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize(
        "Pencarian dokumen berjalan secara lokal."
    )

    assert tokens == [
        "pencarian",
        "dokumen",
        "berjalan",
        "secara",
        "lokal",
    ]


def test_tokenizer_keeps_stopwords_because_core_has_no_stopword_removal() -> None:
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize("the yang untuk")

    assert tokens == ["the", "yang", "untuk"]


def test_tokenizer_does_not_stem_words() -> None:
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize("search searching pencarian pencari")

    assert tokens == [
        "search",
        "searching",
        "pencarian",
        "pencari",
    ]


def test_tokenizer_handles_unicode_normalization() -> None:
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize("Cafe\u0301 DOKUMEN")

    assert tokens == ["café", "dokumen"]


def test_tokenizer_returns_no_tokens_for_punctuation_only_text() -> None:
    tokenizer = Tokenizer()

    assert tokenizer.tokenize("... --- ___ !!!") == []

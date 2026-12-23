import pytest

from app.chunker import Chunker


def test_empty_text_returns_no_chunks() -> None:
    assert Chunker().chunk("") == []


def test_short_text_keeps_exact_source_range() -> None:
    source_text = "This is a short document."

    chunks = Chunker(max_characters=100, overlap_characters=20).chunk(
        source_text
    )

    assert len(chunks) == 1
    assert chunks[0].text == source_text
    assert chunks[0].char_start == 0
    assert chunks[0].char_end == len(source_text)


def test_paragraphs_are_split_when_they_fit() -> None:
    source_text = "First paragraph.\n\nSecond paragraph."

    chunks = Chunker(max_characters=100, overlap_characters=20).chunk(
        source_text
    )

    assert [chunk.text for chunk in chunks] == [
        "First paragraph.",
        "Second paragraph.",
    ]


def test_long_text_preserves_exact_offsets() -> None:
    source_text = ("Offline document search is useful. " * 80).strip()

    chunks = Chunker(max_characters=120, overlap_characters=20).chunk(
        source_text
    )

    assert len(chunks) > 1
    assert chunks[0].char_start == 0
    assert chunks[-1].char_end == len(source_text)

    for chunk in chunks:
        assert source_text[chunk.char_start:chunk.char_end] == chunk.text
        assert 0 <= chunk.char_start < chunk.char_end <= len(source_text)


def test_long_text_has_overlap() -> None:
    source_text = ("A sentence for testing overlap. " * 80).strip()

    chunks = Chunker(max_characters=120, overlap_characters=20).chunk(
        source_text
    )

    for previous_chunk, current_chunk in zip(chunks, chunks[1:]):
        assert current_chunk.char_start < previous_chunk.char_end


def test_long_paragraph_does_not_cross_into_next_paragraph() -> None:
    long_paragraph = "word " * 250
    source_text = f"{long_paragraph.strip()}\n\nNext paragraph."

    chunks = Chunker(max_characters=120, overlap_characters=20).chunk(
        source_text
    )

    assert chunks[-1].text == "Next paragraph."
    assert "Next paragraph." not in chunks[-2].text


def test_text_without_boundaries_uses_hard_cut() -> None:
    source_text = "a" * 250

    chunks = Chunker(max_characters=100, overlap_characters=20).chunk(
        source_text
    )

    assert chunks[-1].char_end == len(source_text)
    assert all(len(chunk.text) <= 100 for chunk in chunks)


def test_crlf_text_preserves_source_offsets() -> None:
    source_text = "First paragraph.\r\n\r\nSecond paragraph."

    chunks = Chunker(max_characters=100, overlap_characters=20).chunk(
        source_text
    )

    assert [source_text[chunk.char_start:chunk.char_end] for chunk in chunks] == [
        "First paragraph.",
        "Second paragraph.",
    ]


@pytest.mark.parametrize(
    ("max_characters", "overlap_characters"),
    [(0, 0), (-1, 0), (100, -1), (100, 100), (100, 101)],
)
def test_invalid_chunker_configuration_is_rejected(
    max_characters: int,
    overlap_characters: int,
) -> None:
    with pytest.raises(ValueError):
        Chunker(
            max_characters=max_characters,
            overlap_characters=overlap_characters,
        )

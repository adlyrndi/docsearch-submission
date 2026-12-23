from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Chunk:
    text: str
    char_start: int
    char_end: int


PARAGRAPH_SEPARATOR_PATTERN = re.compile(r"\n\s*\n+")
SENTENCE_BOUNDARY_PATTERN = re.compile(r"[.!?。！？](?=\s|$)")
WHITESPACE_PATTERN = re.compile(r"\s+")


class Chunker:
    """Split source text into readable, overlapping chunks with offsets."""

    def __init__(
        self,
        max_characters: int = 800,
        overlap_characters: int = 150,
    ) -> None:
        if max_characters <= 0:
            raise ValueError("max_characters must be positive")

        if overlap_characters < 0 or overlap_characters >= max_characters:
            raise ValueError(
                "overlap_characters must be between zero and max_characters"
            )

        self.max_characters = max_characters
        self.overlap_characters = overlap_characters

    def chunk(self, source_text: str) -> list[Chunk]:
        """Return chunks whose offsets refer to the original source text."""
        if not source_text:
            return []

        chunks: list[Chunk] = []
        for paragraph_start, paragraph_end in self._paragraph_ranges(source_text):
            paragraph_length = paragraph_end - paragraph_start

            if paragraph_length <= self.max_characters:
                chunks.append(
                    self._create_chunk(
                        source_text,
                        paragraph_start,
                        paragraph_end,
                    )
                )
                continue

            chunks.extend(
                self._split_long_paragraph(
                    source_text,
                    paragraph_start,
                    paragraph_end,
                )
            )

        return chunks

    def _paragraph_ranges(
        self,
        source_text: str,
    ) -> list[tuple[int, int]]:
        paragraph_ranges: list[tuple[int, int]] = []
        paragraph_start = 0

        for separator_match in PARAGRAPH_SEPARATOR_PATTERN.finditer(source_text):
            self._append_non_empty_range(
                paragraph_ranges,
                source_text,
                paragraph_start,
                separator_match.start(),
            )
            paragraph_start = separator_match.end()

        self._append_non_empty_range(
            paragraph_ranges,
            source_text,
            paragraph_start,
            len(source_text),
        )
        return paragraph_ranges

    def _append_non_empty_range(
        self,
        ranges: list[tuple[int, int]],
        source_text: str,
        start_offset: int,
        end_offset: int,
    ) -> None:
        while start_offset < end_offset and source_text[start_offset].isspace():
            start_offset += 1

        while end_offset > start_offset and source_text[end_offset - 1].isspace():
            end_offset -= 1

        if start_offset < end_offset:
            ranges.append((start_offset, end_offset))

    def _split_long_paragraph(
        self,
        source_text: str,
        paragraph_start: int,
        paragraph_end: int,
    ) -> list[Chunk]:
        chunks: list[Chunk] = []
        current_start = paragraph_start

        while current_start < paragraph_end:
            window_end = min(
                current_start + self.max_characters,
                paragraph_end,
            )
            current_end = self._find_preferred_boundary(
                source_text,
                current_start,
                window_end,
                paragraph_end,
            )
            chunks.append(
                self._create_chunk(source_text, current_start, current_end)
            )

            if current_end >= paragraph_end:
                break

            next_start = current_end - self.overlap_characters
            if next_start <= current_start:
                next_start = current_start + 1
            current_start = next_start

        return chunks

    def _find_preferred_boundary(
        self,
        source_text: str,
        current_start: int,
        window_end: int,
        paragraph_end: int,
    ) -> int:
        if window_end >= paragraph_end:
            return paragraph_end

        window_text = source_text[current_start:window_end]
        sentence_matches = list(
            SENTENCE_BOUNDARY_PATTERN.finditer(window_text)
        )
        if sentence_matches:
            return current_start + sentence_matches[-1].end()

        whitespace_matches = list(WHITESPACE_PATTERN.finditer(window_text))
        if whitespace_matches:
            whitespace_boundary = (
                current_start + whitespace_matches[-1].start()
            )
            if whitespace_boundary > current_start:
                return whitespace_boundary

        return window_end

    def _create_chunk(
        self,
        source_text: str,
        char_start: int,
        char_end: int,
    ) -> Chunk:
        return Chunk(
            text=source_text[char_start:char_end],
            char_start=char_start,
            char_end=char_end,
        )

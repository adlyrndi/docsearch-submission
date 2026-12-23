from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class DocumentRecord:

    document_id: str
    file_name: str
    source_text: str
    size_bytes: int = 0
    char_count: int = 0


@dataclass(frozen=True)
class SkippedFile:

    file_name: str
    reason: str


@dataclass(frozen=True)
class ChunkRecord:

    chunk_id: str
    document_id: str
    text: str
    char_start: int
    char_end: int
    token_frequencies: Mapping[str, int]
    token_count: int


@dataclass(frozen=True)
class RankedChunk:

    chunk: ChunkRecord
    score: float


@dataclass(frozen=True)
class IndexSnapshot:

    documents: Mapping[str, DocumentRecord]
    chunks: Mapping[str, ChunkRecord]
    postings: Mapping[str, Mapping[str, int]]
    document_frequency: Mapping[str, int]
    total_chunks: int
    average_chunk_length: float

    @classmethod
    def empty(cls) -> IndexSnapshot:
        return cls(
            documents={},
            chunks={},
            postings={},
            document_frequency={},
            total_chunks=0,
            average_chunk_length=0.0,
        )


@dataclass(frozen=True)
class IngestResult:

    documents_indexed: int
    chunks_indexed: int
    skipped_files: tuple[SkippedFile, ...]

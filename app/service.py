from __future__ import annotations

from threading import RLock

from app.bm25 import rank_chunks
from app.chunker import Chunker
from app.config import Settings
from app.errors import DomainError
from app.index import build_index_snapshot
from app.loader import DocumentLoader
from app.models import (
    DocumentRecord,
    IndexSnapshot,
    IngestResult,
    RankedChunk,
)
from app.tokenizer import Tokenizer


class SearchService:

    def __init__(
        self,
        document_loader: DocumentLoader,
        chunker: Chunker,
        tokenizer: Tokenizer,
        settings: Settings,
    ) -> None:
        self.document_loader = document_loader
        self.chunker = chunker
        self.tokenizer = tokenizer
        self.settings = settings
        self._active_index = IndexSnapshot.empty()
        self._index_lock = RLock()

    def ingest(self, relative_folder_path: str) -> IngestResult:
        documents, skipped_files = self.document_loader.load_folder(
            relative_folder_path
        )
        new_index = build_index_snapshot(
            documents=documents,
            chunker=self.chunker,
            tokenizer=self.tokenizer,
        )

        with self._index_lock:
            self._active_index = new_index

        return IngestResult(
            documents_indexed=len(documents),
            chunks_indexed=new_index.total_chunks,
            skipped_files=tuple(skipped_files),
        )

    def search(self, query: str, top_k: int) -> list[RankedChunk]:
        query_tokens = self.tokenizer.tokenize(query)
        if not query_tokens:
            raise DomainError(
                code="EMPTY_QUERY",
                message="Query must contain at least one searchable token.",
                status_code=400,
            )

        return rank_chunks(
            index_snapshot=self._active_index,
            query_tokens=query_tokens,
            top_k=top_k,
        )

    def get_document(self, document_id: str) -> DocumentRecord:
        document_record = self._active_index.documents.get(document_id)
        if document_record is None:
            raise DomainError(
                code="DOCUMENT_NOT_FOUND",
                message="The requested document was not found.",
                status_code=404,
            )
        return document_record

    def get_chunk_count(self, document_id: str) -> int:
        return sum(
            chunk.document_id == document_id
            for chunk in self._active_index.chunks.values()
        )

    def get_index_size(self) -> tuple[int, int]:
        return (
            len(self._active_index.documents),
            self._active_index.total_chunks,
        )

    def create_snippet(self, chunk_text: str, query: str) -> str:

        if len(chunk_text) <= self.settings.snippet_characters:
            return chunk_text

        query_tokens = self.tokenizer.tokenize(query)
        normalized_chunk_text = chunk_text.casefold()
        match_positions = [
            normalized_chunk_text.find(query_token)
            for query_token in query_tokens
        ]
        matching_positions = [
            position for position in match_positions if position >= 0
        ]
        match_position = min(matching_positions, default=0)
        snippet_start = max(
            0,
            match_position - self.settings.snippet_characters // 2,
        )
        snippet_end = min(
            len(chunk_text),
            snippet_start + self.settings.snippet_characters,
        )
        snippet_start = max(
            0,
            snippet_end - self.settings.snippet_characters,
        )

        prefix = "..." if snippet_start > 0 else ""
        suffix = "..." if snippet_end < len(chunk_text) else ""
        return f"{prefix}{chunk_text[snippet_start:snippet_end]}{suffix}"

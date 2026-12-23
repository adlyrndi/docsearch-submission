from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable

from app.chunker import Chunker
from app.models import ChunkRecord, DocumentRecord, IndexSnapshot
from app.tokenizer import Tokenizer


def build_index_snapshot(
    documents: Iterable[DocumentRecord],
    chunker: Chunker,
    tokenizer: Tokenizer,
) -> IndexSnapshot:
    document_records: dict[str, DocumentRecord] = {}
    chunk_records: dict[str, ChunkRecord] = {}
    token_postings: dict[str, dict[str, int]] = defaultdict(dict)
    total_token_count = 0

    for document_record in documents:
        document_records[document_record.document_id] = document_record
        document_chunks = chunker.chunk(document_record.source_text)

        for chunk_sequence, document_chunk in enumerate(document_chunks):
            chunk_id = (
                f"{document_record.document_id}:{chunk_sequence:04d}"
            )
            chunk_tokens = tokenizer.tokenize(document_chunk.text)
            token_frequencies = Counter(chunk_tokens)
            token_count = len(chunk_tokens)

            chunk_record = ChunkRecord(
                chunk_id=chunk_id,
                document_id=document_record.document_id,
                text=document_chunk.text,
                char_start=document_chunk.char_start,
                char_end=document_chunk.char_end,
                token_frequencies=dict(token_frequencies),
                token_count=token_count,
            )
            chunk_records[chunk_id] = chunk_record
            total_token_count += token_count

            for token, frequency in token_frequencies.items():
                token_postings[token][chunk_id] = frequency

    document_frequency = {
        token: len(posting_chunks)
        for token, posting_chunks in token_postings.items()
    }
    total_chunks = len(chunk_records)
    average_chunk_length = (
        total_token_count / total_chunks if total_chunks else 0.0
    )

    return IndexSnapshot(
        documents=dict(document_records),
        chunks=dict(chunk_records),
        postings={
            token: dict(posting_chunks)
            for token, posting_chunks in token_postings.items()
        },
        document_frequency=document_frequency,
        total_chunks=total_chunks,
        average_chunk_length=average_chunk_length,
    )

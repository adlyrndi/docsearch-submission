from __future__ import annotations

import math
from collections.abc import Mapping

from app.models import IndexSnapshot, RankedChunk


DEFAULT_K1 = 1.5
DEFAULT_B = 0.75


def rank_chunks(
    index_snapshot: IndexSnapshot,
    query_tokens: list[str],
    top_k: int,
    k1: float = DEFAULT_K1,
    b: float = DEFAULT_B,
) -> list[RankedChunk]:
    _validate_ranking_parameters(top_k, k1, b)

    if not query_tokens or not index_snapshot.chunks:
        return []

    unique_query_tokens = list(dict.fromkeys(query_tokens))
    candidate_chunk_ids = _find_candidate_chunk_ids(
        index_snapshot,
        unique_query_tokens,
    )
    if not candidate_chunk_ids or index_snapshot.average_chunk_length <= 0:
        return []

    inverse_document_frequencies = {
        token: _calculate_inverse_document_frequency(
            total_chunks=index_snapshot.total_chunks,
            document_frequency=index_snapshot.document_frequency[token],
        )
        for token in unique_query_tokens
        if token in index_snapshot.document_frequency
    }

    ranked_chunks: list[RankedChunk] = []
    for chunk_id in candidate_chunk_ids:
        chunk_record = index_snapshot.chunks[chunk_id]
        chunk_score = _calculate_chunk_score(
            index_snapshot=index_snapshot,
            chunk_id=chunk_id,
            query_tokens=unique_query_tokens,
            inverse_document_frequencies=inverse_document_frequencies,
            k1=k1,
            b=b,
        )
        ranked_chunks.append(
            RankedChunk(chunk=chunk_record, score=chunk_score)
        )

    ranked_chunks.sort(
        key=lambda ranked_chunk: (
            -ranked_chunk.score,
            ranked_chunk.chunk.chunk_id,
        )
    )
    return ranked_chunks[:top_k]


def _validate_ranking_parameters(top_k: int, k1: float, b: float) -> None:
    if top_k <= 0:
        raise ValueError("top_k must be positive")

    if k1 <= 0:
        raise ValueError("k1 must be positive")

    if not 0 <= b <= 1:
        raise ValueError("b must be between zero and one")


def _find_candidate_chunk_ids(
    index_snapshot: IndexSnapshot,
    query_tokens: list[str],
) -> set[str]:
    candidate_chunk_ids: set[str] = set()
    for token in query_tokens:
        candidate_chunk_ids.update(index_snapshot.postings.get(token, {}))
    return candidate_chunk_ids


def _calculate_inverse_document_frequency(
    total_chunks: int,
    document_frequency: int,
) -> float:
    return math.log(1 + (total_chunks - document_frequency + 0.5) / (document_frequency + 0.5))


def _calculate_chunk_score(
    index_snapshot: IndexSnapshot,
    chunk_id: str,
    query_tokens: list[str],
    inverse_document_frequencies: Mapping[str, float],
    k1: float,
    b: float,
) -> float:
    chunk_record = index_snapshot.chunks[chunk_id]
    score = 0.0
    length_normalization = (1 - b + b * chunk_record.token_count / index_snapshot.average_chunk_length)

    for token in query_tokens:
        term_frequency = index_snapshot.postings.get(token, {}).get(chunk_id)
        inverse_document_frequency = inverse_document_frequencies.get(token)

        if term_frequency is None or inverse_document_frequency is None:
            continue

        denominator = term_frequency + k1 * length_normalization
        score += inverse_document_frequency * (term_frequency * (k1 + 1)) / denominator

    return score

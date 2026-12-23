import pytest

from app.bm25 import rank_chunks
from app.chunker import Chunker
from app.index import build_index_snapshot
from app.models import DocumentRecord, IndexSnapshot
from app.tokenizer import Tokenizer


def build_test_index() -> IndexSnapshot:
    documents = [
        DocumentRecord(
            document_id="document-rare",
            file_name="rare.txt",
            source_text="Rare retrieval term appears here.",
        ),
        DocumentRecord(
            document_id="document-common",
            file_name="common.txt",
            source_text="Common words appear in this document.",
        ),
        DocumentRecord(
            document_id="document-indonesian",
            file_name="indonesian.txt",
            source_text="Pencarian dokumen berjalan secara offline.",
        ),
    ]

    return build_index_snapshot(
        documents=documents,
        chunker=Chunker(),
        tokenizer=Tokenizer(),
    )


def test_bm25_ranks_relevant_chunk_first() -> None:
    index_snapshot = build_test_index()

    ranked_chunks = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["rare", "retrieval"],
        top_k=5,
    )

    assert ranked_chunks[0].chunk.document_id == "document-rare"
    assert ranked_chunks[0].score > 0


def test_bm25_supports_indonesian_query_tokens() -> None:
    index_snapshot = build_test_index()

    ranked_chunks = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["pencarian", "dokumen"],
        top_k=5,
    )

    assert ranked_chunks[0].chunk.document_id == "document-indonesian"


def test_bm25_returns_empty_for_unknown_tokens() -> None:
    index_snapshot = build_test_index()

    ranked_chunks = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["unknown"],
        top_k=5,
    )

    assert ranked_chunks == []


def test_bm25_respects_top_k() -> None:
    index_snapshot = build_test_index()

    ranked_chunks = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["document"],
        top_k=1,
    )

    assert len(ranked_chunks) == 1


def test_bm25_deduplicates_repeated_query_tokens() -> None:
    index_snapshot = build_test_index()

    repeated_token_score = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["rare", "rare"],
        top_k=1,
    )[0].score
    single_token_score = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["rare"],
        top_k=1,
    )[0].score

    assert repeated_token_score == single_token_score


def test_bm25_orders_equal_scores_deterministically() -> None:
    index_snapshot = build_test_index()

    first_result = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["document"],
        top_k=5,
    )
    second_result = rank_chunks(
        index_snapshot=index_snapshot,
        query_tokens=["document"],
        top_k=5,
    )

    assert [item.chunk.chunk_id for item in first_result] == [
        item.chunk.chunk_id for item in second_result
    ]


@pytest.mark.parametrize(
    ("top_k", "k1", "b"),
    [
        (0, 1.5, 0.75),
        (-1, 1.5, 0.75),
        (5, 0, 0.75),
        (5, 1.5, -0.1),
        (5, 1.5, 1.1),
    ],
)
def test_bm25_rejects_invalid_parameters(
    top_k: int,
    k1: float,
    b: float,
) -> None:
    with pytest.raises(ValueError):
        rank_chunks(
            index_snapshot=build_test_index(),
            query_tokens=["search"],
            top_k=top_k,
            k1=k1,
            b=b,
        )

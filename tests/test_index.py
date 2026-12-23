from app.chunker import Chunker
from app.index import build_index_snapshot
from app.models import DocumentRecord, IndexSnapshot
from app.tokenizer import Tokenizer


def build_test_index() -> IndexSnapshot:
    documents = [
        DocumentRecord(
            document_id="document-english",
            file_name="english.txt",
            source_text="Offline search uses a local index.",
        ),
        DocumentRecord(
            document_id="document-indonesian",
            file_name="indonesian.txt",
            source_text="Pencarian dokumen berjalan secara offline.",
        ),
    ]

    return build_index_snapshot(
        documents=documents,
        chunker=Chunker(max_characters=800, overlap_characters=150),
        tokenizer=Tokenizer(),
    )


def test_index_stores_documents_and_chunks() -> None:
    index_snapshot = build_test_index()

    assert set(index_snapshot.documents) == {
        "document-english",
        "document-indonesian",
    }
    assert index_snapshot.total_chunks == 2
    assert set(index_snapshot.chunks) == {
        "document-english:0000",
        "document-indonesian:0000",
    }


def test_index_builds_token_postings_with_term_frequency() -> None:
    index_snapshot = build_test_index()

    offline_postings = index_snapshot.postings["offline"]

    assert offline_postings == {
        "document-english:0000": 1,
        "document-indonesian:0000": 1,
    }
    assert index_snapshot.document_frequency["offline"] == 2


def test_index_preserves_exact_chunk_offsets() -> None:
    index_snapshot = build_test_index()

    for chunk_record in index_snapshot.chunks.values():
        document_record = index_snapshot.documents[chunk_record.document_id]

        assert (
            document_record.source_text[
                chunk_record.char_start:chunk_record.char_end
            ]
            == chunk_record.text
        )


def test_index_tracks_average_chunk_length() -> None:
    index_snapshot = build_test_index()

    total_token_count = sum(
        chunk_record.token_count
        for chunk_record in index_snapshot.chunks.values()
    )

    assert index_snapshot.average_chunk_length == (
        total_token_count / index_snapshot.total_chunks
    )


def test_empty_document_collection_returns_empty_index() -> None:
    index_snapshot = build_index_snapshot(
        documents=[],
        chunker=Chunker(),
        tokenizer=Tokenizer(),
    )

    assert index_snapshot == IndexSnapshot.empty()

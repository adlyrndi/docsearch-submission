import hashlib
from pathlib import Path

import pytest

from app.errors import DomainError
from app.loader import DocumentLoader


def test_loader_reads_supported_files_and_reports_unsupported_files(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.md").write_text(
        "Offline document search.",
        encoding="utf-8",
    )
    (tmp_path / "notes.txt").write_text(
        "Pencarian dokumen lokal.",
        encoding="utf-8",
    )
    (tmp_path / "ignored.csv").write_text(
        "This file is not supported.",
        encoding="utf-8",
    )
    loader = DocumentLoader(tmp_path)

    documents, skipped_files = loader.load_folder(".")

    assert [document.file_name for document in documents] == [
        "notes.md",
        "notes.txt",
    ]
    assert [document.source_text for document in documents] == [
        "Offline document search.",
        "Pencarian dokumen lokal.",
    ]
    assert skipped_files[0].file_name == "ignored.csv"
    assert skipped_files[0].reason == "unsupported_extension"


def test_loader_creates_stable_id_from_relative_file_path(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.md").write_text("Document text.", encoding="utf-8")
    loader = DocumentLoader(tmp_path)

    documents, _ = loader.load_folder(".")

    expected_document_id = hashlib.sha256(
        "notes.md".encode("utf-8")
    ).hexdigest()
    assert documents[0].document_id == expected_document_id


def test_loader_decodes_utf8_bom_and_preserves_decoded_text(
    tmp_path: Path,
) -> None:
    (tmp_path / "bom.txt").write_bytes(b"\xef\xbb\xbfOffline text.")
    loader = DocumentLoader(tmp_path)

    documents, _ = loader.load_folder(".")

    assert documents[0].source_text == "Offline text."


@pytest.mark.parametrize(
    ("relative_folder_path", "expected_code"),
    [("../outside", "PATH_NOT_ALLOWED"), ("missing", "FOLDER_NOT_FOUND")],
)
def test_loader_rejects_invalid_folders(
    tmp_path: Path,
    relative_folder_path: str,
    expected_code: str,
) -> None:
    loader = DocumentLoader(tmp_path)

    with pytest.raises(DomainError) as error:
        loader.load_folder(relative_folder_path)

    assert error.value.code == expected_code


@pytest.mark.parametrize(
    ("file_name", "file_bytes", "expected_code"),
    [
        ("large.txt", b"x" * 11, "FILE_TOO_LARGE"),
        ("binary.txt", b"text\x00binary", "BINARY_FILE"),
        ("invalid.txt", b"\xff\xfe", "INVALID_TEXT_ENCODING"),
    ],
)
def test_loader_rejects_invalid_supported_files(
    tmp_path: Path,
    file_name: str,
    file_bytes: bytes,
    expected_code: str,
) -> None:
    (tmp_path / file_name).write_bytes(file_bytes)
    loader = DocumentLoader(tmp_path, max_file_bytes=10)

    with pytest.raises(DomainError) as error:
        loader.load_folder(".")

    assert error.value.code == expected_code

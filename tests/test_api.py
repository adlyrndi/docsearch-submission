from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def create_test_client(sample_directory: Path) -> TestClient:
    test_settings = Settings(data_directory=sample_directory)
    return TestClient(create_app(test_settings))


def test_api_supports_ingest_search_document_and_health(
    tmp_path: Path,
) -> None:
    (tmp_path / "english.txt").write_text(
        "Offline search uses a local index for retrieval.",
        encoding="utf-8",
    )
    (tmp_path / "indonesian.txt").write_text(
        "Pencarian dokumen berjalan secara offline.",
        encoding="utf-8",
    )

    client = create_test_client(tmp_path)

    ingest_response = client.post("/ingest", json={"path": "."})

    assert ingest_response.status_code == 200
    assert ingest_response.json()["documents_indexed"] == 2
    assert ingest_response.json()["chunks_indexed"] == 2

    search_response = client.get(
        "/search",
        params={"q": "offline search", "k": 5},
    )

    assert search_response.status_code == 200
    search_result = search_response.json()["results"][0]
    assert search_result["file_name"] == "english.txt"
    assert search_result["score"] > 0

    document_response = client.get(
        f"/documents/{search_result['document_id']}"
    )

    assert document_response.status_code == 200
    document_body = document_response.json()
    assert document_body["text"][
        search_result["char_start"]:search_result["char_end"]
    ]

    health_response = client.get("/health")

    assert health_response.status_code == 200
    assert health_response.json() == {
        "status": "ok",
        "documents": 2,
        "chunks": 2,
    }


def test_api_exposes_swagger_documentation(tmp_path: Path) -> None:
    client = create_test_client(tmp_path)

    response = client.get("/docs")

    assert response.status_code == 200
    assert "DocSearch Lite" in response.text


def test_api_returns_consistent_errors(tmp_path: Path) -> None:
    client = create_test_client(tmp_path)

    empty_query_response = client.get(
        "/search",
        params={"q": "!!!"},
    )

    assert empty_query_response.status_code == 400
    assert empty_query_response.json()["error"]["code"] == "EMPTY_QUERY"

    missing_document_response = client.get("/documents/unknown")

    assert missing_document_response.status_code == 404
    assert (
        missing_document_response.json()["error"]["code"]
        == "DOCUMENT_NOT_FOUND"
    )


def test_api_rejects_path_outside_data_directory(tmp_path: Path) -> None:
    client = create_test_client(tmp_path)

    response = client.post("/ingest", json={"path": "../outside"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "PATH_NOT_ALLOWED"

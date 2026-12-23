from __future__ import annotations

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.chunker import Chunker
from app.config import Settings
from app.errors import DomainError
from app.loader import DocumentLoader
from app.schemas import (
    DocumentResponse,
    ErrorDetail,
    ErrorResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
    SearchResponse,
    SearchResultResponse,
    SkippedFileResponse,
)
from app.service import SearchService
from app.tokenizer import Tokenizer


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or Settings.from_environment()
    document_loader = DocumentLoader(
        data_directory=active_settings.data_directory,
        max_file_bytes=active_settings.max_file_bytes,
    )
    search_service = SearchService(
        document_loader=document_loader,
        chunker=Chunker(),
        tokenizer=Tokenizer(),
        settings=active_settings,
    )

    app = FastAPI(
        title="DocSearch Lite",
        version="0.1.0",
        docs_url=None,
        redoc_url=None,
    )
    app.state.search_service = search_service

    @app.exception_handler(DomainError)
    async def handle_domain_error(
        _request: Request,
        error: DomainError,
    ) -> JSONResponse:
        response_body = ErrorResponse(
            error=ErrorDetail(code=error.code, message=error.message)
        )
        return JSONResponse(
            status_code=error.status_code,
            content=response_body.model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request,
        error: RequestValidationError,
    ) -> JSONResponse:
        message = "; ".join(item["msg"] for item in error.errors())
        response_body = ErrorResponse(
            error=ErrorDetail(code="INVALID_REQUEST", message=message)
        )
        return JSONResponse(
            status_code=400,
            content=response_body.model_dump(),
        )

    @app.post("/ingest", response_model=IngestResponse)
    async def ingest_documents(
        request_body: IngestRequest,
    ) -> IngestResponse:
        ingest_result = search_service.ingest(request_body.path)
        return IngestResponse(
            documents_indexed=ingest_result.documents_indexed,
            chunks_indexed=ingest_result.chunks_indexed,
            skipped=[
                SkippedFileResponse(
                    file=skipped_file.file_name,
                    reason=skipped_file.reason,
                )
                for skipped_file in ingest_result.skipped_files
            ],
        )

    @app.get("/search", response_model=SearchResponse)
    async def search_documents(
        q: str = Query(..., min_length=1, max_length=500),
        k: int = Query(5, ge=1, le=50),
    ) -> SearchResponse:
        ranked_chunks = search_service.search(query=q, top_k=k)
        search_results: list[SearchResultResponse] = []

        for ranked_chunk in ranked_chunks:
            chunk_record = ranked_chunk.chunk
            document_record = search_service.get_document(
                chunk_record.document_id
            )
            search_results.append(
                SearchResultResponse(
                    chunk_id=chunk_record.chunk_id,
                    document_id=chunk_record.document_id,
                    file_name=document_record.file_name,
                    snippet=search_service.create_snippet(
                        chunk_text=chunk_record.text,
                        query=q,
                    ),
                    score=round(ranked_chunk.score, 8),
                    char_start=chunk_record.char_start,
                    char_end=chunk_record.char_end,
                )
            )

        return SearchResponse(query=q, results=search_results)

    @app.get(
        "/documents/{document_id}",
        response_model=DocumentResponse,
    )
    async def get_document(document_id: str) -> DocumentResponse:
        document_record = search_service.get_document(document_id)
        return DocumentResponse(
            id=document_record.document_id,
            file_name=document_record.file_name,
            size_bytes=document_record.size_bytes,
            char_count=document_record.char_count,
            chunk_count=search_service.get_chunk_count(document_id),
            text=document_record.source_text,
        )

    @app.get("/health", response_model=HealthResponse)
    async def get_health() -> HealthResponse:
        document_count, chunk_count = search_service.get_index_size()
        return HealthResponse(
            status="ok",
            documents=document_count,
            chunks=chunk_count,
        )

    return app


app = create_app()

from __future__ import annotations

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    path: str = Field(min_length=1, max_length=500)


class SkippedFileResponse(BaseModel):
    file: str
    reason: str


class IngestResponse(BaseModel):
    documents_indexed: int
    chunks_indexed: int
    skipped: list[SkippedFileResponse]


class SearchResultResponse(BaseModel):
    chunk_id: str
    document_id: str
    file_name: str
    snippet: str
    score: float
    char_start: int
    char_end: int


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultResponse]


class DocumentResponse(BaseModel):
    id: str
    file_name: str
    size_bytes: int
    char_count: int
    chunk_count: int
    text: str


class HealthResponse(BaseModel):
    status: str
    documents: int
    chunks: int


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail

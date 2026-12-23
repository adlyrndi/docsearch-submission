from __future__ import annotations

import hashlib
from pathlib import Path

from app.errors import DomainError
from app.models import DocumentRecord, SkippedFile


class DocumentLoader:

    SUPPORTED_EXTENSIONS = frozenset({".txt"})

    def __init__(
        self,
        data_directory: Path,
        max_file_bytes: int = 1_048_576,
    ) -> None:
        if max_file_bytes <= 0:
            raise ValueError("max_file_bytes must be positive")

        self.data_directory = data_directory.resolve()
        self.max_file_bytes = max_file_bytes

    def load_folder(
        self,
        relative_folder_path: str,
    ) -> tuple[list[DocumentRecord], list[SkippedFile]]:
        folder_path = self._resolve_folder(relative_folder_path)
        document_records: list[DocumentRecord] = []
        skipped_files: list[SkippedFile] = []

        try:
            candidate_files = sorted(
                folder_path.iterdir(),
                key=lambda path: path.name.casefold(),
            )
        except OSError as error:
            raise DomainError(
                code="FOLDER_UNREADABLE",
                message="The requested folder cannot be read.",
                status_code=422,
            ) from error

        for candidate_path in candidate_files:
            resolved_candidate_path = self._resolve_inside_data_directory(
                candidate_path
            )
            if not resolved_candidate_path.is_file():
                continue

            file_extension = resolved_candidate_path.suffix.casefold()
            if file_extension not in self.SUPPORTED_EXTENSIONS:
                skipped_files.append(
                    SkippedFile(
                        file_name=candidate_path.name,
                        reason="unsupported_extension",
                    )
                )
                continue

            document_records.append(
                self._load_document(
                    resolved_file_path=resolved_candidate_path,
                    display_file_name=candidate_path.name,
                )
            )

        return document_records, skipped_files

    def _resolve_folder(self, relative_folder_path: str) -> Path:
        requested_path = Path(relative_folder_path)
        if not relative_folder_path.strip() or requested_path.is_absolute():
            raise DomainError(
                code="PATH_NOT_ALLOWED",
                message="Path must be a non-empty relative path.",
                status_code=400,
            )

        folder_path = self._resolve_inside_data_directory(
            self.data_directory / requested_path
        )
        if not folder_path.exists() or not folder_path.is_dir():
            raise DomainError(
                code="FOLDER_NOT_FOUND",
                message="The requested folder does not exist.",
                status_code=404,
            )
        return folder_path

    def _resolve_inside_data_directory(self, path: Path) -> Path:
        try:
            resolved_path = path.resolve()
        except OSError as error:
            raise DomainError(
                code="PATH_NOT_ALLOWED",
                message="The requested path cannot be resolved safely.",
                status_code=400,
            ) from error

        if not resolved_path.is_relative_to(self.data_directory):
            raise DomainError(
                code="PATH_NOT_ALLOWED",
                message="The requested path is outside DATA_DIR.",
                status_code=400,
            )
        return resolved_path

    def _load_document(
        self,
        resolved_file_path: Path,
        display_file_name: str,
    ) -> DocumentRecord:
        try:
            file_size_bytes = resolved_file_path.stat().st_size
        except OSError as error:
            raise DomainError(
                code="FILE_UNREADABLE",
                message=f"Unable to inspect file: {display_file_name}",
                status_code=422,
            ) from error

        if file_size_bytes > self.max_file_bytes:
            raise DomainError(
                code="FILE_TOO_LARGE",
                message=f"File exceeds the maximum size: {display_file_name}",
                status_code=413,
            )

        try:
            file_bytes = resolved_file_path.read_bytes()
        except OSError as error:
            raise DomainError(
                code="FILE_UNREADABLE",
                message=f"Unable to read file: {display_file_name}",
                status_code=422,
            ) from error

        if b"\x00" in file_bytes:
            raise DomainError(
                code="BINARY_FILE",
                message=f"Binary file is not supported: {display_file_name}",
                status_code=422,
            )

        try:
            source_text = file_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise DomainError(
                code="INVALID_TEXT_ENCODING",
                message=f"File must be valid UTF-8: {display_file_name}",
                status_code=422,
            ) from error

        relative_file_path = resolved_file_path.relative_to(
            self.data_directory
        ).as_posix()
        document_id = hashlib.sha256(
            relative_file_path.encode("utf-8")
        ).hexdigest()

        return DocumentRecord(
            document_id=document_id,
            file_name=display_file_name,
            source_text=source_text,
            size_bytes=file_size_bytes,
            char_count=len(source_text),
        )

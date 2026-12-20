from dataclasses import dataclass
from pathlib import Path

from app.core.config import Settings, get_settings
from app.core.errors import StorageError, ValidationFailedError
from app.utils.security import (
    assert_inside_root,
    generate_stored_filename,
    sanitize_filename,
)


@dataclass
class StoredFile:
    stored_filename: str
    storage_path: str
    file_size: int


class StorageService:
    """Local storage for resume PDFs. Only file path/metadata is stored in the DB."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.root = Path(self.settings.resume_storage_path).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _validate(self, original_filename: str, content: bytes) -> None:
        original_filename = sanitize_filename(original_filename)
        ext = Path(original_filename).suffix.lower()
        if ext not in self.settings.allowed_extensions:
            raise ValidationFailedError(
                f"Unsupported file type '{ext}'. Allowed: {', '.join(self.settings.allowed_extensions)}"
            )
        if not content:
            raise ValidationFailedError("Uploaded file is empty")
        if len(content) > self.settings.max_resume_size_bytes:
            raise ValidationFailedError(
                f"File exceeds the {self.settings.max_resume_size_mb} MB limit"
            )

    def save(self, original_filename: str, content: bytes) -> StoredFile:
        self._validate(original_filename, content)
        stored_filename = generate_stored_filename(original_filename)
        target = self.root / stored_filename
        try:
            assert_inside_root(self.root, target)
            target.write_bytes(content)
        except ValueError as exc:
            raise ValidationFailedError("Unsafe storage path") from exc
        except OSError as exc:
            raise StorageError(f"Failed to write resume to storage: {exc}") from exc
        return StoredFile(
            stored_filename=stored_filename,
            storage_path=str(target),
            file_size=len(content),
        )

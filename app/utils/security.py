import re
import uuid
from pathlib import Path, PurePosixPath, PureWindowsPath


def sanitize_filename(filename: str) -> str:
    """Strip directory components and unsafe characters from a filename."""
    basename = Path(filename.replace("\\", "/")).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", basename)
    cleaned = re.sub(r"_+", "_", cleaned).strip("._")
    if not cleaned:
        cleaned = "resume.pdf"
    return cleaned


def generate_stored_filename(original_filename: str) -> str:
    """Create a unique, safe storage filename preserving the original extension."""
    ext = Path(original_filename).suffix.lower()
    if not ext or len(ext) > 10:
        ext = ".pdf"
    return f"{uuid.uuid4().hex}{ext}"


def is_safe_relative_path(path: str) -> bool:
    """Reject absolute paths (POSIX or Windows drive/UNC) and path-traversal attempts."""
    p = PurePosixPath(path.replace("\\", "/"))
    if p.is_absolute():
        return False
    if ".." in p.parts:
        return False
    if PureWindowsPath(path).is_absolute():
        return False
    return True


def assert_inside_root(root: Path, path: Path) -> None:
    """Raise if `path` is not contained within `root` (path traversal guard)."""
    resolved_root = root.resolve()
    resolved_path = path.resolve()
    if resolved_root not in resolved_path.parents and resolved_path != resolved_root:
        raise ValueError("Path traversal detected")

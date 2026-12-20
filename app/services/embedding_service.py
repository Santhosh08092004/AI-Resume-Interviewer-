import hashlib
import math
import threading
from typing import Any

from app.core.config import Settings, get_settings
from app.core.errors import ExternalServiceUnavailableError, UpstreamError

_MODEL_CACHE: dict[str, Any] = {}
_MODEL_LOCK = threading.Lock()


def _load_sentence_transformer(model_name: str) -> Any:
    """Load a sentence-transformers model once per process and reuse it.

    The model is downloaded automatically on first use and cached both on disk
    (Hugging Face cache) and in memory for the lifetime of the process.
    """
    cached = _MODEL_CACHE.get(model_name)
    if cached is not None:
        return cached
    with _MODEL_LOCK:
        if model_name in _MODEL_CACHE:
            return _MODEL_CACHE[model_name]
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise ExternalServiceUnavailableError(
                "sentence-transformers is not installed. Run: pip install sentence-transformers"
            ) from exc
        try:
            model = SentenceTransformer(model_name)
        except Exception as exc:
            raise UpstreamError(
                f"Failed to load Hugging Face embedding model '{model_name}': {exc}"
            ) from exc
        _MODEL_CACHE[model_name] = model
        return model


class EmbeddingService:
    """Local embeddings via sentence-transformers, with an offline mock for tests."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._provider = self.settings.embedding_provider.lower()

    @property
    def dimension(self) -> int:
        """Real embedding dimension produced by the configured provider/model."""
        if self._provider == "mock":
            return self.settings.embedding_dim
        model = _load_sentence_transformer(self.settings.embedding_model)
        if hasattr(model, "get_embedding_dimension"):
            return model.get_embedding_dimension()
        return model.get_sentence_embedding_dimension()

    def embed(self, text: str) -> list[float]:
        if self._provider == "huggingface":
            return self._embed_huggingface([text])[0]
        if self._provider == "mock":
            return self._embed_mock(text)
        raise ExternalServiceUnavailableError(
            f"Unsupported embedding provider: {self.settings.embedding_provider}"
        )

    def embed_many(self, texts: list[str]) -> list[list[float]]:
        if self._provider == "huggingface":
            return self._embed_huggingface(texts)
        return [self._embed_mock(text) for text in texts]

    def _embed_huggingface(self, texts: list[str]) -> list[list[float]]:
        model = _load_sentence_transformer(self.settings.embedding_model)
        try:
            vectors = model.encode(
                texts,
                normalize_embeddings=True,
                convert_to_numpy=True,
            )
        except Exception as exc:
            raise UpstreamError(
                f"Embedding failed with model '{self.settings.embedding_model}': {exc}"
            ) from exc
        return [[float(value) for value in vector] for vector in vectors]

    def _embed_mock(self, text: str) -> list[float]:
        """Deterministic, locally-computed vector (no network, no model). For tests/dev."""
        dim = self.settings.embedding_dim
        vector = [0.0] * dim
        tokens = [t for t in _tokenize(text) if t]
        if not tokens:
            tokens = ["<empty>"]
        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[idx] += sign * (1.0 + int.from_bytes(digest[5:7], "big") / 65535.0)
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [v / norm for v in vector]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a)) or 1.0
    norm_b = math.sqrt(sum(y * y for y in b)) or 1.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def _tokenize(text: str) -> list[str]:
    import re

    return re.findall(r"[a-zA-Z0-9_+#.\-]+", text.lower())

from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from app.core.config import Settings, get_settings
from app.core.errors import UpstreamError
from app.services.embedding_service import EmbeddingService


@dataclass
class StoredChunk:
    text: str
    section: str


class QdrantService:
    """Vector store for candidate profile chunks. Every search is scoped to candidate_id."""

    def __init__(
        self,
        settings: Settings | None = None,
        embedding_service: EmbeddingService | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.embeddings = embedding_service or EmbeddingService(self.settings)
        self.collection = self.settings.qdrant_collection
        try:
            self.client = QdrantClient(
                url=self.settings.qdrant_url,
                api_key=self.settings.qdrant_api_key or None,
            )
        except Exception as exc:
            raise UpstreamError(f"Qdrant client init failed: {exc}") from exc

    def ensure_collection(self) -> None:
        try:
            exists = self.client.collection_exists(self.collection)
            if not exists:
                self.client.create_collection(
                    collection_name=self.collection,
                    vectors_config=qm.VectorParams(
                        size=self.embeddings.dimension, distance=qm.Distance.COSINE
                    ),
                )
        except Exception as exc:
            raise UpstreamError(f"Qdrant ensure_collection failed: {exc}") from exc

    def index_candidate(
        self,
        candidate_id: str,
        resume_id: str,
        chunks: list[StoredChunk],
    ) -> int:
        """Embed chunks and upsert them, all tagged with candidate_id/resume_id."""
        self.ensure_collection()
        texts = [chunk.text for chunk in chunks]
        if not texts:
            return 0
        try:
            vectors = self.embeddings.embed_many(texts)
        except Exception as exc:
            raise UpstreamError(f"Embedding failed for candidate indexing: {exc}") from exc

        points = [
            qm.PointStruct(
                id=hash_point_id(candidate_id, index),
                vector=vector,
                payload={
                    "candidate_id": candidate_id,
                    "resume_id": resume_id,
                    "section": chunk.section,
                    "text": chunk.text,
                },
            )
            for index, (chunk, vector) in enumerate(zip(chunks, vectors))
        ]
        try:
            self.client.upsert(collection_name=self.collection, points=points)
        except Exception as exc:
            raise UpstreamError(f"Qdrant upsert failed: {exc}") from exc
        return len(points)

    def search(
        self,
        candidate_id: str,
        query_text: str,
        limit: int = 5,
    ) -> list[dict]:
        """Semantic search restricted to a single candidate's chunks."""
        self.ensure_collection()
        try:
            vector = self.embeddings.embed(query_text)
        except Exception as exc:
            raise UpstreamError(f"Embedding failed for search: {exc}") from exc

        query_filter = qm.Filter(
            must=[
                qm.FieldCondition(
                    key="candidate_id",
                    match=qm.MatchValue(value=candidate_id),
                )
            ]
        )
        try:
            result = self.client.query_points(
                collection_name=self.collection,
                query=vector,
                query_filter=query_filter,
                limit=limit,
                with_payload=True,
            )
        except Exception as exc:
            raise UpstreamError(f"Qdrant search failed: {exc}") from exc

        hits = []
        for point in result.points:
            payload = point.payload or {}
            hits.append(
                {
                    "score": point.score,
                    "section": payload.get("section"),
                    "text": payload.get("text"),
                    "candidate_id": payload.get("candidate_id"),
                    "resume_id": payload.get("resume_id"),
                }
            )
        return hits

    def delete_candidate(self, candidate_id: str) -> None:
        query_filter = qm.Filter(
            must=[
                qm.FieldCondition(
                    key="candidate_id",
                    match=qm.MatchValue(value=candidate_id),
                )
            ]
        )
        try:
            self.client.delete(
                collection_name=self.collection,
                points_selector=qm.FilterSelector(filter=query_filter),
            )
        except Exception as exc:
            raise UpstreamError(f"Qdrant delete failed: {exc}") from exc

    def health(self) -> dict:
        try:
            collections = self.client.get_collections().collections
            return {"connected": True, "collections": [c.name for c in collections]}
        except Exception as exc:
            raise UpstreamError(f"Qdrant health check failed: {exc}") from exc


def hash_point_id(candidate_id: str, index: int) -> int:
    import hashlib

    digest = hashlib.md5(f"{candidate_id}:{index}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big", signed=False)

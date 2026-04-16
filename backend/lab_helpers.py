"""Helper module available to lab exercises.

Provides a patched Weaviate collection that adds near_text support
via local sentence-transformers when the Weaviate instance doesn't have
a text2vec module installed.
"""

from sentence_transformers import SentenceTransformer
import weaviate
from weaviate.classes.query import MetadataQuery, Filter
from weaviate.classes.config import Property, DataType, Configure

# Global model instance
_model = None

def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed(text: str) -> list[float]:
    """Convert text to a 384-dim embedding vector."""
    return _get_model().encode(text, show_progress_bar=False).tolist()


def embed_batch(texts: list[str]) -> list[list[float]]:
    """Convert a batch of texts to embedding vectors."""
    return _get_model().encode(texts, show_progress_bar=False).tolist()


class SmartCollection:
    """Wraps a Weaviate collection to add near_text via local embeddings."""

    def __init__(self, collection):
        self._col = collection
        self.config = collection.config
        self.batch = collection.batch
        self.aggregate = collection.aggregate

    @property
    def query(self):
        return _SmartQuery(self._col)


class _SmartQuery:
    def __init__(self, collection):
        self._col = collection

    def near_text(self, query, limit=5, filters=None, return_metadata=None):
        """Semantic search using local embeddings."""
        vec = embed(query)
        return self._col.query.near_vector(
            near_vector=vec,
            limit=limit,
            filters=filters,
            return_metadata=return_metadata,
        )

    def near_vector(self, **kwargs):
        return self._col.query.near_vector(**kwargs)

    def hybrid(self, query, limit=5, alpha=0.5, return_metadata=None, vector=None, **kwargs):
        if vector is None:
            vector = embed(query)
        return self._col.query.hybrid(
            query=query,
            vector=vector,
            limit=limit,
            alpha=alpha,
            return_metadata=return_metadata,
            **kwargs,
        )

    def bm25(self, **kwargs):
        return self._col.query.bm25(**kwargs)

    def fetch_objects(self, **kwargs):
        return self._col.query.fetch_objects(**kwargs)

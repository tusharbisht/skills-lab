import weaviate
import weaviate.classes as wvc
from weaviate.classes.config import Property, DataType, Configure
from weaviate.classes.query import Filter, MetadataQuery
import os
import json
import numpy as np

WEAVIATE_URL = os.getenv("WEAVIATE_URL", "http://localhost:8080")
COLLECTION_NAME = "InsuranceClaim"

# --- Local embedding model (loaded lazily) ---
_embedding_model = None

def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model

def embed_texts(texts: list[str]) -> list[list[float]]:
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()

def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]


SCHEMA_PROPERTIES = [
    Property(name="claim_id", data_type=DataType.TEXT),
    Property(name="description", data_type=DataType.TEXT),
    Property(name="claim_type", data_type=DataType.TEXT),
    Property(name="sub_type", data_type=DataType.TEXT),
    Property(name="amount", data_type=DataType.NUMBER),
    Property(name="status", data_type=DataType.TEXT),
    Property(name="region", data_type=DataType.TEXT),
    Property(name="date_filed", data_type=DataType.TEXT),
    Property(name="policyholder_type", data_type=DataType.TEXT),
    Property(name="priority", data_type=DataType.TEXT),
]


def get_client() -> weaviate.WeaviateClient:
    client = weaviate.connect_to_local(
        host=WEAVIATE_URL.replace("http://", "").replace("https://", "").split(":")[0],
        port=int(WEAVIATE_URL.split(":")[-1]) if ":" in WEAVIATE_URL.split("//")[-1] else 8080,
    )
    return client


def create_schema(client: weaviate.WeaviateClient):
    if client.collections.exists(COLLECTION_NAME):
        return {"status": "exists", "message": f"Collection '{COLLECTION_NAME}' already exists"}

    client.collections.create(
        name=COLLECTION_NAME,
        vectorizer_config=Configure.Vectorizer.none(),
        properties=SCHEMA_PROPERTIES,
    )
    return {"status": "created", "message": f"Collection '{COLLECTION_NAME}' created successfully"}


def add_property(client: weaviate.WeaviateClient, name: str, data_type: str = "text"):
    dt_map = {
        "text": DataType.TEXT,
        "number": DataType.NUMBER,
        "int": DataType.INT,
        "boolean": DataType.BOOL,
        "date": DataType.DATE,
    }
    dt = dt_map.get(data_type, DataType.TEXT)
    collection = client.collections.get(COLLECTION_NAME)
    collection.config.add_property(Property(name=name, data_type=dt))
    return {"status": "added", "property": name, "data_type": data_type}


def load_claims(client: weaviate.WeaviateClient, claims: list[dict]):
    collection = client.collections.get(COLLECTION_NAME)

    # Compute embeddings for all descriptions
    descriptions = [c.get("description", "") for c in claims]
    print("  Computing embeddings for all claims...")
    vectors = embed_texts(descriptions)

    with collection.batch.dynamic() as batch:
        for claim, vec in zip(claims, vectors):
            batch.add_object(properties=claim, vector=vec)

    failed = collection.batch.failed_objects
    return {
        "status": "loaded",
        "total": len(claims),
        "failed": len(failed) if failed else 0,
    }


def get_object_count(client: weaviate.WeaviateClient) -> int:
    collection = client.collections.get(COLLECTION_NAME)
    result = collection.aggregate.over_all(total_count=True)
    return result.total_count


def semantic_search(client: weaviate.WeaviateClient, query: str, limit: int = 5, filters: dict | None = None):
    collection = client.collections.get(COLLECTION_NAME)

    # Embed the query locally
    query_vector = embed_text(query)

    wv_filter = None
    if filters:
        conditions = []
        for key, value in filters.items():
            if key == "amount_gte":
                conditions.append(Filter.by_property("amount").greater_or_equal(value))
            elif key == "amount_lte":
                conditions.append(Filter.by_property("amount").less_or_equal(value))
            else:
                conditions.append(Filter.by_property(key).equal(value))
        if len(conditions) == 1:
            wv_filter = conditions[0]
        elif len(conditions) > 1:
            wv_filter = Filter.all_of(conditions)

    result = collection.query.near_vector(
        near_vector=query_vector,
        limit=limit,
        filters=wv_filter,
        return_metadata=MetadataQuery(distance=True, certainty=True),
    )

    items = []
    for obj in result.objects:
        item = dict(obj.properties)
        item["_distance"] = obj.metadata.distance
        item["_certainty"] = obj.metadata.certainty
        items.append(item)
    return items


def hybrid_search(client: weaviate.WeaviateClient, query: str, limit: int = 5, alpha: float = 0.5):
    collection = client.collections.get(COLLECTION_NAME)

    query_vector = embed_text(query)

    result = collection.query.hybrid(
        query=query,
        vector=query_vector,
        limit=limit,
        alpha=alpha,
        return_metadata=MetadataQuery(score=True),
    )
    items = []
    for obj in result.objects:
        item = dict(obj.properties)
        item["_score"] = obj.metadata.score
        items.append(item)
    return items


def find_similar_claims(client: weaviate.WeaviateClient, claim_description: str, limit: int = 5):
    return semantic_search(client, claim_description, limit=limit)


def get_embeddings_2d(client: weaviate.WeaviateClient, limit: int = 100):
    """Get claims with their vectors, project to 2D using PCA."""
    collection = client.collections.get(COLLECTION_NAME)
    result = collection.query.fetch_objects(
        limit=limit,
        include_vector=True,
    )

    if not result.objects:
        return []

    vectors = []
    metadata = []
    for obj in result.objects:
        vec = obj.vector.get("default") if isinstance(obj.vector, dict) else obj.vector
        if vec:
            vectors.append(vec)
            metadata.append({
                "claim_id": obj.properties.get("claim_id", ""),
                "claim_type": obj.properties.get("claim_type", ""),
                "description": obj.properties.get("description", "")[:80],
            })

    if len(vectors) < 2:
        return []

    arr = np.array(vectors)
    arr_centered = arr - arr.mean(axis=0)
    cov = np.cov(arr_centered.T)
    eigenvalues, eigenvectors = np.linalg.eigh(cov)
    idx = eigenvalues.argsort()[::-1]
    top2 = eigenvectors[:, idx[:2]]
    projected = arr_centered @ top2

    pmin = projected.min(axis=0)
    pmax = projected.max(axis=0)
    prange = pmax - pmin
    prange[prange == 0] = 1
    normalized = (projected - pmin) / prange

    points = []
    for i, meta in enumerate(metadata):
        points.append({
            **meta,
            "x": float(normalized[i, 0]),
            "y": float(normalized[i, 1]),
        })
    return points


def reset_collection(client: weaviate.WeaviateClient):
    if client.collections.exists(COLLECTION_NAME):
        client.collections.delete(COLLECTION_NAME)
    create_schema(client)
    return {"status": "reset", "message": "Collection reset to clean state"}

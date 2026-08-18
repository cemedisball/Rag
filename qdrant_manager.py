
import os
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance

# เชื่อมต่อ Qdrant (Port 6333)
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
client = QdrantClient(QDRANT_HOST, port=6333)
COLLECTION_NAME = "hybrid_knowledge_base"

def init_qdrant():
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE),
        )

def save_vectors_to_qdrant(points_data):
    init_qdrant()
    # Batch Insert (เร็วกว่า loop)
    points = [
        PointStruct(id=p['id'], vector=p['vector'], payload=p['payload'])
        for p in points_data
    ]
    client.upsert(collection_name=COLLECTION_NAME, points=points)

def search_vectors_qdrant(query_vector, limit=5):
    init_qdrant()
    search_result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=limit
    ).points

    # แปลงผลลัพธ์กลับไปให้ app.py
    results = []
    for hit in search_result:
        content = hit.payload.get('content', '')
        category = hit.payload.get('category', '')
        results.append((content, category))
    return results
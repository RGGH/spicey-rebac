from qdrant_client.models import (Distance, PointStruct,
                                  VectorParams)
from common import qdrant, embed, COLLECTION

FILES = {
 "witness_statement": "The neighbour saw the fence moved in May.",
 "valuation_report": "The disputed land is valued at 40,000 pounds.",
 "trust_tax_advice": "Inheritance tax due on the orchard trust.",
}

if qdrant.collection_exists(COLLECTION):
    qdrant.delete_collection(COLLECTION)
qdrant.create_collection(COLLECTION, vectors_config=VectorParams(
    size=384, distance=Distance.COSINE))
qdrant.create_payload_index(COLLECTION, "doc_id", "keyword")
qdrant.upsert(COLLECTION, points=[
    PointStruct(id=i, vector=embed(text),
                payload={"doc_id": doc_id, "text": text})
    for i, (doc_id, text) in enumerate(FILES.items())])
print("Qdrant ready")

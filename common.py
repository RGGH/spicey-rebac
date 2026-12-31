from authzed.api.v1 import (InsecureClient, ObjectReference,
                            SubjectReference)
from fastembed import TextEmbedding
from qdrant_client import QdrantClient

spicedb = InsecureClient("localhost:50051", "devkey")
qdrant = QdrantClient("http://localhost:6333")
model = TextEmbedding("BAAI/bge-small-en-v1.5")  # 384 numbers
COLLECTION = "case_files"

def embed(text):
    return next(iter(model.embed([text]))).tolist()

def obj(ref):
    kind, id_ = ref.split(":")
    return ObjectReference(object_type=kind, object_id=id_)

def user(name):
    return SubjectReference(object=obj(f"user:{name}"))

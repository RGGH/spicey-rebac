from authzed.api.v1 import (CheckPermissionRequest, CheckPermissionResponse,
                            Consistency, LookupResourcesRequest)
from qdrant_client.models import FieldCondition, Filter, MatchAny

from common import COLLECTION, embed, obj, qdrant, spicedb, user


def quiet(message):
    pass


def allowed_files(name, log=quiet):
    log(f"SpiceDB LookupResources case_file view user:{name}")
    request = LookupResourcesRequest(
        resource_object_type="case_file", permission="view",
        subject=user(name),
        consistency=Consistency(fully_consistent=True))
    ids = [r.resource_object_id for r in spicedb.LookupResources(request)]
    log(f"SpiceDB allowed: {ids}")
    return ids


def can_view(name, doc_id, log=quiet):
    response = spicedb.CheckPermission(CheckPermissionRequest(
        resource=obj(f"case_file:{doc_id}"), permission="view",
        subject=user(name),
        consistency=Consistency(fully_consistent=True)))
    ok = (response.permissionship ==
          CheckPermissionResponse.PERMISSIONSHIP_HAS_PERMISSION)
    log(f"SpiceDB CheckPermission case_file:{doc_id} view user:{name} -> "
        f"{'ALLOWED' if ok else 'DENIED'}")
    return ok


def pre_filter_hits(name, question, k=3, log=quiet):
    ids = allowed_files(name, log)
    if not ids:
        return []
    log(f"Qdrant query limit={k} filter doc_id in {ids}")
    return qdrant.query_points(
        COLLECTION, query=embed(question), limit=k,
        query_filter=Filter(must=[FieldCondition(
            key="doc_id", match=MatchAny(any=ids))])).points


def post_filter_hits(name, question, k=3, log=quiet):
    log(f"Qdrant query limit={k * 4} (no filter)")
    hits = qdrant.query_points(COLLECTION, query=embed(question),
                               limit=k * 4).points
    return [h for h in hits if can_view(name, h.payload["doc_id"], log)][:k]


def pre_filter(name, question, k=3):
    return [h.payload["doc_id"] for h in pre_filter_hits(name, question, k)]


def post_filter(name, question, k=3):
    return [h.payload["doc_id"] for h in post_filter_hits(name, question, k)]


if __name__ == "__main__":
    for name in ["priya", "tom", "marcus", "dr_okafor"]:
        print(name, pre_filter(name, "What is the land worth?"))

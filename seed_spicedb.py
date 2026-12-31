from pathlib import Path
from authzed.api.v1 import (Relationship, RelationshipUpdate,
    SubjectReference, WriteRelationshipsRequest, WriteSchemaRequest)
from common import spicedb, obj

def update(line, op=RelationshipUpdate.OPERATION_TOUCH):
    left, right = line.split("@")
    resource, relation = left.split("#")
    subject, _, sub_relation = right.partition("#")
    return RelationshipUpdate(operation=op, relationship=Relationship(
        resource=obj(resource), relation=relation,
        subject=SubjectReference(object=obj(subject),
                                 optional_relation=sub_relation)))

if __name__ == "__main__":
    spicedb.WriteSchema(WriteSchemaRequest(
        schema=Path("schema.zed").read_text()))
    lines = Path("relationships.txt").read_text().split()
    spicedb.WriteRelationships(WriteRelationshipsRequest(
        updates=[update(line) for line in lines]))
    print("SpiceDB ready")

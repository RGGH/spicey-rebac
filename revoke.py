from authzed.api.v1 import WriteRelationshipsRequest
from common import spicedb
from seed_spicedb import update
from search import pre_filter

spicedb.WriteRelationships(WriteRelationshipsRequest(updates=[
    update("matter:harbour_v_oakes#screened@user:priya")]))

print(pre_filter("priya", "What is the land worth?"))  # []

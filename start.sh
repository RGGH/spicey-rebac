#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
unset PYTHONPATH   # keeps ROS packages out

docker rm -f spicedb qdrant >/dev/null 2>&1 || true
docker run -d --rm --name spicedb -p 50051:50051 authzed/spicedb serve --grpc-preshared-key devkey
docker run -d --rm --name qdrant -p 6333:6333 qdrant/qdrant
sleep 5

uv run seed_spicedb.py
uv run seed_qdrant.py
uv run streamlit run app.py

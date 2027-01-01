# Case file search: SpiceDB ReBAC + Qdrant + Ollama
## Permission Aware RAG

<img width="703" height="661" alt="Screenshot from 2027-01-01 11-19-05" src="https://github.com/user-attachments/assets/ea8b345b-eee9-4b3e-baa7-2e43e3a56162" />


## Layout
```
rebac-search/
├── README.md
├── pyproject.toml
├── app.py              Streamlit page
├── auth.py             four demo logins
├── rag.py              Ollama answer step
├── common.py           SpiceDB, Qdrant, embedding clients
├── search.py           pre-filter and post-filter search
├── schema.zed
├── relationships.txt
├── seed_spicedb.py
├── seed_qdrant.py
├── revoke.py
├── test_access.py
└── assets/avatars/     the four avatar images
```

## Setup
You need Docker, uv and Ollama.

1. Add avatars to `assets/avatars/`, named `priya`, `tom`, `marcus`, `dr_okafor` (`.png`, `.jpg`, `.jpeg` or `.webp`). An initial shows if one is missing.
2. Start SpiceDB (terminal 1): `docker run --rm -p 50051:50051 authzed/spicedb serve --grpc-preshared-key devkey`
3. Start Qdrant (terminal 2): `docker run --rm -p 6333:6333 qdrant/qdrant`
4. Get the model: `ollama pull qwen3:1.7b` (start `ollama serve` if it isn't running).
5. In the project folder:
```
uv sync
uv run seed_spicedb.py
uv run seed_qdrant.py
uv run streamlit run app.py
```

## Using it
Click a person to sign in, then search. Turn on **Use LLM** for an answer written from the permitted files only. The log shows the login, SpiceDB calls, Qdrant query and LLM prompt. The `zed` line is the command-line equivalent for reference; the app itself uses the Python gRPC client.

| Person | Password | Can view |
|---|---|---|
| priya | priya-demo-1 | witness_statement, valuation_report |
| tom | tom-demo-2 | nothing (screened) |
| marcus | marcus-demo-3 | all three |
| dr_okafor | okafor-demo-4 | valuation_report |

## How passwords work
SpiceDB has no user passwords. The app checks the username and password (`auth.py`), then asks SpiceDB about `user:<username>`. The app authenticates itself to SpiceDB with the shared key `devkey`.

This is a demo. Before real use: hash passwords or use an identity provider, stop logging secrets, use TLS and real keys.

## Other commands
- Tests (freshly seeded data): `uv run pytest`
- Screen Priya: `uv run revoke.py`, then search again. Restart SpiceDB and re-seed to undo.
- Another model: set `OLLAMA_MODEL`.

# deploy/

`docker-compose.yml` is the reference topology printed in Chapter 32. It is a
blueprint for the capstone you build, not a stack that starts as shipped: the
files it names are part of the exercise.

| Referenced by compose | Status | What to write |
|---|---|---|
| `deploy/api.Dockerfile` | you write it | image for `agentops.api.app` (FastAPI, streaming events) |
| `deploy/worker.Dockerfile` | you write it | image for `python -m agentops.worker` |
| `deploy/sandbox.Dockerfile` | you write it | minimal image for untrusted code execution |
| `deploy/init.sql` | you write it | schema for runs, checkpoints, leases, audit log, pgvector index |
| `deploy/otel.yaml` | you write it | OpenTelemetry collector pipeline |
| `agentops/api/app.py`, `agentops/worker.py` | you write them | API and worker entry points (Chapter 30 module map) |

What ships today: `agentops/api/authz.py` (principal authorisation, Chapter 32),
and the core, graph, tools, ingest, and eval modules used in Chapters 30 and 31.
Run their tests with `pytest -k "chapter_30 or chapter_31 or chapter_32"` or the
lab app: `streamlit run deploy/app.py`.

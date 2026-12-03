# CineGraph AI — Entertainment Discovery Agent

A production-oriented reference implementation of graph-grounded movie discovery, using native LangGraph, Neo4j, FastAPI and a browser UI. Optional OpenAI ranking is restricted to retrieved evidence IDs; deterministic rendering prevents the model from inventing movie facts.

## Quick start
Requires Docker Compose. Copy `.env.example` to `.env` and set a strong Neo4j password.

```sh
cp .env.example .env
# edit .env
docker compose up -d --build
docker compose exec api python -m app.ingest --demo
```
Open http://localhost:8000 or API documentation at http://localhost:8000/docs.
For a larger catalog, set `TMDB_TOKEN` (TMDB API read access token) in `.env`, recreate the API container, and run `docker compose exec api python -m app.ingest --pages 10`. Demo entries use separate IDs from TMDB; use a fresh database for real ingestion to avoid duplicate titles. Review TMDB terms and attribution requirements before commercial use.

## Architecture
```mermaid
flowchart LR
 UI --> API --> Plan --> Retrieve --> Expand --> Rank --> Synthesize --> API
 Retrieve --> Neo4j
 Expand --> Neo4j
 Synthesize --> Model[Optional LLM]
 TMDB --> Ingest --> Neo4j
```
Nodes: Movie, Person, Genre, Franchise. Relationships originate from Movie: ACTED_IN, DIRECTED_BY, HAS_GENRE, PART_OF. Full-text retrieval links query tokens to graph entities, then bounded two-hop traversal discovers related films. Ranking combines lexical overlap and graph evidence. Results include direct relationship facts and movie identifiers. This is lexical GraphRAG, not embedding/vector hybrid search. Related titles may be returned alongside direct matches; this version does not enforce strict Boolean constraints or exact role-specific filtering.

## API
```sh
curl -X POST http://localhost:8000/api/discover -H 'Content-Type: application/json' -d '{"question":"Movies starring Keanu Reeves"}'
```
Response: answer, results, mode, anchors. Try `John Wick franchise`, `Science Fiction`, `Lana Wachowski`, `Movies like The Matrix`.

## Tests
In a Python 3.12 virtual environment run `pip install -r requirements.txt` then `python -m pytest -q`. Includes mocked workflow tests, ranking, normalization fixture and no-results behavior. Syntax compilation was successful in the authoring environment; runtime tests could not execute because LangGraph was not installed. No live Neo4j, TMDB or model integration test was performed.

## Deployment checklist
This repository is a reference implementation, not a certified production deployment. Before public exposure, add authentication, per-user rate limits, TLS, request concurrency controls, secret management, backups, monitoring, integration and load tests, catalog quality evaluation, explicit role/genre filters and data licensing review. Pin dependency hashes and container digests for releases. The local API binds to loopback; Neo4j is not published. Never expose secrets in commits. The sample dataset is intentionally small and not a comprehensive catalog.

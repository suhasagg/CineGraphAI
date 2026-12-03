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

### Agentic GraphRAG pipeline

```mermaid
flowchart TD
    UI["Entertainment Discovery UI<br/>Natural-language query"] --> API["FastAPI gateway<br/>Request validation"]
    API --> PLAN["Query Planning Agent<br/>Normalize and tokenize"]
    PLAN --> RET["Entity Retrieval Agent<br/>Neo4j full-text search"]
    RET --> EXP["Graph Expansion Agent<br/>Bounded relationship traversal"]
    EXP --> RANK["Recommendation Ranking Agent<br/>Graph and lexical relevance"]
    RANK --> SYN["Grounded Synthesis Agent<br/>Validate evidence IDs and render"]
    SYN --> OUT["Explainable movie recommendations"]
    RET -.-> DB[(Neo4j knowledge graph)]
    EXP -.-> DB
    TMDB[TMDB catalog] --> ING[Data ingestion] --> DB
    SYN -.-> LLM["Optional OpenAI evidence selection"]
    classDef entry fill:#166534,color:#fff,stroke:#14532d
    classDef agent fill:#334155,color:#fff,stroke:#475569
    classDef graph fill:#1d4ed8,color:#fff,stroke:#1e40af
    class UI,OUT entry
    class API,PLAN,RANK,SYN,LLM,TMDB,ING agent
    class RET,EXP,DB graph
```

### Entertainment knowledge graph

```mermaid
flowchart TB
    M["The Matrix (1999)"] -->|ACTED_IN| A["Keanu Reeves<br/>Person / Actor"]
    M -->|DIRECTED_BY| D["Lana Wachowski<br/>Person / Director"]
    M -->|HAS_GENRE| G["Science Fiction<br/>Genre"]
    M -->|PART_OF| F["Matrix Franchise"]
    J["John Wick (2014)"] -->|ACTED_IN| A
    classDef movie fill:#334155,color:#fff,stroke:#475569
    classDef actor fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef director fill:#9333ea,color:#fff,stroke:#7e22ce
    classDef genre fill:#d97706,color:#fff,stroke:#b45309
    classDef franchise fill:#db2777,color:#fff,stroke:#be185d
    class M,J movie
    class A actor
    class D director
    class G genre
    class F franchise
```

*Illustrative relationships: the shared actor provides a two-hop connection between The Matrix and John Wick. The example depicts the implemented graph schema, not a guarantee of catalog coverage.*

Nodes: Movie, Person, Genre, Franchise. Relationships originate from Movie: ACTED_IN, DIRECTED_BY, HAS_GENRE, PART_OF. Full-text retrieval links query tokens to graph entities, then bounded two-hop traversal discovers related films. Ranking combines lexical overlap and graph evidence. Results include direct relationship facts and movie identifiers. This is lexical GraphRAG, not embedding/vector hybrid search. Related titles may be returned alongside direct matches; this version does not enforce strict Boolean constraints or exact role-specific filtering.

## Example discovery queries

| Natural-language query | Discovery path |
| --- | --- |
| Find movies starring Keanu Reeves | Actor relationships |
| Find movies similar to The Matrix | Multi-hop graph discovery |
| Movies directed by Lana Wachowski | Director relationships |
| Show movies in the John Wick franchise | Franchise traversal |
| Recommend science fiction action movies | Genre discovery |
| Find movies connected to Christopher Nolan | Entity relationship discovery |

Results depend on the ingested catalog; these are example queries, not strict role or Boolean filtering guarantees.

## API
```sh
curl -X POST http://localhost:8000/api/discover -H 'Content-Type: application/json' -d '{"question":"Movies starring Keanu Reeves"}'
```
Response: answer, results, mode, anchors. Try `John Wick franchise`, `Science Fiction`, `Lana Wachowski`, `Movies like The Matrix`.

## Tests
In a Python 3.12 virtual environment run `pip install -r requirements.txt` then `python -m pytest -q`. Includes mocked workflow tests, ranking, normalization fixture and no-results behavior. Syntax compilation was successful in the authoring environment; runtime tests could not execute because LangGraph was not installed. No live Neo4j, TMDB or model integration test was performed.

## Deployment checklist
This repository is a reference implementation, not a certified production deployment. Before public exposure, add authentication, per-user rate limits, TLS, request concurrency controls, secret management, backups, monitoring, integration and load tests, catalog quality evaluation, explicit role/genre filters and data licensing review. Pin dependency hashes and container digests for releases. The local API binds to loopback; Neo4j is not published. Never expose secrets in commits. The sample dataset is intentionally small and not a comprehensive catalog.

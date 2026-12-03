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

![Agentic GraphRAG pipeline](docs/images/graphrag-pipeline.svg)

### Entertainment knowledge graph

![Entertainment knowledge graph](docs/images/entertainment-knowledge-graph.svg)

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

## Meta / Facebook engineering — repository-specific visual gallery

**Meta social entertainment discovery and rights-aware sharing concepts.** Reuse Neo4j Movie/Person/Genre/Franchise graph, lexical retrieval, two-hop traversal, native LangGraph and deterministic factual rendering. Add user-selected sharing and optional approved business-media metadata, not access to private Facebook preferences.

Independent proposed adaptations; no live Meta integration, official affiliation, internal architecture or measured outcomes claimed. Validate API version, app review, permissions and platform terms before implementing.

### 01. Social entertainment discovery graph

![CineGraphAI: Social entertainment discovery graph](docs/graphics/meta-facebook/01-social-entertainment-discovery-graph.svg)

**Concept and step-by-step workflow:** Resolve title/person/genre anchors, expand bounded catalog relationships and rank candidates with direct evidence. Social sharing is downstream, not a new private data source.

**Diagram reading guide:** Movie → Actor; Movie → Director; Movie → Genre; Movie → Franchise; Actor → Related title. Arrows indicate proposed processing or dependency relationships, not proof of causality.

**How to adapt the current repository:** Reuse existing Neo4j typed catalog and lexical graph retrieval; introduce explicit shareable recommendation record with movie ID and source facts.

**Expected outputs, failure handling and validation:** Do not claim strict Boolean filtering absent implementation; unsupported title facts are omitted.

### 02. Two-hop movie reasoning

![CineGraphAI: Two-hop movie reasoning](docs/graphics/meta-facebook/02-two-hop-movie-reasoning.svg)

**Concept and step-by-step workflow:** Resolve anchor from authorized catalog, traverse actor/director/genre connections within two hops, collect evidence IDs and render factual answer.

**Diagram reading guide:** Movie query → Lexical entity anchor → First relationship hop → Related title hop → Deterministic result. Arrows indicate proposed processing or dependency relationships, not proof of causality.

**How to adapt the current repository:** Reuse native LangGraph and existing retrieval/ranking; add optional explanation of sharing context without exposing personal preferences.

**Expected outputs, failure handling and validation:** Test ambiguous title and missing relation; optional model may rank evidence but not invent facts.

### 03. Watchlist sharing boundary

![CineGraphAI: Watchlist sharing boundary](docs/graphics/meta-facebook/03-watchlist-sharing-boundary.svg)

**Concept and step-by-step workflow:** Build a shareable list from cited catalog records; user explicitly selects what and where to share, preview card before manual handoff.

**Diagram reading guide:** Selected movie list → Verify title facts; Selected movie list → Choose user-approved recipients; Verify title facts → Prepare share card; Choose user-approved recipients → Prepare share card. Arrows indicate proposed processing or dependency relationships, not proof of causality.

**How to adapt the current repository:** Add proposed share/export UI after deterministic rendering, not an automatic Facebook friend-graph integration.

**Expected outputs, failure handling and validation:** No private friend lookup, automatic posting or unapproved media rights.

### 04. Entertainment catalog and owned media

![CineGraphAI: Entertainment catalog and owned media](docs/graphics/meta-facebook/04-entertainment-catalog-and-owned-media.svg)

**Concept and step-by-step workflow:** Separate factual movie catalog from any permitted owned-media metadata; attach rights evidence before generating a link/card.

**Diagram reading guide:** Catalog movie → Authorized trailer reference; Authorized trailer reference → Share card; Creator media metadata → Share card; Rights evidence → Share card. Arrows indicate proposed processing or dependency relationships, not proof of causality.

**How to adapt the current repository:** Reuse TMDB ingestion contract and attribution; add optional read-only approved professional account metadata adapter.

**Expected outputs, failure handling and validation:** No copyrighted trailer download or arbitrary third-party media reuse; missing license blocks export.

### 05. Recommendation evidence display

![CineGraphAI: Recommendation evidence display](docs/graphics/meta-facebook/05-recommendation-evidence-display.svg)

**Concept and step-by-step workflow:** Show why a title is related through actual graph facts; distinguish direct match, related title and unknown role/filter constraint.

**Diagram reading guide:** Independent dimensions: Lexical relevance; Relationship path; Catalog source; Unknown constraint; Rights metadata; User selection. No measured values are implied.

**How to adapt the current repository:** Reuse deterministic rendering and evidence ranking; extend UI with explicit source/relationship explanation and share preview.

**Expected outputs, failure handling and validation:** No inferred user interest from private social data or guaranteed recommendation quality.

### 06. Shared discovery session concept

![CineGraphAI: Shared discovery session concept](docs/graphics/meta-facebook/06-shared-discovery-session-concept.svg)

**Concept and step-by-step workflow:** Create optional collaboration session with explicit invitations and per-user choices; merge list only within session scope.

**Diagram reading guide:** User starts session → Selects titles → Invites by explicit link → Participants choose → Reviewed watchlist. Arrows indicate proposed processing or dependency relationships, not proof of causality.

**How to adapt the current repository:** Add new session/permission store and API separate from current single-user discovery. Manual link sharing by user, no messaging API assumed.

**Expected outputs, failure handling and validation:** Test invite expiry, removal and private session isolation.

### 07. Meta media adapter boundary

![CineGraphAI: Meta media adapter boundary](docs/graphics/meta-facebook/07-meta-media-adapter-boundary.svg)

**Concept and step-by-step workflow:** If business/creator has approved API access, read only allowed media metadata, normalize source and attach to relevant catalog record with explicit mapping.

**Diagram reading guide:** Approved professional account → Permitted media metadata → Normalize link and title → Validate rights → Optional context. Arrows indicate proposed processing or dependency relationships, not proof of causality.

**How to adapt the current repository:** Add separate optional Graph API adapter; retain TMDB as movie facts source and do not scrape public or private profiles.

**Expected outputs, failure handling and validation:** Reject unsupported account or missing rights; no official Meta catalog access.

### 08. Discovery and share validation

![CineGraphAI: Discovery and share validation](docs/graphics/meta-facebook/08-discovery-and-share-validation.svg)

**Concept and step-by-step workflow:** Use fictional catalog and mock permitted media metadata to evaluate retrieval and share approval. Test relationship constraints separately from recommendation ranking.

**Diagram reading guide:** Independent dimensions: Anchor precision; Two-hop path recall; Fact grounding; Rights refusal; Session isolation; Share confirmation. No measured values are implied.

**How to adapt the current repository:** Extend current tests and add optional session/export fixtures only when implemented.

**Expected outputs, failure handling and validation:** No measured Facebook recommendations benchmark or live integration claimed.

Official references: [Meta Marketing API](https://developers.facebook.com/docs/marketing-api/) · [Graph API](https://developers.facebook.com/docs/graph-api/overview/) · [Meta developer documentation](https://developers.facebook.com/docs/).

## Amazon / AWS engineering — repository-specific visual gallery

**Prime Video-inspired graph-grounded entertainment discovery.** Reuse Neo4j movie/person/genre/franchise graph, native LangGraph, lexical retrieval and deterministic factual rendering; no internal Prime Video catalog or viewing data.

Independent proposed adaptations, not internal Amazon architectures or live deployment claims.

### 01. Title relationship discovery

![CineGraphAI: Title relationship discovery](docs/graphics/amazon-aws/01-title-relationship-discovery.svg)

**Concept and step-by-step workflow:** Resolve exact title, traverse bounded graph paths and rank titles with evidence. Related title is not necessarily available to stream.

**Diagram reading guide:** Movie anchor → Actor relationship → Director relationship → Related title → Cited result. Logical stages; branching and conditions follow the explanation.

**How to adapt the current repository:** Reuse Neo4j retrieval; optional Neptune adapter must preserve typed relationships and traversal semantics.

**Expected outputs, failure handling and validation:** Test ambiguous title and missing links.

### 02. Catalog availability separation

![CineGraphAI: Catalog availability separation](docs/graphics/amazon-aws/02-catalog-availability-separation.svg)

**Concept and step-by-step workflow:** Keep factual movie identity separate from time-sensitive streaming offers; return availability only if approved source provides it.

**Diagram reading guide:** Catalog movie → Licensed availability feed → Region and time → Offer evidence → Availability response. Logical stages; branching and conditions follow the explanation.

**How to adapt the current repository:** Add separate licensed availability adapter, not scraping Prime Video or claiming access to internal catalogs.

**Expected outputs, failure handling and validation:** Unknown availability remains unknown.

### 03. Franchise navigation

![CineGraphAI: Franchise navigation](docs/graphics/amazon-aws/03-franchise-navigation.svg)

**Concept and step-by-step workflow:** Traverse franchise membership and order by verified release metadata, flag ambiguous editions.

**Diagram reading guide:** Franchise anchor → Canonical titles → Release metadata → Ordered list → Source evidence. Logical stages; branching and conditions follow the explanation.

**How to adapt the current repository:** Reuse typed graph and deterministic rendering; add explicit release ordering and region-specific editions if supported.

**Expected outputs, failure handling and validation:** Test duplicate titles and missing dates.

### 04. Personalization consent boundary

![CineGraphAI: Personalization consent boundary](docs/graphics/amazon-aws/04-personalization-consent-boundary.svg)

**Concept and step-by-step workflow:** Use explicitly provided genre/title preferences, never infer private watch history; keep factual evidence separate from ranking.

**Diagram reading guide:** User-selected preferences → Scoped session → Graph retrieval → Evidence ranking → Recommendation. Logical stages; branching and conditions follow the explanation.

**How to adapt the current repository:** Add optional session preference store and Bedrock model ranking constrained to retrieved evidence IDs.

**Expected outputs, failure handling and validation:** Test deleted preference and unsupported title claim.

### 05. Neptune migration comparison

![CineGraphAI: Neptune migration comparison](docs/graphics/amazon-aws/05-neptune-migration-comparison.svg)

**Concept and step-by-step workflow:** Export authorized catalog facts, load test graph, compare bounded path and ranking behavior before choosing backend.

**Diagram reading guide:** Neo4j baseline → Typed export → Neptune test graph → Path parity → Migration decision. Logical stages; branching and conditions follow the explanation.

**How to adapt the current repository:** Keep existing Neo4j baseline and implement Neptune query adapter separately; verify query dialect and IDs.

**Expected outputs, failure handling and validation:** Reject path mismatch; no assumed drop-in migration.

### 06. Discovery evaluation

![CineGraphAI: Discovery evaluation](docs/graphics/amazon-aws/06-discovery-evaluation.svg)

**Concept and step-by-step workflow:** Evaluate title/person resolution, related-title recall and citations using synthetic or licensed catalog.

**Diagram reading guide:** Labeled queries → Anchor precision → Path recall → Fact verification → Release report. Logical stages; branching and conditions follow the explanation.

**How to adapt the current repository:** Extend current test fixtures and optional Bedrock ranking tests; no Prime Video private data.

**Expected outputs, failure handling and validation:** No official recommendation benchmark claimed.

References: [AWS architecture center](https://aws.amazon.com/architecture/) · [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html).

## Netflix engineering — repository-specific visual gallery

**Netflix-style graph-grounded title discovery.** Existing Neo4j Movie/Person/Genre/Franchise schema, native LangGraph, lexical retrieval and deterministic rendering. Extend the authorized catalog rather than assume Netflix catalog or member access.

These are independent proposed adaptations informed by public engineering writing, not internal Netflix architectures, private data access, deployed integrations or measured results. All examples use fictional or appropriately licensed data.

### 01. Entertainment graph expansion

![CineGraphAI: Entertainment graph expansion](docs/graphics/netflix/01-entertainment-graph-expansion.svg)

**Concept and step-by-step architecture:** Resolve an exact title or person, traverse typed relationships within a bounded depth, deduplicate candidates and produce a factual explanation using retrieved IDs. Unlike unconstrained generation, the catalog controls which titles and relationships can be asserted.

**Diagram reading guide:** Title anchor → Cast and crew; Title anchor → Genre and franchise; Cast and crew → Two-hop candidates; Genre and franchise → Two-hop candidates; Two-hop candidates → Evidence renderer. Arrows show proposed processing dependencies; the workflow explains conditions and joins.

**How to adapt the current repository:** Reuse app ingestion, Neo4j schema and existing lexical graph retrieval. Add episode, season, language and maturity metadata only from licensed sources; preserve existing deterministic rendering and evidence-ID restriction.

**Expected outputs, failure handling and validation:** Test ambiguous titles, remakes, cycles and missing links. Unknown facts remain unknown; no Netflix catalog availability inferred.

### 02. Personalized row candidate selection

![CineGraphAI: Personalized row candidate selection](docs/graphics/netflix/02-personalized-row-candidate-selection.svg)

**Concept and step-by-step architecture:** Combine user-selected preferences with graph paths and exploration candidates. Filter by verified availability and maturity when provided, then select a diversified row with explicit score weights.

**Diagram reading guide:** Explicit taste profile → Graph candidates; Explicit taste profile → Novelty candidates; Graph candidates → Constraint filter; Novelty candidates → Constraint filter; Constraint filter → Diverse row. Arrows show proposed processing dependencies; the workflow explains conditions and joins.

**How to adapt the current repository:** Add a session preference schema and deterministic reranker after current candidate retrieval; store preference only with user authorization. A future homepage layout service is separate from the existing browser UI.

**Expected outputs, failure handling and validation:** Test cold start, duplicate titles, over-concentration and unavailable metadata. No use of private member viewing history.

### 03. Query-aware artwork selection

![CineGraphAI: Query-aware artwork selection](docs/graphics/netflix/03-query-aware-artwork-selection.svg)

**Concept and step-by-step architecture:** Only after title retrieval, choose an eligible artwork variant using query intent and content features. Never let artwork score alter factual title identity; show original fallback when no asset is eligible.

**Diagram reading guide:** Search intent → Contextual ranker; Retrieved title IDs → Licensed artwork variants; Licensed artwork variants → Contextual ranker; Contextual ranker → Reviewed display. Arrows show proposed processing dependencies; the workflow explains conditions and joins.

**How to adapt the current repository:** Add asset manifest and rights field linked to existing Movie IDs; introduce optional multimodal embedding scorer as a separate component, with deterministic eligibility and ranking baseline.

**Expected outputs, failure handling and validation:** Test incorrect title-to-art mapping, expired rights and missing variants. No Netflix artwork model access or performance claims.

### 04. Catalog availability contract

![CineGraphAI: Catalog availability contract](docs/graphics/netflix/04-catalog-availability-contract.svg)

**Concept and step-by-step architecture:** Join canonical title identity to independently licensed territory offer metadata using explicit IDs, check validity dates and distinguish recommendations from actual streaming availability.

**Diagram reading guide:** Catalog entity → Time-window validation; Territory offer feed → Time-window validation; Time-window validation → Availability evidence; Availability evidence → Answer. Arrows show proposed processing dependencies; the workflow explains conditions and joins.

**How to adapt the current repository:** Extend ingest with separate offer entities rather than overwrite TMDB facts. Add current-region and timestamp query parameters and citation source type.

**Expected outputs, failure handling and validation:** Missing current offer returns unknown; test regional mismatch and expired license window.

### 05. Graph retrieval and ranking evaluation

![CineGraphAI: Graph retrieval and ranking evaluation](docs/graphics/netflix/05-graph-retrieval-and-ranking-evaluation.svg)

**Concept and step-by-step architecture:** Evaluate candidate recall separately from ranking and final factuality. Use title-disjoint or query-disjoint fixtures where appropriate to avoid leakage.

**Diagram reading guide:** Labeled discovery query → Anchor precision; Labeled discovery query → Path recall; Labeled discovery query → Ranking and diversity; Anchor precision → Factuality gate; Path recall → Factuality gate; Ranking and diversity → Factuality gate. Arrows show proposed processing dependencies; the workflow explains conditions and joins.

**How to adapt the current repository:** Extend existing tests with synthetic franchise/cast queries, expected evidence paths, and nDCG and diversity metrics; compare optional LLM ranking with deterministic baseline.

**Expected outputs, failure handling and validation:** Report only executed evaluations; no claim of Netflix recommender parity.

### 06. Homepage experiment proposal

![CineGraphAI: Homepage experiment proposal](docs/graphics/netflix/06-homepage-experiment-proposal.svg)

**Concept and step-by-step architecture:** Compare policies on the same authorized catalog and labeled queries, assess diversity, relevance and latency before proposing a controlled experiment with predeclared guardrails.

**Diagram reading guide:** Baseline row policy → Offline replay; Candidate row policy → Offline replay; Offline replay → Experiment guardrails; Experiment guardrails → Human decision. Arrows show proposed processing dependencies; the workflow explains conditions and joins.

**How to adapt the current repository:** Add offline row policy evaluator around current retrieval results; future online assignment and exposure instrumentation require separate implementation.

**Expected outputs, failure handling and validation:** Offline gain does not establish engagement lift; no live experiment or Netflix traffic assumed.

Public inspiration: [Netflix Technology Blog](https://netflixtechblog.com/supporting-diverse-ml-systems-at-netflix-2d2e6b6d205d). The reference describes Netflix's published work; the diagrams above are original application proposals for this repository.

# OpsDIQ architecture

Phase 1 implements ingestion, analytics and chart preparation in backend/app/graphs/workflows.py. FastAPI serves the Vite build on the same loopback port. Typed graph state holds scope, dataset reference, status and counts. Per-invocation context owns transient frames. Import confirmation repeats the bounded request with the selected sheet and adjustments. The application does not persist checkpoints for this short exchange. AI beyond the calculation assistant, version history, dashboard persistence and resumable jobs in the following diagrams are future architecture. Each graph can be invoked independently by an application service, including through a future dedicated FastAPI route. A request can compose workflows by passing typed outputs between them. CRUD and transient UI state bypass graph orchestration.

## Calculation assistant

The scoped FastAPI service injects an offline interpreter into a separate LangGraph workflow in backend/app/graphs/assistant.py. Schema retrieval validates any existing formula chain. Interpretation uses a bounded local MLX subprocess. Conditional edges select clarification or typed specification generation, validation and deterministic preview. A LangGraph interrupt waits for cancellation, clarification, revision or approval. Feedback resets approval and loops back through schema retrieval. Approval checks schema and preview consistency before invoking the existing analytics graph using the stored specification.

SQLite checkpoints are keyed by session, dataset and thread. A single process serializes assistant requests. Checkpoints contain the full history and a preview digest. The service regenerates the preview on resume from the immutable projection. The model sees the original requirement and up to six recent turns. Neither row samples nor projection contents enter the model or checkpoint. The UI adds the approved definition to its existing in-memory workspace.

## System

```mermaid
flowchart TD
  UI[React + TypeScript + Tailwind + Plotly] --> API[FastAPI session and Pydantic boundary]
  API --> G[LangGraph workflows]
  API --> CRUD[Direct resource operations]
  G --> N[Typed nodes]
  N --> S[Injected application services]
  S --> A[Pandas transforms and DuckDB reductions]
  S --> R[Repository interfaces]
  CRUD --> R
  R --> DB[SQLite metadata and Parquet files]
  S -. authorized optional context .-> L[Provider adapter and LangChain structured output]
  G -. resumable pauses only .-> C[SQLite checkpoint saver]
```

Dependencies point toward contracts. API handlers own transport, session resolution and access checks. The composition root in core wires services and adapters. Services own domain rules. Only repositories know physical storage. The UI renders typed responses and submits edits. A later anomaly workflow can consume a verified result reference without changing ingestion or aggregation.

## LangGraph workflows

```mermaid
flowchart TD
  subgraph Ingestion
    F[Validate file] --> P[Parse selected sheet] --> S[Detect schema]
    S --> H{Confirmation needed?}
    H -->|yes| U[Pause for user] --> S
    H -->|no| Q[Profile dataset] --> V[Validate data] --> D[Generate filter definitions] --> M[Publish metadata]
  end
  subgraph Analytics
    A[Validate request] --> B[Load dataset reference] --> C[Resolve derived fields] --> E[Apply filters] --> G[Execute aggregations] --> I[Validate results] --> J[Return result reference]
  end
  subgraph Visualization
    K[Receive configuration] --> L[Validate chart compatibility] --> N[Prepare specification] --> O[Return chart-ready data]
  end
  subgraph Optional_recommendations
    R{Authorized?} -->|yes| T[Inspect approved metadata] --> W[Identify opportunities] --> X[Generate proposals] --> Y[Validate field references] --> Z[Return recommendations]
    R -->|no| Skip[Skip assistant]
  end
  subgraph Optional_insights
    AA[Receive verified results] --> AB{Authorized?}
    AB -->|yes| AC[Generate narrative] --> AD[Validate metric references] --> AE[Return grounded insights]
    AB -->|no| Skip
  end
  V -->|invalid| Fail[Structured error]
  L -->|incompatible| Fail
  I -->|invalid| Fail
  AD -->|unsupported| Fail
```

A multi-sheet import may pause before parsing for sheet selection. Resume using a scoped source reference after access checks. Branch on validation status before publication. No optional failure invalidates a verified deterministic result. Bound retries to idempotent operations. Never retry access denials or malformed inputs.

## Data flow

```mermaid
flowchart LR
  File[Untrusted input] --> Gate[Resource and format checks]
  Gate --> Source[Immutable source]
  Source --> Parse[Selected sheet and header]
  Parse --> Profile[Schema and quality]
  Profile --> Confirm[Confirmed projection]
  Confirm --> Parquet[Typed Parquet]
  Parquet --> Query[Scoped query]
  Query --> Result[Verified result]
  Result --> View[Preview or chart]
```

## Calculation execution

```mermaid
flowchart LR
  Spec[Typed specification] --> Resolve[Check IDs and expression dependencies]
  Resolve --> Rows[Compute row fields]
  Rows --> Filter[Global AND chart filters]
  Filter --> Groups[Group at declared grain]
  Groups --> Reduce[Aggregate]
  Reduce --> Measures[Aggregate measures and ordered windows]
  Measures --> Check[Validate counts and nulls]
  Check --> Format[Sort, limit and format]
```

Aggregate measures and windows beyond the MVP are deferred. See [data contracts](DATA_CONTRACTS.md) for semantics.

## Persistence

```mermaid
flowchart TD
  Scope[Session and workspace scope] --> Repo[Repository interface]
  Repo --> Catalog[SQLite catalog]
  Catalog --> Version[Dataset version]
  Version --> Raw[Original file]
  Version --> Projection[Parquet projection]
  Catalog --> Board[Dashboard revision]
  Board --> Version
  Board --> Config[Filters, calculations and chart specs]
  Threads[Scoped resumable threads] --> Saver[SQLite checkpoint database]
  Saver --> Ref[Version and workflow references]
```

Stage files privately before publishing catalog references. Clean abandoned staging files on failure. A dashboard pins a version. A replacement never silently redirects saved views. A PostgreSQL adapter should be able to satisfy the same ownership and atomic publication contract.

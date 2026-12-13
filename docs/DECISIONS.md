# Engineering decision log

Accepted for Phase 0 on 2026-12-12. Runtime behavior remains planned.

| ID | Decision and rationale | Alternative considered | Consequence |
|---|---|---|---|
| 001 | Use a standalone OpsDIQ Git repository to isolate ownership, data and releases. | Extend the Drive repository | Separate development setup and eventual integration work. |
| 002 | Use FastAPI and Pydantic with separate typed LangGraph workflows. Branches and approval pauses can evolve independently. | One graph for all requests | More explicit interfaces and routing tests. Ordinary CRUD stays direct. |
| 003 | Pandas handles normalization and row transforms. DuckDB executes scoped reductions on Parquet. This keeps numbers independently verifiable. | Model-computed answers or duplicated browser logic | Null handling, grouping and precision need shared contract tests. |
| 004 | SQLite stores metadata and scoped checkpoints. Original files and Parquet stay private on local disk. | Hosted database and object storage | No required service bill. Local writes need recovery and future multi-user deployments need a repository adapter. |
| 005 | Gate AI behind optional adapters. LangChain Core is available through LangGraph. Defer provider SDKs and prompt execution to Phase 3. | Mandatory model calls | Full local analytics works without credentials. Later proposals require structured validation and explicit consent. |
| 006 | Target Python 3.12 with uv.lock and Node 22.20.0 with npm 10.9.3 and package-lock.json. Both runtimes can be installed locally without global changes. | System Python 3.14 and unpinned npm packages | A narrower verified environment. Re-resolve and rerun tests on upgrades. The optional node group adds disk use. |
| 007 | Use React 19, strict TypeScript, Vite 7, Tailwind 4 and Plotly's prebuilt distribution. Exact frontend versions make the npm peer resolution reproducible. | Custom SVG engine | Larger chart payload. Validate lazy loading and accessibility when views exist. |
| 008 | Configure pytest importlib mode so graph and integration suites can use matching filenames. Use a frontend fixture module for root Playwright specs. | Unique global test filenames and a second npm installation | One frontend lock and fewer path collisions. Use the fixture module for new browser specs. |

The Python lock resolves FastAPI 0.168.0, Pydantic 2.14.4, LangGraph 1.3.3, SQLite saver 3.2.0, Pandas 2.3.3, DuckDB 1.5.6, OpenPyXL 3.1.5 and PyArrow 26.0.1. The lockfiles own all exact resolutions. Review transitive dependencies before release. SQLite saver brings sqlite-vec transitively. No vector store is configured.

## Phase 1 · 2026-12-12

| Decision | Alternative and reason | Consequence |
|---|---|---|
| Serve compiled React and FastAPI together on 5173 | A separate API port 8001 would conflict with DIQ Drive. | Same-origin scope and a single start command. Rebuild the frontend after changes. |
| Use a random browser credential with a hashed SQLite scope | Account sign-in belongs to Phase 4. | Local isolation only. Losing the browser credential removes that browser's access. |
| Keep frames in request context and replay file selection on confirmation | Persisting temporary checkpoints would retain unapproved inputs. | Preview and publication parse twice. Immutable source bytes are retained after confirmation. |
| Evaluate row arithmetic with Pandas and reductions through fixed DuckDB expressions | Browser computations would duplicate semantics. | Bounded queries repeat per chart. Profile before adding caches. Floating point is unsuitable for exact financial ledgers. |
| Keep visibility on each React view and toggle by chart type | Deleting unchecked views would discard custom settings and multiple KPI cards. | Hidden views stop querying and retain their slots until removed or the workspace resets. |
| Use a fixed set of views per dataset | Appending additional charts from the popup produced identical copies. | Visibility changes never append charts. Removing a view resets its configuration and hides it until its type is re-enabled. |
| Download the stored upload through a session-scoped read | Rebuilding the file from the projection would lose worksheets and original formatting. | The repository checks the digest and reads up to 5 MB. The browser saves the original file without applying dashboard filters. |
| Apply optional blank replacements during ingestion after type detection | Display-only substitutions would leave calculations and filters inconsistent. Inferring types after filling could change numeric fields to text. | The dashboard uses validated replacements. The original upload stays intact. The UI uses automatic header and type detection while the API retains overrides. |
| Save display names as scoped catalog metadata only on explicit Save | Reimporting would reset filters, calculated fields and charts. | Column IDs and source files stay fixed. Automatic titles follow renames. Custom titles remain unchanged. Concurrent edits use the last saved profile. |
| Render filtered graphs with Plotly and canvas in the browser. Load docx or ExcelJS on demand for the selected format. | A full dashboard screenshot could include private filter choices, raw table rows and controls. | No server export or external service. Word and Excel embed static chart images without source data cells. Graphs must be ready before export. |
| Keep the last uploaded dataset reference for Recent Workspace. | Automatically reopening the last active dataset bypassed the welcome screen and could load a sample unexpectedly. | Reload shows Welcome. Recent Workspace restores the uploaded dataset and saved labels. In-memory dashboard edits reset on reload. |
| Bundle Inter locally. | A hosted font would require network access. | Typography remains available offline. |
| Share the editor and existing query between chart configuration and live preview | A client-side aggregation path would duplicate the analytical engine. | Scatter uses grouped numeric coordinates. Donut uses the existing pie representation. Workflow topology stays unchanged. |
| Interpret requests using optional offline MLX and a restricted intent contract. | Remote inference would disclose metadata and require a provider. Generated code would bypass validation. | The tested model requires Apple Silicon and local weights. Manual calculation remains independent. |
| Save LangGraph interrupts with a preview digest and revalidate before running the stored specification. | Storing raw preview rows duplicates user data. Accepting a replacement formula on approval risks changing the reviewed logic. | Resume regenerates sample results. A schema change requires a new review. This local deployment uses one writer. |

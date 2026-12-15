# OpsDIQ

Standalone local analytics workspace · Phase 1. Open [OpsDIQ](http://127.0.0.1:5173/) after starting the local server. FastAPI serves the compiled React client and API on the same port. No LLM key is used.

[How I built OpsDIQ with Codex](docs/PROMPT_JOURNAL.md) · [Reviewer guide](docs/OpsDIQ_Reviewer_Guide.md)

## Local setup

Use Git, uv, Python 3.12 and Google Chrome. Verified on Apple Silicon with uv 0.13.13 and Python 3.12.16. The optional node dependency group supplies Node 22.20.0 and npm 10.9.3 inside the project virtual environment. No global Node install, cloud account or API key is required. Run these commands from the repository root in a POSIX shell.

```sh
uv python install 3.12
uv sync --locked --group node
source .venv/bin/activate
node --version
npm --version
(cd frontend && npm ci --no-audit --no-fund && npm run build)
./start.sh
```

If using a matching system Node installation, omit the node group. Use the lockfiles for repeatability. The first install needs package registry access. The test fixtures run locally. For subsequent starts run `./start.sh` in the project root. Stop with Ctrl+C. Rebuild with `(cd frontend && npm run build)` after changing the client. Set OPSDIQ_PORT, OPSDIQ_DATA_DIR or OPSDIQ_MAX_UPLOAD_BYTES in your shell to customize defaults. The upload cap may only be lowered. The server binds to loopback. The example environment file is documentation and is never loaded automatically.

## Appearance

Use the moon or sun button on the welcome screen or workspace header to switch themes. OpsDIQ starts with the device preference and remembers your selection in this browser. Changing the theme preserves your active dashboard and filters.

## Manual walkthrough

1. Every visit and refresh opens the same welcome screen as Home and the OpsDIQ logo. Drop a file, browse for one, or choose Recent Workspace to reopen the last uploaded dataset. Exploring the sample leaves that shortcut intact. Choose Explore Sample to load 384 synthetic retail rows. Verify 288,130 total revenue and 3,955 units. Select a channel from the legend to filter the dashboard. Reset, then select Dataset to review the active file and its column names.
2. Choose Import data and drop a UTF-8 CSV or XLSX. Select a sheet. Header Row shows the first nonblank row and is locked. Review Original Column Name and edit Rename Column if needed. Blank cells stay blank. Choose Update profile after edits and then Use dataset. Open Dataset to compare the original and saved names side by side. For uploaded files, edit Rename Column and select Save to apply the names and return to Dashboard. Switching tabs keeps unsaved edits in Dataset until reload or a dataset switch. Discard changes restores the saved names. The sample stays read-only. Older imports without original header metadata use the first saved name as the original. Duplicate labels need unique names.
3. In Calculation select two numeric fields and an operator. Inspect five preview values before adding a calculated field. Use the new field in a range filter or choose it as a measure via the pencil on a chart.
4. After import, click the filename beside Import data to download the original CSV or complete Excel workbook. The download includes all original rows and sheets, regardless of filters or edits. Calculation and Add view are centered above the dashboard. In Add view, select a card for a live preview. Set the fields, aggregation and title and check the views to display. Apply to dashboard commits all selected edits together. Closing without applying discards the draft. Compatible views start checked. Scatter Plot uses numeric X values and is initially hidden if all numeric fields exceed 500 distinct values. Uncheck a type to hide its views when you apply. Check it again to restore the same views. When all views are hidden, the Add view link in the empty dashboard opens the same popup. KPI controls the record count and up to two numeric totals together. Remove view resets and hides an individual chart. Chart filters apply in addition to global filters. View values exposes a chart's underlying numbers.

5. Choose Export to download visible KPI cards followed by line, bar, donut and scatter charts as one PNG, a Word document or an Excel workbook. Excel places separate static chart images on a single Dashboard sheet with gridlines hidden. Filters affect the results. The files exclude controls, filter panels and tables. Show at least one KPI card or graph and wait for all visible cards and graphs to finish loading. If a graph has no data, adjust its filters or hide it before exporting.

## AI Calculation Assistant

Standard Calculation works with the base install. For the optional assistant on Apple Silicon, run `uv sync --locked --group node --group ai` instead of the base sync. Use a trusted local Qwen2.5-1.5B-Instruct snapshot with tokenizer, config.json and model.safetensors. The adapter looks in the default Hugging Face cache or you can export OPSDIQ_MODEL_DIR pointing to the snapshot directory before running ./start.sh. The app never downloads weights. The external provider settings are unused.

Choose **Calculation → AI Calculation Assistant**. Name the inputs and operation, for example “Multiply Quantity by Price and call it Gross” on a sheet with those columns. Select **Generate Formula**. Check operand order, assumptions and highlighted results on up to five source rows before filters. Choose **Refine Calculation** to change the proposal or **Approve & Apply** to use it. Check the preview carefully because a small language model can misunderstand requests.

- Row fields combine two numeric columns with addition, subtraction, multiplication, division or percentage ratio. Missing inputs and zero denominators leave blanks. Use the fields in filters, charts and further calculations.
- Metrics support sum, average, median, minimum, maximum, distinct count and row count. The preview aggregates only the sample. Approved KPIs respond to dashboard filters and are available as chart presets. A metric has no individual row values to filter.
- Ask for one operation at a time. Conditions, date arithmetic, constants and compound expressions are unsupported. For very wide schemas or long conversations the local model can reach its context limit.
- Only the request, recent conversation, field definitions and supported operations go to the offline model. Keep sensitive values out of prompts. The app stores requests, proposals, feedback and preview fingerprints in assistant.sqlite in the data directory. Closing the dialog preserves a pending review for the same browser and dataset. Cancel calculation deletes that thread. Completed checkpoints remain on disk. Applied calculations follow the usual dashboard reload rules.

## Local data and limits

The most recent uploaded dataset ID and a random session credential live in browser local storage. Use the same browser profile and exact origin to reopen it. Clearing site storage loses access through that session. Original files and typed projections stay on disk under data, with a local SQLite catalog. Keep that directory private. There is no account sign-in or UI for deleting past imports yet. Dashboard edits, filters and calculations reset on reload or import. Saved dashboards are planned for Phase 2.

Limit files to 5 MB, workbooks to 20 MB expanded and 50 sheets, and data to 20,000 rows, 64 columns, 300,000 cells and 1,024 characters per cell. The normalized view trims whitespace and skips blank rows. Excel formulas use cached values only. Dates use ISO or month-first slash notation and UTC. Preserve long numeric codes as identifiers. Views support 500 groups, 20 pie slices, 100 displayed table rows and 12 tiles. Plotly loads separately and may take a moment on first use.

## Verify the application

```sh
source .venv/bin/activate
uv lock --check
ruff check backend tests
LANGSMITH_TRACING=false pytest -q
(cd frontend && npm run build && npm test && npm run test:e2e)
```

Playwright uses installed Chrome. To use its Chromium build instead, run the following from the activated environment.

```sh
(cd frontend && npx playwright install chromium && PLAYWRIGHT_CHANNEL=chromium npm run test:e2e)
```

Tests use synthetic data and a separate local server on port 5199 with temporary storage. They cover graphs, API access, column corrections, filtering, independent chart edits and calculation accuracy.

## Repository map

```text
OpsDIQ/
  AGENTS.md, CONSTRAINTS.md          Development workflow and engineering rules
  .agents/skills/                   Seven reusable Codex instructions
  docs/                             Requirements, boundaries, decisions and progress
  backend/app/
    api/ core/ schemas/ validators/ Transport, composition, contracts and validation
    graphs/ nodes/ state/           Workflow orchestration
    services/ tools/ repositories/  Domain services, tools and infrastructure adapters
    prompts/ llm/                   Prompt resources and optional offline model adapter
  frontend/src/
    components/ hooks/ services/ types/
    features/upload/ filters/ calculations/ dashboard/
  tests/                            unit/ integration/ graph/ fixtures/ e2e/
  data/                             uploads/ processed/ exports/ (local contents ignored)
  pyproject.toml, uv.lock           Python environment and test configuration
  frontend/package*.json            Frontend scripts and dependency lock
```

## Review guide

Start with [requirements](docs/PRODUCT_REQUIREMENTS.md) and [phase gates](docs/IMPLEMENTATION_PLAN.md). Review [architecture diagrams](docs/ARCHITECTURE.md), [data contracts](docs/DATA_CONTRACTS.md), [decisions](docs/DECISIONS.md) and [changes](docs/CHANGELOG.md). Coding agents begin with [AGENTS.md](AGENTS.md) and [constraints](CONSTRAINTS.md).

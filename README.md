# OpsDIQ

Standalone operational analytics platform. **Phase 0 is ready for review.** This repository currently supplies engineering guidance, dependency locks and executable environment tests. There is no application server or product URL yet. Phase 1 requires explicit authorization.

## Local setup

Use Git, uv, Python 3.12 and Google Chrome. Verified on Apple Silicon with uv 0.13.13 and Python 3.12.16. The optional node dependency group supplies Node 22.20.0 and npm 10.9.3 inside the project virtual environment. No global Node install, cloud account or API key is required. Run these commands from the repository root in a POSIX shell.

```sh
uv python install 3.12
uv sync --locked --group node
source .venv/bin/activate
node --version
npm --version
(cd frontend && npm ci --no-audit --no-fund)
```

If using a matching system Node installation, omit the node group. Use the lockfiles for repeatability. The first install needs package registry access. The test fixtures run locally. The .env.example file describes future server defaults. Leave secrets blank and keep local overrides in ignored .env files. No runtime reads configuration yet.

## Verify the foundation

```sh
source .venv/bin/activate
uv lock --check
ruff check tests
LANGSMITH_TRACING=false pytest -q
(cd frontend && npm run typecheck && npm test && npm run test:e2e)
```

Playwright uses installed Chrome. To use its Chromium build instead, run the following from the activated environment.

```sh
(cd frontend && npx playwright install chromium && PLAYWRIGHT_CHANNEL=chromium npm run test:e2e)
```

Tests cover skill discovery, safe environment defaults, synthetic library interoperability, FastAPI's in-process client, a temporary graph checkpoint, React rendering and browser focus. They make no claims about future business features.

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
    prompts/ llm/                   Reserved for optional provider integration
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

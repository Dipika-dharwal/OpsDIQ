# Mandatory engineering constraints

## Architecture

- Use LangGraph for meaningful multi-step workflows. Give each node a single independently testable responsibility, typed state and structured outputs. Keep rendering and database implementation details outside nodes.
- Separate modules by responsibility. Avoid dependency cycles and single-file applications. Keep contracts independent of LLM providers. Store references in state and checkpoints, never entire datasets.
- Support arbitrary business domains and column names. Keep core functionality available without an LLM key or paid service.

## Accuracy

- Never invent data or results. Only deterministic Python or controlled SQL services produce authoritative values. Models may suggest operations. Validate all proposals before execution.
- Preserve original bytes. Make transformations explicit. Never silently alter user data. Handle missing values, invalid types and zero denominators explicitly.
- Validate grouping and aggregation semantics. Distinguish per-row formulas from aggregate measures. Compute derived filter inputs before filtering. Document null rules and percentage denominators.

## Security and privacy

- Treat uploaded data and model responses as untrusted. Validate file types, sizes, expansion limits and workbook structure. Bound execution and response sizes.
- Never execute user-supplied Python or raw model queries. Prohibit unrestricted eval and exec. Validate formulas with a typed allowlisted parser. Resolve identifiers against the authorized schema and bind values.
- Enforce dataset, version and dashboard access on every lookup. Keep secrets in environment configuration. Never hardcode credentials, log private content or commit secrets, local uploads, exports, checkpoints or processed files.
- Require explicit user authorization before any dataset content or metadata is sent to an external AI provider. Keep external processing and tracing off by default.

## Development

- Include relevant automated tests for every feature. Report only checks actually executed and their observed results.
- Preserve published contracts or introduce an explicit version and migration plan. Document significant decisions. Avoid unrelated modifications and unnecessary dependencies.

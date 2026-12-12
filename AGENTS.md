# OpsDIQ development instructions

This is the primary guide for coding agents working in the standalone OpsDIQ repository. Stay within the authorized phase. Phase 0 ends at foundation review. Begin Phase 1 only on explicit owner authorization.

## Before editing

1. Read CONSTRAINTS.md, docs/IMPLEMENTATION_PLAN.md, docs/ARCHITECTURE.md and docs/DATA_CONTRACTS.md. Check the requested outcome against docs/PRODUCT_REQUIREMENTS.md.
2. Read the relevant .agents/skills/<name>/SKILL.md files. Use project-architecture for boundaries and dependencies, langgraph-development for orchestration, data-ingestion for files and profiling, analytics-engine for calculations, visualization for rendering, testing for verification and security for trust boundaries.
3. Inspect git status, existing implementations, callers, tests and decisions. Preserve unrelated edits. Identify the smallest owner for each behavior and reuse existing business logic.

## During and after changes

- Separate frontend interaction, API validation, orchestration, deterministic analytics and persistence. Inject services at composition boundaries. Skills guide developers only.
- Keep changes scoped. Update automated tests with every behavior change. Use synthetic fixtures and isolated temporary storage. Never expose credentials or sensitive dataset contents.
- Update relevant docs and the changelog. Record significant decisions with alternatives, rationale and consequences. Recheck locks when dependencies change.
- Run relevant checks from README.md. Report features, paths, decisions, actual test outcomes, assumptions, limitations, unresolved issues, technical debt and next steps. Mark skipped checks and incomplete work explicitly.

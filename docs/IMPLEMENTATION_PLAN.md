# Implementation plan

The separately authorized local calculation assistant adds an optional interpreter, scoped approval interrupts and deterministic previews. Other Phase 2 and Phase 3 work remains deferred.

## Phase 0 · Foundation delivered for review

- [x] Inspect the empty standalone directory, available Python runtimes, Node availability and Chrome.
- [x] Establish Git, directory layout, instructions, mandatory constraints and seven skills.
- [x] Define product acceptance, boundaries, five workflow designs, data contracts and decisions.
- [x] Resolve locks and verify Python, graph saver, data libraries, React, TypeScript and browser test harnesses.
- [x] Owner review and explicit authorization to start Phase 1.

## Phase 1 · Core MVP delivered for local review

1. Define scope resolution, resource limits, typed contracts and isolated storage interfaces. Start with synthetic CSV and multi-sheet XLSX fixtures.
2. Compose independent ingestion nodes for validation, selection, schema correction, quality reporting, filter definitions and publication.
3. Implement the analytics graph with checked arithmetic, derived field dependencies, filtering and standard reductions. Compare with hand-computed results.
4. Implement visualization compatibility and output mapping. Connect upload, preview, dynamic filters, calculation preview and independent basic views.
5. Run acceptance checks M1–M8 from PRODUCT_REQUIREMENTS.md. Report evidence and remaining risks.

Phase 1 evidence includes tests/graph/test_phase_one.py, tests/integration/test_api.py, frontend/src/features/filters/Filters.test.tsx and tests/e2e/dashboard.spec.ts. Use the manual walkthrough in README.md for owner review.

## Requested addition · local graph export

The dashboard exports its visible graphs to PNG, Word and Excel. Saved dashboards and version-specific exports remain deferred.

## Later phases · deferred

| Phase | Scope | Exit evidence |
|---|---|---|
| 2 · Advanced analytics | Conditional and time calculations, advanced views, version history, saved dashboards and version-specific export | Reopen the exact version and reproduce totals, filters and export scope |
| 3 · AI intelligence | Optional recommendation and insight graphs, natural-language plans, structured adapters and evaluation | Deny unapproved disclosure, reject invalid references and preserve no-key parity |
| 4 · Production readiness | Identity, multi-user authorization, observability, performance, deployment and security review | Access isolation tests, recovery drill, operational thresholds and deployment runbook |

## Risks and open decisions

| Risk | Required mitigation and timing |
|---|---|
| Ambiguous dates, headers, identifiers or workbook formulas | Confirm ambiguous parsing and report conversion losses before publication. Decide locale, timezone and formula cache policy in Phase 1. |
| Oversized compressed workbooks or high-cardinality groups | Set and test expansion, sheet, row, memory, time and chart limits before import is exposed. The example 5 MB transport cap is provisional. |
| Incorrect denominator or filter order | Test derived predicates, empty groups, zero and nulls against independent expectations before UI integration. |
| Session confusion or disclosure | Scope local handles from the first endpoint. Keep tracing disabled. Recheck access on every resume. Do not expose the local demo to a network. |
| Stale dashboard or partial publication | Pin version references, isolate staging files and test retry behavior before enabling saves. |
| Platform-specific packages | Verify clean setup on target systems. The current evidence covers macOS arm64 only. |

At every phase boundary report delivered behavior, changed paths, decisions, commands and outcomes, limitations, debt and next steps. Mark pending work explicitly.

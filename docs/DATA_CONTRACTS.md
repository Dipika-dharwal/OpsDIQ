# Proposed contracts · v1

Design only. Phase 1 will define concrete Pydantic schemas, OpenAPI and corresponding TypeScript types. Require explicit schema versions. Add optional fields compatibly. Breaking changes require a new version, migration tests and a decision record.

## Resource boundaries

| Record | Required meaning |
|---|---|
| Scope | Server-resolved session and workspace IDs. Check resource ownership on every read, write, export, result lookup and resume. A client ID alone grants no access. |
| DatasetRef | Opaque dataset ID and immutable version ID, bound to scope. Physical paths remain private. |
| Source | Original digest, byte count, inspected format, authorized sheet choices, selected sheet and header row. |
| Column | Stable ID, source position, original and display labels, inferred and confirmed type, nullable flag and conversion warnings. Names may repeat. |
| Profile | Row and column counts, candidate duplicate count, per-field null, invalid and distinct counts, typed statistics and filter descriptors. Preview is a separate bounded response. |
| Filter | Field ID, allowed comparison, typed operands and scope. Filter group has an explicit AND or OR operator. |
| Calculation | Stable ID, name, row or aggregate grain, allowed operator, typed operands, optional grouping and criteria, output format and precision. |
| AnalyticsSpec | DatasetRef, global and chart predicates, derived fields, dimensions, measures, sort direction, optional date bucket and limit. |
| Result | Opaque result ID, input version, specification digest, filtered row count, result grain, named metrics, units, warnings and bounded rows. |
| ChartSpec | Independent view ID, title, kind, field mappings, series, sort, calculation IDs and result reference. Validate mappings against output types. |
| Dashboard | Workspace, dataset version, revision, shared filters, calculations, layout and ordered chart specifications. Use optimistic revision checks in Phase 2. |
| AI output | Structured proposal or narrative with authorized field IDs and verified metric IDs. Reject unknown references. Render numbers from verified results. |

## Workflow state

Use narrow typed subsets of shared scope, request ID, dataset reference, metadata reference, column schema, quality summary, available and active filters, calculations, aggregation and visualization configuration, result reference, chart specification, recommendation IDs, status and validation errors. Keep large collections, preview rows, provider secrets and frames outside state. Store ephemeral working frames only in scoped services.

Transition from pending to running, then complete, awaiting_input, failed or cancelled. Only a reauthorized confirmation resumes awaiting_input. Persist checkpoints only across real pauses. Errors carry a stable code, safe message, optional field ID and retryable flag. Example categories include invalid_file, ambiguous_schema, incompatible_measure, access_denied and stale_version.

## Calculation rules

- Category selections are OR within one field. Default to AND across fields. Combine global and chart groups with AND. Clearing a filter removes its predicate. Explicit empty selection matches nothing. Bounds are inclusive. Missing values match only explicit missing checks.
- Count rows includes nulls. Count distinct excludes nulls. Numeric reductions skip missing operands and return null for empty inputs. Counts return zero. Preserve a missing dimension bucket. Report invalid conversions separately.
- Compute row arithmetic before dependent filters. Reject cycles, unknown fields, mixed grains and incompatible types. Propagate null operands. Division by zero returns null with a warning. Round for display only.
- For future shares, divide the group metric by its recomputed total over all filtered rows before Top N, times 100. Label denominator and scope. Reject non-additive shares unless explicitly defined. Percentage change uses the previous ordered period as denominator and reports missing or zero baselines. Define timezone and tie order before date bucketing or ordered windows.
- Example verification fixture uses quantities 2, 3 and 4 with prices 5, 4 and 2. Row products are 10, 12 and 8. Filtering products at least 10 retains two rows and a sum of 22.

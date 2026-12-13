# Proposed contracts · v1

Phase 1 implements the subset in backend/app/schemas/contracts.py and frontend/src/types. See /openapi.json for wire schemas. The remainder describes later phase targets.

| Endpoint | Contract |
|---|---|
| POST /api/v1/import | Multipart file plus JSON options string. Omit sheet to discover workbook sheets. Supply sheet, header, types, labels and optional fill_blanks for review. The UI uses automatic headers and types. Set publish true to persist a new immutable dataset. |
| GET /api/v1/datasets/{key} | Return authorized profile and bounded source preview. |
| POST /api/v1/datasets/{key}/labels | Submit labels keyed by column ID and optional calculation_names to check for conflicts. Returns the updated profile. Names must be nonempty and unique ignoring case. Only display names change. |
| GET /api/v1/datasets/{key}/original | Return the original upload as an attachment after session and SHA-256 checks. Return 404 for inaccessible, missing or mismatched files. |
| POST /api/v1/datasets/{key}/query | Submit formulas and global filters with optional chart and local filters. Without a chart return the latest formula preview and count. Otherwise return verified rows and labels. |
| POST /api/v1/datasets/{key}/assistant | Start with requirement, ordered formulas and reserved metric_names. Return a thread, revision, status, question or proposal, validation and bounded preview. |
| GET /api/v1/datasets/{key}/assistant/{thread} | Restore a scoped conversation. Recompute pending preview values after checking schema version. |
| POST /api/v1/datasets/{key}/assistant/{thread} | Submit revision and action approve, refine with feedback, or cancel. Reject client formula overrides, stale approvals and replay. |

Each proposal carries name, kind, expression, explanation of interpreted intent, inputs, output, conditions and spec. Row specs use Formula with two numeric references. The percent operator computes 100 times the ratio. Metric specs use a KPI Chart. Only the server-held approved revision may be executed by the assistant.

Send a random 64-character lowercase hex X-Ops-Session value. The service stores a hash. Each dataset ID denotes one immutable projection within that local scope. Errors have an error string and HTTP status. Phase 1 uses request-local results, without persistent result IDs. Dashboard revisions, general AI insights and richer error envelopes remain planned.

The optional fill_blanks map uses column IDs and trimmed strings up to 1,024 characters. Empty entries leave blanks missing. Replacements apply to blank cells in retained rows after type inference and before conversion. Incompatible replacements fail validation. Column original_name preserves the parsed header for new profiles. Older profiles may omit it. Missing counts and statistics describe the edited projection. The source preview, duplicate count and original download still describe the input.

## Evolution

 Require explicit schema versions. Add optional fields compatibly. Breaking changes require a new version, migration tests and a decision record.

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

## Dashboard chart types

The v1 chart kind now accepts `scatter`. The X field must be numeric, including numeric calculated fields. The query uses the same filtered, grouped reductions and 500-group limit as a bar chart. Each distinct numeric X has one aggregated Y. A missing coordinate omits that group with a warning, while the filtered input count still includes its rows. A nonempty input with no complete points returns a validation error. Donut Chart retains the existing `pie` wire value and validation.

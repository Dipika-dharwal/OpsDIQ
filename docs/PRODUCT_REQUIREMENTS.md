# OpsDIQ product requirements

OpsDIQ is a standalone, local-first visual analytics workspace. A person with an unfamiliar spreadsheet should be able to inspect its quality, define a calculation, and compare multiple views without writing code or providing an API key. No feature depends on a fixed column name, template or industry.

## Calculation assistant acceptance

Keep manual calculations available with no model. Require a reviewed, explicitly approved revision for every assistant calculation. Verify clarification, unsupported requests, metadata isolation, schema checks, approval replay protection, recovery and unchanged source bytes in tests/integration/test_assistant.py. Exercise the browser workflow and metric filters in tests/e2e/dashboard.spec.ts.

## Phase 1 acceptance matrix

Use the automated suites and the README walkthrough to assess this local release.

| ID | User outcome | Evidence required |
|---|---|---|
| M1 | Browse or drop CSV or XLSX, choose a worksheet, review the detected header and compare original and saved headers after import | Import two unrelated schemas and a workbook with two sheets. Verify that the selected sheet determines the schema. Reject malformed and oversized files safely. |
| M2 | Inspect dimensions, missing counts, duplicate candidates and column names. Rename columns during import or from Dataset and select Save to update Dashboard. Type overrides and blank replacements remain available through the API | Exercise number, category, date, datetime, boolean, identifier and free text. Preserve source bytes and leading zeros. Show failed conversions. |
| M3 | Filter by the fields present | Search category checkboxes, select or clear all, enter numeric and date ranges, choose booleans, match identifiers or search text. Combine filters, remove one and reset. Verify filtered counts. |
| M4 | Group and calculate without code | Select count, distinct count, sum, average, min, max and median. Name and preview row addition, subtraction, multiplication and division. Verify precision and units. Reject invalid combinations and report zero denominators. |
| M5 | Compare independent charts | Choose bar, line, donut, scatter, KPI and data table cards. Toggle visibility independently and preview edits before applying. Give each view its own fields, aggregation and title. Global and local filters update applicable views. Editing one leaves others intact. |
| M6 | Trust the numbers | Check filtered derived values against hand-computed fixtures. Test nulls and duplicates. Show the input grain and row count. |
| M7 | Work offline after setup | Run independent ingestion and analytics graph tests with no provider or tracking. Reproduce on a clean developer machine. |
| M8 | Recover from errors | Test loading, empty, invalid and retry states, keyboard access, mobile width and safe handling of hostile labels. |

## Experience and later scope

Show the same welcome screen on startup, refresh, Home and logo navigation. Wait for an explicit upload, Recent Workspace or Explore Sample choice before loading data on startup. Keep Recent Workspace for uploads only. Use progressive disclosure across upload, preview, filter panel, calculation builder, chart controls and dashboard canvas. Show counts and warnings near the affected result. Keep the optional assistant collapsible.

The Export button downloads visible filtered KPI cards followed by graphs as PNG, Word or Excel images without dashboard controls.

Phase 2 adds saved version-specific dashboards, version-specific export, advanced sorting, Top N, series and date granularity. Add horizontal and stacked bars, area, histogram, heatmap and pivot views. Extend calculations to conditional counts and sums, date differences, ratios, percentages, percentage change and running totals. Support explicit grouping, criteria, output format and decimal precision.

Phase 3 adds optional recommendations, KPI and calculation suggestions, natural-language specifications, grounded trends, anomaly discussion and executive summaries. Require user review of interpreted requests. Separate verified facts from interpretation. Phase 4 addresses authenticated collaboration, production operations and deployment.

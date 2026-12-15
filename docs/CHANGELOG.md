# Changelog

## 2026-12-14 · Documentation

- Added the [OpsDIQ product brief](<Product – OpsDIQ (Operational DIQ).pdf>).

## 2026-12-13 · Welcome screen

- Added a Home button alongside Dashboard and Dataset. Open the logo’s welcome screen on every visit and refresh. Wait for a selection before loading data and keep the last upload available through Recent Workspace when exploring the sample.

## 2026-12-12 · Documentation

- Added a [prompt journal](PROMPT_JOURNAL.md) tracing the project from the original brief through local testing and publication.

## 2026-12-12 · AI Calculation Assistant

- Added optional offline formula interpretation alongside manual calculations, with resumable review, refinement and approval.
- Added percentage ratios and reusable filter-aware KPI metrics. Preview and execution use the existing analytical engine.

## 2026-12-12 · Phase 0

- Initialized the standalone repository structure and local data exclusions.
- Added repository instructions, engineering constraints and seven task-specific development skills.
- Documented the proposed architecture, contracts, roadmap, decisions and MVP acceptance matrix.
- Locked Python and frontend dependencies and added isolated toolchain checks.
- No application endpoints, dataset processing features, product UI or AI connections are available in this phase.

## 2026-12-12 · Phase 1

- Added the local FastAPI service, three independent LangGraph workflows and SQLite-backed file catalog.
- Added reviewed CSV and workbook ingestion, schema overrides, filters, seven reductions and four arithmetic operations.
- Added the React workspace, five independent view types, sample data and automated browser and calculation checks.
- Display the active upload beside Import data, center the dashboard actions and toggle visual types in Add view.
- Removed the popup copy buttons. Repeated toggles reuse existing views, and chart types distinguish matching default titles.
- Linked Add view in the empty dashboard message to the existing view picker.
- Made the active filename a download control for the original CSV or full workbook with session and integrity checks.
- Removed the original row preview from Import dataset. The Dataset page still shows it.
- Locked the detected header row and simplified import to original names, editable names and optional per-column blank replacements.
- Simplified the import table to Original Column Name and Rename Column. Blank cells stay blank in the UI import flow.
- Updated Dataset to show the active file, worksheet and saved column names in the import layout. Removed the old preview and statistics table.
- Updated the Load sample confirmation to describe resetting the dashboard to the default sample.
- Added editable column names for uploads on Dataset. Save applies edits to the dashboard. Discard changes restores saved names. Switching tabs alone keeps edits pending.
- Dashboard persistence, advanced analytics, provider calls and production authentication remain deferred.

## Dashboard graph export

- Added local PNG, Word and Excel downloads for visible, filtered line, bar and pie charts. Exports omit interface controls, hidden charts and data tables.

## Workspace and chart builder

- Applied the OpsDIQ Operational Intelligence identity with local Inter, navy navigation, responsive controls and updated chart colors.
- Added first-visit file drop, Browse Files, Recent Workspace and Explore Sample using the existing import and reopen flow.
- Added six visual chart cards, shared configuration and live previews. Numeric scatter plots use the existing filtered aggregation and graph export paths.
- Replaced Done with a single Apply to dashboard action for chart selections and edits. Closing the popup cancels the draft.
- Added light and dark modes with a browser-local preference and updated the Load sample reset confirmation.
- Included visible KPI calculations above graphs in PNG, Word and Excel exports. Dashboards with only KPIs visible can also be exported.

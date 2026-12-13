# Changelog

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
- Display the active upload beside Import data, center the dashboard actions and toggle visual types immediately in Add view.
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

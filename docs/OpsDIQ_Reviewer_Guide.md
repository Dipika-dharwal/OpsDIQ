# OpsDIQ

Operational Intelligence  |  Developed by Dipika Dharwal

## From raw data to meaningful decisions.

OpsDIQ is a local, interactive analytics workspace that turns Excel and CSV files into configurable dashboards. It is designed for users who want to explore operational data without writing code or manually building every chart in a spreadsheet.

### What you can do today

| Capability | What it does |
| --- | --- |
| Import data | Upload Excel or CSV, select a worksheet, review detected headers and rename columns without changing the original file. |
| Explore data | Use filters generated from the uploaded dataset to narrow records and update dashboard results. |
| Visualize | Configure KPI cards, bar, line, donut and scatter charts, or tables using relevant fields and aggregations. |
| Calculate | Create derived numeric fields and use them in compatible filters and charts. An optional AI assistant is being enhanced. |
| Export | Download visible KPI cards and graphs as PNG, Word or Excel. Download the original uploaded file separately. |

### Start exploring

Open the welcome screen, upload a dataset, resume a recent workspace or select Explore Sample. The built-in synthetic retail dataset lets reviewers try the experience without supplying their own information. Light and dark themes are available.

Current release: local prototype. Dataset access is tied to the browser session; dashboard edits, filters and calculations reset on reload or import. Saved dashboards are planned.

## A first-time walkthrough

### 01  Import and review

Choose Import data, select a file and worksheet if applicable, then review the dataset profile. Correct column labels if needed and select Use dataset.

### 02  Explore and customize

Use the dynamic filters to focus on the records that matter. Open Add view, select a visualization, choose the relevant fields, aggregation and title, and review the live preview before applying it to the dashboard.

### 03  Example: incident analytics

An incident report could be explored by category, resource, priority or month, depending on its available columns. For example, group by Category and sum Effort Hours to identify where operational effort is concentrated.

Illustrative chart configuration (not a live screenshot)

| Setting | Example |
| --- | --- |
| Chart type | Bar chart |
| Dimension | Incident category |
| Measure | Effort hours |
| Aggregation | Sum |
| Chart title | Total effort by incident category |

### 04  Share the results

Export the visible KPI cards and graphs to PNG, Word or Excel. Exported results reflect active filters; tables and filter controls are excluded. Excel exports contain static chart images, not editable native charts.

## Calculations & technical foundation

### Calculations — actively being enhanced

Standard Calculation supports arithmetic between numeric columns. The optional AI Calculation Assistant translates a natural-language request into a proposed formula or metric for the user to review. The Calculations code is still being enhanced and refined; reviewers should treat this experience as work in progress.

> Example: “Multiply Quantity by Price and call it Gross.” The assistant proposes a formula, explains its interpretation and shows a small result preview. The user can refine the request or approve and apply the calculation. The deterministic analytics engine, not the language model, computes the results.

The optional assistant currently requires a compatible local model setup. It supports a limited set of row calculations and summary metrics; conditions, date arithmetic, constants and compound expressions are not yet supported.

### How the application is structured

| Component | Role |
| --- | --- |
| Frontend | React / TypeScript — upload, filters, calculations and dashboard components. |
| API & workflows | FastAPI and LangGraph — request handling, workflow orchestration and state. |
| Analytics & storage | Python services — ingestion, validation and deterministic calculations; local files and SQLite catalog. |
| AI assistant | Optional offline model adapter — intent interpretation and formula proposals. |
| Engineering | AGENTS.md, CONSTRAINTS.md, reusable skills, documentation and automated tests. |

Source: OpsDIQ repository README and frontend structure, main branch, reviewed December 12, 2026. Functionality described from source documentation; live browser behavior was not independently tested for this guide.

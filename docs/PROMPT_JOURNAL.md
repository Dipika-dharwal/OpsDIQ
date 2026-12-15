# How I built OpsDIQ with Codex

**December 12, 2026** · [Reviewer guide](OpsDIQ_Reviewer_Guide.md)

One of the most useful prompts I wrote was eight words long.

> can we do export in excel as well

I had already asked for image and Word exports. Once I could see the dashboard, I wanted to take the results back to the same place the data often came from. A second round of feedback changed what belonged in that export, too.

This journal follows the build from the first idea to the public repository. I’ve combined related messages into **merged prompts**, edited for clarity. **Original excerpts** preserve my wording. The notes after each prompt describe what changed in the application.

## 1. Give OpsDIQ its own project

**Original excerpt**

> create a folder project - OpsDIQ

**Merged prompt**

> I want someone to upload an operational spreadsheet, explore its fields and build a dashboard without writing code. My first idea was to add this to the existing DIQ application. Revert those changes and give OpsDIQ its own project. It should work with different kinds of spreadsheets, whatever the columns are called.

That decision gave OpsDIQ its own repository. I could now make decisions about analytics, storage and releases independently of the documentation application. The next question was how to keep that independence inside the codebase.

## 2. Decide who does the math

**Original excerpt**

> LangGraph should orchestrate workflows, but Pandas and DuckDB should perform actual data calculations. The application must remain functional even without an LLM API key.

**Merged prompt**

> Start with the engineering framework. Use React, TypeScript and Plotly for the interface, FastAPI for requests, and separate LangGraph workflows for importing, calculating and preparing charts. Keep data local with SQLite and Parquet. Document the boundaries, define reusable development skills and set up tests. Stop after Phase 0 so I can review the plan before feature development begins.

The [first commit](https://github.com/Dipika-dharwal/OpsDIQ/commit/60522ee) established the rules for the build. This choice mattered later when I asked for an AI assistant. There was already a calculation engine available to check its proposals.

## 3. Get a spreadsheet onto a working dashboard

**Merged prompt**

> Build the first local version. Let me upload a CSV or Excel workbook, choose a worksheet and review the detected columns. Generate filters from the actual fields. Let me create a calculation, choose how to summarize the results and compare several views. Include sample data and give me the local URL so I can test the whole experience myself.

A small example in the [data contracts](DATA_CONTRACTS.md#calculation-rules) captures the behavior I needed. Multiply quantity by price for three rows and the results are 10, 12 and 8. Filter those results to values of at least 10. The dashboard should show two rows totaling **22**. That example makes the order of operations easy to check by hand.

Once I could open the app, my prompts became much more specific.

## 4. Fix what happened when I hid a chart

**Original excerpt**

> remove the + sign from the "Add View" popup and somehow the dashboard showing duplicates. correct that to

**Merged prompt**

> Show the active filename next to Import data and let me click it to download the original file. Center Calculations and Add view. Start with the current views checked. Unchecking a view should hide it, and selecting it again should bring back the same view. If I hide everything, make “Add view” in the empty dashboard message open the same picker.

These requests defined what a checkbox meant. If I customized a bar chart, hid it and brought it back, I expected to see my edited chart exactly once. The empty dashboard also needed a way back to the charts.

## 5. Let me rename a column after import

**Merged prompt**

> Simplify Import dataset. Use the detected header and remove the row preview, unique counts and ranges. Show Original Column Name alongside Rename Column. Leave blank cells alone. Give Dataset the same layout so I can come back later, edit names and choose Save or Discard changes. Update the dashboard when I save.

I briefly asked for a **Blank to** field so I could fill missing values during import. In the next prompt I removed it. Renaming a heading and changing the values underneath it were two different decisions.

The [first working release](https://github.com/Dipika-dharwal/OpsDIQ/commit/79f2b67) kept the original file available for download. I could change a label, switch tabs and return to the pending edit. Saving updated the dashboard. Discarding restored the saved name.

## 6. Decide what belongs in an export

**Merged prompt**

> Add Export so I can take the visible graphs into an image or Word document. Leave out the filter panel and dashboard controls. Add Excel as well. Keep the current filters applied so the exported numbers match what I’m looking at.

Later, after revisiting the dashboard, I added one more requirement.

**Original excerpt**

> the export should display the top Calculations section also

The distinction was between the **Calculations button** and the **calculated values**. The button stays in the app. Visible KPI cards now appear above the graphs, even when those cards are the only results on screen. Excel contains static chart images. Data tables stay out of the export.

## 7. Give the first visit and the chart editor a clear next step

**Merged prompt**

> Keep the existing workflows and redesign the workspace around the OpsDIQ identity. Give first-time users a drop area, Browse Files, Recent Workspace and Explore Sample. Offer light and dark modes. In Add view, show visual cards for the available charts, let me configure the fields and show a live preview. Replace Done with one action, Apply to dashboard.

The welcome screen gave reviewers a way to try the app without supplying a file. In the editor, I could try a bar chart, line chart, donut, scatter plot, KPI or table before committing my changes. Closing the editor discarded the draft.

Even the sample confirmation needed a second pass. The final wording from my prompt explained what would happen to the current workspace.

> Are you sure you want to reset the dashboard to the default sample data?

## 8. Let AI propose a calculation and leave approval to me

**Merged prompt**

> Keep Standard Calculation available. Add an AI Calculation Assistant alongside it so I can describe the result I need in plain language. Ask a follow-up question when my request is ambiguous. Show the proposed formula, explain the interpretation and preview the results. Let me refine or cancel it. Apply only the version I approve.

For example, the [reviewer guide](OpsDIQ_Reviewer_Guide.md) uses *Multiply Quantity by Price and call it Gross.* I can check the selected fields and preview before adding Gross to the workspace. If I revise the request, I review the new proposal again.

This brought the build back to the decision in entry 2. The optional local model interprets the request. The analytics engine computes the preview and final result. Manual calculations still work without a model. The [assistant and workspace update](https://github.com/Dipika-dharwal/OpsDIQ/commit/af78af9) also added browser tests for clarification, revision and approval.

## 9. Make the project easy to review

**Merged prompt**

> Push the code to GitHub. Give me the repository link and the local application URL. Put the reviewer guide in docs and make it readable directly on GitHub. Keep the Markdown version and remove the Word copy. Make the code public while keeping control of changes to the repository.

The [public repository](https://github.com/Dipika-dharwal/OpsDIQ) lets people read the code and guide. To try the dashboard, reviewers follow the [local setup instructions](../README.md#local-setup) and open the app on their own computer. Publishing the source left the application running locally.

## What I’d repeat on the next build

I’d keep the early architecture review and start testing the interface as soon as a complete task works. The most useful follow-ups came from trying to undo or repeat an action. What happens if I hide the last chart? What if I spot a bad heading after import? What if I change my mind about a formula?

Those questions gave me concrete tests for the next build. Bring back the same chart once. Keep the original file intact. Ask for approval again when the formula changes.

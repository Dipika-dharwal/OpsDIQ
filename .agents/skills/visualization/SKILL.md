---
name: visualization
description: Build schema-driven React and Plotly configuration, interactive charts and dashboard layouts.
---

# visualization

## Purpose

Represent verified results faithfully across screen sizes.

## When to use

Adding a chart, series, axis setting, export or dashboard interaction.

## Required inputs

Approved chart set, column types, result grain, filter scope and output format.

## Implementation procedure

Map compatible fields to controls. Give every selected chart an independent specification. Validate compatibility server-side. Render verified data with accessible labels and a table equivalent. Translate selections to typed filters. Discard stale responses. For authorized exports preserve active scope and units.

## Relevant constraints

Avoid recalculating measures in the browser. Treat labels as plain text. Keep chart state separate from data.

## Expected outputs

Typed specification, controls, renderer and accessible fallback.

## Validation requirements

Check empty results, negative values, long labels, readable axes and keyboard navigation.

## Testing requirements

Use component tests for compatibility and independent edits. In Playwright compare displayed values with a known filtered result on narrow and wide screens.

## Common failure scenarios

A shared mutable config changes two tiles, or a stale response replaces a newer filter result.

## Definition of done

All applicable filters affect the right charts and users can recover from invalid choices.

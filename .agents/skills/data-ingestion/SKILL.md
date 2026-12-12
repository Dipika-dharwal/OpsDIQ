---
name: data-ingestion
description: Plan and test bounded CSV and Excel import, worksheet selection, schema inference and profiling.
---

# data ingestion

## Purpose

Keep imports reproducible and preserve the source.

## When to use

Changing parsing, quality checks, version identity or inferred field types.

## Required inputs

Synthetic file variants, configured limits, owner scope, selected sheet and optional header overrides.

## Implementation procedure

Validate the envelope and expanded workbook before parsing. Preserve immutable bytes and digest. List sheets, confirm ambiguous headers and infer types using evidence. Allocate stable field IDs separate from labels. Profile blanks, conversion failures and duplicate rows. Publish the selected projection only after validation.

## Relevant constraints

Never evaluate formulas or follow workbook links. Preserve leading zeros and original values. Defer version history UI to its approved phase.

## Expected outputs

Source reference, schema, quality report, preview and proposed filter kinds.

## Validation requirements

Reconcile source counts and header offset with parsed rows. Confirm original digest after overrides.

## Testing requirements

Cover quoted delimiters, duplicate headers, multiple sheets, empty files, mixed dates, identifiers and size failures.

## Common failure scenarios

Excel serial dates shift, duplicate names collide, or a failed import leaves a queryable partial file.

## Definition of done

Each conversion can be explained and repeated against the unchanged original.

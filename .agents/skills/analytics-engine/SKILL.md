---
name: analytics-engine
description: Implement deterministic filters, derived fields, measures and grouped analytics with Pandas and DuckDB.
---

# analytics engine

## Purpose

Produce auditable numbers independent of an LLM.

## When to use

Changing formula grammar, grouping, dates, aggregations, ranking, denominators or query execution.

## Required inputs

Versioned schema, input grain, typed expression tree, filter scope, expected numbers and null policy.

## Implementation procedure

Resolve stable IDs. Validate allowed operations and operands. Reject cycles. Compute row expressions required by filters before applying predicates. Aggregate at declared grain. Apply aggregate ratios and ordered windows only where authorized. Bind values and map identifiers through the schema.

## Relevant constraints

Never accept arbitrary code or SQL. Preserve precision until formatting. Specify denominator, timezone, sort order and zero handling.

## Expected outputs

Typed plan, deterministic result reference, warnings and calculation notes.

## Validation requirements

Compare group totals to independent expectations. Check empty groups and non-additive measures separately.

## Testing requirements

Hand-calculate fixtures with repeated keys, nulls, zero, leap days and derived-field predicates. Compare both engines when semantics overlap.

## Common failure scenarios

A ratio of sums becomes an average of ratios, or filtering precedes a dependent calculation.

## Definition of done

Every displayed metric traces to validated operands, scope and an independently checked result.

---
name: project-architecture
description: Place new capabilities and review dependency or contract changes in OpsDIQ.
---

# project architecture

## Purpose

Preserve independent release and test boundaries.

## When to use

A feature spans modules or introduces a library, schema or public interface.

## Required inputs

Authorized phase, caller map, prior decisions, lockfiles and affected contracts.

## Implementation procedure

Trace the request from transport to storage. Identify the existing owner for each invariant. Sketch imports and choose an interface at each infrastructure boundary. Compare extending an existing service with a new module. Record the trade-off in docs/DECISIONS.md.

## Relevant constraints

Avoid cycles and duplicate business rules. Keep database drivers behind repositories and provider SDKs behind adapters.

## Expected outputs

Placement map, decision entry, versioned contract diff and reproducible lock changes when needed.

## Validation requirements

Check reverse dependencies, supported clients, migrations and offline operation.

## Testing requirements

Run import checks and contract tests against current and previous payloads. Verify clean dependency resolution.

## Common failure scenarios

An API handler takes over aggregation, an adapter leaks SDK types, or a new package duplicates a locked capability.

## Definition of done

Existing callers remain supported or have a documented migration, and each changed rule has one owner.

---
name: testing
description: Select and execute OpsDIQ unit, contract, graph, integration, component and browser regression checks.
---

# testing

## Purpose

Establish trustworthy evidence for changes.

## When to use

Adding behavior, reproducing a defect or reporting phase readiness.

## Required inputs

Acceptance criteria, changed boundaries, synthetic fixture and an expected result computed independently.

## Implementation procedure

Map each criterion to a test. Build minimal synthetic fixtures. Isolate SQLite, Parquet and checkpoints in temporary paths. Test pure logic first, then routes and contracts, then UI behavior. Exercise the no-key path. Record exact commands and outcomes.

## Relevant constraints

Never use personal uploads or live services. Keep failure output free of sensitive rows. Avoid deriving expected values with the code under test.

## Expected outputs

Repeatable checks, fixture provenance and a coverage summary.

## Validation requirements

Verify the test detects the intended failure. Check that a fresh run needs no previous state.

## Testing requirements

Run pytest, frontend type checks and Vitest where relevant. Run Playwright for user journeys. Separate toolchain checks from feature coverage.

## Common failure scenarios

A stub hides a broken contract, tests share database rows, or a skipped suite appears green.

## Definition of done

Report passed, failed, skipped and unexecuted checks separately with remaining risks.

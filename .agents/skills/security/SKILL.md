---
name: security
description: Review OpsDIQ file handling, formula safety, access scope, secret handling and AI privacy.
---

# security

## Purpose

Preserve trust boundaries for untrusted files, requests and model replies.

## When to use

Introducing an input, lookup, export, logging path, external provider or resource-intensive operation.

## Required inputs

Data flow, authorization context, resource limits, allowed grammar and intended disclosures.

## Implementation procedure

Trace input through storage, query, rendering and logs. Enforce ownership before reads and writes. Bound bytes, expansion, rows and execution time. Reject unsupported syntax. Treat cell instructions as data. Require explicit disclosure approval and constrain model output to typed references.

## Relevant constraints

Keep credentials server-side. Never execute untrusted code, follow workbook links or send dataset context by default.

## Expected outputs

Boundary review, defensive validations, redacted failures and negative tests.

## Validation requirements

Confirm denied requests leave no output or checkpoint. Review logs and response fields for leakage.

## Testing requirements

Use synthetic invalid files, oversized inputs, invalid expressions, cross-session IDs and a fake provider that records unexpected calls.

## Common failure scenarios

A cached result bypasses authorization, an error echoes a row, or browser configuration exposes a secret.

## Definition of done

Unauthorized requests fail safely and legitimate local workflows still pass without external calls.

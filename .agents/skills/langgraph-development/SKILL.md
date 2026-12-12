---
name: langgraph-development
description: Design typed LangGraph workflows, independent nodes, conditional routes and recovery tests.
---

# langgraph development

## Purpose

Coordinate multi-step operations with explicit transitions.

## When to use

Adding or revising a graph, subgraph, approval interrupt or checkpoint.

## Required inputs

Workflow diagram, typed references, service interfaces, retry policy and authorization context.

## Implementation procedure

Specify state keys read and written per node. Inject services. Compose pure transitions, then add conditional edges for invalid inputs, manual confirmation and completion. Use an interrupt only for a real pause. Persist references with scoped thread IDs for resumable work. Reauthorize on resume and make writes idempotent.

## Relevant constraints

Keep frames, binary data, SQL drivers and rendering outside nodes. Skip model calls where deterministic checks suffice. Keep CRUD outside graphs.

## Expected outputs

Typed state, transition table, independently invocable graph and error contract.

## Validation requirements

Inspect checkpoint contents and verify every route terminates or reaches a documented pause.

## Testing requirements

Test each node with fakes. Exercise split paths, cancellation, retries, restart and denied resume using a temporary saver.

## Common failure scenarios

A replay duplicates a version, stale state skips validation, or a retry cycle never terminates.

## Definition of done

Every reachable outcome is covered and core paths pass with model access disabled.

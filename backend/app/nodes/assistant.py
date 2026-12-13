import hashlib
import json

from app.graphs.workflows import analytics, run
from app.schemas.assistant import Intent, Proposal
from app.schemas.contracts import Formula
from app.services import calculations as calc
from app.services.ingest import Invalid, require
from app.state.assistant import CalculationJob
from app.state.workflow import AnalysisJob
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from pydantic import ValidationError


def context(state, job):
    profile = job.store.lookup(job.scope, state["dataset"])
    formulas = [Formula.model_validate(f) for f in state["formulas"]]
    version, columns = calc.schema(profile, formulas)
    require(
        version == state.get("version", version),
        "Column names have changed. Cancel and start a new calculation.",
    )
    return profile, formulas, version, columns


def retrieve_schema(state, runtime: Runtime[CalculationJob]):
    profile, formulas, version, _ = context(state, runtime.context)
    if formulas:
        calc.validate_schema(profile, formulas)
    return {
        "version": version,
        "approved": False,
        "executed": False,
        "proposal": {},
        "preview_ref": "",
        "validation": "pending",
        "question": "",
        "status": "interpreting",
    }


def interpret(state, runtime: Runtime[CalculationJob]):
    job = runtime.context
    _, _, _, columns = context(state, job)
    previous = state["history"]
    latest = previous[-1]["feedback"] if previous else state["requirement"]
    instruction = calc.operation_text(latest, columns)
    if calc.unsupported(instruction):
        return {"intent": {"op": "unsupported"}}
    prompt = {
        "columns": columns,
        "row_operations": calc.ROW,
        "metrics": calc.METRIC,
        "requirement": state["requirement"],
        "conversation": [
            {
                "question": h["question"],
                "formula": h["proposal"].get("expression"),
                "feedback": h["feedback"],
            }
            for h in previous[-6:]
        ],
    }
    # A name-only refinement may inherit the previous operation, never an
    # unsupported condition or an ambiguous combination of operations.
    requested = None
    for message in reversed([state["requirement"], *[h["feedback"] for h in previous]]):
        text = calc.operation_text(message, columns)
        if calc.unsupported(text):
            return {"intent": {"op": "unsupported"}}
        operations = calc.requested_operations(text)
        if len(operations) > 1:
            return {"intent": {"op": "clarify", "question": "Which single operation should I use?"}}
        if operations:
            requested = next(iter(operations))
            break
    prompt["latest_instruction"] = latest
    if requested:
        prompt["requested_operator"] = requested
    try:
        raw = job.model.interpret(prompt)
        intent = Intent.model_validate(raw)
        if intent.op not in (requested, "clarify", "unsupported"):
            return {
                "intent": {
                    "op": "clarify",
                    "question": "Please confirm the operation and its inputs in order.",
                }
            }
        if intent.op == "clarify" and (not intent.question or not intent.question.endswith("?")):
            return {
                "intent": {"op": "clarify", "question": "Which columns and operation should I use?"}
            }
        return {"intent": intent.model_dump(exclude_none=True)}
    except ValidationError:
        return {
            "intent": {
                "op": "clarify",
                "question": "Could you name the operation and the exact columns to use?",
            }
        }
    except Invalid as exc:
        return {"intent": {"op": "clarify", "question": str(exc)}}


def clarify(state):
    intent = state["intent"]
    unsupported = intent["op"] == "unsupported"
    return {
        "status": "unsupported" if unsupported else "clarify",
        "validation": "not proposed",
        "question": calc.LIMITS
        if unsupported
        else intent.get("question") or "What operation and columns should I use?",
    }


def generate(state, runtime: Runtime[CalculationJob]):
    _, formulas, _, columns = context(state, runtime.context)
    messages = [state["requirement"], *[h["feedback"] for h in state["history"]]]
    try:
        proposal = calc.generate(
            Intent.model_validate(state["intent"]),
            columns,
            formulas,
            state["metric_names"],
            messages,
        )
        return {"proposal": proposal.model_dump(mode="json"), "status": "proposed"}
    except Invalid as exc:
        return {"status": "clarify", "question": str(exc), "validation": "invalid"}


def validate(state, runtime: Runtime[CalculationJob]):
    job = runtime.context
    profile, formulas, _, _ = context(state, job)
    proposal = Proposal.model_validate(state["proposal"])
    try:
        q = calc.query_for(formulas, proposal)
        # Validate against the current schema before attempting the preview.
        calc.validate_schema(profile, q.formulas, q.chart)
        return {"validation": "valid"}
    except Invalid as exc:
        return {"validation": "invalid", "status": "clarify", "question": str(exc), "proposal": {}}


def materialize(state, job):
    profile, formulas, _, _ = context(state, job)
    job.preview = calc.preview(
        job.store, job.scope, profile, formulas, Proposal.model_validate(state["proposal"])
    )
    return hashlib.sha256(json.dumps(job.preview, sort_keys=True).encode()).hexdigest()


def preview(state, runtime: Runtime[CalculationJob]):
    try:
        return {"preview_ref": materialize(state, runtime.context), "status": "review"}
    except Invalid as exc:
        return {"status": "clarify", "validation": "invalid", "question": str(exc), "proposal": {}}


def approval(state):
    reply = interrupt({"revision": state["revision"], "status": state["status"]})
    if reply["action"] == "cancel":
        return {"status": "cancelled", "approved": False}
    if reply["action"] == "approve":
        require(
            state["status"] == "review" and state["validation"] == "valid",
            "Review a valid proposal first.",
        )
        return {"approved": True, "status": "approved"}
    return {"feedback": reply["feedback"], "approved": False, "status": "refining"}


def feedback(state):
    turn = {
        "question": state["question"],
        "proposal": state["proposal"],
        "feedback": state["feedback"],
    }
    return {"history": [*state["history"], turn], "revision": state["revision"] + 1}


def execute(state, runtime: Runtime[CalculationJob]):
    job = runtime.context
    _, formulas, _, _ = context(state, job)
    require(
        state["approved"] and state["validation"] == "valid",
        "Review the formula before applying it.",
    )
    try:
        require(
            materialize(state, job) == state["preview_ref"],
            "The preview changed. Review the formula again.",
        )
        proposal = Proposal.model_validate(state["proposal"])
        query = calc.query_for(formulas, proposal)
        run(analytics, AnalysisJob(job.store, query), job.scope, state["dataset"])
        return {"status": "applied", "executed": True}
    except Invalid as exc:
        return {
            "status": "clarify",
            "approved": False,
            "validation": "invalid",
            "question": str(exc),
        }

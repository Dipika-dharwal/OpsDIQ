from uuid import uuid4

from app.graphs.assistant import build_assistant
from app.nodes.assistant import context, materialize
from app.repositories.assistant import checkpoint
from app.services.ingest import require
from app.state.assistant import CalculationJob
from langgraph.types import Command


def interact(store, scope, dataset, model, *, start=None, thread=None, decision=None):
    store.lookup(scope, dataset)
    job = CalculationJob(store, scope, model)
    thread = thread or uuid4().hex
    with checkpoint(store, scope, dataset, thread) as (saver, config):
        graph = build_assistant(saver)
        if start:
            initial = {
                **start.model_dump(mode="json"),
                "dataset": dataset,
                "history": [],
                "revision": 1,
            }
            graph.invoke(initial, config, context=job)
        else:
            snapshot = graph.get_state(config)
            state = snapshot.values
            if not state or state["dataset"] != dataset:
                raise LookupError
            if decision:
                require(
                    decision.revision == state["revision"],
                    "This review has changed. Reopen the assistant.",
                )
                if decision.action == "cancel":
                    if snapshot.interrupts:
                        graph.invoke(Command(resume={"action": "cancel"}), config, context=job)
                    saver.delete_thread(config["configurable"]["thread_id"])
                    return {"status": "cancelled"}
                require(bool(snapshot.interrupts), "This calculation has already been processed.")
                context(state, job)
                if decision.action == "approve":
                    require(
                        state["status"] == "review" and not decision.feedback,
                        "Approve the current review without changes or refine it first.",
                    )
                else:
                    require(bool(decision.feedback), "Describe what to change.")
                graph.invoke(Command(resume=decision.model_dump()), config, context=job)
        state = graph.get_state(config).values
        if state["status"] == "review" and job.preview is None:
            require(
                materialize(state, job) == state["preview_ref"],
                "The dataset has changed. Start again.",
            )
        if state["status"] == "applied":
            context(state, job)
        return {
            **{
                k: state[k]
                for k in (
                    "status",
                    "revision",
                    "requirement",
                    "question",
                    "proposal",
                    "formulas",
                    "validation",
                    "approved",
                    "executed",
                )
            },
            "thread": thread,
            "preview": job.preview,
            "history": state["history"][-6:],
        }

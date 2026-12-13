"""Compile once. Runtime context is request-local and never checkpointed."""

from app.nodes import steps
from app.services.ingest import Invalid
from app.state.workflow import AnalysisJob, ImportJob, State
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime


def operation(fn):
    def execute(state: State, runtime: Runtime):
        try:
            return {"step": fn.__name__, **(fn(runtime.context, state) or {})}
        except Invalid as exc:
            return {"step": fn.__name__, "status": "failed", "error": str(exc)}

    return execute


def route(next_step):
    def choose(state):
        return next_step if state["status"] == "running" else END

    return choose


def workflow(context, *nodes):
    builder = StateGraph(State, context_schema=context)
    builder.add_edge(START, nodes[0].__name__)
    for i, fn in enumerate(nodes):
        name = fn.__name__
        builder.add_node(name, operation(fn))
        target = nodes[i + 1].__name__ if i + 1 < len(nodes) else "complete"
        builder.add_conditional_edges(name, route(target), [target, END])
    builder.add_node("complete", lambda state: {"status": "ready"})
    builder.add_edge("complete", END)
    return builder.compile()


ingestion = workflow(
    ImportJob,
    steps.validate_file,
    steps.parse,
    steps.detect,
    steps.profile,
    steps.validate_data,
    steps.filters,
    steps.publish,
)
analytics = workflow(
    AnalysisJob,
    steps.validate_request,
    steps.load,
    steps.resolve,
    steps.apply_filters,
    steps.aggregate,
    steps.verify,
)
visualization = workflow(AnalysisJob, steps.validate_chart, steps.prepare)


def run(graph, job, scope, dataset=""):
    state = graph.invoke({"scope": scope, "dataset": dataset, "status": "running"}, context=job)
    if state["status"] == "failed":
        raise Invalid(state["error"])
    return state

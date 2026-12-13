from app.nodes import assistant as nodes
from app.state.assistant import CalculationJob, CalculationState
from langgraph.graph import END, START, StateGraph


def build_assistant(saver):
    graph = StateGraph(CalculationState, context_schema=CalculationJob)
    for fn in (
        nodes.retrieve_schema,
        nodes.interpret,
        nodes.clarify,
        nodes.generate,
        nodes.validate,
        nodes.preview,
        nodes.approval,
        nodes.feedback,
        nodes.execute,
    ):
        graph.add_node(fn.__name__, fn)
    graph.add_edge(START, "retrieve_schema")
    graph.add_edge("retrieve_schema", "interpret")
    graph.add_conditional_edges(
        "interpret",
        lambda s: "clarify" if s["intent"]["op"] in ("clarify", "unsupported") else "generate",
    )
    graph.add_edge("clarify", "approval")
    graph.add_conditional_edges("generate", lambda s: "validate" if s["proposal"] else "approval")
    graph.add_conditional_edges(
        "validate", lambda s: "preview" if s["validation"] == "valid" else "approval"
    )
    graph.add_edge("preview", "approval")
    graph.add_conditional_edges(
        "approval",
        lambda s: {"approved": "execute", "cancelled": END, "refining": "feedback"}[s["status"]],
    )
    graph.add_edge("feedback", "retrieve_schema")
    graph.add_conditional_edges("execute", lambda s: END if s["executed"] else "approval")
    return graph.compile(checkpointer=saver)

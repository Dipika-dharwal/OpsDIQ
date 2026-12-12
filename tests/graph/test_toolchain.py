from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph


class Probe(TypedDict):
    ready: bool


def test_sqlite_saver_survives_reopen(tmp_path):
    graph = StateGraph(Probe)
    graph.add_node("probe", lambda state: {"ready": True})
    graph.add_edge(START, "probe")
    graph.add_edge("probe", END)
    config = {"configurable": {"thread_id": "test-only"}}
    path = str(tmp_path / "probe.sqlite")
    with SqliteSaver.from_conn_string(path) as saver:
        graph.compile(checkpointer=saver).invoke({"ready": False}, config)
    with SqliteSaver.from_conn_string(path) as saver:
        assert graph.compile(checkpointer=saver).get_state(config).values == {"ready": True}

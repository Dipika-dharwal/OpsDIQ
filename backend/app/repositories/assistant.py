"""One local single-process writer, with isolated browser/dataset checkpoint keys."""

import hashlib
from contextlib import contextmanager
from threading import Lock

from langgraph.checkpoint.sqlite import SqliteSaver

_writer = Lock()


@contextmanager
def checkpoint(store, scope, dataset, thread):
    thread_id = hashlib.sha256(f"{scope}:{dataset}:{thread}".encode()).hexdigest()
    with _writer, SqliteSaver.from_conn_string(str(store.root / "assistant.sqlite")) as saver:
        yield saver, {"configurable": {"thread_id": thread_id}}

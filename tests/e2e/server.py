"""Serve built frontend with a disposable database and a synthetic interpreter."""

import os
import tempfile

import uvicorn
from app.api.main import app
from app.llm.local import LocalModel


class TestInterpreter:
    def interpret(self, context):
        text = context["latest_instruction"]
        if text == "Calculate something":
            return {"op": "clarify", "question": "Which inputs?"}
        if text == "Average Gross":
            return {"op": "average", "left": "f0", "name": "Mean gross"}
        if "multiply" in text:
            return {"op": "*", "left": "c0", "right": "c1", "name": "Gross"}
        return {"op": "/", "left": "c0", "right": "c1", "name": "Ratio"}


with tempfile.TemporaryDirectory() as folder:
    os.environ["OPSDIQ_DATA_DIR"] = folder
    app.dependency_overrides[LocalModel] = TestInterpreter
    uvicorn.run(app, host="127.0.0.1", port=5199, log_level="warning")

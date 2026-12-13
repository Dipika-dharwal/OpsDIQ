"""Serve built frontend with a disposable database for Playwright."""

import os
import tempfile

import uvicorn

with tempfile.TemporaryDirectory() as folder:
    os.environ["OPSDIQ_DATA_DIR"] = folder
    uvicorn.run("app.api.main:app", host="127.0.0.1", port=5199, log_level="warning")

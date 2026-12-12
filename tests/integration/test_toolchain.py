import duckdb
import pandas as pd
from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_data_libraries_exchange_synthetic_values(tmp_path):
    frame = pd.DataFrame({"probe": [1, 2]})
    workbook = tmp_path / "probe.xlsx"
    parquet = tmp_path / "probe.parquet"
    frame.to_excel(workbook, engine="openpyxl", index=False)
    pd.read_excel(workbook, engine="openpyxl").to_parquet(parquet, engine="pyarrow")
    with duckdb.connect(":memory:") as db:
        rows = db.execute("SELECT probe FROM read_parquet(?) ORDER BY probe", [str(parquet)])
        assert rows.fetchall() == [(1,), (2,)]


def test_in_process_fastapi_harness():
    with TestClient(FastAPI()) as client:
        assert client.get("/openapi.json").json()["paths"] == {}

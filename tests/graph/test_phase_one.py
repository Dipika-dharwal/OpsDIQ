from io import BytesIO

import pytest
from app.graphs.workflows import analytics, ingestion, run, visualization
from app.repositories.local import Local
from app.schemas.contracts import ImportOptions, Query
from app.services.ingest import Invalid
from app.state.workflow import AnalysisJob, ImportJob
from openpyxl import Workbook

RAW = b"Qty,Price,Area,Day,Code,Active\n2,5,A,2024-02-29,001,True\n3,4,B,2024-03-01,002,False\n4,2,A,2024-03-02,003,True\n"
FORMULA = {"id": "f0", "left": "c0", "right": "c1", "op": "*", "name": "Gross"}
CHART = {"kind": "kpi", "agg": "sum", "y": "f0", "title": "Total"}


@pytest.fixture
def dataset(tmp_path):
    job = ImportJob(Local(tmp_path), "qty.csv", RAW, ImportOptions(publish=True))
    state = run(ingestion, job, "local")
    assert state["status"] == "ready"
    assert (tmp_path / "uploads" / state["dataset"]).read_bytes() == RAW
    assert all(isinstance(v, (int, str)) for v in state.values())
    assert [c.kind for c in job.profile.columns] == [
        "number",
        "number",
        "category",
        "date",
        "identifier",
        "boolean",
    ]
    return job.catalog, state["dataset"]


def execute(dataset, **opts):
    store, key = dataset
    job = AnalysisJob(store, Query.model_validate(opts))
    run(analytics, job, "local", key)
    if job.query.chart:
        run(visualization, job, "local", key)
    return job.result


@pytest.mark.parametrize(
    "agg,expected",
    [
        ("count", 3),
        ("distinct", 3),
        ("sum", 9),
        ("average", 3),
        ("min", 2),
        ("max", 4),
        ("median", 3),
    ],
)
def test_reducers(dataset, agg, expected):
    assert execute(dataset, chart=dict(CHART, agg=agg, y="c0")).rows == [[expected]]


def test_calculate_before_filter(dataset):
    rules = {"items": [{"field": "f0", "mode": "range", "values": ["10", ""]}]}
    res = execute(dataset, formulas=[FORMULA], filters=rules, chart=CHART)
    assert (res.count, res.rows) == (2, [[22]])
    local = {"items": [{"field": "c2", "mode": "in", "values": ["A"]}]}
    res = execute(dataset, formulas=[FORMULA], filters=rules, chart=dict(CHART, local=local))
    assert res.rows == [[10]]


def test_or_date_and_boolean(dataset):
    rules = {
        "join": "or",
        "items": [
            {"field": "c3", "mode": "range", "values": ["", "2024-02-29"]},
            {"field": "c5", "mode": "in", "values": ["false"]},
        ],
    }
    assert execute(dataset, filters=rules).count == 2
    assert (
        execute(
            dataset, filters={"items": [{"field": "c4", "mode": "exact", "values": ["001"]}]}
        ).count
        == 1
    )


@pytest.mark.parametrize("op,expected", [("+", 7), ("-", -3), ("*", 10), ("/", 0.4)])
def test_row_operations(dataset, op, expected):
    assert execute(dataset, formulas=[dict(FORMULA, op=op)]).rows[0] == [expected]


def test_cycles_and_types(dataset):
    for left in ["f0", "c2", "c99"]:
        with pytest.raises(Invalid):
            execute(dataset, formulas=[dict(FORMULA, left=left)])
    with pytest.raises(Invalid):
        execute(dataset, chart=dict(CHART, y="c2"))
    with pytest.raises(LookupError):
        dataset[0].load("someone else", dataset[1])


def test_blank_and_zero(tmp_path):
    job = ImportJob(
        Local(tmp_path), "demo.csv", b"X,Y\n1,0\n,3\n1,0\n", ImportOptions(publish=True)
    )
    key = run(ingestion, job, "local")["dataset"]
    assert job.profile.duplicates == 1
    r = execute((job.catalog, key), formulas=[dict(FORMULA, op="/")], chart=CHART)
    assert r.rows == [[None]] and "2 zero" in r.warnings[0]


def test_sheet_and_rename(tmp_path):
    wb = Workbook()
    wb.active.append(["Other"])
    ws = wb.create_sheet("Sales")
    ws.append(["Title"])
    ws.append(["Code", "Code"])
    ws.append(["001", "A"])
    data = BytesIO()
    wb.save(data)
    job = ImportJob(Local(tmp_path), "data.xlsx", data.getvalue(), ImportOptions())
    assert run(ingestion, job, "local")["status"] == "select_sheet"
    assert job.sheets == ["Sheet", "Sales"]
    job.opts = ImportOptions(
        sheet="Sales", header=2, labels={"c1": "Group"}, types={"c0": "text"}, publish=True
    )
    run(ingestion, job, "local")
    assert job.profile.columns[0].kind == "text"
    assert job.profile.preview == [["001", "A"]]


@pytest.mark.parametrize(
    "name,raw",
    [
        ("x.csv", b"Headers"),
        ("x.xlsx", RAW),
        ("x.csv", b"\xff"),
        ("x.xls", RAW),
        ("x.csv", b"x" * 5000001),
    ],
)
def test_invalid_imports(tmp_path, name, raw):
    with pytest.raises(Invalid):
        run(ingestion, ImportJob(Local(tmp_path), name, raw, ImportOptions(publish=True)), "local")
    assert not list((tmp_path / "uploads").iterdir())


def test_fill_blanks_before_analytics(tmp_path):
    raw = b"\nQty,Area,Other\n2,,\n  ,East,1\n0,West,3"
    opts = ImportOptions(
        labels={"c0": "Units"}, fill_blanks={"c0": "4", "c1": "Unknown", "c2": ""}, publish=True
    )
    job = ImportJob(Local(tmp_path), "fill.csv", raw, opts)
    key = run(ingestion, job, "local")["dataset"]
    p = job.catalog.lookup("local", key)
    assert p.header == 2
    assert p.columns[0].original_name == "Qty" and p.columns[0].name == "Units"
    assert [c.missing for c in p.columns] == [0, 0, 1]
    assert "Unknown" in p.columns[1].choices
    assert p.preview[1][0] == ""
    assert job.catalog.original("local", key)[1] == raw
    assert execute((job.catalog, key), chart=dict(CHART, y="c0")).rows == [[6.0]]


@pytest.mark.parametrize("fills", [{"c0": "oops"}, {"c9": "0"}])
def test_invalid_fill_not_published(tmp_path, fills):
    opts = ImportOptions(fill_blanks=fills, publish=True)
    job = ImportJob(Local(tmp_path), "fill.csv", b"A,B\n1,x\n,y", opts)
    with pytest.raises(Invalid):
        run(ingestion, job, "local")
    assert not list((tmp_path / "uploads").iterdir())


def test_scatter_grouping_and_missing_coordinates(tmp_path):
    job = ImportJob(
        Local(tmp_path), "xy.csv", b"X,Y,Area\n2,9,A\n2,3,B\n5,4,C\n,9,A\n6,,B",
        ImportOptions(publish=True),
    )
    dataset = (job.catalog, run(ingestion, job, "local")["dataset"])
    chart = dict(CHART, kind="scatter", x="c0", agg="average")
    result = execute(dataset, formulas=[FORMULA], chart=chart)
    assert result.rows == [[2, 12], [5, 20]]
    assert result.count == 5 and "missing coordinates" in result.warnings[0]
    with pytest.raises(Invalid, match="numeric X"):
        execute(dataset, chart=dict(chart, x="c2", y="c1"))

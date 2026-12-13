from app.services import analytics as calc
from app.services import ingest as files


def validate_file(job, state):
    try:
        job.sheets = files.inspect(job.name, job.raw)
    except files.Invalid:
        raise
    except Exception:  # noqa: BLE001 - normalize parser errors without file data
        raise files.Invalid("Cannot read this workbook. Use a valid, unencrypted XLSX.") from None
    job.sheet = job.opts.sheet
    if job.sheets and job.sheet is None:
        if len(job.sheets) > 1:
            return {"status": "select_sheet"}
        job.sheet = job.sheets[0]
    files.require(
        job.sheet in job.sheets or (not job.sheets and job.sheet is None),
        "Select an available sheet.",
    )


def parse(job, state):
    try:
        job.parsed = files.parse(job.raw, job.sheet, job.opts.header)
    except files.Invalid:
        raise
    except Exception:  # noqa: BLE001 - normalize parser errors without file data
        raise files.Invalid("Check the file structure, quoting and UTF-8 encoding.") from None


def detect(job, state):
    job.inferred = {k: files.detect(s) for k, s in job.parsed[2].items()}


def profile(job, state):
    job.profile, job.frame = files.profile(
        job.name, job.raw, job.sheets, job.sheet, job.opts, job.parsed, job.inferred
    )


def validate_data(job, state):
    files.require(job.profile.rows == len(job.frame), "Row counts do not match.")
    if job.opts.publish:
        files.validate_names(job.profile.columns)
    return {"rows": len(job.frame)}


def filters(job, state):
    files.controls(job.profile, job.frame)


def publish(job, state):
    if job.opts.publish:
        return {"dataset": job.catalog.publish(state["scope"], job.profile, job.raw, job.frame)}


def validate_request(job, state):
    profile = job.catalog.lookup(state["scope"], state["dataset"])
    job.fields = {c.id: c for c in profile.columns}


def load(job, state):
    job.frame = job.catalog.load(state["scope"], state["dataset"])


def resolve(job, state):
    job.warnings = calc.derive(job.frame, job.fields, job.query.formulas)
    if job.query.chart:
        calc.compatible(job.query.chart, job.fields)


def apply_filters(job, state):
    job.frame = calc.select(job.frame, job.fields, job.query.filters)
    if job.query.chart:
        job.frame = calc.select(job.frame, job.fields, job.query.chart.local)
    return {"rows": len(job.frame)}


def aggregate(job, state):
    job.result = calc.calculate(job.frame, job.fields, job.query, job.warnings)


def verify(job, state):
    calc.verify(job.result)


def validate_chart(job, state):
    calc.compatible(job.query.chart, job.fields)
    return {"grouped": job.query.chart.kind not in ("kpi", "table")}


def prepare(job, state):
    result = job.result
    files.require(
        result.kind == job.query.chart.kind
        and all(len(row) == len(result.labels) for row in result.rows),
        "Invalid chart shape.",
    )
    if state["grouped"] and len(result.rows) > 60:
        result.warnings.append("Dense chart. Filter groups or inspect the values table.")

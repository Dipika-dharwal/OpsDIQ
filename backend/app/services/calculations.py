"""Turn a limited intent into a specification. Never evaluate model text."""

import hashlib
import json
import re

import pandas as pd
from app.schemas.assistant import Intent, Proposal
from app.schemas.contracts import Chart, Formula, Query
from app.services import analytics
from app.services.ingest import require

ROW = {"+": "add", "-": "subtract", "*": "multiply", "/": "divide", "percent": "percentage"}
METRIC = {
    "sum": "Sum",
    "average": "Average",
    "min": "Minimum",
    "max": "Maximum",
    "count": "Count rows",
    "distinct": "Count distinct",
    "median": "Median",
}
LIMITS = (
    "I can combine two numeric columns per row, calculate a percentage ratio, "
    "or calculate one aggregate. Conditions, dates, constants and multi-step expressions "
    "are not supported. What would you like to calculate instead?"
)


def schema(profile, formulas):
    columns = [{"id": c.id, "name": c.name, "kind": c.kind} for c in profile.columns]
    version = hashlib.sha256(json.dumps([profile.id, profile.digest, columns]).encode()).hexdigest()
    for f in formulas:
        columns.append(
            {
                "id": f.id,
                "name": f.name,
                "kind": "number",
                "calculation": {"left": f.left, "right": f.right, "op": f.op},
            }
        )
    return version, columns


def validate_schema(profile, formulas, chart=None):
    fields = {c.id: c for c in profile.columns}
    empty = pd.DataFrame({key: pd.Series(dtype=float) for key in fields})
    analytics.derive(empty, fields, formulas)
    if chart:
        analytics.compatible(chart, fields)


def operation_text(text, columns):
    # Guard against the model dropping conditions and returning a simpler expression.
    text = text.casefold()
    for col in sorted(columns, key=lambda c: -len(c["name"])):
        text = re.sub(r"(?<!\w)" + re.escape(col["name"].casefold()) + r"(?!\w)", " FIELD ", text)
    return text


def unsupported(text):
    return bool(
        re.search(
            r"\b(if|when|where|unless|otherwise|conditional|only for|group by|per month|"
            r"date|days?|months?|years?|yesterday|today|running total|rolling|growth|"
            r"percent(?:age)? change|greater than|less than|above|below)\b|[<>]|(?<!\w)\d+(?!\w)",
            text,
        )
    )


OPERATORS = {
    "+": r"\b(add|plus)\b|\+",
    "-": r"\b(subtract|minus|difference)\b| - ",
    "*": r"\b(multiply|multiplied|times|product)\b|[×*]",
    "/": r"\b(divide|divided|ratio|over)\b|[/÷]",
    "percent": r"\b(percent|percentage)\b|%",
    "sum": r"\b(sum|total)\b",
    "average": r"\b(mean|average|avg)\b",
    "min": r"\b(minimum|min|lowest|smallest)\b",
    "max": r"\b(maximum|max|highest|largest)\b",
    "median": r"\bmedian\b",
    "distinct": r"\b(distinct|unique)\b",
    "count": r"\b(count|how many)\b",
}


def requested_operations(text):
    instructions = re.split(r"\b(call it|name it|named|called)\b", text)[0]
    found = {op for op, pattern in OPERATORS.items() if re.search(pattern, instructions)}
    if "distinct" in found:
        found.discard("count")
    if "percent" in found:
        found.discard("/")
    return found


def generate(intent: Intent, columns, formulas, reserved, messages):
    fields = {c["id"]: c for c in columns}
    op = intent.op
    row = op in ROW
    ids = [intent.left, intent.right] if row else ([] if op == "count" else [intent.left])
    require(
        all(i in fields for i in ids),
        "Which existing columns should I use? Include their exact names.",
    )
    require(row or not intent.right, "Which single column should I aggregate?")
    require(
        op != "count" or not intent.left, "Should I count all rows or distinct values of a column?"
    )
    require(
        op == "distinct" or all(fields[i]["kind"] == "number" for i in ids),
        "Which numeric columns should I use for this calculation?",
    )
    names = [fields[i]["name"] for i in ids]
    # Do not silently substitute a model-selected business field.
    text = " ".join(messages).casefold()
    if row:
        require(
            ids[0] != ids[1] or text.count(names[0].casefold()) >= 2,
            "Which two input columns should I use?",
        )
    if op == "count":
        require(
            re.search(r"\b(rows?|records?|entries)\b", text),
            "Do you want a count of all rows or distinct values in a column?",
        )
    for name, key in zip(names, ids, strict=True):
        require(
            any(
                re.search(r"(?<!\w)" + re.escape(label.casefold()) + r"(?!\w)", text)
                for label in (name, key)
            ),
            "Which columns do you mean? Please include their names.",
        )
    if row:
        require(len(formulas) < 12, "This dataset already has 12 calculated fields.")
        a, b = names
        expression = f"[{a}] {op} [{b}]" if op != "percent" else f"([{a}] / [{b}]) × 100"
        explanation = {
            "+": f"Add {a} and {b} for each row.",
            "-": f"Subtract {b} from {a} for each row.",
            "*": f"Multiply {a} by {b} for each row.",
            "/": f"Divide {a} by {b} for each row.",
            "percent": f"Express {a} as a percentage of {b} for each row. 25 means 25%.",
        }[op]
        conditions = [
            "A missing input leaves the result blank. Values display to two decimal places."
        ]
        if op in ("/", "percent"):
            conditions.append(f"A zero in {b} leaves the result blank.")
        name = intent.name or expression[:100]
        spec = Formula(id=f"f{len(formulas)}", name=name, left=ids[0], right=ids[1], op=op)
    else:
        require(len(reserved) < 12, "The workspace has reached its metric limit.")
        expression = METRIC[op] + (f"([{names[0]}])" if ids else "")
        explanation = f"Calculate {expression} across the rows matching dashboard filters."
        conditions = [
            "Count includes all rows, even those with missing values."
            if op == "count"
            else "Missing values are excluded. Distinct count returns zero for no values."
            if op == "distinct"
            else "Missing values are excluded. No values gives a blank result."
        ]
        name = intent.name or expression[:100]
        spec = Chart(kind="kpi", title=name, agg=op, y=intent.left)
    require(
        name.casefold() not in {n.casefold() for n in [*reserved, *(c["name"] for c in columns)]},
        "That name is already in use. What should this calculation be called?",
    )
    return Proposal(
        name=name,
        kind="row" if row else "metric",
        expression=expression,
        explanation=explanation,
        inputs=names,
        output="percentage" if op == "percent" else "number",
        conditions=conditions,
        spec=spec,
    )


def query_for(formulas, proposal):
    if proposal.kind == "row":
        return Query(formulas=[*formulas, proposal.spec])
    return Query(formulas=formulas, chart=proposal.spec)


def preview(store, scope, profile, formulas, proposal):
    # Use only a source head and only return the operands used for this proposal.
    frame = store.load(scope, profile.id).head(5).copy()
    fields = {c.id: c for c in profile.columns}
    query = query_for(formulas, proposal)
    warnings = analytics.derive(frame, fields, query.formulas)
    if query.chart:
        analytics.compatible(query.chart, fields)
    result = analytics.calculate(frame, fields, query, warnings)
    analytics.verify(result)
    keys = (
        [proposal.spec.left, proposal.spec.right]
        if proposal.kind == "row"
        else [proposal.spec.y]
        if proposal.spec.y
        else []
    )
    values = frame[keys].astype(object)
    rows = values.where(values.notna(), None).values.tolist() if keys else []
    if proposal.kind == "row":
        rows = [row + out for row, out in zip(rows, result.rows, strict=True)]
    return {
        "rows": rows,
        "count": len(frame),
        "warnings": result.warnings,
        "metric": result.rows[0][0] if query.chart else None,
    }

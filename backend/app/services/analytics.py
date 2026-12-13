import math

import duckdb
import numpy as np
import pandas as pd
from app.schemas.contracts import Column, Result
from app.services.ingest import Invalid, require


def derive(frame, fields, formulas):
    warnings = []
    for f in formulas:
        require(
            f.id not in fields
            and f.name.casefold() not in {c.name.casefold() for c in fields.values()},
            "Use a unique calculation name and ID.",
        )
        require(
            all(k in fields and fields[k].kind == "number" for k in (f.left, f.right)),
            "Choose two numeric fields defined before this calculation.",
        )
        a, b = frame[f.left], frame[f.right]
        if f.op in ("/", "percent"):
            zeros = int(b.eq(0).sum())
            if zeros:
                warnings.append(
                    f"{f.name} · {zeros} zero denominators in source, treated as missing."
                )
            b = b.mask(b == 0)
        value = {"+": a.add, "-": a.sub, "*": a.mul, "/": a.div, "percent": a.div}[f.op](b)
        if f.op == "percent":
            value = value * 100
        require(not np.isinf(value).any(), "Calculation exceeds numeric range.")
        frame[f.id] = value
        fields[f.id] = Column(
            id=f.id,
            name=f.name,
            kind="number",
            inferred="number",
            missing=int(value.isna().sum()),
            invalid=0,
            unique=value.nunique(),
            control="range",
        )
    return warnings


def predicate(s, field, rule):
    v = rule.values
    if rule.mode == "missing":
        return s.isna()
    require(rule.mode == field.control, "Choose a compatible filter.")
    if rule.mode == "range":
        require(len(v) == 2, "Enter lower and upper bounds.")
        if field.kind == "number":
            try:
                limits = [float(a) if a else None for a in v]
            except ValueError:
                raise Invalid("Use numeric bounds.") from None
            require(all(a is None or math.isfinite(a) for a in limits), "Use finite bounds.")
        else:
            from datetime import date

            try:
                limits = [date.fromisoformat(a).isoformat() if a else None for a in v]
            except ValueError:
                raise Invalid("Use YYYY-MM-DD for dates.") from None
            s = s.str[:10]
        lo, hi = limits
        require(lo is None or hi is None or lo <= hi, "Minimum must not exceed maximum.")
        mask = s.notna()
        if lo is not None:
            mask &= s >= lo
        if hi is not None:
            mask &= s <= hi
        return mask
    if rule.mode == "in":
        return s.isin(v)
    require(len(v) == 1, "Enter one search value.")
    if rule.mode == "contains":
        return s.str.contains(v[0], case=False, regex=False, na=False)
    return s.eq(v[0]).fillna(False)


def select(frame, fields, filters):
    if not filters.items:
        return frame
    mask = pd.Series(filters.join == "and", index=frame.index)
    for rule in filters.items:
        require(rule.field in fields, "Unknown filter field.")
        include = predicate(frame[rule.field], fields[rule.field], rule)
        mask = mask & include if filters.join == "and" else mask | include
    return frame.loc[mask]


def compatible(c, fields):
    if c.kind == "table":
        return
    if c.kind != "kpi":
        require(c.x in fields, "Choose a grouping column.")
    if c.kind == "scatter":
        require(fields[c.x].kind == "number", "Scatter plots need a numeric X-axis.")
    if c.agg != "count":
        require(c.y in fields, "Choose a measure.")
        require(
            c.agg == "distinct" or fields[c.y].kind == "number",
            "Select a numeric measure or use a count.",
        )


def calculate(frame, fields, q, warnings):
    c = q.chart
    precision = {f.id: f.precision for f in q.formulas}
    if c is None or c.kind == "table":
        keys = list(fields) if c else list(fields)[-1:]
        display = frame[keys].head(100 if c else 5).copy()
        for key in keys:
            if key in precision:
                display[key] = display[key].round(precision[key])
        return Result(
            count=len(frame),
            warnings=warnings,
            rows=display.astype(object).where(display.notna(), None).values.tolist(),
            keys=keys,
            labels=[fields[k].name for k in keys],
            kind="table",
            title=c.title if c else "Preview",
            total=len(frame),
        )
    grouped = c.kind != "kpi"
    # Only schema-validated positional keys and constant aggregate fragments reach SQL.
    y = f'"{c.y}"'
    reduction = {
        "count": "count(*)",
        "distinct": f"count(distinct {y})",
        "sum": f"sum({y})",
        "average": f"avg({y})",
        "min": f"min({y})",
        "max": f"max({y})",
        "median": f"median({y})",
    }[c.agg]
    group = f'"{c.x}",' if grouped else ""
    suffix = "GROUP BY 1 ORDER BY 1 NULLS LAST LIMIT 501" if grouped else ""
    with duckdb.connect(":memory:", config={"threads": 2, "enable_external_access": False}) as db:
        db.register("filtered", frame)
        rows = db.execute(f"SELECT {group} {reduction} FROM filtered {suffix}").fetchall()
    require(len(rows) <= 500, "Over 500 groups. Narrow the filters or choose another grouping.")
    if c.kind == "scatter":
        points = [row for row in rows if None not in row]
        if len(points) < len(rows):
            warnings.append("Groups with missing coordinates are omitted from this scatter plot.")
        require(not len(frame) or points, "No complete coordinates. Choose another field.")
        rows = points
    label = "Row count" if c.agg == "count" else f"{c.agg.title()} · {fields[c.y].name}"
    return Result(
        count=len(frame),
        warnings=warnings,
        rows=rows,
        total=len(rows),
        kind=c.kind,
        title=c.title,
        labels=([fields[c.x].name] if grouped else []) + [label],
        precision=precision.get(c.y, 2),
    )


def verify(result):
    require(
        all(not isinstance(x, float) or math.isfinite(x) for row in result.rows for x in row),
        "Result exceeds numeric limits.",
    )
    if result.kind == "pie" and result.rows:
        values = [r[1] for r in result.rows if r[1] is not None]
        require(
            len(result.rows) <= 20 and values and min(values) >= 0 and max(values) > 0,
            "Pie charts need up to 20 groups and nonnegative values with a positive total.",
        )

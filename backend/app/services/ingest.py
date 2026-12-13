import csv
import io
from datetime import date
from hashlib import sha256
from zipfile import ZipFile

import pandas as pd
from app.schemas.contracts import Column, Profile
from defusedxml.ElementTree import iterparse
from openpyxl import load_workbook


class Invalid(ValueError):
    pass


def require(ok, msg):
    if not ok:
        raise Invalid(msg)


def inspect(name, raw):
    require(0 < len(raw) <= 5_000_000, "Choose a nonempty file up to 5 MB.")
    if name.lower().endswith(".csv"):
        require(
            b"\x00" not in raw and not raw.startswith(b"PK\x03\x04"), "Expected UTF-8 CSV data."
        )
        return []
    require(name.lower().endswith(".xlsx"), "Choose a CSV or XLSX file.")
    with ZipFile(io.BytesIO(raw)) as book:
        parts = book.infolist()
        require(
            len(parts) <= 400
            and sum(p.file_size for p in parts) <= 20_000_000
            and "xl/workbook.xml" in book.namelist(),
            "Use an XLSX file under 20 MB expanded.",
        )
        for part in parts:
            require(
                not part.filename.lower().endswith(".bin"), "Embedded binaries are unsupported."
            )
            if part.filename.endswith((".xml", ".rels")):
                with book.open(part) as f:
                    for _, el in iterparse(f, forbid_dtd=True):
                        if el.tag.endswith("}row"):
                            require(int(el.get("r", "1")) <= 20100, "Use up to 20,000 data rows.")
                        el.clear()
    with io.BytesIO(raw) as f:
        wb = load_workbook(f, read_only=True, data_only=True, keep_links=False)
        try:
            names = [w.title for w in wb.worksheets]
            require(0 < len(names) <= 50, "Choose a workbook with 1–50 worksheets.")
            return names
        finally:
            wb.close()


def records(raw, sheet):
    if sheet is None:
        s = raw.decode("utf-8-sig")
        try:
            dialect = csv.Sniffer().sniff(s[:4096], delimiters=",;\t")
        except csv.Error:
            dialect = "excel"
        yield from csv.reader(io.StringIO(s, newline=""), dialect, strict=True)
    else:
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
        try:
            ws = wb[sheet]
            ws.reset_dimensions()
            yield from ws.values
        finally:
            wb.close()


def parse(raw, sheet, header):
    rows = []
    size = width = 0
    for i, row in enumerate(records(raw, sheet), 1):
        require(i <= 20100 and len(row) <= 64, "Use up to 20,000 rows and 64 columns.")
        cells = [
            v.isoformat() if isinstance(v, date) else str(v).strip() if v is not None else ""
            for v in row
        ]
        width = max(width, len(cells))
        size += sum(map(len, cells))
        require(
            i * width <= 300000 and size <= 8_000_000 and all(len(s) <= 1024 for s in cells),
            "Limit the sheet to 300,000 cells, 8M characters and 1,024 characters per cell.",
        )
        rows.append(cells)
    if header is None:
        header = next((i for i, r in enumerate(rows[:100], 1) if any(r)), 1)
    data = [r + [""] * (width - len(r)) for r in rows[header:] if any(r)]
    require(0 < len(data) <= 20000, "Include a header followed by 1–20,000 nonempty records.")
    labels = rows[header - 1] + [""] * (width - len(rows[header - 1]))
    return header, labels, pd.DataFrame(data, columns=[f"c{i}" for i in range(width)])


def detect(s):
    a = s[s != ""]
    if a.empty:
        return "text"
    if a.str.lower().isin(["true", "false", "yes", "no"]).all():
        return "boolean"
    if a.str.fullmatch(r"0\d+").any():
        return "identifier"
    if a.str.match(r"^\d{4}-\d\d-\d\d|^\d{1,2}/\d{1,2}/\d{4}").mean() >= 0.8:
        return "datetime" if a.str.contains(r"[T ](?!00:00:00$)\d\d:").any() else "date"
    if a.str.fullmatch(r"\d{16,}").any():
        return "identifier"
    if pd.to_numeric(a, errors="coerce").notna().mean() >= 0.9:
        return "number"
    if a.is_unique and a.str.fullmatch(r"[A-Za-z_-]+\d+").all():
        return "identifier"
    if a.nunique() <= min(100, max(12, len(a) // 2)) and a.str.len().max() < 80:
        return "category"
    return "text"


def convert(s, kind):
    s = s.replace("", None)
    if kind == "number":
        values = pd.to_numeric(s, errors="coerce").astype(float)
        return values.where(values.abs() <= 1e100)
    if kind in ("date", "datetime"):
        valid = s.where(s.str.match(r"^\d{4}-\d{2}-\d{2}|^\d{1,2}/\d{1,2}/\d{4}", na=False))
        dates = pd.to_datetime(valid, errors="coerce", format="mixed", utc=True)
        return dates.dt.strftime("%Y-%m-%d" if kind == "date" else "%Y-%m-%dT%H:%M:%S").where(
            dates.notna(), None
        )
    if kind == "boolean":
        return (
            s.str.lower()
            .map(
                {
                    "yes": "true",
                    "true": "true",
                    "no": "false",
                    "false": "false",
                    "1": "true",
                    "0": "false",
                }
            )
            .fillna(pd.NA)
        )
    return s


def profile(name, raw, sheets, sheet, opts, parsed, inferred):
    header, labels, frame = parsed
    overrides = set(opts.types) | set(opts.labels) | set(opts.fill_blanks)
    require(overrides <= set(frame.columns), "Unknown column override.")
    if opts.fill_blanks:
        size = sum(int(s.str.len().sum()) for _, s in frame.items())
        size += sum(len(value) * int((frame[k] == "").sum()) for k, value in opts.fill_blanks.items())
        require(size <= 8_000_000, "Blank replacements exceed the 8M character limit.")
    fields = []
    typed = pd.DataFrame(index=frame.index)
    warnings = []
    if sheet is not None:
        warnings.append("Excel uses cached formula values. Uncached formulas may be blank.")
    for i, key in enumerate(frame):
        s = frame[key]
        kind = opts.types.get(key, inferred[key])
        label = opts.labels.get(key, labels[i][:100] or f"Column {i + 1}")
        if not labels[i] or labels.count(labels[i]) > 1 or len(labels[i]) > 100:
            warnings.append(f"Check the header in column {i + 1}.")
        replacement = opts.fill_blanks.get(key)
        blanks = s == ""
        if replacement:
            s = s.mask(blanks, replacement)
        v = typed[key] = convert(s, kind)
        if replacement:
            require(
                not v[blanks].isna().any(),
                f"Blank to in column {i + 1} must be a valid {kind} value.",
            )
        distinct = v.nunique()
        missing = int((s == "").sum())
        stats = ""
        if distinct and kind == "number":
            stats = f"{v.min():g} – {v.max():g} · mean {v.mean():.5g}"
        elif distinct and kind in ("date", "datetime"):
            stats = f"{v.dropna().min()} – {v.dropna().max()}"
        fields.append(
            Column(
                id=key,
                name=label,
                original_name=labels[i],
                kind=kind,
                inferred=inferred[key],
                missing=missing,
                invalid=int(v.isna().sum()) - missing,
                unique=distinct,
                stats=stats,
            )
        )
    p = Profile(
        name=name,
        sheets=sheets,
        sheet=sheet,
        header=header,
        rows=len(frame),
        columns=fields,
        duplicates=int(frame.duplicated().sum()),
        digest=sha256(raw).hexdigest(),
        warnings=warnings,
        preview=frame.head(8).values.tolist(),
    )
    return p, typed


def validate_names(columns, calculation_names=()):
    names = [c.name.casefold() for c in columns]
    require(len(set(names)) == len(names), "Give each column a unique name.")
    require(
        set(names).isdisjoint(n.casefold() for n in calculation_names),
        "Choose a column name different from your calculated fields.",
    )


def relabel(profile, changes):
    require(set(changes.labels) <= {c.id for c in profile.columns}, "Unknown column.")
    for column in profile.columns:
        if column.id in changes.labels:
            if column.original_name is None:
                column.original_name = column.name
            column.name = changes.labels[column.id]
    validate_names(profile.columns, changes.calculation_names)


def controls(profile, frame):
    for f in profile.columns:
        f.control = {
            "number": "range",
            "date": "range",
            "datetime": "range",
            "text": "contains",
            "identifier": "exact",
        }.get(f.kind, "in")
        if f.control == "in":
            if f.unique > 500:
                f.control = "exact"
                profile.warnings.append(f"{f.name} uses exact search above 500 choices.")
            else:
                f.choices = sorted(frame[f.id].dropna().unique().tolist())

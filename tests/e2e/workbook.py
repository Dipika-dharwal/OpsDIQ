"""Create a disposable two-sheet Playwright fixture on stdout."""

import sys
from io import BytesIO

from openpyxl import Workbook

book = Workbook()
book.active.append(["First"])
book.active.append(["One"])
sheet = book.create_sheet("Sensors")
sheet.append(["Station", "Reading"])
sheet.append(["A", 9])
sheet.append(["B", 7])
raw = BytesIO()
book.save(raw)
sys.stdout.buffer.write(raw.getvalue())

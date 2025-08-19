import csv
import re
from datetime import datetime
from pathlib import Path

# Paths
BASE_DIR    = Path(__file__).parent
INPUT_DIR   = BASE_DIR / "in"
OUTPUT_DIR  = BASE_DIR / "out"

# Date for filename and fields
today      = datetime.now()
iso_date   = today.date().isoformat()       # e.g. "2025-08-19"
retrieved  = today.strftime("%-m/%-d/%Y")
OUTPUT_FILE = OUTPUT_DIR / f"{iso_date}.csv"

# Map each filename to its beds count
FILES_AND_BEDS = [
    ("studio.txt", 0),
    ("onebed.txt",  1),
    ("twobed.txt",  2),
]

# Regex to capture price, baths, sqft, unit, avail
pattern = re.compile(
    r"\$(?P<price>[\d,]+)\s+"
    r"(?P<baths>\d+)ba,\s+"
    r"(?P<sqft>\d+)\s+sq ft,\s+"
    r"Unit\s+(?P<unit>\d{4})\s+-\s+"
    r"Avail\s+(?P<avail>[A-Za-z]+(?:\s+\d+)?|Today)",
    re.MULTILINE
)

rows = []
for filename, beds in FILES_AND_BEDS:
    raw_text = (INPUT_DIR / filename).read_text(encoding="utf-8")

    for m in pattern.finditer(raw_text):
        price     = int(m.group("price").replace(",", ""))
        baths     = int(m.group("baths"))
        sqft      = int(m.group("sqft"))
        unit      = m.group("unit")
        floor     = int(unit[:2])
        door      = int(unit[2:])

        raw_avail = m.group("avail")
        if raw_avail.lower() == "today":
            avail = today.strftime("%-m/%-d/%Y")
        else:
            dt    = datetime.strptime(raw_avail, "%b %d")
            avail = dt.strftime(f"%-m/%-d/{today.year}")

        rows.append([
            price,
            baths,
            sqft,
            unit,
            floor,
            door,
            beds,
            avail,
            retrieved
        ])

# Write CSV (overwrites if exists)
with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "price", "baths", "sqft", "unit",
        "floor", "door", "beds",
        "avail", "retrieved"
    ])
    writer.writerows(rows)

print(f"Wrote {len(rows)} rows to {OUTPUT_FILE.resolve()}")

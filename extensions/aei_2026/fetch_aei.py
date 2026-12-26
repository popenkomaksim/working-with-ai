"""Extract monthly IWA shares (USA and global) from the AEI v1.0 claude_ai.csv.

The source is 1.9 GB and sorted by its primary key, so this binary-searches it
with HTTP range requests instead of downloading it. Standard library only.
Usage: python fetch_aei.py OUT.csv [YYYY-MM ...]
"""
import csv
import io
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "https://huggingface.co/datasets/Anthropic/EconomicIndex/resolve/main/v1.0/claude_ai.csv"
SIZE = 1923181124  # bytes, release-2026-10
COLUMNS = ["date_start", "date_end", "geo_id", "geo_level", "category_name",
           "hierarchy_level", "metric_id", "value", "node_name", "node_external_id"]
MONTHS = ["2024-04", "2024-05", "2024-06", "2024-07", "2024-08", "2024-09",
          "2025-01", "2025-07", "2025-11", "2026-01", "2026-02", "2026-03", "2026-04",
          "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"]


def read(start, length):
    request = urllib.request.Request(
        URL, headers={"Range": f"bytes={start}-{min(start + length, SIZE) - 1}"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                if response.status != 206:
                    raise RuntimeError("server ignored the range request")
                return response.read().decode("utf-8", "ignore")
        except OSError:
            if attempt == 3:
                raise
            time.sleep(1 + attempt)


def key(row):
    return (row[0], row[3], row[2], row[4], int(row[5]))


def extract(target):
    low, high = 0, SIZE - 4000
    while high - low > 20000:
        middle = (low + high) // 2
        line = read(middle, 3000).split("\n")[1]
        if key(next(csv.reader([line]))) < target:
            low = middle
        else:
            high = middle
    length = 500_000
    while True:
        lines = read(low, length).split("\n")[1:-1]
        rows = list(csv.reader(io.StringIO("\n".join(lines))))
        if key(rows[-1]) > target or low + length >= SIZE:
            return [r for r in rows if key(r) == target and r[6] == "pct"]
        length *= 3


if __name__ == "__main__":
    months = sys.argv[2:] or MONTHS
    targets = [(f"{m}-01", level, geo, "onet", 2) for m in months
               for level, geo in (("country", "USA"), ("global", "GLOBAL"))]
    with ThreadPoolExecutor(8) as pool:
        rows = sorted(r for part in pool.map(extract, targets) for r in part)
    with open(sys.argv[1], "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows)

"""Reproducible public-data aggregation of NASA Exoplanet Archive discoveries."""
import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

API = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
QUERY = "select pl_name,disc_year,discoverymethod from pscomppars order by disc_year,pl_name"
GROUP_QUERY = "select disc_year,discoverymethod,count(*) as planets from pscomppars group by disc_year,discoverymethod order by disc_year,discoverymethod"

def download(query):
    url = API + "?" + urlencode({"query":query,"format":"csv"})
    with urlopen(url, timeout=60) as response:
        return response.read()

def aggregate(path):
    seen = set()
    counts = Counter()
    with Path(path).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["pl_name","disc_year","discoverymethod"]:
            raise ValueError("Unexpected archive schema")
        for row in reader:
            name, year, method = row["pl_name"], row["disc_year"], row["discoverymethod"]
            if not name or name in seen or not year or not method:
                raise ValueError(f"Duplicate or incomplete record: {row}")
            year = int(year)
            if not 1900 <= year <= datetime.now(timezone.utc).year:
                raise ValueError("Unexpected discovery year")
            seen.add(name)
            counts[(year, method)] += 1
    if not seen:
        raise ValueError("Empty archive response")
    return counts

def read_groups(path):
    result = {}
    with Path(path).open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = int(row["disc_year"]), row["discoverymethod"]
            value = int(row["planets"])
            if key in result or value <= 0 or not key[1]:
                raise ValueError("Group duplicate, invalid count, or missing method")
            result[key] = value
    return result

def write_groups(counts, path):
    with Path(path).open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["disc_year","discoverymethod","planets"])
        for (year, method), total in sorted(counts.items()):
            out.writerow([year, method, total])

def cumulative(counts):
    methods = sorted({method for _,method in counts})
    totals = dict.fromkeys(methods,0)
    for year in range(min(year for year,_ in counts),max(year for year,_ in counts)+1):
        for method in methods:
            totals[method] += counts.get((year,method),0)
        yield year, totals.copy()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download",action="store_true",help="Refresh both independent source queries (archive can revise)")
    p.add_argument("--raw",default="archive.csv")
    p.add_argument("--check",default="aggregate-check.csv")
    p.add_argument("--output",default="discoveries_by_year_method.csv")
    args = p.parse_args()
    if args.download:
        Path(args.raw).write_bytes(download(QUERY))
        Path(args.check).write_bytes(download(GROUP_QUERY))
    counts = aggregate(args.raw)
    if counts != read_groups(args.check):
        raise ValueError("First and independent group query don't agree; archive may have changed")
    write_groups(counts,args.output)
    print(f"{sum(counts.values()):,} unique catalog planets, {len(counts)} year/method groups")
    for year,totals in cumulative(counts):
        if year in (1992,1995,2008,2014,2016,2026):
            print(year,sum(totals.values()),totals.get("Transit",0))
    print("Source SHA256:",hashlib.sha256(Path(args.raw).read_bytes()).hexdigest())
if __name__ == "__main__":
    main()

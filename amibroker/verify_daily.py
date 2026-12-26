"""Independently compare each generated ASCII field to the pinned stock sample."""
import argparse
import csv
import io
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

# Expected identities and row counts from the sample, independent of the exporter.
EXPECTED = {
    "TSLA22": ("TSLA_day.csv", 127),
    "KO22": ("KO_day.csv", 127),
    "SPY22": ("SPY_day.csv", 127),
    "TWTR22": ("TWTR_day_delisted_2022-10-31.csv", 83),
}


def verify(archive, folder):
    template = Path(__file__).with_name("hdn.format").read_text(encoding="ascii").splitlines()
    if template != [
        "$FORMAT Ticker,Date_YMD,Open,High,Low,Close,Volume",
        "$SEPARATOR ,", "$SKIPLINES 1", "$AUTOADD 1", "$CONT 1", "$BREAKONERR 1",
    ]:
        raise ValueError("Unexpected template. Recheck the field order and import settings.")
    with ZipFile(archive) as source:
        for filename, suffix, prefix in (("raw.csv", "R", ""), ("adjusted.csv", "A", "adj_")):
            expected = {}
            for alias, (member, count) in EXPECTED.items():
                raw = source.read("day_by_symbol/" + member).decode("utf-8-sig")
                rows = list(csv.DictReader(io.StringIO(raw)))
                if len(rows) != count:
                    raise ValueError(f"{member} has an unexpected row count")
                for row in rows:
                    key = (alias + suffix, row["date"].replace("-", ""))
                    if key in expected:
                        raise ValueError(f"Duplicate input {key}")
                    expected[key] = [row[prefix + name] for name in ("open", "high", "low", "close", "volume")]
            twtr = max(day for symbol, day in expected if symbol == "TWTR22" + suffix)
            if twtr != "20221027":
                raise ValueError("Check TWTR last observation")
            lines = (Path(folder) / filename).read_text(encoding="ascii").splitlines()
            if lines[0] != "Ticker,Date,Open,High,Low,Close,Volume":
                raise ValueError("Wrong header")
            for line in lines[1:]:
                ticker, day, *values = line.split(",")
                datetime.strptime(day, "%Y%m%d")
                if expected.pop((ticker, day), None) != values:
                    raise ValueError(f"Unexpected or inconsistent output for {ticker} on {day}")
            if expected:
                raise ValueError(f"{len(expected)} bars absent from {filename}")
            print(f"{filename}: {len(lines) - 1} bars verified, last TWTR row {twtr}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("folder")
    args = parser.parse_args()
    verify(args.archive, args.folder)

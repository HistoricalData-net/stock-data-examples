"""Convert the four daily histories in the 2022 H2 sample to AmiBroker ASCII."""
import argparse
import csv
import hashlib
import io
import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

# Key by full file identity. Each security gets an explicit, distinct local alias.
HISTORIES = {
    "TSLA_day.csv": ("TSLA22", "c9bdf121749575f6c556f33633b891b01253452bc93e334f7e181d1ccba0f9e7"),
    "KO_day.csv": ("KO22", "f9f17356c28d9ae86341237bf44517bc3038f8c3d28c1191dd21636195901978"),
    "SPY_day.csv": ("SPY22", "25728a585d2c428292307bed78b910584eb8ef575fd2b1fced6363e5badf986f"),
    "TWTR_day_delisted_2022-10-31.csv": (
        "TWTR22", "d867fb733517a0949942f2203f3a830a199108fd0bdaf1431e0c1c1555020ecf"
    ),
}
HEADER = ("Ticker", "Date", "Open", "High", "Low", "Close", "Volume")
MODES = {"raw": ("R", ""), "adjusted": ("A", "adj_")}


def bars(rows, alias, mode):
    suffix, prefix = MODES[mode]
    last = None
    for row in rows:
        day = date.fromisoformat(row["date"])
        if last is not None and day <= last:
            raise ValueError(f"{alias}: unordered or duplicate session {day}")
        last = day
        fields = [row[prefix + name.lower()] for name in HEADER[2:]]
        if any(not value or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) for value in fields):
            raise ValueError(f"{alias}: missing or invalid value on {day}")
        opening, high, low, close, _ = map(Decimal, fields)
        if not (0 < low <= min(opening, close) <= max(opening, close) <= high):
            raise ValueError(f"{alias}: inconsistent OHLC on {day}")
        yield [alias + suffix, day.strftime("%Y%m%d"), *fields]


def convert(archive, out, histories=HISTORIES):
    aliases = [alias for alias, _ in histories.values()]
    if len(set(aliases)) != len(aliases) or not all(re.fullmatch("[A-Z0-9]+", a) for a in aliases):
        raise ValueError("Provide a unique uppercase alphanumeric alias for each history")
    result = {mode: [] for mode in MODES}
    with ZipFile(archive) as z:
        for filename, (alias, digest) in histories.items():
            member = "day_by_symbol/" + filename
            if z.getinfo(member).file_size > 1024**2:
                raise ValueError(f"Unexpected member size for {member}")
            data = z.read(member)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected version of {member}")
            rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
            if not rows:
                raise ValueError(f"No sessions for {alias}")
            for mode in MODES:
                result[mode].extend(bars(rows, alias, mode))
    out = Path(out)
    out.mkdir(exist_ok=False)
    for mode, records in result.items():
        with (out / f"{mode}.csv").open("x", encoding="ascii", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(HEADER)
            writer.writerows(records)
    return {mode: len(records) for mode, records in result.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("out", help="New folder under an existing directory")
    args = parser.parse_args()
    for name, count in convert(args.archive, args.out).items():
        print(f"{name}.csv: {count} daily bars")

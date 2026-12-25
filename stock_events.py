"""Read TSLA and TWTR daily and minute bars from the free US stock sample."""

import argparse
import csv
import hashlib
import io
from collections import Counter
from decimal import Decimal
from zipfile import ZipFile

DAILY = "day_by_symbol/TSLA_day.csv"
MINUTES = "minute_by_symbol/TSLA_minute.csv"
DELISTED = "day_by_symbol/TWTR_day_delisted_2022-10-31.csv"
EXPECTED = {
    DAILY: "c9bdf121749575f6c556f33633b891b01253452bc93e334f7e181d1ccba0f9e7",
    MINUTES: "2487641ec9db7eb6b3d0245d87b59dad2e2c955394f76b2af6fe7b37e4bae7c2",
    DELISTED: "d867fb733517a0949942f2203f3a830a199108fd0bdaf1431e0c1c1555020ecf",
}


def read_member(source, member):
    data = source.read(member)
    if hashlib.sha256(data).hexdigest() != EXPECTED[member]:
        raise ValueError(f"{member} differs from the documented sample. Check its version.")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")))


def changes(rows, start, end):
    """Compare the same two dates using each price series independently."""
    days = {row["date"]: row for row in rows}
    return {
        field: (Decimal(days[end][field]) / Decimal(days[start][field]) - 1) * 100
        for field in ("close", "adj_close")
    }


def session_counts(rows, day):
    """Count recorded bars using the file's US Eastern session labels."""
    return Counter(row["session"] for row in rows if row["timestamp"][:10] == day)


def last_observation(rows):
    dates = [row["date"] for row in rows]
    return len(dates), max(dates, default=None)


def report(archive):
    with ZipFile(archive) as source:
        moves = changes(read_member(source, DAILY), "2022-08-24", "2022-08-25")
        bars = session_counts(read_member(source, MINUTES), "2022-08-25")
        count, last = last_observation(read_member(source, DELISTED))
    print("TSLA | 2022-08-24 to 2022-08-25 | 3-for-1 split")
    print(f"Raw close change:      {moves['close']:+.2f}%")
    print(f"Adjusted close change: {moves['adj_close']:+.2f}%")
    print(f"TSLA | 2022-08-25 | pre: {bars['pre']} | reg: {bars['reg']} | post: {bars['post']}")
    print(f"TWTR | daily rows: {count} | last observation: {last}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to stocks_sample_2022H2.zip")
    report(parser.parse_args().archive)

import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from export_daily import bars, convert

DATA = (b"date,open,high,low,close,volume,adj_open,adj_high,adj_low,adj_close,adj_volume\n"
        b"2022-08-24,15,18,12,15,20,5,6,4,5,60.25\n")
NAMES = ["XYZ_day.csv", "XYZ_day_delisted_2021-03-01.csv"]


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.zip = self.folder / "input.zip"
        self.out = self.folder / "result"
        self.histories = {}
        with ZipFile(self.zip, "w") as archive:
            for name, alias, data in zip(NAMES, ["XYZ2", "XYZ1"], [DATA, DATA.replace(b"2022", b"2020")]):
                archive.writestr("day_by_symbol/" + name, data)
                self.histories[name] = (alias, hashlib.sha256(data).hexdigest())

    def test_ticker_reuse_and_precision(self):
        self.assertEqual(convert(self.zip, self.out, self.histories), {"raw": 2, "adjusted": 2})
        self.assertEqual((self.out / "adjusted.csv").read_text().splitlines(), [
            "Ticker,Date,Open,High,Low,Close,Volume",
            "XYZ2A,20220824,5,6,4,5,60.25", "XYZ1A,20200824,5,6,4,5,60.25"])
        self.assertIn("XYZ2R,20220824,15,18,12,15,20", (self.out / "raw.csv").read_text())
        with self.assertRaises(FileExistsError):
            convert(self.zip, self.out, self.histories)

    def test_reject_same_alias(self):
        self.histories[NAMES[1]] = self.histories[NAMES[0]]
        with self.assertRaisesRegex(ValueError, "unique"):
            convert(self.zip, self.out, self.histories)

    def test_changed_member(self):
        self.histories[NAMES[0]] = ("XYZ2", "0" * 64)
        with self.assertRaisesRegex(ValueError, "version"):
            convert(self.zip, self.out, self.histories)
        self.assertFalse(self.out.exists())

    def test_reject_bad_session(self):
        row = next(csv.DictReader(DATA.decode().splitlines()))
        for batch in ([row, row], [dict(row, low="16")], [dict(row, volume="")]):
            with self.assertRaises(ValueError):
                list(bars(batch, "XYZ", "raw"))


if __name__ == "__main__":
    unittest.main()

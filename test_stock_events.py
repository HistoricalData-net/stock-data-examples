from decimal import Decimal
from unittest import TestCase

from stock_events import changes, last_observation, session_counts


class EventTests(TestCase):
    def test_split_changes_price_basis(self):
        rows = [
            dict(date="2022-01-04", close="51", adj_close="51"),
            dict(date="2022-01-03", close="100", adj_close="50"),
        ]
        moves = changes(rows, "2022-01-03", "2022-01-04")
        self.assertEqual(moves, {"close": Decimal("-49"), "adj_close": Decimal("2")})

    def test_missing_day_cannot_be_silently_filled(self):
        with self.assertRaises(KeyError):
            changes([], "2022-01-03", "2022-01-04")

    def test_session_labels_and_dates(self):
        rows = [
            dict(timestamp="2022-01-03 09:29:00", session="pre"),
            dict(timestamp="2022-01-03 09:30:00", session="reg"),
            dict(timestamp="2022-01-04 16:00:00", session="post"),
        ]
        self.assertEqual(session_counts(rows, "2022-01-03"), {"pre": 1, "reg": 1})

    def test_last_observed_date(self):
        self.assertEqual(last_observation([{"date": "2022-01-04"}, {"date": "2022-01-03"}]),
                         (2, "2022-01-04"))
        self.assertEqual(last_observation([]), (0, None))

from datetime import date
from unittest import TestCase
from strc.resets import updated, hold_errors
from strc.history import rate_on


class ResetTest(TestCase):
    def test_reported_notices(self):
        rows = updated()
        self.assertEqual([a.notice.isoformat() for a in rows[-3:]],
                         ['2026-10-15', '2026-11-15', '2026-12-15'])
        for day in ['2026-11-01','2026-12-31','2027-01-31']:
            self.assertEqual(rate_on(date.fromisoformat(day), rows), 12)
        with self.assertRaises(ValueError):
            rate_on(date(2027, 2, 1), rows)
        self.assertEqual(hold_errors(rows), [0, 0])

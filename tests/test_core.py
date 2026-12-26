import os
import shutil
import tempfile
import unittest

from sakhteman.jalali import g2j, month_label, today_month_str, today_str
from sakhteman.store import REPAIR_STATUSES, Store
from sakhteman.text import fa, fa_digits, money


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "data.json")
        self.store = Store(self.path)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_units_crud_and_persistence(self):
        unit = self.store.add_unit("واحد ۱", floor="1", resident="علی", phone="0912", area="85")
        self.assertEqual(self.store.units()[0]["name"], "واحد ۱")
        self.store.update_unit(unit["id"], resident="رضا")
        self.assertEqual(self.store.units()[0]["resident"], "رضا")

        reopened = Store(self.path)
        self.assertEqual(len(reopened.units()), 1)
        self.assertEqual(reopened.units()[0]["resident"], "رضا")

        reopened.delete_unit(unit["id"])
        self.assertEqual(reopened.units(), [])

    def test_add_unit_requires_name(self):
        with self.assertRaises(ValueError):
            self.store.add_unit("   ")

    def test_charges_and_debt(self):
        u1 = self.store.add_unit("واحد ۱")
        u2 = self.store.add_unit("واحد ۲")
        c1 = self.store.add_charge(u1["id"], "شارژ ماهانه", "500000", month="1404/10")
        self.store.add_charge(u1["id"], "شارژ ماهانه", 300000, month="1404/11")
        self.store.add_charge(u2["id"], "شارژ ماهانه", 400000, month="1404/10", paid=True)

        self.assertEqual(self.store.unit_debt(u1["id"]), 800000)
        self.assertEqual(self.store.unit_debt(u2["id"]), 0)

        self.store.set_charge_paid(c1["id"], True)
        self.assertEqual(self.store.unit_debt(u1["id"]), 300000)

        summary = self.store.summary()
        self.assertEqual(summary["units"], 2)
        self.assertEqual(summary["unpaid"], 300000)

        self.store.delete_unit(u1["id"])
        self.assertEqual(self.store.charges(u1["id"]), [])
        self.assertEqual(len(self.store.units()), 1)

    def test_charge_amount_validation(self):
        u = self.store.add_unit("واحد ۱")
        with self.assertRaises(ValueError):
            self.store.add_charge(u["id"], "شارژ", "abc")
        with self.assertRaises(ValueError):
            self.store.add_charge(u["id"], "شارژ", 0)
        with self.assertRaises(KeyError):
            self.store.add_charge(999, "شارژ", 1000)

    def test_expenses(self):
        self.store.add_expense("نظافت راه‌پله", 200000, category="نظافت")
        self.store.add_expense("تعمیر آسانسور", "1500000", category="تعمیرات")
        self.assertEqual(sum(e["amount"] for e in self.store.expenses()), 1700000)

    def test_repairs_status_cycle(self):
        u = self.store.add_unit("واحد ۱")
        repair = self.store.add_repair(u["id"], "چکه شیر آب", "حمام")
        self.assertEqual(repair["status"], REPAIR_STATUSES[0])
        self.assertEqual(self.store.summary()["open_repairs"], 1)

        self.store.next_repair_status(repair["id"])
        self.assertEqual(self.store.repairs()[0]["status"], "در حال انجام")
        self.store.next_repair_status(repair["id"])
        self.assertEqual(self.store.repairs()[0]["status"], "انجام‌شده")
        self.assertEqual(self.store.summary()["open_repairs"], 0)

        with self.assertRaises(ValueError):
            self.store.set_repair_status(repair["id"], "نامعتبر")

    def test_report_totals(self):
        u1 = self.store.add_unit("۱")
        u2 = self.store.add_unit("۲")
        self.store.add_charge(u1["id"], "شارژ", 1000000, paid=True)
        self.store.add_charge(u2["id"], "شارژ", 1000000, paid=False)
        self.store.add_expense("نظافت", 300000)
        report = self.store.report()
        self.assertEqual(report["paid"], 1000000)
        self.assertEqual(report["debt"], 1000000)
        self.assertEqual(report["expenses"], 300000)
        self.assertEqual(report["balance"], 700000)
        self.assertEqual(len(report["rows"]), 2)

    def test_announcements(self):
        self.store.add_announcement("قطعی آب", "فردا از ساعت ۱۰ تا ۱۲", date="1404/10/05")
        self.store.add_announcement("نظافت", "پنجشنبه")
        items = self.store.announcements()
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "نظافت")

    def test_corrupt_file_recovers(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("{broken json")
        store = Store(self.path)
        self.assertEqual(store.units(), [])


class JalaliTest(unittest.TestCase):
    def test_known_dates(self):
        self.assertEqual(g2j(2024, 3, 20), (1403, 1, 1))
        self.assertEqual(g2j(2025, 3, 21), (1404, 1, 1))
        self.assertEqual(g2j(2026, 12, 26), (1405, 10, 5))

    def test_today_formats(self):
        self.assertRegex(today_str(), r"^\d{4}/\d{2}/\d{2}$")
        self.assertRegex(today_month_str(), r"^\d{4}/\d{2}$")

    def test_month_label(self):
        self.assertEqual(month_label("1404/10"), "دی 1404")
        self.assertEqual(month_label("دی"), "دی")
        self.assertEqual(month_label("1404/13"), "1404/13")


class TextTest(unittest.TestCase):
    def test_fa_digits_and_money(self):
        self.assertEqual(fa_digits("1404/10/05"), "۱۴۰۴/۱۰/۰۵")
        self.assertIn("تومان", money(1250000))
        self.assertTrue(fa("سلام").strip())


if __name__ == "__main__":
    unittest.main()

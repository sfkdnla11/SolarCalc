import os
import tempfile
import unittest
from solarcalc.calculator import SolarCalculator
from solarcalc.storage import StorageManager


class TestSolarCalculator(unittest.TestCase):
    def setUp(self) -> None:
        self.calc = SolarCalculator()

    def test_valid_calculation_kyiv(self) -> None:
        res = self.calc.calculate(area=40.0, region="Київська обл.", tariff=4.32, budget=250000.0)
        self.assertEqual(res.panels_count, 20)
        self.assertEqual(res.total_power_kw, 9.0)
        self.assertAlmostEqual(res.monthly_kwh, 826.2, places=2)
        self.assertAlmostEqual(res.monthly_savings_uah, 3569.18, places=2)
        self.assertAlmostEqual(res.payback_years, 5.84, places=2)

    def test_invalid_area_too_small(self) -> None:
        with self.assertRaises(ValueError):
            self.calc.calculate(area=2.0, region="Київська обл.", tariff=4.32, budget=100000.0)

    def test_invalid_negative_tariff(self) -> None:
        with self.assertRaises(ValueError):
            self.calc.calculate(area=40.0, region="Одеська обл.", tariff=-3.5, budget=100000.0)

    def test_invalid_region(self) -> None:
        with self.assertRaises(ValueError):
            self.calc.calculate(area=40.0, region="Невідома обл.", tariff=4.32, budget=100000.0)

    def test_storage_history_and_export(self) -> None:
        res = self.calc.calculate(area=20.0, region="Львівська обл.", tariff=4.32, budget=120000.0)
        with tempfile.TemporaryDirectory() as tmpdir:
            hist_path = os.path.join(tmpdir, "history.json")
            txt_path = os.path.join(tmpdir, "report.txt")
            storage = StorageManager(history_path=hist_path)

            storage.save_to_history(res)
            loaded = storage.load_history()
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["region"], "Львівська обл.")

            self.assertTrue(storage.export_txt(res, txt_path))
            self.assertTrue(os.path.exists(txt_path))


if __name__ == "__main__":
    unittest.main()

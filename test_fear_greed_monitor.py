"""Offline tests: python3 -m unittest -v"""
import unittest

from fear_greed_monitor import SAMPLE, classify, parse, summarize


class TestParse(unittest.TestCase):
    def test_sample_parses_newest_first(self):
        readings = parse(SAMPLE)
        self.assertEqual(len(readings), 5)
        self.assertEqual(readings[0].value, 18)
        self.assertEqual(readings[0].classification, "Extreme Fear")

    def test_bad_rows_are_skipped(self):
        payload = {"data": [{"value": "abc"}, {"value": "150"}, {"value": "50"}]}
        readings = parse(payload)
        self.assertEqual([r.value for r in readings], [50])

    def test_empty_payload(self):
        self.assertEqual(parse({}), [])


class TestClassify(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(classify(0), "Extreme Fear")
        self.assertEqual(classify(24), "Extreme Fear")
        self.assertEqual(classify(25), "Fear")
        self.assertEqual(classify(50), "Neutral")
        self.assertEqual(classify(74), "Greed")
        self.assertEqual(classify(75), "Extreme Greed")
        self.assertEqual(classify(100), "Extreme Greed")


class TestSummarize(unittest.TestCase):
    def test_summary_and_alert(self):
        summary = summarize(parse(SAMPLE))
        self.assertEqual(summary["latest"], 18)
        self.assertEqual(summary["min"], 18)
        self.assertEqual(summary["max"], 72)
        self.assertEqual(summary["change_vs_oldest"], -54)
        self.assertTrue(summary["extreme"])
        self.assertEqual(summary["alert"], "Extreme Fear zone")

    def test_empty_summary(self):
        self.assertEqual(summarize([]), {"count": 0})


if __name__ == "__main__":
    unittest.main()

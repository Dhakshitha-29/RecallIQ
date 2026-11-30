import unittest
from analytics import accuracy, topic_summary

class AnalyticsTests(unittest.TestCase):
    def test_accuracy(self):
        self.assertEqual(accuracy(8, 10), 80.0)
        self.assertEqual(accuracy(0, 0), 0.0)

    def test_topic_needs_enough_data(self):
        rows = [
            {"topic": "Trees", "attempted": 2, "correct": 0},
            {"topic": "Graphs", "attempted": 5, "correct": 2},
            {"topic": "SQL", "attempted": 5, "correct": 5},
        ]
        result = topic_summary(rows)
        self.assertEqual(result[0]["status"], "Not enough data")
        self.assertEqual(result[1]["status"], "Needs practice")
        self.assertEqual(result[2]["status"], "Strong")

if __name__ == "__main__":
    unittest.main()

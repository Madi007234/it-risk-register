import unittest
from it_risk_register.engine import analyze
from it_risk_register.reporting import render_html


class RiskTests(unittest.TestCase):
    def test_overdue(self):
        r=dict(id="R",title="X",asset="A",owner="O",likelihood=5,impact=5,residual_likelihood=2,residual_impact=2,control="C",treatment="mitigate",review_date="2025-01-01")
        out=analyze({"as_of":"2026-01-01","risks":[r]});self.assertIn("overdue",out["rows"][0]["flags"]);self.assertEqual(out["rows"][0]["residual"],4)
    def test_duplicate(self):
        r=dict(id="R",title="X",asset="A",owner="O",likelihood=5,impact=5,residual_likelihood=2,residual_impact=2,control="C",treatment="mitigate",review_date="2027-01-01")
        with self.assertRaises(ValueError):analyze({"as_of":"2026-01-01","risks":[r,r]})

    def setUp(self):
        self.record = dict(id="R", title="X", asset="A", owner="O", likelihood=5, impact=5,
                           residual_likelihood=2, residual_impact=2, control="C", treatment="mitigate")

    def test_review_window_and_order(self):
        cases = [dict(self.record, id=name, review_date=due) for name, due in (
            ("later", "2026-02-02"), ("soon", "2026-01-05"), ("today", "2026-01-01"), ("late", "2025-12-30"),
        )]
        out = analyze({"as_of": "2026-01-01", "risks": cases, "review_window_days": 4})
        self.assertEqual([item["id"] for item in out["review_queue"]], ["late", "today", "soon"])
        self.assertEqual([item["review_status"] for item in out["review_queue"]], ["overdue", "due today", "due soon"])
        self.assertEqual(out["metrics"]["overdue_reviews"], 1)
        self.assertEqual(out["metrics"]["upcoming_reviews"], 2)
        self.assertEqual(out["actionable"], 1)

    def test_same_day_orders_by_residual_then_id(self):
        records = [dict(self.record, id=name, residual_impact=score, review_date="2026-01-01") for name, score in (
            ("Z", 3), ("C", 5), ("A", 3),
        )]
        out = analyze({"as_of": "2026-01-01", "risks": records, "review_window_days": 0})
        self.assertEqual([item["id"] for item in out["review_queue"]], ["C", "A", "Z"])

    def test_zero_window_excludes_tomorrow(self):
        out = analyze({"as_of": "2026-01-01", "review_window_days": 0,
                       "risks": [dict(self.record, review_date="2026-01-02")]})
        self.assertEqual(out["review_queue"], [])
        self.assertEqual(out["rows"][0]["review_status"], "scheduled")

    def test_invalid_review_window(self):
        for days in (-1, 366, True, "14"):
            with self.subTest(days=days), self.assertRaises(ValueError):
                analyze({"as_of": "2026-01-01", "risks": [], "review_window_days": days})

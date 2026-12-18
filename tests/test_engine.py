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

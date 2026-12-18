# IT Risk Register

Prioritized governance risk register with control traceability.

**Python 3.10+ · No runtime dependencies · Offline-first · JSON / CSV / Markdown / HTML**

## Why use it?

Score inherent and residual risks, classify treatment priority, check ownership and overdue reviews, and compute a summary for management.

## Quick start

```bash
git clone https://github.com/Madi007234/it-risk-register.git
cd it-risk-register
python app.py examples/sample.json
python app.py examples/sample.json --format html --output report.html
```

Open `report.html` in any browser. The report includes summary metrics and a searchable table; it requires no server or JavaScript libraries.

## Example input

```json
{
  "as_of": "2026-12-18",
  "risks": [
    {
      "id": "R01",
      "title": "Service outage",
      "asset": "API",
      "owner": "Platform team",
      "likelihood": 4,
      "impact": 5,
      "residual_likelihood": 2,
      "residual_impact": 4,
      "control": "Tested restore runbook",
      "treatment": "mitigate",
      "review_date": "2026-12-10"
    },
    {
      "id": "R02",
      "title": "Unreviewed access",
      "asset": "Directory",
      "owner": "Security team",
      "likelihood": 3,
      "impact": 4,
      "residual_likelihood": 2,
      "residual_impact": 3,
      "control": "Access review",
      "treatment": "mitigate",
      "review_date": "2027-01-15"
    }
  ]
}
```

## CLI reference

| Option | Purpose |
| --- | --- |
| `FILE` | JSON input with the structure shown above |
| `--format json\|csv\|markdown\|html` | Select format (default JSON) |
| `--output PATH` | Write locally instead of printing |
| `--strict` | Exit 2 when actionable findings exist; invalid input exits 1 |

## Architecture

```mermaid
flowchart LR
    A[JSON input] --> B[Domain validation]
    B --> C[Analysis engine]
    C --> D[Structured result]
    D --> E[JSON / CSV / Markdown / HTML]
```

`app.py` handles arguments, `it_risk_register/engine.py` owns domain rules, `reporting.py` renders results, and `tests/` exercises correctness and failure cases.

## Example report

[Open the generated demonstration report](examples/demo.html) (download and open locally). All example data is synthetic.

## Development

```bash
python -m unittest discover -s tests -v
```

## Assumptions and limitations

Scoring thresholds are example organizational defaults, not regulatory guidance. Formal risk acceptance requires the responsible authority.

## Contributing

Open an issue describing a reproducible example, expected result, and actual result. Add a test for domain changes; never include credentials or private data.

## Project status

Version 0.2.0 is an educational, AI-assisted portfolio prototype. It is not a certified or production-grade product. Test on representative inputs before use.

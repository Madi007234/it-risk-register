"""Offline risk prioritization and review queue."""

from datetime import date


def analyze(data):
    today = date.fromisoformat(data["as_of"])
    review_window = data.get("review_window_days", 30)
    if type(review_window) is not int or not 0 <= review_window <= 365:
        raise ValueError("review_window_days must be an integer between 0 and 365")
    rows, seen = [], set()
    for r in data["risks"]:
        if r["id"] in seen:
            raise ValueError("Duplicate risk ID")
        seen.add(r["id"])
        values = [r[k] for k in ("likelihood", "impact", "residual_likelihood", "residual_impact")]
        if any(type(v) is not int or not 1 <= v <= 5 for v in values):
            raise ValueError("Risk scores must be between 1 and 5")
        inherent, residual = values[0] * values[1], values[2] * values[3]
        review_date = date.fromisoformat(r["review_date"])
        days = (review_date - today).days
        if days < 0:
            review_status = "overdue"
        elif days == 0:
            review_status = "due today"
        elif days <= review_window:
            review_status = "due soon"
        else:
            review_status = "scheduled"
        missing = not r.get("owner") or not r.get("control")
        if r["treatment"] not in {"mitigate", "accept", "avoid", "transfer"}:
            raise ValueError("Unsupported treatment")
        severity = "critical" if residual >= 20 else "high" if residual >= 12 else "medium" if residual >= 6 else "low"
        flags = [label for condition, label in (
            (days < 0, "review overdue"),
            (missing, "missing owner/control"),
            (residual > inherent, "residual increased"),
            (severity in ("critical", "high"), "priority treatment"),
        ) if condition]
        rows.append({
            "id": r["id"], "title": r["title"], "asset": r["asset"], "owner": r.get("owner", ""),
            "inherent": inherent, "residual": residual, "reduction_percent": round(100 * (inherent - residual) / inherent, 1),
            "severity": severity, "treatment": r["treatment"], "flags": ", ".join(flags) or "none",
            "review_date": review_date.isoformat(), "days_until_review": days, "review_status": review_status,
        })
    rows.sort(key=lambda row: (-row["residual"], row["id"]))
    queue = sorted(
        ({key: row[key] for key in ("id", "owner", "review_date", "days_until_review", "review_status", "residual")}
         for row in rows if row["days_until_review"] <= review_window),
        key=lambda row: (row["days_until_review"], -row["residual"], row["id"]),
    )
    actionable = sum(r["flags"] != "none" for r in rows)
    metrics = {
        "risks": len(rows), "actionable": actionable,
        "high_or_critical": sum(r["severity"] in ("high", "critical") for r in rows),
        "overdue_reviews": sum(r["days_until_review"] < 0 for r in queue),
        "upcoming_reviews": sum(r["days_until_review"] >= 0 for r in queue),
    }
    return {
        "summary": f"Risk register as of {today}. Priority is based on residual likelihood multiplied by impact.",
        "rows": rows, "metrics": metrics, "actionable": actionable, "review_queue": queue,
    }

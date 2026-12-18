from datetime import date
def analyze(data):
    today=date.fromisoformat(data["as_of"]); rows=[];seen=set()
    for r in data["risks"]:
        if r["id"] in seen:raise ValueError("Duplicate risk ID")
        seen.add(r["id"])
        values=[r[k] for k in ("likelihood","impact","residual_likelihood","residual_impact")]
        if any(type(v) is not int or not 1<=v<=5 for v in values):raise ValueError("Risk scores must be 1–5")
        inherent=values[0]*values[1];residual=values[2]*values[3]
        overdue=date.fromisoformat(r["review_date"])<today
        missing=not r.get("owner") or not r.get("control")
        if r["treatment"] not in {"mitigate","accept","avoid","transfer"}:raise ValueError("Unsupported treatment")
        severity="critical" if residual>=20 else "high" if residual>=12 else "medium" if residual>=6 else "low"
        flags=[s for yes,s in [(overdue,"review overdue"),(missing,"missing owner/control"),(residual>inherent,"residual increased"),(severity in ("critical","high"),"priority treatment")] if yes]
        rows.append({"id":r["id"],"title":r["title"],"asset":r["asset"],"owner":r.get("owner",""),"inherent":inherent,"residual":residual,"reduction_percent":round(100*(inherent-residual)/inherent,1),"severity":severity,"treatment":r["treatment"],"flags":"; ".join(flags) or "none"})
    rows.sort(key=lambda x:(-x["residual"],x["id"]));actionable=sum(r["flags"]!="none" for r in rows)
    return {"summary":f"Risk register as of {today}; priority is based on residual likelihood × impact.","rows":rows,"metrics":{"risks":len(rows),"actionable":actionable,"high_or_critical":sum(r["severity"] in ("high","critical") for r in rows)},"actionable":actionable}

#!/usr/bin/env python3
"""Merge GitHub traffic (14-day window) into stats/traffic.json, keeping every day ever seen."""
import json, subprocess, sys
from pathlib import Path
R = sys.argv[1] if len(sys.argv) > 1 else "yasserlhmd/studio-hub"
out = Path(sys.argv[2] if len(sys.argv) > 2 else "traffic.json")
gh = lambda p: json.loads(subprocess.run(["gh", "api", f"repos/{R}/{p}".rstrip("/")], capture_output=True, text=True, check=True).stdout)
d = json.loads(out.read_text()) if out.exists() else {"repo": R, "clones": {}, "views": {}, "snapshots": []}
for kind in ("clones", "views"):
    for row in gh(f"traffic/{kind}")[kind]:
        day = row["timestamp"][:10]
        old = d[kind].get(day, {"count": 0, "uniques": 0})
        d[kind][day] = {"count": max(old["count"], row["count"]), "uniques": max(old["uniques"], row["uniques"])}
repo = gh("")
snap = {"date": subprocess.run(["date", "-u", "+%F"], capture_output=True, text=True).stdout.strip(),
        "stars": repo["stargazers_count"], "forks": repo["forks_count"], "watchers": repo["subscribers_count"],
        "open_issues": repo["open_issues_count"], "referrers": gh("traffic/popular/referrers"),
        "top_paths": [{"path": p["path"], "count": p["count"], "uniques": p["uniques"]} for p in gh("traffic/popular/paths")[:5]]}
d["snapshots"] = [s for s in d["snapshots"] if s["date"] != snap["date"]] + [snap]
out.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
tot = lambda k: sum(v["count"] for v in d[k].values())
print(json.dumps({"days": len(d["clones"]), "clones_total": tot("clones"), "views_total": tot("views"), **{k: snap[k] for k in ("stars", "forks", "open_issues")}}))

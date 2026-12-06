#!/usr/bin/env python3
"""Content Studio chain of command: pick the best available tool for every job.

  route.py --inventory inv.json [--job captions] [--all] [--explain]
  route.py jobs                       list departments, sections and jobs with their RACI
  route.py check                      validate install/tool_chain.json
  route.py audit --brief brief.json --providers providers.json
                                      check that every tool a brief used follows the chain of command

Rule (first principles): for each job, use the first candidate in its chain that is available and fits.
Chains run from the most capable to the least: paid (only when the user already has it or opted in),
then free with a key or account, then free with nothing. The free candidate at the end always works.

Inventory (written by the setup skill, names only, never secret values):
  {"tools": ["mcp__Composio__...", "mcp__Hugging_Face__..."], "toolkits": ["instagram", "kaggle"],
   "env": ["GROQ_API_KEY"], "types": ["Design", "Docs"], "skills": ["docx", "pptx"],
   "paid": ["canva"], "accounts": ["google_flow"], "paid_mode": "ask", "device": "phone"}
  accounts: free app accounts the user said they use (no API), for hand-off routes.
Environment variable names that are set are added automatically (values are never read or printed).
"""
import argparse
import json
import os
import sys
from pathlib import Path

CHAIN = Path(__file__).resolve().parent / "tool_chain.json"
TIERS = ("paid", "free_key", "free")


def load(path=CHAIN):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _norm(s):
    return str(s).lower().replace("-", "_").replace(" ", "_")


def inventory(inv=None):
    inv = dict(inv or {})
    env = set(inv.get("env") or [])
    env |= {k for k in os.environ if k.isupper() and os.environ.get(k)}
    inv["env"] = sorted(env)
    for k in ("tools", "toolkits", "types", "skills", "paid", "accounts"):
        inv[k] = [str(x) for x in (inv.get(k) or [])]
    inv["paid_mode"] = str(inv.get("paid_mode") or os.environ.get("CS_PAID") or "ask").lower()
    return inv


def available(cand, inv):
    """Available when any detect group matches (connector, toolkit, key, type, skill, paid plan) and every `need` group matches too."""
    d = cand.get("detect") or {}
    if cand.get("tier") == "paid" and inv["paid_mode"] == "off":
        return False, "paid is off"
    tools = " ".join(_norm(t) for t in inv["tools"])
    checks = {
        "b": lambda v: bool(v),
        "c": lambda v: any(_norm(x) in tools for x in v),
        "t": lambda v: any(_norm(x) in {_norm(k) for k in inv["toolkits"]} for x in v),
        "e": lambda v: any(x in inv["env"] for x in v),
        "a": lambda v: any(_norm(x) in {_norm(k) for k in inv["types"]} for x in v),
        "s": lambda v: any(any(_norm(x) in _norm(k) for k in inv["skills"]) for x in v),
        "paid": lambda v: _norm(v) in {_norm(k) for k in inv["paid"]},
        "acct": lambda v: any(_norm(x) in {_norm(k) for k in inv["accounts"]} for x in v),
    }
    if not d:
        return False, "no detect rule"
    need = d.get("need") or {}
    groups = {k: v for k, v in d.items() if k in checks}
    if groups and not any(checks[k](v) for k, v in groups.items()):
        return False, "not connected: " + ", ".join(sorted(groups))
    missing = [k for k, v in need.items() if k in checks and not checks[k](v)]
    return (not missing), ("" if not missing else "also needs " + ", ".join(missing))


def route(job, inv):
    chosen, backups, upgrades = None, [], []
    for c in job["chain"]:
        ok, why = available(c, inv)
        row = {"id": c["id"], "tier": c["tier"], "name": c["name"]}
        if c.get("fits"):
            row["fits"] = c["fits"]
        if ok and chosen is None:
            chosen = row
        elif ok:
            backups.append(row)
        elif chosen is None:
            upgrades.append({**row, "why_not": why})
    return {"job": job["id"], "name": job["name"], "department": job["department"], "section": job["section"],
            "use": chosen, "then": backups, "not_available": upgrades, "raci": job["raci"]}


def check(data):
    errs, ids = [], set()
    for j in data["jobs"]:
        if j["id"] in ids:
            errs.append(f"duplicate job {j['id']}")
        ids.add(j["id"])
        ranks = [TIERS.index(c["tier"]) if c["tier"] in TIERS else 9 for c in j["chain"]]
        if 9 in ranks:
            errs.append(f"{j['id']}: unknown tier")
        if ranks != sorted(ranks):
            errs.append(f"{j['id']}: chain is not ordered paid, free_key, free")
        if not j["chain"] or not j["chain"][-1]["detect"].get("b"):
            errs.append(f"{j['id']}: the last candidate must be free and always work")
        r = j.get("raci") or {}
        if not r.get("R") or not r.get("A"):
            errs.append(f"{j['id']}: RACI needs R and A")
        if j["department"] not in data["departments"]:
            errs.append(f"{j['id']}: unknown department")
    return errs


def audit(brief, providers, data=None):
    """Every `blocks.<step>.tools[]` entry {job, doer, tier, why} must use the saved doer for its job,
    or say why it differs (stepped_down: <error>, fits: <reason>, user_asked). Unknown jobs or doers fail."""
    data = data or load()
    jobs = {j["id"]: {c["id"] for c in j["chain"]} for j in data["jobs"]}
    out = []
    for step, blk in (brief.get("blocks") or {}).items():
        for t in (blk or {}).get("tools", []) if isinstance(blk, dict) else []:
            job, doer, why = t.get("job"), t.get("doer"), str(t.get("why") or "")
            if job not in jobs:
                out.append(f"{step}: unknown job {job}")
            elif doer not in jobs[job]:
                out.append(f"{step}: {doer} is not in the chain for {job}")
            elif providers.get(job) and doer != providers[job] and not why.startswith(("stepped_down", "fits", "user_asked")):
                out.append(f"{step}: {job} used {doer} instead of {providers[job]} with no reason")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["route", "jobs", "check", "audit"], default="route")
    ap.add_argument("--brief")
    ap.add_argument("--providers")
    ap.add_argument("--inventory")
    ap.add_argument("--job")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--chain", default=str(CHAIN))
    a = ap.parse_args(argv)
    data = load(a.chain)
    if a.cmd == "check":
        errs = check(data)
        print(json.dumps({"ok": not errs, "jobs": len(data["jobs"]), "errors": errs}, indent=1))
        return 1 if errs else 0
    if a.cmd == "audit":
        prov = json.loads(Path(a.providers).read_text(encoding="utf-8")) if a.providers else {}
        prov = prov.get("providers", prov)
        errs = audit(json.loads(Path(a.brief).read_text(encoding="utf-8")), prov, data)
        print(json.dumps({"ok": not errs, "problems": errs}, ensure_ascii=False, indent=1))
        return 1 if errs else 0
    if a.cmd == "jobs":
        out = {}
        for j in data["jobs"]:
            out.setdefault(j["department"], {}).setdefault(j["section"], []).append({"id": j["id"], "name": j["name"], "raci": j["raci"]})
        print(json.dumps({"departments": data["departments"], "jobs": out}, ensure_ascii=False, indent=1))
        return 0
    inv = inventory(json.loads(Path(a.inventory).read_text(encoding="utf-8")) if a.inventory else {})
    jobs = [j for j in data["jobs"] if a.all or not a.job or j["id"] == a.job]
    if a.job and not jobs:
        raise SystemExit(f"unknown job {a.job}")
    res = [route(j, inv) for j in jobs]
    if a.all or not a.job:
        print(json.dumps({"providers": {r["job"]: r["use"]["id"] if r["use"] else None for r in res}, "detail": res}, ensure_ascii=False, indent=1))
    else:
        print(json.dumps(res[0], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

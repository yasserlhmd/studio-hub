#!/usr/bin/env python3
"""Free first, paid when it pays off: suggest a paid option only when a real trigger happens.

Every process runs on free tools. When something happens that a paid tool would fix (a free daily
limit hit, many clips a week, client work, a Content ID claim), the advisor returns the one paid
option for that process with its price and why, so Claude can ask the user. Nothing here spends
money; paid routes in the other scripts need the user's setting or a yes and stay under the cap.

  python advisor.py list                                 all processes, free route and paid option
  python advisor.py matrix --device phone                what paid adds on this device and where it reaches, with cost
  python advisor.py suggest captions --signal no_script_and_dialect_errors
  python advisor.py spend --add 0.40 --what "Scribe 2 hours" --profile bakery
  python advisor.py allowed 0.40                         is this under the monthly cap?

Settings (environment, or the Studio Hub `settings/studio.paid` and `ai_budget`, which Claude passes in):
  CS_PAID=off|ask|on        off: never suggest; ask (default): suggest and wait for a yes; on: run inside the cap
  CS_MONTHLY_CAP=5          US dollars a month for all paid routes together
"""
import argparse
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CATALOG = ROOT / "install" / "paid_options.json"
LEDGER = Path(os.environ.get("CS_HOME", Path.home() / ".content-studio")) / "spend.json"


def catalog():
    return json.loads(CATALOG.read_text())


def option(pid):
    for p in catalog()["processes"]:
        if p["id"] == pid:
            return p
    raise KeyError(pid)


def mode():
    m = os.environ.get("CS_PAID", "ask").lower()
    return m if m in ("off", "ask", "on") else "ask"


def cap():
    try:
        return float(os.environ.get("CS_MONTHLY_CAP", "5"))
    except ValueError:
        return 5.0


def _month():
    return time.strftime("%Y-%m")


def ledger(path=None):
    p = Path(path or LEDGER)
    if p.exists():
        try:
            return json.loads(p.read_text())
        except ValueError:
            pass
    return {}


def spent(path=None):
    return round(sum(e["usd"] for e in ledger(path).get(_month(), [])), 4)


def add_spend(usd, what, profile=None, path=None):
    p = Path(path or LEDGER)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = ledger(p)
    data.setdefault(_month(), []).append({"usd": round(float(usd), 4), "what": what, "profile": profile,
                                          "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    p.write_text(json.dumps(data, indent=1))
    return spent(p)


def allowed(usd, path=None):
    """Whether a paid run may go ahead without asking: mode on and still under the cap."""
    left = round(cap() - spent(path), 4)
    return {"mode": mode(), "cap": cap(), "spent": spent(path), "left": left,
            "run_without_asking": mode() == "on" and usd <= left,
            "ask_first": mode() == "ask" or (mode() == "on" and usd > left), "blocked": mode() == "off"}


def has_keys(p):
    env = p["paid"].get("env", [])
    test = any if p["paid"].get("env_any") else all
    return test(os.environ.get(k) for k in env) if env else True


DEVICES = ("phone", "computer", "cloud_chat")


def matrix(device=None):
    """What each paid option adds on a device (phone, computer, cloud_chat) and on which platforms, with its cost."""
    cat = catalog()
    rows = []
    for p in cat["processes"]:
        rows.append({"process": p["name"], "paid": p["paid"]["name"], "cost": p["paid"]["price"],
                     "adds_on_device": p["devices"].get(device) if device else p["devices"],
                     "reach": p["reach"], "free_now": p["free"]})
    return {"device": device, "note": cat["device_notes"].get(device) if device else cat["device_notes"],
            "rows": rows, "decide": "Each option is optional. Add one only if the benefit is worth its cost to you."}


def suggest(pid, signals=(), declined=(), device=None):
    """The paid option for a process when a trigger fired, else None. `declined`: options the user said no to."""
    if mode() == "off" or pid in declined:
        return None
    p = option(pid)
    fired = [s for s in signals if s in p["triggers"]]
    if not fired:
        return None
    paid = p["paid"]
    return {"process": p["name"], "bpmn": p["bpmn"], "because": fired, "free_now": p["free"],
            "suggest": paid["name"], "price": paid["price"], "why": p["why"],
            "ready": has_keys(p), "setup": paid.get("env") or ["connect it in Claude"],
            "source": paid["source"], "adds_on_device": p["devices"].get(device) if device else None,
            "reach": p["reach"],
            "ask": f"{p['name']}: {p['why']} It costs {paid['price']}. Want to add it, or keep the free route?"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("suggest"); s.add_argument("process"); s.add_argument("--signal", action="append", default=[])
    s.add_argument("--declined", action="append", default=[]); s.add_argument("--device", choices=DEVICES)
    m = sub.add_parser("matrix"); m.add_argument("--device", choices=DEVICES)
    sp = sub.add_parser("spend"); sp.add_argument("--add", type=float, required=True); sp.add_argument("--what", required=True)
    sp.add_argument("--profile")
    a = sub.add_parser("allowed"); a.add_argument("usd", type=float)
    x = ap.parse_args()
    if x.cmd == "list":
        out = [{"id": p["id"], "process": p["name"], "free": p["free"], "paid": p["paid"]["name"],
                "price": p["paid"]["price"], "ready": has_keys(p)} for p in catalog()["processes"]]
    elif x.cmd == "suggest":
        out = suggest(x.process, x.signal, x.declined, x.device) or {"suggest": None, "keep": "free route"}
    elif x.cmd == "matrix":
        out = matrix(x.device)
    elif x.cmd == "spend":
        out = {"spent_this_month": add_spend(x.add, x.what, x.profile), "cap": cap()}
    else:
        out = allowed(x.usd)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

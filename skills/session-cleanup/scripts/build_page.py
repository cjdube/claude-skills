"""Merge sessions.json + verdicts.json into the review page.

Usage:
  python3 build_page.py <work_dir> "<project name>"

verdicts.json maps each session id to
  {"verdict": "waiting|optional|stale|done",
   "waiting_on": "<what it asked, or null>",
   "left_open": ["<offer or loose end not required>", ...]}
Writes <work_dir>/session-review.html.
"""
import json
import sys
from datetime import date
from html import escape
from pathlib import Path

VERDICTS = ("waiting", "optional", "stale", "done")

work = Path(sys.argv[1]).expanduser()
label = sys.argv[2]
template = Path(__file__).resolve().parent.parent / "assets" / "template.html"

ses = json.loads((work / "sessions.json").read_text())
ver = json.loads((work / "verdicts.json").read_text())

ids = {s["id"] for s in ses["sessions"]}
missing = sorted(ids - set(ver))
extra = sorted(set(ver) - ids)
bad = sorted(i for i, v in ver.items()
             if v.get("verdict") not in VERDICTS
             or (v["verdict"] == "waiting" and not v.get("waiting_on")))
if missing or extra or bad:
    sys.exit(f"verdicts.json problems: missing={missing} extra={extra} bad={bad} "
             "(every session needs a verdict; waiting needs waiting_on)")

rows = []
for s in ses["sessions"]:
    v = ver[s["id"]]
    rows.append({"id": s["id"], "title": s["title"], "last": s["last"][:10], "pinned": s["pinned"],
                 "verdict": v["verdict"], "waiting_on": v.get("waiting_on"),
                 "suggestions": v.get("left_open") or []})
data = {"project": label, "scanned": date.today().isoformat(),
        "running_skipped": ses["running_skipped"], "rows": rows}
blob = json.dumps(data).replace("<", "\\u003c")
html = (template.read_text().replace("/*__DATA__*/null", blob)
        .replace("<title>Session Cleanup Review</title>", f"<title>{escape(label)} Session Cleanup</title>"))
(work / "session-review.html").write_text(html)
counts = {k: sum(1 for r in rows if r["verdict"] == k) for k in VERDICTS}
print(f"wrote {work / 'session-review.html'}  {counts}")

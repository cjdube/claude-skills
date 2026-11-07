"""Merge signals.json + verdicts.json into the review page.

Usage:
  python3 build_page.py <work_dir> "<project label>"

Reads <work_dir>/signals.json and <work_dir>/verdicts.json, writes
<work_dir>/memory-review.html. verdicts.json maps each memory filename to
[verdict, merge_target_or_null, reason]; verdict is keep|trim|merge|drop.
"""
import json
import sys
from pathlib import Path

work = Path(sys.argv[1]).expanduser()
label = sys.argv[2]
template = Path(__file__).resolve().parent.parent / "assets" / "template.html"

sig = json.loads((work / "signals.json").read_text())
ver = json.loads((work / "verdicts.json").read_text())

files = {r["file"] for r in sig["memories"]}
missing = sorted(files - set(ver))
extra = sorted(set(ver) - files)
bad = sorted(f for f, (v, t, _) in ver.items()
             if v not in ("keep", "trim", "merge", "drop")
             or (v == "merge" and (t not in files or ver.get(t, ["drop"])[0] in ("drop", "merge"))))
if missing or extra or bad:
    sys.exit(f"verdicts.json problems: missing={missing} extra={extra} bad={bad}")

rows = []
for r in sig["memories"]:
    v, target, reason = ver[r["file"]]
    rows.append({**r, "verdict": v, "target": target, "reason": reason})
data = {
    "project": label,
    "sessions": sig["sessions"],
    "sessions_since": sig.get("sessions_since"),
    "index_bytes": sig["index_bytes"],
    "rows": rows,
}
blob = json.dumps(data).replace("</", "<\\/")
html = template.read_text().replace("/*__DATA__*/null", blob)
(work / "memory-review.html").write_text(html)
counts = {k: sum(1 for r in rows if r["verdict"] == k) for k in ("keep", "trim", "merge", "drop")}
print(f"wrote {work/'memory-review.html'}  {counts}")

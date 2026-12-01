"""Combine Claude's verdicts with the user's page decisions into the archive list.

Usage:
  python3 finalize.py <work_dir> [--decisions <dir>]

<dir> is the out_dir given to ArtifactData list (collection "decisions"); each
document lands at <dir>/decisions/<session id>.json as {"plan": "archive|keep",
"note": ...}. A session with no document keeps Claude's pick: keep for waiting
or pinned, archive for the rest. A pinned session is never archived.

Writes <work_dir>/final.json and prints:
  ARCHIVE <id>\t<session label>   one line per session to archive
  KEEP    <id>\t<title>
  NOTE    <id>\t<note>            every user note, archived or kept
  CHANGED <n>
"""
import json
import sys
from pathlib import Path

args = sys.argv[1:]
work = Path(args[0]).expanduser()
dec_dir = Path(args[args.index("--decisions") + 1]).expanduser() if "--decisions" in args else None

ses = json.loads((work / "sessions.json").read_text())["sessions"]
ver = json.loads((work / "verdicts.json").read_text())


def decision(sid):
    if not dec_dir:
        return None
    for p in (dec_dir / "decisions" / f"{sid}.json", dec_dir / f"{sid}.json"):
        if p.exists():
            doc = json.loads(p.read_text())
            return doc["data"] if isinstance(doc.get("data"), dict) else doc
    return None


final, changed = [], 0
for s in ses:
    mine = "keep" if s["pinned"] or ver[s["id"]]["verdict"] == "waiting" else "archive"
    d = decision(s["id"]) or {}
    plan = d.get("plan") if d.get("plan") in ("archive", "keep") else mine
    if s["pinned"]:
        plan = "keep"
    note = d.get("note") or None
    changed += plan != mine or bool(note)
    final.append({**s, "verdict": ver[s["id"]]["verdict"], "mine": mine, "plan": plan, "note": note})

(work / "final.json").write_text(json.dumps(final, indent=1))
for r in final:
    if r["plan"] == "archive":
        print(f'ARCHIVE {r["id"]}\t{r["label"]}')
for r in final:
    if r["plan"] == "keep":
        print(f'KEEP    {r["id"]}\t{r["title"]}')
for r in final:
    if r["note"]:
        print(f'NOTE    {r["id"]}\t{r["note"]}')
print(f"CHANGED {changed}")

"""Combine Claude's verdicts with the user's page decisions, then apply the deletions.

Usage:
  python3 finalize.py <work_dir> [--decisions <dir>]          # plan only, writes final.json
  python3 finalize.py <work_dir> --apply                        # apply final.json

<dir> is the out_dir given to ArtifactData list (collection "decisions"); each
document lands at <dir>/decisions/<stem>.json. A memory with no document keeps
Claude's verdict.

--apply does only the mechanical part, and only after Claude has already written
the trimmed and merged bodies:
  1. copies the memory folder to <work_dir>/memory-backup (refuses if it exists)
  2. deletes every drop and merge file
  3. rewrites [[merged-name]] links to [[merge-target]] in the remaining files
  4. removes MEMORY.md lines that point at deleted files
  5. prints links that still point at nothing, and memories missing from the index
"""
import json
import re
import shutil
import sys
from pathlib import Path

args = sys.argv[1:]
work = Path(args[0]).expanduser()
apply = "--apply" in args
dec_dir = Path(args[args.index("--decisions") + 1]).expanduser() if "--decisions" in args else None

sig = json.loads((work / "signals.json").read_text())
mem = Path(sig["memory_dir"])


def plan():
    ver = json.loads((work / "verdicts.json").read_text())
    final, changed = {}, []
    for f, (v, target, reason) in ver.items():
        row = {"verdict": v, "merge_into": target, "reason": reason, "note": None}
        doc = None
        if dec_dir:
            for p in (dec_dir / "decisions" / (f[:-3] + ".json"), dec_dir / (f[:-3] + ".json")):
                if p.exists():
                    doc = json.loads(p.read_text())
                    doc = doc.get("data", doc) if isinstance(doc.get("data"), dict) else doc
                    break
        if doc:
            nv = doc.get("verdict") or v
            into = doc.get("merge_into") or target
            if into and not into.endswith(".md"):
                into += ".md"
            row.update(verdict=nv, merge_into=into if nv == "merge" else None, note=doc.get("note"))
            if nv != v or row["merge_into"] != (target if v == "merge" else None) or row["note"]:
                changed.append(f)
        final[f] = row
    for f, r in final.items():
        if r["verdict"] == "merge":
            t = final.get(r["merge_into"])
            if not t or t["verdict"] in ("merge", "drop"):
                sys.exit(f"{f}: merge target {r['merge_into']} is missing, merged or dropped; fix before applying")
    (work / "final.json").write_text(json.dumps(final, indent=1))
    by = {}
    for f, r in sorted(final.items()):
        by.setdefault(r["verdict"], []).append(f)
    for k in ("keep", "trim", "merge", "drop"):
        print(f"{k}: {len(by.get(k, []))}")
    print(f"changed by the user: {len(changed)}")
    for f in changed:
        r = final[f]
        print(f"  {f}: {r['verdict']}" + (f" into {r['merge_into']}" if r["merge_into"] else "")
              + (f"  note: {r['note']}" if r["note"] else ""))
    print(f"wrote {work/'final.json'}")


def do_apply():
    final = json.loads((work / "final.json").read_text())
    backup = work / "memory-backup"
    if backup.exists():
        sys.exit(f"{backup} already exists; a second apply would overwrite the only backup")
    shutil.copytree(mem, backup)
    gone = [f for f, r in final.items() if r["verdict"] in ("drop", "merge")]
    for f in gone:
        (mem / f).unlink(missing_ok=True)
    redirect = {f[:-3]: r["merge_into"][:-3] for f, r in final.items() if r["verdict"] == "merge"}
    fixed = 0
    for p in mem.glob("*.md"):
        if p.name == "MEMORY.md":
            continue
        t = p.read_text()
        n = t
        for a, b in redirect.items():
            n = n.replace(f"[[{a}]]", f"[[{b}]]")
        if n != t:
            p.write_text(n)
            fixed += 1
    idx = mem / "MEMORY.md"
    lines = idx.read_text().splitlines() if idx.exists() else []
    keep = [l for l in lines if not any(f"]({f})" in l for f in gone)]
    idx.write_text("\n".join(keep) + "\n")
    left = sorted(p for p in mem.glob("*.md") if p.name != "MEMORY.md")
    names = {p.stem for p in left}
    for p in left:
        m = re.search(r"^name:\s*\"?([^\"\n]+)", p.read_text(), re.M)
        if m:
            names.add(m.group(1).strip())
    print(f"backup: {backup}")
    print(f"deleted {len(gone)} files; redirected merge links in {fixed} files; "
          f"dropped {len(lines) - len(keep)} index lines; {len(left)} memories remain")
    backup_names = {p.stem for p in backup.glob("*.md")}
    for p in left:
        for l in sorted(set(re.findall(r"\[\[([^\]]+)\]\]", p.read_text()))):
            if l not in names:
                why = "was dropped in this review" if l in backup_names else "was already missing before"
                print(f"dangling link: {p.name} -> [[{l}]] ({why})")
    text = idx.read_text()
    for p in left:
        if f"]({p.name})" not in text:
            print(f"not in MEMORY.md: {p.name}")


do_apply() if apply else plan()

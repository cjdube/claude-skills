"""Collect per-memory signals for a memory review.

Usage:
  python3 audit.py <memory_dir> <repo_root> <out_dir>

Writes <out_dir>/signals.json (one row per memory) and <out_dir>/bodies.txt
(every memory file concatenated, for reading in chunks).
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

mem_dir, repo, out = (Path(a).expanduser() for a in sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
logs_dir = mem_dir.parent

index_path = mem_dir / "MEMORY.md"
index = index_path.read_text() if index_path.exists() else ""
index_lines = {}
for line in index.splitlines():
    m = re.search(r"\]\(([^)]+\.md)\)", line)
    if m:
        index_lines[m.group(1)] = line

# How many past sessions opened (Read) or wrote (Write/Edit) each memory file.
reads, writes = {}, {}
read_re = re.compile(r'"name":"Read","input":\{"file_path":"[^"]*/memory/([^"/]+\.md)"')
write_re = re.compile(r'"name":"(?:Write|Edit)","input":\{"file_path":"[^"]*/memory/([^"/]+\.md)"')
sessions = sorted(logs_dir.glob("*.jsonl"))
first = None
for log in sessions:
    text = log.read_text(errors="ignore")
    m = re.search(r'"timestamp":"(\d{4}-\d{2}-\d{2})', text)
    if m and (first is None or m.group(1) < first):
        first = m.group(1)
    for f in set(read_re.findall(text)):
        reads[f] = reads.get(f, 0) + 1
    for f in set(write_re.findall(text)):
        writes[f] = writes.get(f, 0) + 1

# Backticked paths under the repo's own top-level folders; report the ones gone.
tops = sorted(p.name for p in repo.iterdir() if p.is_dir() and not p.name.startswith(".")) if repo.is_dir() else []
path_re = re.compile(r"`((?:%s)/[\w./-]+\.\w+)`" % "|".join(map(re.escape, tops))) if tops else None

rows, bodies = [], []
for p in sorted(mem_dir.glob("*.md")):
    if p.name == "MEMORY.md":
        continue
    text = p.read_text()
    bodies.append(f"=================== {p.name}\n{text}")
    parts = text.split("---", 2) if text.startswith("---") else ["", "", text]
    fm = dict(re.findall(r"^\s*(name|description|type):\s*(.+)$", parts[1], re.M))
    body = parts[2].strip()
    named = sorted(set(path_re.findall(body))) if path_re else []
    rows.append({
        "file": p.name,
        "name": fm.get("name", p.stem).strip('"'),
        "description": fm.get("description", "").strip('"'),
        "type": fm.get("type", "?"),
        "bytes": len(text.encode()),
        "modified": datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d"),
        "sessions_read": reads.get(p.name, 0),
        "sessions_written": writes.get(p.name, 0),
        "in_index": p.name in index_lines,
        "index_chars": len(index_lines.get(p.name, "")),
        "paths_missing": [n for n in named if not (repo / n).exists()],
        "links": sorted(set(re.findall(r"\[\[([^\]]+)\]\]", body))),
    })

stale_index = [f for f in index_lines if not (mem_dir / f).exists()]
summary = {
    "memory_dir": str(mem_dir),
    "sessions": len(sessions),
    "sessions_since": first,
    "index_bytes": len(index.encode()),
    "index_points_at_missing_files": stale_index,
    "memories": rows,
}
(out / "signals.json").write_text(json.dumps(summary, indent=1))
(out / "bodies.txt").write_text("\n".join(bodies))
never = sum(1 for r in rows if r["sessions_read"] == 0)
print(f"{len(rows)} memories, index {len(index.encode())} bytes, "
      f"{len(sessions)} sessions since {first}, {never} never opened, "
      f"{sum(r['bytes'] for r in rows)} body bytes")
print(f"wrote {out/'signals.json'} and {out/'bodies.txt'}")

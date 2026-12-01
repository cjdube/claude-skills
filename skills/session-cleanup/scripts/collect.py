"""Pick one project's open sessions out of a saved list_sessions result.

Usage:
  python3 collect.py <list_sessions_file> <project_path> <work_dir>

Keeps sessions whose cwd is the project or a folder under it (worktrees live in
<project>/.claude/worktrees/...). Skips archived and running ones. Writes
<work_dir>/sessions.json and prints one tab-separated line per session:
id, last active, pinned, title.

Each session gets the exact `session` label that archive_session wants in auto
mode. The date is the UTC date (first 10 chars of lastActivityAt), never local.
"""
import json
import sys
from pathlib import Path

src, project, work = Path(sys.argv[1]), sys.argv[2].rstrip("/"), Path(sys.argv[3]).expanduser()
work.mkdir(parents=True, exist_ok=True)

rows, running = [], 0
for s in json.loads(src.read_text()):
    cwd = s.get("cwd") or ""
    if s.get("isArchived") or not (cwd == project or cwd.startswith(project + "/")):
        continue
    if s.get("isRunning"):
        running += 1
        continue
    last = s["lastActivityAt"]
    rows.append({
        "id": s["sessionId"],
        "title": s["title"],
        "cwd": cwd,
        "last": last,
        "pinned": bool(s.get("pinned")),
        "label": f'"{s["title"]}" (auto-generated title), folder {cwd}, last active {last[:10]} ({s["sessionId"]})',
    })

(work / "sessions.json").write_text(json.dumps({"project": project, "running_skipped": running, "sessions": rows}, indent=1))
for r in rows:
    print(f'{r["id"]}\t{r["last"][:10]}\t{"pinned" if r["pinned"] else "-"}\t{r["title"]}')
print(f"{len(rows)} open sessions, {running} running (skipped) -> {work / 'sessions.json'}", file=sys.stderr)

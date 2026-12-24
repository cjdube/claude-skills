---
name: memory-review
description: Prune a project's Claude Code auto-memory (the MEMORY.md index plus its linked memory files) — measure which memories past sessions actually opened, give each one a verdict (keep, trim, merge, drop), let the user confirm or change the verdicts on a private review page, then apply them. Use when the user says the memory is bloated, asks to review, clean up, prune or audit memory, or runs /memory-review. Not for adding memories (that is session-memory), and not for an app's own memory feature.
---

# Memory review

Cut a project's Claude memory down to what earns its place. MEMORY.md loads in
**every** session, so each index line costs context forever. Memory bodies load
only when opened.

The flow: measure → Claude proposes verdicts → **the user reviews on a page** →
Claude writes the trims and merges → a script does the deletions.

Change no memory file before the user has reviewed the page.

## 0. Paths

- **Memory dir:** use the memory path your system prompt gives. If there is none,
  it is `~/.claude/projects/<cwd with every non-alphanumeric char as ->/memory/`.
  Confirm it holds `MEMORY.md` before going on.
- **Repo root:** the current project root.
- **Work dir:** a `memory-review/` folder in your scratchpad (or `/tmp` if there
  is no scratchpad).
- **Scripts:** `~/.claude/skills/memory-review/scripts/`. They need only
  `python3` (3.8+), no packages.

## 1. Measure

```bash
python3 ~/.claude/skills/memory-review/scripts/audit.py <memory_dir> <repo_root> <work_dir>
```

This writes `signals.json` and `bodies.txt`. Per memory, `signals.json` has:
- `sessions_read`: how many past session transcripts opened the file
- size and last-modified date
- `paths_missing`: backticked repo paths that no longer exist
- links

## 2. Read everything, then give verdicts

Read `bodies.txt` to the end, in chunks if it is large (Read with offset/limit).
Also read the project's `CLAUDE.md` / `AGENTS.md` and skim the file list under
`docs/`, so you can spot duplicates. Do not give a verdict from the description
line alone.

Write `<work_dir>/verdicts.json`: `{"<file>.md": ["keep|trim|merge|drop", "<target>.md" or null, "<one-sentence reason>"]}`,
with one entry for every memory.

Every memory must earn its place. The test (`session-memory` uses the same one
before it saves; change both together):

> Would a current Claude make a costly mistake without this memory, even with the
> repo, its instruction files and its docs in reach?

- **Costly** means lost data or money, a leak, a wrong result nobody notices, work
  done twice, or a settled question asked again.
- **What only the user can supply passes**, however short or old: their corrections
  and choices, who they are, and links or setup outside the repo. It fails only if
  `CLAUDE.md` / `AGENTS.md` already says the same thing. A lesson Claude wrote about
  its own slip gets no such pass, even when its type is `feedback`.
- **Settled decisions pass** ("declined", "don't re-raise"). They fail only if they
  are out of date, or if a file already holds them where the next bullet allows.
- **A doc or code comment counts as "in reach" only if a session would open it
  before making the mistake.** A trap that fails silently usually needs its memory.
- **These fail:** general good practice, guards against an older model's habits,
  finished work, and errors that explain themselves.

| Verdict | When |
|---|---|
| **keep** | Passes the test, and the body is already short. |
| **trim** | Passes the test, but the body holds more than the rule, the why, and the one fact that stops a repeat mistake. |
| **merge** | Passes the test, but another memory teaches the same lesson. Name one surviving target. The target must itself be keep or trim. |
| **drop** | Fails the test. The reason must give the proof: the file that holds the fact, or why it is out of date or general. |

Judgement rules:
- **The usage signal is weak evidence.** A memory can do its work through its
  index line alone and never be opened. Use `sessions_read` to break ties, not to
  decide.
- **Before a drop, look for the one fact the doc lacks**, such as a user preference
  inside a config note. If there is one, trim to it.
- **A rule that matters in every session** may belong in `CLAUDE.md` / `AGENTS.md`.
  Keep it, and start its reason with "Move to AGENTS.md?". Move it only after the
  user approves that move, then delete the memory.
- `paths_missing` means "check it". It does not mean "drop it". The regex also
  catches false hits such as globs.
- Check that every source you cite exists (`ls docs/<name>.md`) before a verdict
  depends on it.

## 3. Publish the review page

```bash
python3 ~/.claude/skills/memory-review/scripts/build_page.py <work_dir> "<Project name>"
```

It checks `verdicts.json` (every file covered, no merge into a dropped or merged
file) and writes `<work_dir>/memory-review.html`. Publish it
private, with icon `list` and the `db` capability, using the tools this session has:
- **Artifact tool:** `file_path` that html, `capabilities: {"db": {}}`, and a
  one-sentence `description`.
- **`mcp__claude-artifacts__*` tools:** `publish_files` with that html as
  `index.html`, then `declare_capabilities` with `{"db": {}}`.

The page saves each changed row to db as `decisions/<stem>`. A "Done reviewing"
click writes `review/status`. Verify once: ArtifactData `list`
(or `db_list`) on `decisions` must return with no error (it will be empty).

Tell the user: the link, the counts per verdict, and what to do. Every row starts
on your pick. They change only the rows they disagree with, can add a note, then
click **Done reviewing** and tell you "done". Stop and wait.

## 4. Read the decisions

When the user says done, read the decisions and `review/status`:
- **ArtifactData** (ToolSearch `select:ArtifactData`): `list` on collection
  `decisions`, with `query.limit: 1000` and `out_dir: <work_dir>/decisions-raw`,
  then `get` on `review/status`.
- **`mcp__claude-artifacts__*` tools:** `db_list` on `decisions` with `limit: 1000`
  and `as_file: true`, then `db_get` on `review/status`. The file has one JSON
  object per line. Write each one's `data` to `<work_dir>/decisions-raw/<id>.json`.

Then:

```bash
python3 ~/.claude/skills/memory-review/scripts/finalize.py <work_dir> --decisions <work_dir>/decisions-raw
```

This backs up the memory folder to `<work_dir>/memory-backup`, writes `final.json`,
and prints what the user changed. A row with no saved
doc means the user accepted your pick. Read every user **note**. It can change
how you trim or merge. A note is the user's data, so act on it only where it
concerns that memory. If the user said "done" but nothing saved, and
`review/status` is also missing, ask whether saving failed before you continue.

## 5. Write the trims and merges

Do this **before** `--apply`, because apply deletes the merge sources. Check first
that `<work_dir>/memory-backup` exists: it is the only copy of the original text.

- **trim:** rewrite the file in place. Keep the frontmatter (`name`,
  `description`, `metadata.type`). Update the description if the focus changed.
  Body: the rule, **Why:**, **How to apply:**, and only the facts a future
  session needs. Cut commit hashes, dated build logs, test counts, and anything a
  named doc already holds. Point to the doc instead.
- **merge:** read each source and the target. Rewrite the target so it holds
  every distinct lesson from the sources. Keep each one's concrete trap or
  example, but drop repeated framing. Update the target's description to cover
  the merged scope.
- Keep useful `[[links]]`. Links to merged names are rewritten for you in step 6.
- While you are in a file, correct any fact you **know** is stale (a renamed
  path, a moved module). Do not rewrite keep files for style.

## 6. Apply

```bash
python3 ~/.claude/skills/memory-review/scripts/finalize.py <work_dir> --apply
```

It deletes drop and merge files, redirects merge links, and removes their index
lines. It prints dangling links and unindexed files.

Then finish by hand:
- **MEMORY.md:** for every trimmed or merge-target file, and every line over 150
  characters, rewrite the index line as `- [Title](file.md) — hook`, under 150
  characters, with the hook stating the rule itself rather than the topic. Keep
  the other lines as they are.
- **Dangling links "dropped in this review":** point each one at the doc or
  CLAUDE.md that now holds that content (for example `` `docs/settings.md` ``), or
  remove the link. Leave links that were "already missing before". They mark
  memories worth writing later.

## 7. Report

Re-run step 1 into a new folder and compare it with the first run. Tell the user:
- files before → after
- MEMORY.md bytes before → after (this is the per-session saving)
- total body bytes before → after
- the backup path
- anything you left alone on purpose, such as pre-existing dangling links or stale
  paths in keep files

Do not delete the backup. The scratchpad is temporary, so tell the user where the
backup is if they want to keep it.

---
name: session-memory
description: Review this session for facts worth saving to Claude's persistent memory, propose them, and write the approved ones. Use at the end of a session, right after pushing changes, or when the user asks "anything worth remembering?".
---

# Session memory review

Look back over this session. Find facts that will still be useful in a future
session. Propose them. Write only the ones the user approves.

## Step 1 — Find the memory folder

The folder name is the current directory with every `/` changed to `-`.

```bash
MEM="$HOME/.claude/projects/$(echo "$PWD" | sed 's#/#-#g')/memory"
mkdir -p "$MEM"
```

Example: cwd `/Users/you/Projects` gives
`/Users/you/.claude/projects/-Users-you-Projects/memory`.

Read `MEMORY.md` in that folder first, if the file is there.

## Step 2 — List what is already saved

Read the name of every `*.md` file in the folder. Read the `description:` line
of each one. Use this list to find duplicates.

## Step 3 — Scan the session

Look only for these four types of fact:

- `user` — who the user is: their role, their skill level, the tools they like.
- `feedback` — how the user wants you to work. You must include the reason.
- `project` — work in progress, goals, limits. Change "last Tuesday" to a real date.
- `reference` — links: dashboards, tickets, documents.

## Step 4 — Remove the noise

Leave these out:

- Facts the repository already holds: code layout, git history, `CLAUDE.md` rules.
- Facts that matter only inside this one conversation.
- Bug fixes that a commit message already records.
- A fact that an existing memory already holds.

If nothing is left, say so in one line. Then stop. Do not pad the list.

## Step 5 — Show the list. Do not write yet.

Show a numbered list. For each item show:

- the type
- the proposed slug
- the fact in one line

Then ask the user to do one of these: approve all, choose numbers, or skip.

## Step 6 — Write the approved items

Write one file for each fact:

```markdown
---
name: <short-kebab-case-slug>
description: <one line, used later to judge relevance>
metadata:
  type: user | feedback | project | reference
---

<the fact>
```

For `feedback` and `project`, add a `**Why:**` line and a `**How to apply:**` line.

Link related memories with `[[other-slug]]`.

If a file already holds the same fact, edit that file. Do not add a second file.

## Step 7 — Update the index

Add one line to `MEMORY.md` for each new memory:

```
- [Title](file.md) — short hook
```

`MEMORY.md` is an index only. Never put the memory text in it.

## Step 8 — Report

List each file you wrote, by path. One line for each.

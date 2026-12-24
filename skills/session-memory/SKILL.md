---
name: session-memory
description: Review this session for facts worth saving to Claude's persistent memory, propose them, and write the approved ones. Use at the end of a session, right after pushing changes, or when the user asks "anything worth remembering?".
---

# Session memory review

Look back over this session. Find facts that will still be useful in a future
session. Propose them. Write only the ones the user approves.

## Step 1 — Find the memory folder

Use the memory path your system prompt gives. If there is none, it is
`~/.claude/projects/<repo root with every non-alphanumeric char as ->/memory`. In a
git worktree, use the main checkout's root: all worktrees share one folder. Create
the folder if it is missing.

Example: `/Users/you/Projects/my.app` gives
`/Users/you/.claude/projects/-Users-you-Projects-my-app/memory`.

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

## Step 4 — Keep only what earns its place

Test each fact (`memory-review` uses the same test when it prunes; change both
together):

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

Also leave these out:

- Facts the repository already holds: code layout, git history, `CLAUDE.md` rules.
- Facts that matter only inside this one conversation.
- Bug fixes that a commit message already records.
- A fact that an existing memory already holds. If the session adds to that memory
  or corrects it, propose an update to it.

"Nothing to save" is a normal, good result. Say so in one line. Then stop. Do not
pad the list.

## Step 5 — Show the list. Do not write yet.

Show a numbered list. For each item show:

- the type
- the slug, and whether it is **new** or an **update** to an existing memory
- the fact in one line
- the mistake it prevents, in one line

Then ask the user to do one of these: approve all, choose numbers, or skip.

## Step 6 — Write the approved items

If an existing memory covers the same lesson, edit that file. Do not add a second
file. Otherwise write one file for each fact:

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

Keep the body short: the rule, the why, how to apply it, and the one fact that stops
a repeat mistake. Leave out commit lists, dated logs and test counts. If a doc holds
the detail, point to the doc.

Link related memories with `[[other-slug]]`.

## Step 7 — Update the index

Add one line to `MEMORY.md` for each new memory. For an updated one, correct its
line if the rule changed:

```
- [Title](file.md) — short hook
```

Keep the line under 150 characters. The hook states the rule itself, not the topic.

`MEMORY.md` is an index only. Never put the memory text in it.

## Step 8 — Report

List each file you wrote, by path. One line for each.

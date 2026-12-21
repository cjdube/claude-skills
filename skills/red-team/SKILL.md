---
name: red-team
description: Attack-minded review of an app the user owns - logins and permissions, the access rules on every database table, secrets left in the code or git history, and every public entry point with no limit on how often it can be called, including what a flood of calls would cost (denial of wallet). Ranks what it finds from worst to least bad and changes nothing. Use when the user says "red team this", "attack my app", "is this safe to launch", "denial of wallet", "could someone run up my bill", "check my rate limits", or runs /red-team. Not for whole-repo health including structure, speed and docs (use repository-review), and not for outdated packages (use dependency-audit).
---

# Red team

Assume whoever built this app made mistakes, and go find them. Think like a
stranger with the public URL, then like a signed-in user with the lowest role.

**Change nothing.** No code, settings, database rows or tickets. Read the code
and the config; do not attack the running app. Never send load, guess
passwords, or try an exploit against a live system. If a claim can only be
settled on a live system or a dashboard, list it under "Could not check".
Offer the live check; do not run it unasked.

If the user names only one part ("just the denial of wallet part"), do only
that step, plus steps 1 and 6.

## 1. Learn the app and what is already known

- Read the instruction files (`CLAUDE.md`, `AGENTS.md`), the newest reports in
  `docs/reviews/`, and the project's auto-memory:
  `~/.claude/projects/<current directory with every / changed to ->/memory/MEMORY.md`
  and any security or review file it links to.
- Note what was already fixed, and what the user accepted on purpose. Do not
  report an accepted risk again. If a fix that was recorded as done is missing
  from the code now, that is a finding.
- Write down who can reach the app (public internet, private network, local
  only), the roles, and what is worth stealing or breaking. Judge every
  finding against this: a missing limit on a local-only tool is not a hole.

## 2. List every way in

Find them from the code, not from the docs. Include pages, API routes, server
actions, edge and serverless functions, webhooks, scheduled jobs with a URL,
file uploads, storage buckets, sign-in and reset flows, and any backend a
browser can reach directly with a public key (Supabase, Firebase). That last
kind skips the app's own code, so its limits and checks do not apply there.

For each one record: who can call it, and where the code checks that.

## 3. Logins and permissions

- Is the check on the server, for every way in, or only hidden in the screen?
- Can a user reach another user's or another organization's data by changing an ID?
- Can a low role write a field that raises its own role or links it to someone else's account?
- Do sessions, invite links, reset links and codes expire, and can they be reused or guessed?
- Do webhooks and scheduled-job URLs prove who is calling?

## 4. Every database table

Go table by table; do not sample. Work out the final state after all
migrations, because a later one can undo an earlier one. For each table: are
row rules on, who can read, add, change and delete, and which columns? Also
check views, functions that run with the owner's rights, and storage buckets.

If the app has no database with access rules, say so and check file
permissions and data files instead.

## 5. Secrets

Search tracked files, client-side bundles and variables exposed to the
browser, logs, and git history (`git log -p -G '<pattern>'`; use `gitleaks` if
it is already installed, but do not install it). Search for one kind of key at
a time: one long pattern can fail, and a search that failed is not a pass. A key
that is meant to be public is not a finding.

**Never print a secret's value.** Give the file and line, the kind of key, and
at most its last 4 characters. A secret in git history counts as leaked:
the fix is to replace the key, not only to delete the line.

## 6. Denial of wallet

Imagine someone calls every way in from step 2, 1,000 times a minute, all night.
Fill in one row for each. Group rows only when they share the same limit and
the same cost.

| Way in | Who can call it | Limit today | What it spends | Cheapest fix |
|---|---|---|---|---|

- **Limit today**: name the code or the setting. "None found" is an answer.
  Say what the limit counts by (address, account, everyone together), and
  whether it survives many servers and restarts; a counter in memory does not
  on serverless hosting. A limit that runs after the costly step is no limit.
- **Ways around a limit**: a cap in the app's code does not hold if the same
  table can be written directly. A cap on how many are open does not hold if the
  caller can close one and start again. A cap that counts finished work does not
  hold against many calls at the same moment.
- **What it spends**: hosting, database, email, text messages, AI calls,
  storage, bandwidth. Give a money figure only with a price you looked up or
  the user gave, and show the sum. Otherwise name the cost and say "not priced".
- A provider that stops at its cap turns a bill into an outage. Say which one
  the user would get, and what else shares that cap: if sign-in codes and
  notices use one email quota, a flood of notices locks everyone out.
- **Cheapest fix**: prefer a spending cap or a setting the user already pays
  for over new code, and new code over a new service.

## 7. Try to prove yourself wrong

For each finding, trace the real path from the way in to the damage, and look
for a check you missed (middleware, database rule, platform setting). Drop it
if you cannot name who does what to cause the harm. Move it to "Could not
check" if it depends on something you cannot see.

## 8. Report and stop

Reply in the chat. Save a file only if the user asks.

1. One line: the worst thing you found, or that you found nothing serious.
2. Findings, ranked from worst to least bad. Rank by damage times how easy it
   is. For each: a short title, who can do it and how, what they get, the
   `file:line` proof, the smallest fix, and how to test the fix.
3. The denial of wallet table.
4. What you checked and found safe, one line per step. Include how many tables
   and how many ways in you checked, out of how many.
5. Could not check: each item, and where the user can look.

Do not pad the list. Few findings is a good result, not a failed review.

Then ask which ones to fix. Fix nothing until the user picks.

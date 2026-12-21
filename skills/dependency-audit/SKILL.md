---
name: dependency-audit
description: Check everything a project depends on, list what is outdated or has a known security fix, and wait. After the user approves, update the riskiest first, one at a time, and prove the app still works after each one. Use when the user says "run my weekly audit", "check my dependencies", "what's outdated", "any security updates", "update my packages", or runs /dependency-audit. A scheduled run makes the list only. Not for security holes in the app's own code (use red-team), and not for checking apps after a Homebrew upgrade (use after-brew-upgrade).
---

# Dependency audit

Two parts: make the list, then update. **Never go from the first to the second
without the user's OK.** In a scheduled run nobody is there to say yes, so make
the list and stop, whatever the scheduled prompt says.

## Part 1: The list (changes nothing)

1. **Find every place that pins something.** Package manifests and lockfiles
   in every folder of the repo, runtime versions (`.nvmrc`, `.python-version`,
   `engines`, `requires-python`), Dockerfile base images, CI actions, git
   submodules, and scripts loaded from a CDN. Skip installed copies such as
   `node_modules` and `.venv`.
2. **Read the project's rules.** Check the instruction files and the comments
   next to each pin. A version held back on purpose stays held back; list it
   with its reason.
3. **Ask the tools.** Use the project's own package manager, in its read-only
   mode. Never run `npm audit fix` or any command that writes.

   | Project | Outdated | Known security fixes |
   |---|---|---|
   | npm | `npm outdated` | `npm audit`, then `npm audit --omit=dev` for what ships |
   | pnpm / yarn | `pnpm outdated` / `yarn outdated` | `pnpm audit` / `yarn audit` (`yarn npm audit` on version 2+) |
   | Python (uv) | `uv pip list --outdated` | `uvx pip-audit` on an exported requirements file |
   | Python (pip) | `pip list --outdated` in the project's venv | `pip-audit` |
   | Swift | compare `Package.resolved` with each repo's release tags | GitHub security advisories |
   | Other | the ecosystem's own command | <https://osv.dev> |

   `npm outdated` and `npm audit` exit with 1 when they find something. That is
   a result, not a failure. Write any exported file to a temp folder. If a tool
   is missing or a check fails, say so. A check that did not run is not a pass.
4. **Judge the risk here, not in general.** For each security fix, find out
   whether the app ships the package or only uses it to build and test, and
   whether the app uses the weak part. Read the advisory. Say when you are not
   sure. For a big version jump, read the release notes for what breaks.
5. **Show the list**, riskiest first:

   | # | Package | Now → target | Why | Risk if left | Risk of the update |
   |---|---|---|---|---|---|

   - Order: security fixes the app is exposed to, then other security fixes,
     then versions that no longer get support, then the rest.
   - The target is the smallest version that has the fix, unless the user wants
     the newest. If only a major version has the fix, say so.
   - If the weak package came in through another one, name the direct
     dependency to update.
   - Put plain minor and patch updates in one summary row; they do not need a
     line each.
   - End with what you held back and why, and what you could not check.

Then ask which ones to update, and stop.

## Part 2: The updates (only what the user approved)

1. **Start clean.** If the working tree has uncommitted changes, stop and ask.
   Follow the repo's rules on branches.
2. **Know what "works" means first.** Run the project's tests, type check, lint
   and build before you change anything. If something already fails, tell the
   user before you go on; you cannot tell old breakage from new otherwise. If
   the project has no tests, say so, and agree on a check such as opening the
   app and using its main screen.
3. **One at a time, in list order.** Packages that must move together (a
   framework and its plugins) count as one. For each:
   - Update only that package, with the package manager, so the lockfile moves
     too. Check the lockfile diff for changes you did not expect.
   - Make only the code changes the new version needs.
   - Run every check from step 2, then start the app and use a part that
     depends on the package. Passing tests alone do not prove the app starts.
   - Works: commit it alone, `Update <package> <old> to <new>`, with the
     advisory ID if there is one.
   - Fails, and one focused try does not fix it: restore the manifest, the
     lockfile and your code changes, reinstall from the lockfile, confirm the
     checks pass again, write down why, and go to the next one.
4. **Check the end result.** Run the security check again and compare.

Never push or deploy unless the user asked for it. Never use a force flag
(`--force`, `--legacy-peer-deps`) to get past a version conflict; report the
conflict.

Finish with a short report: updated (with commit and the check that passed),
tried and undone (with the reason), left alone, and security fixes still open.

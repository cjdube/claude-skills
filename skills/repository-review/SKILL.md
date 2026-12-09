---
name: repository-review
description: Audit an entire repository across security, structure, performance, and documentation accuracy, then save an evidence-backed improvement plan to docs/reviews/. By default it changes no reviewed code. In fix mode ("implement fixes", "fix mode", "/repository-review fix") it then makes the safe fixes itself, one commit each, and files the report with what was found and what was done as a ClickUp ticket. Use for whole-codebase reviews and repository health audits; use a diff or PR review workflow for change-specific reviews.
---

# Repository Review

Two modes:

- **Report mode (default).** Produce a review plan for manual consideration. The review does not change the code: leave code, documentation, configuration, repository state, and external systems unchanged. The one file you write is the review report itself (step 7).
- **Fix mode.** Used when the user or the scheduled prompt says "implement fixes", "fix mode", "fix", or "trust the review". Do steps 1–7 exactly as in report mode, then do step 8. Asking for fix mode is the approval: do not stop to confirm between steps, even in a scheduled run.

## Workflow

1. **Establish authority and scope.** Read the repository's instruction files and treat its documented architecture, security model, conventions, and acceptance criteria as review standards. Inspect the current checkout, tracked changes, and untracked files. Record the commit and any history range used. Follow a user-specified scope; otherwise review the whole current repository.

2. **Build a coverage map.** Identify the languages, entrypoints, module boundaries, user-facing routes, privileged operations, data stores, background work, external integrations, configuration surfaces, tests, dependency manifests, and prose documentation. Use repository-provided indexes and analysis tools when available. The map is complete when every material subsystem has been assigned to at least one review dimension.

3. **Apply the rubric.** Read [references/review-rubric.md](references/review-rubric.md) and examine every dimension. Trace concrete paths before reporting issues. Treat repository rules and the user's threat model as authoritative over generic preferences.

4. **Verify safely.** Use read-only inspection. Run existing tests or static checks only when repository guidance and test isolation make them safe; otherwise record them as unrun. Keep network calls, live integrations, production data, credentials, and external side effects out of scope unless the user explicitly authorizes them.

5. **Separate evidence from uncertainty.** Report a finding only when supported by a concrete code path, inconsistency, unsafe invariant, growth pattern, or other repository evidence. Put claims requiring runtime measurement or external validation in a separate investigation section. Omit generic best-practice advice and speculative refactors.

6. **Write the plan.** Consolidate findings that share a root cause, prioritize them by risk, and include enough evidence and verification detail for another engineer to implement each fix. Finish only when all four dimensions appear in the coverage summary, including an explicit statement when a dimension has no findings.

7. **Save the report.** Write the full plan to `docs/reviews/<YYYY-MM-DD>-repository-review.md`, relative to the repository root, using the date of the review. Create `docs/reviews/` if it does not exist. **Use the Write tool for the file itself — never a shell heredoc (`cat > file <<'EOF'`).** The report is tens of KB of prose, and possessive apostrophes, markdown table pipes and quoted shell examples inside it are read as shell syntax: the 2026-09-16 run was refused outright by the command guard, which could not segment the body and fell back to a catch-all pattern with no rule name to allowlist. The Write tool takes the text verbatim and is not inspected as a command. Save every finding and every section of the output contract — the file is the complete report, not a summary of it. Do this on the first run of a review, before you reply, and write the file even when there are no findings. If a file for that date already exists, overwrite it only after reading it; otherwise append a run to it. In the reply, give the file path and a short summary; do not repeat the whole report.

8. **Fix mode only: implement, record, ticket.**
   - **Where to commit.** Follow the repository's own instructions (CLAUDE.md, AGENTS.md, memory) on branches. If they say nothing, create the branch `repo-review/<YYYY-MM-DD>` from the current branch. Start only from a clean working tree; if it has uncommitted changes, skip fixing, say why in the report, and still do the ticket. Never push, merge, or open a pull request unless the repository's instructions say to.
   - **What to fix.** Work in the report's recommended order. Fix a finding only when all of these hold: confidence is high, the fix is contained in this repository, and it is the concrete fix the report proposed. Skip, and mark "left for a human" with the reason, anything that: needs runtime measurement (the investigation section), touches live systems, credentials, secret rotation, production data, or data migrations; deletes user data; changes a public API or file format other code depends on; or is a large redesign rather than a contained fix.
   - **How to fix.** One finding per commit, message `Fix <priority>: <finding title> (repository review <date>)`. After each fix, run its verification method and the safe test or check commands from step 4. If they fail and one more focused attempt does not fix it, revert that finding's changes (`git restore` / `git reset` on your own uncommitted work only), mark it "attempted, reverted" with the failure, and move on.
   - **Record it.** Add a `## Fixes applied` section to the report file: for each finding, one of fixed (with commit hash and the check that passed), left for a human (with reason), or attempted and reverted (with the failure). Commit the report on the same branch.
   - **Ticket it.** Use the `clickup-ticket` skill in plan mode with the report file, so one Task holds what was found and what was done. Title: `Repository review <date>: <N> fixed, <M> left`. Put the branch name and the "left for a human" items in the description. If ClickUp tools are missing, say so in the reply and stop there; the fixes stay committed.
   - **Reply** with the branch, the counts, the ticket link, and the items left for a human.

## Output contract

For each confirmed finding include:

- Title, priority, and applicable dimension or dimensions.
- Specific file and line or narrow line range.
- Observed behavior and supporting evidence.
- Project-specific impact or failure mode.
- Concrete proposed fix.
- Verification method.
- Confidence and any material assumption.

After the findings, include:

- Items requiring measurement or further investigation.
- Coverage summary by subsystem and dimension.
- Review limitations and checks not run.
- Recommended implementation order based on risk and dependencies.

Use priorities consistently: P0 for immediate compromise, data loss, or severe breakage; P1 for high-impact defects; P2 for meaningful correctness, maintenance, performance, or documentation issues; and P3 for low-risk improvements.

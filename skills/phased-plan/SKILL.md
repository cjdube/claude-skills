---
name: phased-plan
description: Plan a task in phases and assign each step to the cheapest model that can do it well (opus / sonnet / haiku), with acceptance criteria for every delegated step and a final review. Use in plan mode, or when the user asks for a phased plan, a model-tiered plan, or says /phased-plan.
---

# Phased plan

Plan this task in phases. Use the cheapest model that can do each step well.
Identify which steps need frontier-level judgment and which can be
delegated to cheaper subagents. Write clear acceptance criteria for
every delegated step, then review the combined result for correctness,
security, and missed requirements.

## Pick a model for each step

| Tier | Model (`Agent` tool `model:`) | Use for |
|------|------|------|
| Frontier | main session (opus) | Architecture, ambiguous requirements, security-sensitive code, tricky debugging, cross-cutting refactors, the final review |
| Mid | `sonnet` | Well-specified implementation, tests from a clear spec, moderate refactors inside one module |
| Cheap | `haiku` | Search and locate, file inventories, mechanical edits, renames, boilerplate, summarising logs or docs |

Rules:
- Default down. Move a step up a tier only when you can say why the cheaper tier would fail.
- Always write `model:` explicitly. This machine sets `CLAUDE_CODE_SUBAGENT_MODEL=sonnet`, so an unset model silently becomes sonnet.
- Keep a step in the main session when handing it off costs more context than doing it.
- Steps with no shared files may run in parallel. Say so.

## Plan format

```
## Phase N — <name>

### Step N.M — <what>
- Model: opus (main) | sonnet | haiku — <one-line reason>
- Agent type: main | Explore | general-purpose | Plan
- Input: <files, context the subagent needs; subagents start cold>
- Output: <exact deliverable>
- Acceptance criteria:
  - [ ] <verifiable check: command, test, grep, file exists>
- Depends on: <step ids> | none (parallel ok)
```

Every delegated step needs acceptance criteria a checker can verify
without judgment calls: a test passes, a command exits 0, a grep finds
or does not find a string.

## Final phase — Review (always opus, main session)

- [ ] Every delegated step met its acceptance criteria (check, do not trust the report)
- [ ] Correctness: the combined change does what the user asked
- [ ] Security: input handling, secrets, auth, injection, file permissions
- [ ] Missed requirements: re-read the original request line by line
- [ ] Tests and build pass

## Cost note

End the plan with one line: how many steps go to each tier.

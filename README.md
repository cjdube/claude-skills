# claude-skills

Skills I use with [Claude Code](https://claude.com/claude-code). Each folder in
`skills/` is one skill: a `SKILL.md` file, plus any scripts or references it needs.

| Skill | What it does |
|---|---|
| [no-ai-slop](skills/no-ai-slop) | Edits drafts so they read sharper and more human, in the writer's own voice. Can also just flag AI-sounding patterns. |
| [phased-plan](skills/phased-plan) | Plans a task in phases and gives each step to the cheapest model that can do it well (Opus, Sonnet or Haiku), with acceptance criteria and a final review. |
| [repository-review](skills/repository-review) | Audits a whole repo for security, structure, performance and doc accuracy, then saves an evidence-backed plan to `docs/reviews/`. Changes no code. |
| [memory-review](skills/memory-review) | Prunes a project's Claude Code auto-memory: measures which memories get used, proposes keep/trim/merge/drop, and applies what you approve. |
| [session-memory](skills/session-memory) | At the end of a session, proposes facts worth saving to Claude's memory and writes the ones you approve. |
| [product-site-review](skills/product-site-review) | Compares what a product has shipped with what its website says, and writes the new site copy. |
| [clickup-read](skills/clickup-read) | Reads a ClickUp Task with its comments, or lists Tasks in a Space or List. |
| [clickup-ticket](skills/clickup-ticket) | Files ClickUp Tasks from a quick list of issues, files a session's plan as a Task with the plan attached, or updates the matching Task when work ships. |

## Install

Copy the skill folders you want into `~/.claude/skills/` (all projects) or
`.claude/skills/` in one project:

```bash
git clone https://github.com/cjdube/claude-skills.git
cp -R claude-skills/skills/no-ai-slop ~/.claude/skills/
```

Claude Code picks up new skills on its next start. Run one by name, for
example `/no-ai-slop`, or just ask for what it does.

## ClickUp skills

The two ClickUp skills use ClickUp's official MCP server. Add it once:

```bash
claude mcp add --transport http clickup https://mcp.clickup.com/mcp
```

Then run `/mcp` in Claude Code and sign in to ClickUp. To skip the "which
List?" question, add a line to your project's `CLAUDE.md`:

```
ClickUp list: Backlog (Space: MyApp)
```

## License

[MIT](LICENSE)

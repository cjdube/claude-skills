# claude-skills

Skills I use with [Claude Code](https://claude.com/claude-code). Each folder in
`skills/` is one skill: a `SKILL.md` file, plus any scripts or references it needs.

| Skill | What it does |
|---|---|
| [no-ai-slop](skills/no-ai-slop) | Edits drafts so they read sharper and more human, in the writer's own voice. Can also just flag AI-sounding patterns. |
| [phased-plan](skills/phased-plan) | Plans a task in phases and gives each step to the cheapest model that can do it well (Opus, Sonnet or Haiku), with acceptance criteria and a final review. |
| [repository-review](skills/repository-review) | Audits a whole repo for security, structure, performance and doc accuracy, then saves an evidence-backed plan to `docs/reviews/`. Changes no code, unless you ask for fix mode: then it commits the safe fixes and files a ClickUp ticket of what it found and did. |
| [red-team](skills/red-team) | Looks at your app the way an attacker would: logins, database table rules, leaked keys, and what a flood of calls would cost you. Ranks what it finds and changes nothing. |
| [dependency-audit](skills/dependency-audit) | Lists what your project depends on that is outdated or has a security fix. After you approve, updates the riskiest first, one at a time, and tests after each. |
| [memory-review](skills/memory-review) | Prunes a project's Claude Code auto-memory: measures which memories get used, proposes keep/trim/merge/drop, and applies what you approve. |
| [session-cleanup](skills/session-cleanup) | Clears finished sessions from the Claude desktop app's side panel: marks which ones still wait on you and what each left open, lets you check the plan on a page, then archives what you approve. |
| [session-memory](skills/session-memory) | At the end of a session, proposes facts worth saving to Claude's memory and writes the ones you approve. |
| [product-site-review](skills/product-site-review) | Compares what a product has shipped with what its website says, and writes the new site copy. |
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

## ClickUp skill

The ClickUp skill uses a small script, `clickup.mjs`, that calls ClickUp's REST
API. It needs Node 20 or later and a token: in ClickUp, go to Settings > Apps >
API Token, then set it as `CLICKUP_API_TOKEN`. The script has no delete command.

ClickUp's official MCP server covers what the script does not. Without the
Everything AI add-on, it has a daily call limit on most plans. Add it once:

```bash
claude mcp add --transport http clickup https://mcp.clickup.com/mcp
```

Then run `/mcp` in Claude Code and sign in to ClickUp. To skip the "which
List?" question, add a line to your project's `CLAUDE.md`:

```
ClickUp list: Backlog (Space: MyApp)
```

### ClickUp-first hook (optional)

[hooks/clickup-first.sh](hooks/clickup-first.sh) puts ClickUp first in the
projects you map. It calls nothing itself; it only adds instructions to the
session:

- **At session start**, it names the project's ClickUp List and tells Claude
  to search ClickUp for a Task before it starts a feature or fix.
- **After a `git push`**, it tells Claude to run clickup-ticket in sync mode:
  comment on the Task, or file one if there is none.

To set it up:

1. Copy it and make it executable:

   ```bash
   mkdir -p ~/.claude/hooks && cp claude-skills/hooks/clickup-first.sh ~/.claude/hooks/ && chmod +x ~/.claude/hooks/clickup-first.sh
   ```

2. Edit the `case` block to map your project folders to your Lists. A folder
   that is not in the block gets nothing. Worktrees use the main checkout's
   folder name.
3. Add it to `~/.claude/settings.json` under `hooks`, on two events:

   ```json
   "SessionStart": [
     { "hooks": [{ "type": "command", "command": "~/.claude/hooks/clickup-first.sh" }] }
   ],
   "PostToolUse": [
     { "matcher": "Bash", "hooks": [{ "type": "command", "command": "~/.claude/hooks/clickup-first.sh" }] }
   ]
   ```

   If those events already have entries, add these next to them.
4. Start a new session in a mapped project.

The hook needs `jq` at `/usr/bin/jq`, which macOS 15 and later include.

## Credits

`red-team` and `dependency-audit` grew out of prompts shared by Austin Marchese
(@austin.marchese). The wording here is my own, and Austin has not reviewed it.

## License

[MIT](LICENSE)

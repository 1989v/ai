# Claude Code adapter

Use the existing `hns:<skill>` Skill calls and `hns:<role>` Agent types. Resolve
`HNS_PLUGIN_ROOT` from `CLAUDE_PLUGIN_ROOT` when provided; otherwise use the
invoked SKILL.md location (see runtime.md). Claude's loaded CLAUDE.md, scoped
rules and permissions remain authoritative. Use AskUserQuestion for unresolved
decisions; Read/Grep/Glob/Edit/Write/Bash and Agent are examples of Claude tools,
not requirements to emulate in another runtime. Explicit user model selection
wins over defaults. Preserve independent reviewer and verdict roles. Agent
worktree isolation is optional and used only when scope requires it.

Install lifecycle hooks only into the chosen project's `.claude/settings.json`
or existing `.claude/settings.local.json`, preserving other hooks/settings.
The Claude prompt Stop gate remains supported. No plugin-global auto hooks.

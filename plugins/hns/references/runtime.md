# Runtime selection

Read this contract once per task; then read only the current runtime adapter.
Shared procedures use `HNS_PLUGIN_ROOT` for paths. Resolve it from this invoked
`skills/<name>/SKILL.md`: use `Path(SKILL.md).resolve().parents[2]` as the plugin root. Keep the actual
absolute path in command arguments; never rely on the current directory or a
literal unexpanded `${HNS_PLUGIN_ROOT}` in Codex. If a tool requires an env
variable, set `HNS_PLUGIN_ROOT` explicitly to that resolved path in that call.
Do not write shell profiles or user settings.

- Claude Code: [claude.md](../adapters/claude.md).
- Codex: [codex.md](../adapters/codex.md).
- Other runtimes: use available read/search/edit/run tools. If an independent
  reviewer cannot be started, stop the independent-review gate and report it.

User and project instructions, stop conditions, approvals, privacy and tool
permissions govern every adapter. An approval already granted for this scope
remains valid. New scope or irreversible external effects need approval.

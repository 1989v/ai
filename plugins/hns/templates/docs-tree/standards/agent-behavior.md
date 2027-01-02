# Agent Behavior Standards

Follow the active runtime project instructions: AGENTS.md in Codex, CLAUDE.md and
scoped rules in Claude. Read surrounding code before editing. Reuse the relevant
project standards and `docs/checks/common.md` plus changed module checks.

## Scope and risk

Queries inspect and explain with file/line evidence. Specified local changes use
relevant checks. New behavior, architecture, security, schema or data-integrity
changes require the applicable project approval and ADR gates. Existing explicit
scope approval persists; expansion requires a decision. For a spec, read its
key-decisions, spec, current tasks and open questions. Unresolved pre-impl stops.

## Implementation and evidence

Analyze once; hand over summary, ownership and API contracts. Tests follow ACs,
failures and regression risk without fixed counts. Implement the entire approved
scope, then one owner performs integrated mandatory and relevant checks. Record
command, output lines, exit, code/diff identity, environment and scope. Reuse valid
evidence; rerun only after relevant edits, integration changes or missing evidence.
Do not claim success without evidence or weaken tests to pass. Preserve others'
changes. No automatic tool use, UI permission, publication or telemetry is granted.

## Independent review and stop conditions

High-risk work needs a fresh reviewer with diff, spec and relevant standards and
checks. Findings go to a separate verdict judge; the author cannot dismiss them.
Maintained BLOCK stops immediately; only REVISE permits at most two targeted
rounds. Two consecutive attempts without demonstrated improvement stop the loop.
Stricter user/project quota and attempt limits take precedence; unknown quota must
not be estimated. Preserve files, blockers and next actions when stopping.

## Session recovery and docs

Recover only the current requested work. Reuse prior analysis/evidence, never
rerun tests just because of compaction. Progress and key decisions belong only to
an actual feature; unrelated questions do not need a spec. Record decisions,
blockers, verification evidence and next actions without copying prompts or private
usage records. Review relevant documentation changes and preserve canonical docs.

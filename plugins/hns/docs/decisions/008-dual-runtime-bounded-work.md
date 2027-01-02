# ADR-008: Shared procedures with bounded runtime adapters

Status: Accepted for v0.17.0

## Decision

Preserve all 25 skill names/options and the prior analyze-once, integrated
verification and UI-copy safeguards. Move common work rules into a short canonical
contract. Keep entry routing small: queries need no extra contract reads, specified
local work gets focused checks, and feature/high-risk work uses independent
risk-relevant review. Deep shaping remains opt-in. Maintained BLOCK stops; REVISE
alone allows at most two targeted rounds. Test coverage follows AC/regression
risk. Reuse valid execution evidence instead of repeating it at every wrapper.

Separate runtime instructions under adapters/. Claude retains its invocation and
prompt Stop behavior. Codex uses actual SKILL.md paths, AGENTS.md, available tools,
manual-only policies and six optional TOML roles generated from shared role bodies.
An explicit implementation model wins; default Codex implementation uses
gpt-6.1-sol. No reasoning-effort or parent-model changes are implied.

Hooks are project-scoped and opt-in. Codex installation merges only owned handlers,
preserves other settings/scripts and never edits trust or user-global configuration.
The existing Claude local env is a read-only compile/lint fallback. PreCompact
uses Codex's supported common-output shape. Stop is a conservative local success-
evidence check with recursion prevention; it never parses/transmits transcripts.

Mechanical FE regex/scoring lives in one local script. Package discovery uses
actual manifests, prunes generated/hidden/worktree/symlink trees and retains copy
gates. Scanner hits are candidates, not a visual-quality verdict. Context-dependent
legacy items move to an explicit manual rule list. Only viewport user-scalable=no
has a scoped automated fix. Docs validation reports gaps without writing defaults.

## Validation and limits

Synthetic temporary-repository regressions cover hook success/failure, mixed
handler and existing-file preservation, idempotency, unsafe collision rejection,
explicit model generation, Stop recursion, patch-path quoting and FE fixtures.
Static contracts check routing/high-risk/BLOCK/manual-only policies; they do not
prove model compliance. Plugin schema validation remains required. Fixture event
execution is not evidence of a live trusted Codex hook. Some tool paths bypass
hooks; a helper gate is not a complete enforcement boundary.

No usage records, project-specific examples, telemetry, external execution or
actual installation state are stored by this change. Existing changelog entries
remain historical evidence. Runtime installation and trust remain separate actions.

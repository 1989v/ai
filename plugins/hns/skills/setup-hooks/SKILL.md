---
name: setup-hooks
description: Use when the user requests project lifecycle hook installation.
disable-model-invocation: true
argument-hint: "[reminder|feedback|enforce] [--no-ci]"
---

# /hns:setup-hooks

Read [runtime](../../references/runtime.md) and the matching adapter. Retain
`[reminder|feedback|enforce] [--no-ci]`. Ask tier only when not specified.
Never install user-global hooks, overwrite settings, or grant trust automatically.

## Codex

Resolve the plugin root from this SKILL.md, then run:
```bash
python3 "${HNS_PLUGIN_ROOT}/scripts/install-codex.py" --project "$PWD" --tier feedback --agents
```
Use the requested tier. `--agents` is optional. An explicit implementation model
uses `--implementation-model MODEL`. This changes only `.codex/hooks.json`,
managed `.codex/hooks/hns/`, missing `.codex/hns-hooks.env` and optional role files.
Existing `.claude/hns-hooks.env` is the fallback for compile/lint commands.
Existing Claude settings, hooks (including project compile wrappers), Codex
config.toml, unrelated hook handlers and trust stay intact. No CI is installed.

Review exact definitions in Codex `/hooks`, trust them manually, then start a new
session as needed. Changed definitions need renewed review. Report installation,
local tests and observed live event activation as separate facts.

## Claude

Use `templates/hooks/settings.hooks.json` and shared `templates/hooks/scripts/*.sh`.
Choose existing `.claude/settings.local.json` when present, otherwise settings.json.
Copy only the named HNS scripts; preserve other files including compile wrappers.
Merge handlers by command identity, never delete a mixed group containing another
plugin's handler. Preserve existing env values; propose missing compile/lint
commands from the actual build files. Stop prompt handler applies only to enforce.
Pass the resolved source path as an argument to any Python heredoc (for example
`python3 - "$HNS_PLUGIN_ROOT" <<'PYCODE'` and `Path(sys.argv[1])`); do not place an
unexpanded shell variable inside a quoted heredoc. Do not replace whole settings.

## Verification before reporting

Run the plugin's bounded synthetic-fixture suite:
```bash
python3 -m unittest discover -s "${HNS_PLUGIN_ROOT}/tests" -v
```
It creates temporary repositories only: injected compile failure → deny, success
→ silence, scope warning, event adaptation, Stop recursion, existing file
preservation and duplicate prevention. Never create/delete a project's build/
for a test. The live project is not a failure-injection fixture.

## Optional doctor and CI

`--no-ci` disables optional CI. Otherwise install only if separately authorized:
project doctor pre-commit (preserving existing hooks) and docs-health workflow
from templates. Explain remote workflow execution and required secrets before
publishing. Never add telemetry or secrets. No CI secret is required for hooks.

## Removal

Report the exact managed paths and handler identities for approval. Remove only
HNS handlers and managed files. Preserve unrelated settings, scripts, role files
and existing compile wrappers; do not use broad rm -rf examples.

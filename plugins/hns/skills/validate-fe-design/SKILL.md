---
name: validate-fe-design
description: Use when checking frontend changes against project design and copy rules.
when_to_use: FE 디자인 검증, AI slop, 디자인 컨벤션 확인, design lint
argument-hint: "[--target name] [--auto-only] [--fix]"
---

# /hns:validate-fe-design

Runtime: [shared contract](../../references/runtime.md). Input: project root and
optional `--target name`, `--auto-only`, `--fix` (all existing options retained).
Read project DESIGN.md tokens, design/copy conventions and required gates first.

## Local candidate scan
```bash
python3 "${HNS_PLUGIN_ROOT}/scripts/fe-design.py" . --auto-only
```
Pass --target for an exact package name/path and --fix only when requested. The
script discovers actual package.json frontend dependencies/source trees, including
packages named `*-fe`; excludes dependencies/build/cache output; prints JSON file/
line candidates and deterministic candidate_score. Regex and deductions live in
that script, not in an LLM checklist. Exit 1 means no matching frontend package.
A candidate score does not measure visual quality or establish a project rule.
Intentional exceptions need `fe-design-exempt: RULE — reason` in that file.

`--fix` currently removes only user-scalable=no. Other candidates need contextual
review; do not rewrite layouts, typography or motion just to raise a score.
Rescan affected files after a fix and report what changed.

## Project gates and manual review
- H-1: run the discovered project copy gate (scripts/lint-ui-copy.* or a declared
  package copy-lint script) using the project's documented command. Reuse valid
  evidence. Gate failures are FAIL; never omit it under --auto-only.
- H-2: if no copy gate exists, report whether copy conventions exist; absent is INFO.
- Unless --auto-only: confirm design-rule candidates against project conventions,
  interaction states, contrast, keyboard/focus, reduced motion and responsive
  behavior using code evidence. UI/computer use still requires its own approval.
- H-3: compare button/empty/error copy to its handler/branch. Report actual action,
  visible wording, file:line and any mismatch. Preserve the v0.16.3 copy safeguards:
  project copy rules first, actual behavior checked, no internal implementation
  terms or literal translations exposed to users.

Output: packages/files scanned, candidates and confirmed findings separately,
project/copy gate command and result, fixes, exemptions and unverified manual
checks. A pattern hit alone cannot establish accessibility or design quality.

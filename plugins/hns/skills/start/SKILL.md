---
name: start
description: Use when beginning a work request in an hns project.
when_to_use: 새 기능, 기능 추가, 피처 개발, feature 만들어, 서비스 구현, new feature, add feature, 코드 분석, 이거 어떻게 동작해, 구조 알려줘, explain this
argument-hint: "[request] [--feat] [--quick|--deep] [--no-interview] [--skip-to implement] [--no-validate] [--wrapup]"
---

# /hns:start

Classify from the request and already loaded project instructions. A query needs
no additional HNS references. For a change, read only the [runtime adapter](../../references/runtime.md) and
[work contract](../../references/work-contract.md) needed for its scope; apply agent-behavior when risk requires it.
Load project docs/glossary/KB only for a decision they can resolve; reuse results.

- **Query**: inspect relevant code, answer with file/line evidence. Do not create
  a spec or ask for an implementation approval for an explanation.
- **Small change**: use this path when the behavior is specified, scope is local,
  and no business-rule, architecture, schema, security or external-contract
  decision changes. State scope and checks, make the approved change and verify
  relevant evidence. Preserve project-required independent review and approvals.
- **Feature / high risk**: use [feature-pipeline](../../references/feature-pipeline.md).
- **Unclear**: inspect code first; ask only the unresolved decision that changes
  scope/behavior. Already approved work proceeds within that scope.

Options (existing names preserved): `--feat` forces feature; `--quick` uses only
blocking questions; `--deep` opts into detailed shaping; `--no-interview` reuses
explicit requirements but never waives unresolved pre-impl; `--skip-to implement`
requires approved spec/tasks; `--no-validate` skips optional extra validation;
`--wrapup` requests retrospective after verification.

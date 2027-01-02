---
name: create-tasks
description: Use to break an approved hns spec.md into dependency-ordered task groups with focused tests and executable verification steps.
user-invocable: false
---

# create-tasks

Runtime: [shared contract](../../references/runtime.md); resolve paths before commands.

입력: `spec.md` (+ `planning/requirements.md`, `planning/test-quality.md`). 출력: `tasks.md`.

## 규칙
- 그룹은 레이어/스킬 단위(DB · API · Frontend · Test review). 기초 → 의존 순.
- 그룹마다 `dependencies` · `phase` · `required_skills` 메타데이터, 시작은 AC·회귀 테스트 설계, 끝은 **실행 가능한 검증 명령**.
- 테스트는 AC·실패·회귀 위험에서 도출한다. 개수 제한은 없다. 검증 명령을 계획하되 실행은 공용 계약에 따라 최종 통합 단계에서 한 담당자가 맡는다.
- 프로젝트 표준(`docs/standards/` `docs/conventions/` `.claude/rules/`)을 인용한다.
- 600줄을 넘기면 스펙이 너무 크다 — 스펙 분할을 제안한다.

## tasks.md 형식
```markdown
# Task Breakdown: {Feature}
## Overview
Total Task Groups: {N}

### Task Group 1: {name}
**Dependencies:** None | Task Group X
**Phase:** {phase-id}
**Required Skills:** {list}
- [ ] 1.0 Complete {group}
  - [ ] 1.1 Write AC and regression tests for {behavior}
  - [ ] 1.2 {implementation sub-task}
  - [ ] 1.N Verify: `{concrete command}`
**Acceptance Criteria:**
- {measurable}

## Execution Order
1. {dependency-ordered list}
```
체크박스는 검증 통과 후에만 표시한다.

## 완료
`Tasks created: {folder}/tasks.md ({N} groups) → Next: hns:implement-tasks`

---
name: implement-tasks
description: Use when executing approved tasks from an hns spec.
user-invocable: false
---

# implement-tasks

Runtime: [shared contract](../../references/runtime.md); resolve paths before commands.

## 0. 게이트
1. `context/open-questions.yml` 에 `pre-impl` + `open` 이 있으면 **BLOCK** — 목록을 보여주고 해소를 요청한다.
2. `spec.md` 를 정본으로, `tasks.md` `context/key-decisions.md` 를 읽는다.
3. `hns:spec-evolution` 규칙이 구현 내내 활성이다.

## 1. 공용 계약
[work-contract.md](../../references/work-contract.md)를 따른다. 기존 1회 분석 요약,
소유권·API 계약을 인계하고 전체 통합 후 한 담당자가 검증한다. 실제 quota/상위
중단 기준을 보존한다. 이미 승인된 전체 범위를 그룹마다 재승인받지 않는다.

## 1.1 세션 시작 루틴
- **첫 세션**: `context/progress.md` 를 만든다(현재 그룹 · 완료 · 다음 단계 · 블로커).
- **이어가는 세션**(progress.md 있음): progress와 기존 분석 요약 → 필요한 변경 이력만 확인 → 기록된 다음 단계부터. 이전 분석/테스트를 반복하지 않는다. 완료된 그룹은 다시 구현하지 않는다.
- 한 그룹씩 구현하되 전체 요청 범위가 끝날 때까지 계속한다. 중지 시 구현·미검증·미완료 상태를 구분해 기록한다.

## 2. 실행 방식
| 방식 | 언제 | 어떻게 |
|---|---|---|
| **Task-Group** (기본) | 작은~중간 기능 | 그룹마다 `hns:implementer` 에 위임(스펙 경로·그룹·이전 그룹 요약·그 그룹이 건드리는 모듈의 `docs/checks/` 경로·사람이 읽는 문구를 쓰면 프로젝트 문구 규약 경로). 순차. |
| **Parallel** | 의존성 없는 그룹이 2개 이상 | 같은 위임을 런타임의 서브에이전트 도구로 동시에, 충돌 위험이 있으면 런타임이 지원하는 워크트리 격리. 의존 순서로 머지, 충돌은 사용자에게. 통합 테스트 후 다음 단계. |
| **Step** | 그룹 6개 이상, step 간 간섭 최소화 | `references/step-execution-protocol.md`: tasks.md → `steps/step{N}.md`(자기완결) + `steps/index.json` 상태머신 → step 마다 새 서브에이전트 → 공용 중단 기준 → step 별 커밋. 사용자가 Workflow 도구를 요청했으면 그것을 드라이버로 쓴다. |

## 3. 그룹 완료 절차
1. implementer는 변경 파일·API·남은 사항을 보고한다. 그룹별 검증을 실행하거나 루트에서 중복 실행하지 않는다.
2. 구현 체크와 검증 체크를 구분한다. 검증 체크는 최종 통합 검증 후에만 표시한다.
3. 커밋: `feat({feature}): complete task group {N} — {name}`.
4. `context/progress.md` 갱신(완료·다음 단계). 결정은 `key-decisions.md`.
5. implementer 가 올린 open questions 를 `open-questions.yml` 에 분류해 넣는다.

## 4. 최종 검증
모든 그룹을 통합한 후 검증 담당을 한 명 지정해 필요한 테스트·실행·시각 검증을 한 번의 단계로 수행하고 `verifications/final-verification.md`에 실제 결과를 남긴다. 루트가 같은 명령을 재실행하지 않는다. FAIL이면 해당 부분을 수정하고 관련 검증만 재실행한다.

## 5. 구현 후 검증 (기본 ON, `--no-validate`)
최종 통합 검증 단계에 `hns:validate --code` / `hns:drift-check` / `hns:validate --docs`의 해당 범위를 함께 처리한다. 같은 빌드·테스트를 다시 돌리지 않는다. 코드·drift·docs 결과와 재사용한 근거를 한 보고서로 남긴다.
`--wrapup` 이 있으면 `hns:wrapup`.

## Iron Laws
1. 검증 증거 없이 완료 없음.
2. pre-impl 미해결 상태로 구현 없음.
3. 공용 계약과 상위 중단 기준을 넘겨 반복하지 않는다.

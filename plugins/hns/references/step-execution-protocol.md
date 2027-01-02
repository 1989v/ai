# Step Execution Protocol

구현 실행의 Step 모드를 정의한다(기본 Task-Group 모드는 `skills/implement-tasks/SKILL.md`). 대화형 세션 안에서 동작하며 별도 스크립트가 필요 없다. 사용자가 Workflow 도구(멀티 에이전트 오케스트레이션)를 요청한 경우 그 스크립트가 이 상태머신의 드라이버가 될 수 있다.

> 출처: jha0313/harness_framework `execute.py`의 step 분할·자가교정·상태머신 패턴을 흡수하되, 세션 외부 python 드라이버 대신 **세션 내 subagent 루프**로 실현. 벤치마크: `docs/benchmarks/2026-06-04-jha0313-harness-framework.md`.

## 두 가지 모드

| | **Task-Group 모드** (기존/기본) | **Step 모드** (분할) |
|---|---|---|
| 실행 단위 | task group (tasks.md 그대로) | self-contained step 파일 |
| 컨텍스트 | implementer subagent 가 부모 세션 맥락 위에서 작업 | step마다 새 subagent = **독립 컨텍스트**, 가드레일+이전요약만 주입 |
| 적합 | 작은~중간 기능, 같이 보며 진행 | step 많은 큰 작업, step간 간섭 최소화하고 싶을 때 |
| 상태 추적 | `status.md` (서술) | `steps/index.json` (상태 머신) + `status.md` |

둘 다 무인 실행이 아니다 — 권한 프롬프트·확인은 평소처럼 사람이 응답한다. Step 모드의 이점은 "무인"이 아니라 **step별 컨텍스트 격리 + 결정론적 resume**이다.

## Step 모드 실행 절차 (세션 내)

### 1) Step 파일 생성 (tasks.md → steps/)
각 task group을 `steps/step{N}.md` 1개로 변환 (`templates/steps/step-template.md`). 규칙:
1. **Scope 최소화** — step당 1레이어/1모듈. 여러 모듈이면 쪼갠다.
2. **자기완결성** — "이전 대화에서 논의한 대로" 외부 참조 금지. 필요 정보 전부 파일 안에.
3. **사전 준비 강제** — 읽을 파일 경로(이전 step 산출물 포함) 명시.
4. **시그니처 수준 지시** — 인터페이스만, 구현은 에이전트 재량. 단 핵심 불변식(멱등성·보안·무결성)은 명시.
5. **AC = 실행 가능 커맨드** — 추상 서술 금지. `./gradlew build && test` 같은 실제 커맨드.
6. **구체적 금지** — "조심해라" 대신 "X 하지 마라. 이유: Y".

`steps/index.json` 생성 (`templates/steps/index.json`) — task group 순서대로 `pending`.

### 2) 순차 실행 루프
`index.json`의 첫 `pending` step부터:
1. **subagent 위임** — `hns:implementer` 에게 위임(테스트 포함). 프롬프트 = `step{N}.md` 본문 + 가드레일 + 이전 완료 step의 `summary` 누적. subagent는 자기 컨텍스트에서 실행.
2. **AC 계획** — 검증 명령과 범위를 최종 통합 검증 담당에게 넘긴다. step별 테스트를 중복 실행하지 않는다.
3. **상태 기록** — `completed`는 구현 체크포인트다. `summary`에 `implemented; awaiting integrated verification`를 기록하고 검증 체크는 비워 둔다. BLOCK·필수 승인·새 블로커는 즉시 중단한다.
4. **통합 검증** — 모든 step 통합 후 한 담당자가 [공용 계약](work-contract.md)에 따라 AC·회귀·필수 게이트를 실행한다. 해당 코드/환경의 유효한 근거는 재사용한다. 실패 수정 후 관련 항목만 재실행하며 두 번 연속 개선이 없으면 중단한다.
5. **커밋** — step 완료마다 `feat({phase}): step {N} — {name}` 커밋 (체크포인트).

### 3) Resume
- `error`: 원인 수정 → 해당 step `status`를 `pending`으로, `error_message` 삭제 → 재개
- `blocked`: `blocked_reason` 해결 → `pending`으로, `blocked_reason` 삭제 → 재개
- 이미 `completed`인 step은 재실행하지 않음.

## 상태 머신 (`steps/index.json`)

```json
{
  "project": "<name>", "phase": "<task-name>",
  "steps": [ { "step": 0, "name": "core-types", "status": "pending" } ]
}
```

| status | 의미 | 기록 |
|--------|------|------|
| `pending` | 미실행 | — |
| `completed` | AC 통과 | `completed_at`, `summary` |
| `error` | 공용 중단 기준 도달 | `failed_at`, `error_message` |
| `blocked` | 휴먼 게이트 | `blocked_at`, `blocked_reason` |

`status.md`(서술형 진행 노트)와 **병행** — 기계용 상태 머신(resume) + 사람용 노트의 역할 분리. (2026-04-06 벤치마크 "structured state + unstructured notes" 원칙.)

## 가드레일 주입

step subagent 는 루트 `CLAUDE.md` 를 자동으로 받는다. step 파일이 다루는 디렉토리의 `CLAUDE.md`·`.claude/rules/` 는 그 파일을 읽을 때 로드되므로, step 파일의 "읽을 파일" 목록에 해당 경로를 넣는다.

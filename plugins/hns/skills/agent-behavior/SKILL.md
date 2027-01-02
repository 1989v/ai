---
name: agent-behavior
description: Use when working in an hns-managed project.
user-invocable: false
---

# Agent Behavior

Runtime: [shared contract](../../references/runtime.md); resolve paths before commands.

## 0. 원칙
- 증거 먼저: 추론 전에 코드·문서를 읽는다. 충돌 시 런타임의 사용자·프로젝트 지시가 memory·추정보다 우선한다.
- "고쳤다" 는 값이 달라진 것으로 판정한다. "테스트 통과" 는 실행 명령과 결과 줄이 있을 때만 말한다.
- 사용자에게 확인이 필요한 것은 한 번에 하나씩 묻는다.

## 1. 작업 전 (스펙이 있는 경우)
`docs/specs/{feature}/context/key-decisions.md` → `spec.md` → `tasks.md`(현재 그룹) → `context/open-questions.yml`(`pre-impl` + `open` 이면 구현 금지).
코드를 건드리기 전에 `docs/checks/common.md` 와 그 모듈의 `docs/checks/{module}.md` 를 읽는다(있으면). 이 프로젝트에서 실제로 터진 것들이고, 구현 후 리뷰가 같은 목록을 위반 관점으로 다시 본다.

## 2. 리스크 분류
| Level | 종류 | 행동 |
|---|---|---|
| L1 | 리팩토링·포맷·주석·문서 | 진행 + 관련 문서/형식 확인 |
| L2 | 신규 파일·시그니처·테스트 추가 | 진행 + 검증 루프 |
| L3 | 비즈니스 로직·도메인 개념·아키텍처·스키마 | 해당 범위의 사용자 승인이 없으면 승인 후 진행 |

L3 승인 요청 형식: `Task / Reason / Impact(files) / Evidence(docs·code) / Proceed?`

## 3. 검증
[공용 작업·검증 계약](../../references/work-contract.md)이 정본이다.
분석 1회·통합 후 검증·유효 근거 재사용·상위 중단 기준을 적용한다.

## 4. 구현 후 리뷰
- L1·L2: 프로젝트 린터.
- L3: `git diff` + spec + standards + 변경이 닿은 모듈의 `docs/checks/` 만 주고 **fresh-context 서브에이전트**에 리뷰시킨다(구현 히스토리 제외). 서브에이전트는 **발견만** 하고, 유지/강등/기각은 `hns:review-verdict` 가 판정한다 — 구현한 세션이 자기 발견을 재량으로 기각하면 재리뷰 루프가 그 편향을 못 잡는다. 판정 후 SHIP / REVISE(최대 2회) / BLOCK.
- **서브에이전트를 못 부르면 내가 대신 리뷰하지 않는다** — 멈추고 사유를 알린다(저자가 검증자를 겸하면 이 단계가 무의미).
- 유지된 발견 중 다른 변경에서도 재발할 만한 것은 `/hns:code-check` 후보로 올린다.
- 변경 파일 키워드로 `docs/standards/` `docs/conventions/` 를 훑어 갱신할 문서를 보고한다.

## 5. 세션과 컨텍스트
- Claude에서 로딩은 플랫폼이 한다: 루트 `CLAUDE.md` 는 항상, 하위 디렉토리 `CLAUDE.md` 와 `.claude/rules/*.md`(`paths:`) 는 그 경로의 파일을 읽을 때, 스킬은 호출될 때. hns 가 따로 라우팅하지 않는다.
- 세션 시작·컴팩션 후에는 `SessionStart` 훅(`/hns:setup-hooks`)이 최신 `progress.md` · key-decisions · 열린 pre-impl 수 · 최근 커밋을 주입한다. 훅이 없으면 같은 것을 직접 읽는다.
- 레포 밖 지식베이스가 설정돼 있으면(`HNS_KB_PATH`) `hns:kb` 규칙대로 필요할 때만 최대 3페이지를 읽고 `updated` 와 함께 인용한다. 쓰기는 `obsidian-organize` 로.
- 이어갈 때 기존 분석과 검증 근거를 먼저 읽는다. 변경·통합·근거 부족일 때만 관련 검증을 실행한다. 완료 그룹을 재구현하지 않는다.
- 컴팩션은 자동이다. 시점을 통제하려 하지 말고 **파일을 원본**으로 유지한다: task group 완료·결정·블로커가 생길 때마다 `context/progress.md`(현재 위치·완료·다음 단계·블로커)와 `key-decisions.md` 를 갱신하고 커밋한다. `PreCompact` 훅이 요약에 보존할 항목을 지시한다.

## 6. 결정 기록
```md
### [YYYY-MM-DD] 제목
- Decision / Reason / Evidence(docs·code) / Impact(files)
```
→ `docs/specs/{feature}/context/key-decisions.md`

Codex는 [Codex adapter](../../adapters/codex.md)의 AGENTS·도구·모델 규칙을 따른다.

## 7. 서브에이전트
- 메인에서: 왕복이 잦은 작업, 앞 단계 컨텍스트를 공유해야 하는 작업, 파일 하나 읽고 고치기, grep 한 번이면 되는 것.
- 서브에이전트: 출력이 큰 탐색·테스트·로그(`Explore`), 도구를 제한해야 하는 작업(리뷰어·검증자), 독립 결과를 요약만 받으면 되는 것, 병렬 가능한 것.
- fork: 대화 맥락 전체가 필요한 곁가지.
- Claude에서 격리가 필요하면 Agent의 `isolation: worktree`를 쓴다. Codex는 해당 런타임이 지원하는 격리 수단을 사용하고 기존 프로젝트/사용자 워크트리 규칙을 따른다.

## 8. 외부 스킬
hns 파이프라인이 활성일 때 브레인스토밍·플랜·구현·검증은 hns 단계가 맡는다. 겹치는 외부 스킬(superpowers 등)은 사용자가 요청할 때만. 디버깅·코드리뷰 같은 보조 스킬은 자유.

## 중단과 금지
스펙이 있는 작업에서만 key-decisions·pre-impl을 확인한다. 검증 근거·테스트 보존·
승인·반복 중단은 공용 work-contract가 정본이며 이곳에 다른 횟수를 정의하지 않는다.

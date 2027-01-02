---
name: shape-spec
description: Use when feature requirements still contain unresolved decisions.
user-invocable: false
---

# shape-spec

Runtime: [shared contract](../../references/runtime.md); resolve paths before commands.

메인 컨텍스트에서 실행한다(서브에이전트는 사용자에게 질문할 수 없다).

## 산출물
`docs/specs/YYYY-MM-DD-{kebab-name}/` 아래 `planning/initialization.md` · `planning/requirements.md` · `planning/test-quality.md`(--deep만 `planning/shaping-state.yml`) · `context/open-questions.yml`.

## 1. 초기화
```bash
SPEC="docs/specs/$(date +%Y-%m-%d)-{name}"; mkdir -p "$SPEC"/{planning/visuals,context,implementation,verifications}
```
`planning/initialization.md`에는 승인된 범위·필요 요구사항·결정만 기록한다. 프롬프트·대화·개인 경로·사용 이력을 복사하거나 커밋하지 않는다. 기존 산출물이 있으면 확정된 결정부터 이어간다. shaping-state는 --deep에서만 만든다.

## 2. 컨텍스트
- 이번 결정과 관련된 `docs/product/mission.md` · `roadmap.md` · `glossary.md`만(이미 읽었으면 재사용). 사전의 `Avoid:` 동의어를 사용자가 쓰면 먼저 바로잡는다.
- 브라운필드는 관련 코드와 기존 결정부터 확인한다. 코드가 답하는 것은 묻지 않는다. 레포 밖 지식이 필요한 미해결 결정이 있고 기존 KB 근거가 없을 때만 helper를 한 번 조회한다. 최대 세 관련 페이지를 읽고 출처·updated를 인용한다. 런타임별 helper 환경은 adapter를 따른다.
- 이전 스펙 `docs/specs/*/planning/requirements.md` 에서 이미 확정된 사실을 재활용한다.

## 3. 결정 확인
기본/`--quick`: 코드와 기존 문서로 확인할 수 없는 결정 중 범위·행동·인수조건을
바꾸는 것만 한 번에 하나씩 묻는다. 요청이 충분하면 바로 요구사항을 쓴다.
목표·범위 밖·실패 의미·검증 방법은 관련이 있을 때만 확인한다.
답에서 필요한 결정만 보존하고 미해결 구현 전 결정을 `pre-impl`로 기록한다.
점수·라운드·토폴로지 표·챌린지는 기본 절차에 넣지 않는다.
`--deep`을 명시한 경우에만 [심층 인터뷰](../../references/ambiguity-gating-protocol.md)를
사용한다. 상위 중단 조건은 심층 모드에도 우선한다.

## 4. 테스트 전략 — `planning/test-quality.md`
시나리오를 unit / integration / component / e2e 에 배정하고 critical path 를 표시한다. 스택 중립.

## 5. 열린 질문 — `context/open-questions.yml`
미해결 항목을 `pre-impl` 로 시드한다(`hns:spec-evolution` 분류). 없으면 빈 레지스트리.
인터뷰에서 나온 도메인 용어는 `/hns:glossary` 후보로 넘긴다. 여기서 두 번째 사전을 만들지 않는다.

## 완료
```
Spec shaped: {folder} (resolved decisions / remaining pre-impl)
Next: hns:write-spec
```

---
name: spec-review
description: Use when a spec needs independent review before implementation.
user-invocable: false
---

# spec-review

Runtime: [shared contract](../../references/runtime.md); resolve paths before commands.

## 절차
1. 스펙 폴더와 `spec.md` 를 확정한다.
2. 변경 리스크와 관련된 차원을 고르고 선정/생략 근거를 한 줄 기록한다.
   구현 계획에는 `implementation`과 `test-strategy`를, 도메인 행동에는 `domain`과
   `usecase`를, 경계/구조에는 `architecture`를, 권한·입력·개인정보에는 `security`를
   포함한다. 고위험(인증·결제·스키마·서비스 경계·데이터 손실)은 6개 전체를 본다.
   [runtime adapter](../../references/runtime.md)의 독립 리뷰어를 선택한 차원마다
   호출한다. 독립 차원은 지원될 때 병렬로 실행할 수 있다.
   입력은 스펙·차원·`skills/spec-review/reviewers/{dim}/checklist.md`·관련 표준/KB
   근거다. 부모가 읽은 자료는 재사용하고 차원 밖 문서를 전부 읽지 않는다.
3. **심판** — 발견이 하나라도 있으면 `hns:review-verdict` 에이전트를 1회 호출해 전건의 유지/강등/기각을 받는다(입력: 발견 전건 · 스펙 경로 · 표준 경로). 발견 0건이면 생략.
4. 판정대로 집계한다.

> **메인은 발견을 직접 강등·기각하지 않는다.** 스펙을 쓴 세션이 그대로 구현을 지휘하므로, 여기서의 재량 기각은 재리뷰 루프가 못 잡는 유일한 편향이다(부실 수정은 다음 라운드가 재검출하지만, 기각은 같은 재량이 반복 적용된다). 심판 판정을 재량 없이 따르고, 판정이 틀렸다고 보면 근거를 들어 사용자에게 올린다.
> **서브에이전트를 못 부르면 메인이 대신 리뷰하지 않는다** — 그 자리에서 멈추고 사유를 알린다. 저자가 검증자를 겸하면 이 단계의 존재 이유가 사라진다.

## 판정 규칙 (`references/review-protocol.md`)
- 하나라도 **BLOCK**(심판이 유지한 것) → 사람에게 보고, 진행 중단. 이중 근거(스펙 결정 + 코드/문서 위반) 검사는 심판이 한다.
- **REVISE** → 이슈를 모아 `spec.md` 를 수정하고 해당 차원만 재리뷰. 최대 2회, 그 뒤엔 BLOCK 으로 취급.
- 전부 **SHIP** → 진행.

## 출력
```
| Reviewer | Verdict | Issues |
|---|---|---|
| Architecture | SHIP | 0 |
| … | … | … |
Overall: SHIP | REVISE | BLOCK
Action: {다음 행동}
```
리뷰 원문은 각 리뷰어가 `context/engineer-review-{dim}.md` 에 남긴다.

## 지식베이스
관련 KB 결과를 재사용한다. 새 결정이 생겨 추가 조회가 필요할 때만 리뷰어 프롬프트에 "`hns:kb` 로 스펙의 기술 결정 키워드를 조회해 개념 페이지를 표준으로 취급하고 `[[page]] (볼트, updated)` 로 인용" 을 넣는다.

## 리뷰어 자료
`reviewers/{dim}/checklist.md` 가 체크리스트, `reviewers/{dim}/skillsets/*.md` 가 항목별 절차. 도메인 리뷰는 `references/language-reference.md`, 아키텍처 리뷰는 같은 문서 §3(모듈 깊이·seam) 을 참조한다.

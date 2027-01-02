---
name: validate
description: Use when checking project documentation or code against project rules.
argument-hint: "[--docs | --code | --crosscheck]"
---

# /hns:validate

Runtime: [shared contract](../../references/runtime.md); resolve paths before commands.

## Purpose
문서 일관성 검증(docs 모드)과 코드 규칙 준수 검증(code 모드)을 통합 제공한다.

## Usage

```
/hns:validate              # 기본: docs + code 모두 실행
/hns:validate --docs       # docs 모드만 실행
/hns:validate --code       # code 모드만 실행
/hns:validate --crosscheck # docs·specs·tasks·code 교차 일관성 (Mode 3)
```

## Required Inputs
- Applicable project guidance (AGENTS.md/CLAUDE.md) and relevant docs, when present
- 프로젝트 소스 코드

## Expected Outputs
- Validation report (PASS/WARN/FAIL per check)

---

## Mode 1: Docs Validation (`--docs`)

문서가 실제 코드 구조와 일치하는지 검증한다.
검증 방향: **docs → code** (docs가 source of truth).

### Check 1: CLAUDE.md 규칙 vs 코드 구조

- 모듈 구조 섹션에 나열된 모듈이 실제로 존재하는지 확인
- 빌드 파일 경로가 올바른지 확인 (예: `build.gradle.kts` 위치)
- 테스트 디렉터리 경로가 실제와 일치하는지 확인
- 새로 추가된 인프라(docker/backup/ 등)가 문서에 반영되었는지 확인

### Check 2: 모듈 존재 확인

settings.gradle.kts 또는 워크스페이스 설정에서 감지된 모듈:
- 각 모듈 디렉터리가 실제로 존재하는지 확인
- 각 모듈의 `src/main`, `src/test` (또는 동등한) 구조 확인
- docs에 나열된 모듈과 실제 모듈 목록 비교

### Check 3: 패키지 경로 확인

docs/architecture/에 명시된 패키지 구조:
- 실제 소스 파일에서 해당 패키지/디렉터리 존재 여부 확인
- 레이어 구조 (예: domain, application, infrastructure) 실재 확인
- 클래스/인터페이스 네이밍 패턴 샘플 검증

### Check 4: 문서 상호 참조 일관성

- docs/README.md 인덱스에 나열된 문서가 실제로 존재하는지
- README.md(루트)에서 참조하는 문서 경로가 유효한지
- CLAUDE.md에서 참조하는 문서 경로가 유효한지

### Check 5: index.yml 보완 (doctor 용 문서 색인, 있을 때만)

docs/index.yml이 존재하면:
- 실제 docs/ 디렉토리를 스캔하여 index.yml에 누락된 문서를 감지
- 누락된 문서를 보고만 한다. `--docs`는 index·lock·문서를 쓰지 않는다. 갱신은 별도 승인된 gc/doc-gen 작업에서 한다.
- 이미 등록된 문서 중 파일이 삭제된 항목은 ⚠ WARN으로 보고

### Check 6: 정책 vs 코드 일관성

docs/policies/ 하위 문서에 명시된 규칙:
- 금지된 패턴이 코드에 위반 사례가 없는지 확인
- 필수 패턴이 실제로 적용되는지 샘플 확인
- API 포맷 규칙이 컨트롤러 코드에서 준수되는지 확인

---

## Mode 2: Code Validation (`--code`)

코드가 하네스 규칙(CLAUDE.md, docs/architecture/, docs/standards/)에 맞게 작성되었는지 검증한다.
검증 방향: **rules → code** (규칙이 source of truth).

### Step 0: 프로젝트 게이트 먼저 — 프로그램으로 판정할 수 있는 건 읽어서 판정하지 않는다

CLAUDE.md(또는 `docs/architecture/overview.md`, `docs/standards/agent-behavior.md`)에 구조·규칙 게이트
명령이 있으면(예: `./gradlew verifyArchitecture`, `npm run lint:arch`) **유효한 기존 근거가 없을 때만 실행하고 결과 줄을 인용한다.**
아래 Check 가운데 그 게이트가 이미 판정하는 항목은 샘플을 다시 읽지 않고 게이트 결과로 채운다.

게이트가 없는 규칙이라도 import·파일명·정규식으로 참/거짓이 나오는 것(금지 import, 네이밍, 반환 타입,
의존 방향)은 이 스킬이 읽어서 판정한 뒤 끝내지 않는다 — 리포트의 **Follow-up** 에 "게이트로 옮길 것"을
적는다. 샘플 판정은 느리고, 표본 밖 위반을 놓치며, 돌릴 때마다 결과가 다르다. 실제로 이 스킬이
테스트 규칙을 샘플로 판정하던 동안 아무것도 검사하지 않는 StringSpec 네 개가 레포에 남아 있었다.
LLM 판정은 판단이 필요한 것(레이어 배치의 적절성, 규칙의 의도적 예외 여부)에만 쓴다.

### Project-derived checks

프로젝트 지시(런타임별 AGENTS.md/CLAUDE.md), 관련 architecture·standards·conventions
에서 이번 변경에 적용되는 규칙과 기존 게이트를 뽑는다. 아키텍처 경계·패키지·테스트
도구·메시징·응답 형식·빌드 구성은 프로젝트가 정한다. 공용 HNS가 특정 스택을 강제하지 않는다.
기존 게이트가 판정한 규칙은 그 결과를 재사용하고, 의미 판단이 필요한 부분만 코드와 대조한다.
규칙/게이트가 없으면 N/A 또는 UNVERIFIED 사유를 남기며 새 규칙을 지어내지 않는다.
[공용 검증 계약](../../references/work-contract.md)에 따라 같은 명령을 반복하지 않는다.

출력: 규칙 출처·검사 범위·PASS/WARN/FAIL/UNVERIFIED·파일:줄 또는 명령/결과.
명확한 위반은 FAIL, 근거 부족은 UNVERIFIED다. 수정은 별도 승인 범위에 따른다.

## Mode 3: Crosscheck (`--crosscheck`)

문서·스펙·태스크·코드 간 교차 일관성. 특정 스펙을 지정하면 그 스펙만.

| Layer | 검사 |
|---|---|
| 1 docs 내부 | index.md 목록 실재, 상호 링크 유효, CLAUDE.md ↔ architecture/overview.md 모듈 목록(있을 때) |
| 2 docs ↔ CLAUDE.md | standards 규칙 반영, 빌드 명령 일치 |
| 3 product ↔ specs | mission 목표 반영, 미션 밖 범위 없음 |
| 4 standards ↔ specs | 표준과 충돌하는 결정에 ADR 존재 |
| 5 specs ↔ tasks | 모든 SR 에 task, 과잉 task 없음, AC → task 매핑 |
| 6 tasks ↔ code | 완료 표시 task 의 구현 실재, 미완료 task 의 코드 선존재, task 에 매핑되지 않은 변경 |
| 7 repo ↔ 지식베이스 (`HNS_KB_PATH` 있을 때) | `kb-search.sh` 로 living 페이지(현황판·플랫폼 entity)를 찾아 레포의 인프라·모듈·정책 서술과 대조. 모순은 `[[page]] (볼트, updated)` 와 레포 파일:줄을 나란히 보고 — 레포가 진실, 볼트 갱신은 `obsidian-organize` 로 |

출력: 레이어별 PASS/WARN/FAIL 표 + 상세. 기본은 대화로 보고한다. 파일 보고서는 요청한 경로에만 쓴다.

## 제약

- 게이트가 없는 정책/코드 검증은 패턴 매칭 기반 샘플 확인 (100% 커버리지 아님) — 그래서 Step 0 이 판정 가능한 규칙을 게이트로 옮기라고 보고한다
- 자동 트리거는 훅으로: 커밋 전 컴파일·편집 후 린트는 `/hns:setup-hooks`, 이 스킬은 수동·파이프라인 PHASE 7 에서 실행

## Integration

- **Called by:** hns:init (Phase 3), hns:gc
- **Standalone:** `/hns:validate`, `/hns:validate --docs`, `/hns:validate --code`
- **Calls:** 없음 (검증 전용)
- **Supersedes:** hns:doc-validate, hns:verify-crosscheck (이 스킬로 통합)

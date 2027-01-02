# hns v0.17.0

Claude Code와 Codex에서 쓰는 프로젝트 하네스다. 공용 절차는 `skills/`와
`references/`, 도구·호출·모델·설정 차이는 `adapters/`에 둔다. 기존 25개 스킬 이름과
옵션을 유지한다. 질의는 바로 조사하고, 범위가 정해진 국소 수정은 관련 검증만 한다.
신규·고위험 기능은 스펙, 리스크별 독립 리뷰와 판정, 통합 검증을 거친다.

## 시작

Claude Code는 `/hns:start [request]`로 호출한다. Codex는 설치된 hns:start 또는
실제 `skills/start/SKILL.md`를 읽어 실행한다. 일반 Codex에서는
CLAUDE_PLUGIN_ROOT 치환을 가정하지 않는다. 실제 SKILL.md에서
`Path(SKILL.md).resolve().parents[2]`로 플러그인 루트를 구한다.

- 질문: 관련 코드와 파일:줄 근거. 스펙·인터뷰·추가 공용 계약 로딩 불필요.
- 국소 수정: 명시된 동작·범위와 관련 체크. 프로젝트의 필수 승인·검토는 유지.
- 피처: shape → spec → 관련 차원 리뷰 → tasks → 구현 → 한 번의 통합 검증.
- 기본 shape는 코드로 풀 수 없는 결정만 묻는다. 점수·라운드·챌린지는 --deep만.
- BLOCK 즉시 중단. REVISE만 최대 두 번. 개선 없는 두 번 뒤에는 중단한다.
- 인수조건·회귀 위험으로 테스트를 정한다. 고정 테스트 개수는 없다.
- 분석과 검증 근거를 재사용한다. 관련 코드·통합·환경 변경이나 근거 부족일 때만
  필요한 검증을 다시 실행한다. 상위 중단·quota·개인정보·승인 규칙이 우선한다.

## 스킬

사용자 진입점 16개: `start`, `verify`, `validate`, `doctor`, `glossary`, `code-check`,
`wrapup`, `evolve`, `diet`, `gc`, `audit`, `init`, `setup-hooks`, `doc-gen`, `health-mode`,
`validate-fe-design`.

내부 단계 9개: `shape-spec`, `write-spec`, `spec-review`, `create-tasks`,
`implement-tasks`, `drift-check`, `agent-behavior`, `spec-evolution`, `kb`.

수동 전용 8개(init, setup-hooks, doc-gen, health-mode, audit, diet, gc, evolve)는
Claude disable-model-invocation과 Codex policy.allow_implicit_invocation=false를
함께 제공한다. Codex의 명시적 호출은 현재 런타임의 스킬 호출 방식으로 한다.

## 설치

Claude:
```bash
claude plugin install hns@ai-common
# 로컬 검토: claude --plugin-dir /path/to/ai/plugins/hns
```
스킬은 자동 발견된다. `/hns:setup-hooks`는 프로젝트 설정에만 병합한다.
기존 settings.local.json·다른 훅·프로젝트 compile wrapper를 보존한다.

Codex 플러그인은 `codex plugin add hns@ai-common`으로 추가한다.
Codex 스킬: 플러그인 제공 경로를 사용하거나 프로젝트 `.agents/skills/`에서 실제
`skills/<name>`를 참조하도록 사용자의 기존 설치 방식을 따른다. 플러그인 루트 없이
SKILL.md만 복사하면 references/scripts를 찾을 수 없으므로 전체 구조를 보존한다.

프로젝트 Codex 훅과 선택적 역할:
```bash
python3 /path/to/hns/scripts/install-codex.py --project /path/to/project --tier enforce --agents
```
설치 대상은 `.codex/hooks.json`, 관리 대상 `.codex/hooks/hns/`, 없는 경우
`.codex/hns-hooks.env`, 선택한 `.codex/agents/hns-*.toml`이다. config.toml, 사용자
전역 설정, Claude 설정·훅은 수정하지 않는다. 충돌하는 비관리 파일·symlink·잘못된
기존 JSON은 쓰기 전에 중단한다. 다른 훅이 같은 group에 있어도 보존하고 중복을 막는다.
기존 Codex env가 있으면 tier를 포함해 보존하며 Stop 설치도 그 tier에 맞춘다.

공용 compile/lint 설정 우선순위는 환경변수 → Codex 로컬 env → 기존 Claude 로컬
env다. 파일을 source하지 않는다. 설치만으로 새 컴파일 명령을 만들거나 실행하지 않는다.
명시 모델은 `--implementation-model MODEL`. 기본 구현 역할은 gpt-6.1-sol,
나머지 역할은 상속한다. 모델 사용 불가를 숨기거나 부모 모델을 바꾸지 않는다.

신뢰 승인: 설치 뒤 Codex `/hooks`에서 정확한 정의를 검토하고 사용자가 직접
신뢰한다. 변경된 정의는 다시 검토한다. 설치기가 신뢰 기록을 조작하거나 우회하지 않는다.
새 세션/다시 로드는 설치된 Codex 안내를 따른다. 로컬 스크립트 검증과 실제 이벤트
발화는 별도이며, 라이브 발화 증거가 없으면 활성화됐다고 보고하지 않는다.

## 훅

- SessionStart: 최근 진행 후보를 짧게 주입한다. 현재 요청이 같은 작업일 때만 복구한다.
- PreCompact: 보존할 결정·근거·다음 단계 안내. Codex에서는 지원하는 systemMessage 사용.
- PreToolUse Bash: 실제 단일 `git commit`만 scope/compile 검사. 인용된 예시·일반 명령은
  즉시 반환한다. compound/git -C 명령은 대상 범위가 불분명해 이 보조 검사에서 제외한다.
- PostToolUse Edit/Write/apply_patch: 실제 프로젝트 파일만 설정된 lint로 검사한다.
- Stop enforce: Codex는 로컬의 명확한 검증 성공 주장에 명령/결과가 없을 때만 보수적으로
  계속하도록 요청한다. 질문·실패·미실행·계획·모호한 구현 완료는 통과하며 재귀를 막는다.
  Claude는 기존 prompt Stop 게이트를 유지한다. 문자열 검사는 진실성·완전성을 보장하지 않는다.

일부 도구 경로는 훅을 발화하지 않는다. 훅은 모든 코드/커밋 경로를 강제하는 보안 경계가 아니다.
공식 형식: [Codex hooks](https://learn.chatgpt.com/docs/hooks.md),
[custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md).

## 검증

```bash
python3 -m unittest discover -s plugins/hns/tests -v
claude plugin validate plugins/hns --strict
```
테스트는 합성 임시 레포만 사용한다. 경로 분기·BLOCK·수동 정책의 정적 계약,
훅 정상/실패·설정 보존/중복/충돌·Stop 재귀·파일명 인용·FE 패키지/면제/문구 게이트
발견·viewport 수정 범위를 확인한다. 모델 행동, 실제 UI, 라이브 훅 신뢰/발화는 검증하지 않는다.

FE 정규식과 점수 계산은 `scripts/fe-design.py`에만 둔다. 실제 package.json을 찾고
숨은 작업 폴더·별도 git worktree·symlink·빌드 산출물을 제외한다. 점수는 패턴 후보
집계이며 시각 품질 점수가 아니다. 프로젝트 DESIGN·디자인/문구 규약·게이트가 우선이다.
문구는 실제 동작과 대조한다. 기본 validate --docs는 index/lock/문서를 쓰지 않는다.

외부 KB는 결정에 필요할 때만 한 번 조회하고 최대 세 관련 페이지를 읽는다. 기존
조회는 재사용하며 읽기 전용이다. Codex helper는 HNS_RUNTIME=codex와 실제 프로젝트
루트를 전달한다. 새 텔레메트리·사용 기록 수집·외부 전송은 추가하지 않는다.

설계·한계: [ADR-008](docs/decisions/008-dual-runtime-bounded-work.md).

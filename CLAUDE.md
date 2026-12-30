# AI Common Plugins

Claude Code 플러그인 모노레포.

## Build

플러그인은 마크다운 기반이라 빌드 없음. 변경 후 commit + push로 배포.

## Plugin Development Rules

플러그인 개발/수정 시 반드시 [docs/plugin-development-guide.md](docs/plugin-development-guide.md)를 따른다.

### 핵심 규칙 요약

1. **skills/<name>/SKILL.md 한 단계만** — 플러그인 `skills/` 는 하위 디렉토리를 탐색하지 않고, 호출명은 디렉토리명이다(`name:` 프론트매터가 덮어쓰지 않는다). `commands/` 는 deprecated
2. **호출 주체는 프론트매터로** — 사용자만: `disable-model-invocation: true`, 모델만: `user-invocable: false`
3. **marketplace.json 등록 필수** — 없으면 `claude plugins install` 실패
4. **version bump 필수** — 안 올리면 캐시 갱신 안 됨
5. **description 250자 이내** — 초과 시 자동완성에서 잘림

### Plugin 구조

```
plugins/{name}/
├── .claude-plugin/plugin.json    # 매니페스트 (name, version, description)
├── skills/{skill}/SKILL.md       # 스킬 — 한 단계. 사용자 전용은 disable-model-invocation, 모델 전용은 user-invocable: false
├── agents/{agent}.md             # 서브에이전트
├── hooks/hooks.json              # (선택) 플러그인 훅 — 실제 스키마, 전역 활성 플러그인이면 신중히
├── references/                   # 참조 프로토콜
└── templates/                    # 생성 템플릿
```

### 테스트

```bash
claude --plugin-dir ./plugins/{name}     # 로컬 테스트
/reload-plugins                           # 세션 내 리로드
```

## Active Plugins

| Plugin | Commands | Description |
|--------|----------|-------------|
| hns | 16 + 9 hidden skills | 하네스 엔지니어링 — `/hns:start` 파이프라인(모호성 게이트 Shape · 6차원 병렬 리뷰 · Step 모드), 실제 훅(SessionStart 복구·PreCompact·커밋 게이트·Stop 증거 게이트), doctor, 사용 증거 기반 diet, `/hns:glossary`. v0.16.2 (2026-09-29, ADR-007) |
| ai-debugger | 2 | API 디버깅 |
| private-repo | 1 | Private repo 분리 |
| content-analyzer | 1 | 콘텐츠 분석 |
| study | 4 | 스터디 파이프라인 (init → bs → exec → start) |
| ideabank | 3 | 아이디어 → PRD → 구현 파이프라인 (init → bs → impl) |
| portfolio | 1 | git commit history 기반 개발자 포트폴리오 생성·incremental 보완 (`/portfolio:build`) |
| claude-md-analyzer | 3 | 레이어별 CLAUDE.md/메모리/settings 합성 분석 (`/claude-md:analyze` 활성/덮어쓴 룰 가시화, `/claude-md:diff` 레포 간 비교, `/claude-md:simulate` 가상 프롬프트 dry-run) |
| skill-quality-eval | 4 + 1 skill | 스킬 품질 동적 평가 + closed-loop refinement (fork + `--json-schema` + 스냅샷 + N-repeat + semantic judge + suggester). `/skill-eval:baseline` 사람 1회 컨펌 → `/skill-eval:run` 자동 N회 측정 + accuracy/stability + 회귀 시 suggester 가 SKILL.md 수정 제안 → `/skill-eval:compare` / `/skill-eval:promote`. 라우터 스킬 `skill-quality-eval:skill-quality-eval` 자연어 트리거 ("스킬 평가", "정답셋 만들어", "회귀 측정"). v0.2.1 (2026-05-23), dogfooding = `hns:glossary` |
| artifact-catalog | 1 + 훅 1 | 발행한 클로드 아티팩트의 **볼트별 누적 등록부**(`claude/artifact/catalog.json`) + 프로젝트별 섹션·검색 카탈로그 페이지. `Artifact list` 50건 창 밖으로 밀린 것을 지킨다. **페이지 = 볼트 하나** — 회사·개인은 설정 구조상 한 페이지에 못 섞인다. **PostToolUse(Artifact) 훅**이 발행 직후 「/artifact-catalog 를 돌려라」를 세션에 넣어 이후 발행분이 계속 들어간다. v0.2.0 (2026-09-19) |
| media-gen | 1 + 훅 1 | AI 미디어 생성 파이프라인 — `/media-gen:create <장르>` 다섯 장르(인물 사진 변신 숏폼 · 게임 캐릭터 시트 · 게임 배경 · 이미지 · 배경 사진)를 **인테이크 게이트**(`intake.py`, 필수 리소스 없으면 종료 2) → **비용 게이트**(`budget.py`, `pricing.json` 검증일 기준 크레딧·$·₩ + ₩0 수동 경로, 사용자 선택 뒤 승인 기록) → 정체성 고정 프롬프트 → 단계별 검수 → `job.md` 로. **PreToolUse(`mcp__*higgsfield*`) 훅**이 유료 도구를 승인 기록 없이는 deny, 호출마다 승인 횟수 차감. v0.1.0 (2026-09-21) |
| session-artifacts | 1 (mod) | 이 세션에서 발행한 아티팩트 링크를 **프롬프트 위(`AbovePrompt`)에 최근 3건 한 줄로** 띄우는 Mods 플러그인. 넘치면 줄 끝 `외 N건 전체보기` 버튼이 나머지를 세 개씩 펼치고 `접기` 로 돌아온다. `/session-artifacts` 로 전체 목록. 세션 id 별 저장(최근 30세션) + 세션 기록 파일 복구라 `/resume`·컴팩션·설치 이전 발행도 이어진다. 입력창 아래는 한 줄 힌트(`PromptHint`)뿐이라 버튼을 못 두어 위에 둔다. v0.3.0 (2026-10-15) |
| work-evidence | 2 skills | 승인한 근거로 만드는 오프라인 작업 타임라인과 프로젝트 인수인계. 로컬 최소화·검토 후 생성. v0.1.0 |
| appkit | 7 | 데스크톱 앱 출시 키트 — README/LICENSE/배포 문서, GitHub SEO 메타데이터, 릴리스 파이프라인, 노출 점검 |
| sustain-loop | 1 | Jira 상위 티켓의 하위 작업을 하나씩 처리해 작업마다 draft PR 생성, 작업 사이에 사람 확인 |
| webgame-guardrails | 1 skill | 브라우저 게임 품질 가드레일과 장르 프리셋 |

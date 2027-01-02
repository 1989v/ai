#!/usr/bin/env bash
# SessionStart(startup|resume|compact|clear): 진행 중인 스펙이 있으면 복구 컨텍스트를 주입한다.
# 진행 노트가 없으면 아무것도 내지 않는다 (성공은 조용히).
set -u
. "$(dirname "$0")/_lib.sh"
hns_input
reason=$(hns_field start_reason); [ -z "$reason" ] && reason=$(hns_field source)

# Recent progress is a recovery candidate, not permission to resume unrelated work.
progress=$(ls -t "$HNS_PROJECT"/docs/specs/*/context/progress.md 2>/dev/null | head -1)
[ -z "$progress" ] && exit 0
kb_line=""
spec_dir=$(dirname "$(dirname "$progress")")
rel=${spec_dir#"$HNS_PROJECT"/}

{
  echo "## hns 진행 상태 복구 (SessionStart: ${reason:-unknown})"
  echo "최근 진행 기록 후보: $rel — 현재 요청과 같은 작업일 때만 이어간다"
  [ -n "$kb_line" ] && echo "$kb_line"
  echo
  echo "### progress.md"
  head -30 "$progress"
  if [ -f "$spec_dir/context/key-decisions.md" ]; then
    echo; echo "### key-decisions.md (최근 항목)"
    grep -E '^### ' "$spec_dir/context/key-decisions.md" | tail -3
  fi
  if [ -f "$spec_dir/context/open-questions.yml" ]; then
    open_pre=$(awk '/category: *pre-impl/{p=1} /status: *open/{if(p){c++}} /^- /{p=0} END{print c+0}' "$spec_dir/context/open-questions.yml")
    echo; echo "열린 pre-impl 질문: $open_pre 건 (0 이 아니면 구현 전에 해소)"
  fi
  echo; echo "### 최근 커밋"
  git -C "$HNS_PROJECT" log --oneline -5 2>/dev/null || echo "(git 없음)"
  echo
  echo "같은 작업을 이어갈 때만 기존 분석과 검증 근거를 재사용한다. 코드·통합·환경 변경이나 근거 부족일 때만 관련 검증을 실행한다. 새 요청이면 그 범위부터 시작한다."
} | hns_emit SessionStart additionalContext
exit 0

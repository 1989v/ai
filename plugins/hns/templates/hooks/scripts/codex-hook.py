#!/usr/bin/env python3
# hns-managed: Codex event adapter. No network, transcripts or global settings.
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

SCRIPTS = {'SessionStart': ['session-start-recover.sh'],
           'PreCompact': ['precompact-preserve.sh'],
           'PreToolUse': ['commit-scope.sh', 'commit-gate.sh'],
           'PostToolUse': ['edit-lint.sh']}
SUCCESS = re.compile(r'\b(?:tests? (?:pass(?:ed)?|succeed(?:ed)?)|(?:build|lint|verification) (?:pass(?:ed)?|succeed(?:ed)?|successful))\b|(?:빌드|테스트|검증|린트)\s*(?:성공|통과|완료)', re.I)
EVIDENCE = re.compile(r'BUILD SUCCESSFUL|(?:exit(?: code| status)?\s*[:=]?\s*0)\b|\b\d+ (?:passed|tests? passing|tests? passed)\b|Tests run:\s*\d+[^\n]*Failures:\s*0', re.I)
COMMAND = re.compile(r'(?:^\s*\$\s+\S|```(?:bash|sh|shell)?\s*\n[^`]+|`[^`]*(?:pytest|gradlew|npm |pnpm |cargo |python|node |claude )[^`]*`)', re.M)

def is_git_commit(command):
    if not isinstance(command, str):
        return False
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=';&|()')
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return False
    # Conservative support: plain git commit only. Compound commands and git -C
    # could target another repository and must not use this project's gate.
    return (len(tokens) >= 2 and tokens[:2] == ['git', 'commit'] and
            not any(t in {';', '&', '&&', '|', '||', '(', ')'} for t in tokens))

def main():
    event = sys.argv[1] if len(sys.argv) > 1 else ''
    try:
        data = json.load(sys.stdin)
        if not isinstance(data, dict):
            return 0
    except (ValueError, TypeError):
        return 0
    if event == 'Stop':
        message = data.get('last_assistant_message') or ''
        # A Stop continuation never triggers another continuation. Questions,
        # analysis, failures, explicit skips and vague completion text pass.
        if data.get('stop_hook_active') is not True and isinstance(message, str):
            claims = [line for line in message.splitlines()
                      if SUCCESS.search(line) and not re.search(r'\?|실패|미실행|보류|생략|건너|하지 않|못|검증 전|예정|않았|않음|not |fail|skip|unverified|will |plan|expect|should|would|if |pending', line, re.I)
                      and not line.lstrip().startswith(('>', '#', '- [ ]'))]
            if claims and not (EVIDENCE.search(message) and COMMAND.search(message)):
                print(json.dumps({'decision': 'block', 'reason': '성공한 검증 주장에 실행 명령과 결과 줄을 첨부하세요. 미실행이면 그 사실을 적으세요.'}, ensure_ascii=False))
                return 0
        print('{}')
        return 0
    if event not in SCRIPTS:
        return 0
    here = Path(__file__).resolve().parent
    # Installed path is <project>/.codex/hooks/hns/codex-hook.py.
    project = here.parents[2]
    env = dict(os.environ, HNS_PROJECT_DIR=str(project), HNS_RUNTIME='codex')
    if event == 'PreToolUse':
        tool_input = data.get('tool_input') or {}
        if data.get('tool_name') != 'Bash' or not isinstance(tool_input, dict) or not is_git_commit(tool_input.get('command')):
            return 0
        # A subdirectory command in a nested repository must not check outer scope.
        command_cwd = Path(data.get('cwd') or project).resolve()
        if not command_cwd.is_relative_to(project):
            return 0
        repository = subprocess.run(['git', '-C', str(command_cwd), 'rev-parse', '--show-toplevel'], text=True, capture_output=True)
        if repository.returncode or Path(repository.stdout.strip()).resolve() != project:
            return 0
    inputs = [data]
    if event == 'PostToolUse':
        if data.get('tool_name') not in {'apply_patch', 'Edit', 'Write'}:
            return 0
        tool_input = data.get('tool_input') or {}
        if not isinstance(tool_input, dict):
            return 0
        file = tool_input.get('file_path')
        # Codex apply_patch uses command, unlike Claude's file_path.
        patch = tool_input.get('command', '')
        paths = [file] if isinstance(file, str) else re.findall(r'^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$', patch, re.M) if isinstance(patch, str) else []
        inputs = []
        for path in paths:
            path = next((x for x in path if x), '') if isinstance(path, tuple) else path
            target = Path(path) if Path(path).is_absolute() else Path(data.get('cwd') or project) / path
            target = target.resolve()
            if not target.is_relative_to(project) or not target.is_file():
                continue
            inputs.append(dict(data, tool_input={'file_path': str(target)}))
    contexts = []
    for payload in inputs:
        for script in SCRIPTS[event]:
            result = subprocess.run(['bash', str(here / script)], input=json.dumps(payload),
                                    text=True, capture_output=True, cwd=project, env=env)
            if result.returncode:
                print(json.dumps({'systemMessage': f'hns {script}: exit {result.returncode}; hook not verified'}))
                return 0
            if not result.stdout.strip():
                continue
            output = json.loads(result.stdout)
            specific = output.get('hookSpecificOutput', {})
            if specific.get('permissionDecision') == 'deny':
                print(json.dumps(output))
                return 0
            if specific.get('additionalContext'):
                contexts.append(specific['additionalContext'])
    if contexts:
        text = '\n'.join(contexts)
        # PreCompact supports common output only; additionalContext is not valid.
        output = {'systemMessage': text} if event == 'PreCompact' else {
            'hookSpecificOutput': {'hookEventName': event, 'additionalContext': text}}
        print(json.dumps(output, ensure_ascii=False))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

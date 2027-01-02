#!/usr/bin/env python3
"""Install only project-scoped Codex hooks and optional roles; never grant trust."""
import argparse
import json
import os
from pathlib import Path
import shlex
import tempfile

PLUGIN = Path(__file__).resolve().parents[1]
MARKER = '# hns-managed:'
EVENTS = ('SessionStart', 'PreCompact', 'PreToolUse', 'PostToolUse', 'Stop')

def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as handle:
        handle.write(text)
        temporary = Path(handle.name)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)

def safe_path(project, path):
    if not path.resolve().is_relative_to(project) or any(parent.is_symlink() for parent in [path, *path.parents] if parent != project and parent.is_relative_to(project)):
        raise ValueError(f'refusing symlink/outside project: {path.name}')

def install(project, tier='feedback', agents=False, implementation_model='gpt-6.1-sol'):
    project = project.resolve()
    if project == Path.home().resolve() or not project.is_dir():
        raise ValueError('choose an existing project directory, never the user home')
    target = project / '.codex/hooks.json'
    safe_path(project, target)
    config = json.loads(target.read_text()) if target.exists() else {}
    if not isinstance(config, dict) or not isinstance(config.get('hooks', {}), dict):
        raise ValueError('hooks.json must contain an object and hooks object')
    hooks = config.setdefault('hooks', {})
    # Validate before any writes; never silently discard unknown data.
    for event, groups in hooks.items():
        if not isinstance(groups, list) or any(not isinstance(g, dict) or not isinstance(g.get('hooks', []), list) or any(not isinstance(h, dict) for h in g.get('hooks', [])) for g in groups):
            raise ValueError(f'invalid existing hook groups: {event}')
    writes = {}
    for name in ['_lib.sh', 'commit-scope.sh', 'commit-gate.sh', 'session-start-recover.sh', 'precompact-preserve.sh', 'edit-lint.sh', 'codex-hook.py']:
        dest = project / '.codex/hooks/hns' / name
        text = (PLUGIN / 'templates/hooks/scripts' / name).read_text()
        if MARKER not in text:
            text = text.replace('\n', '\n# hns-managed: project hook shared implementation\n', 1)
        safe_path(project, dest)
        if dest.exists() and MARKER not in dest.read_text():
            raise ValueError(f'preserve unmanaged file; resolve collision first: {dest.relative_to(project)}')
        writes[dest] = text
    env = project / '.codex/hns-hooks.env'
    safe_path(project, env)
    # Shared Claude env fallback preserves project compile commands. No env is sourced.
    if not env.exists():
        writes[env] = f'# hns-managed: local overrides; falls back to .claude/hns-hooks.env\nHNS_HOOK_TIER={tier}\n'
    effective_tier = tier
    if env.exists():
        import re
        match = re.search(r'^HNS_HOOK_TIER=(?:[\'"])?(reminder|feedback|enforce)', env.read_text(), re.M)
        if match:
            effective_tier = match.group(1)
    for event in EVENTS:
        current = hooks.setdefault(event, [])
        # Remove only our handler, preserving other handlers in the same group.
        cleaned = []
        for group in current:
            kept = [h for h in group.get('hooks', []) if '/.codex/hooks/hns/codex-hook.py' not in h.get('command', '')]
            if kept or not group.get('hooks'):
                cleaned.append(dict(group, hooks=kept))
        if event != 'Stop' or effective_tier == 'enforce':
            command = 'python3 "$(git rev-parse --show-toplevel)/.codex/hooks/hns/codex-hook.py" ' + shlex.quote(event)
            group = {'hooks': [{'type': 'command', 'command': command, 'timeout': 300 if event == 'PreToolUse' else 120 if event == 'PostToolUse' else 10}]}
            if event == 'SessionStart': group['matcher'] = 'startup|resume|compact|clear'
            if event == 'PreCompact': group['matcher'] = 'manual|auto'
            if event == 'PreToolUse': group['matcher'] = '^Bash$'
            if event == 'PostToolUse': group['matcher'] = '^(Edit|Write|apply_patch)$'
            cleaned.append(group)
        hooks[event] = cleaned
    writes[target] = json.dumps(config, ensure_ascii=False, indent=2) + '\n'
    if agents:
        adapter = 'Codex role: use available tools and active AGENTS.md. Paths in the shared role body refer to the invoked hns plugin root: Path(SKILL.md).parents[2]. Explicit user model choice wins; if the configured model is unavailable, report it without substitution.'
        for source in sorted((PLUGIN / 'agents').glob('*.md')):
            _, front, body = source.read_text().split('---', 2)
            name = 'hns-' + source.stem
            description = next(line.partition(':')[2].strip() for line in front.splitlines() if line.startswith('description:'))
            instructions = '\n\n'.join((body.strip(), adapter,
                'Preserve others’ changes. Reuse the parent analysis and valid verification evidence. Implementer defers test execution until integration; one verification owner records commands/results. Honor user quota/stop rules, unresolved pre-impl and BLOCK. Only REVISE allows at most two targeted rounds; two consecutive attempts without improvement stop. Reviewer/verifier/judge roles never edit production files. The author cannot dismiss findings; a separate judge adjudicates. No role grants tools, trust, permissions or model availability.'))
            text = MARKER + ' generated from common agents/' + source.name + '\n'
            text += f'name = {json.dumps(name)}\ndescription = {json.dumps(description)}\n'
            if source.stem == 'implementer': text += f'model = {json.dumps(implementation_model)}\n'
            text += 'developer_instructions = ' + json.dumps(instructions, ensure_ascii=False) + '\n'
            dest = project / '.codex/agents' / (name + '.toml')
            safe_path(project, dest)
            if dest.exists() and not dest.read_text().startswith(MARKER):
                raise ValueError(f'preserve unmanaged agent: {dest.name}')
            writes[dest] = text
    for dest, text in writes.items():
        atomic_write(dest, text)
    return [str(path.relative_to(project)) for path in writes]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True)
    parser.add_argument('--tier', choices=('reminder', 'feedback', 'enforce'), default='feedback')
    parser.add_argument('--agents', action='store_true')
    parser.add_argument('--implementation-model', default='gpt-6.1-sol')
    args = parser.parse_args()
    try:
        files = install(Path(args.project), args.tier, args.agents, args.implementation_model)
    except (ValueError, OSError) as exc:
        parser.exit(2, f'Installation stopped: {exc}\n')
    print(json.dumps({'installed': files, 'activation': 'Review exact definitions in Codex /hooks; trust is unchanged.'}, indent=2))

if __name__ == '__main__':
    main()

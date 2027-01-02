"""Bounded, local synthetic fixtures. No model/network calls or real config edits."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest

PLUGIN = Path(__file__).resolve().parents[1]

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

INSTALL = module('hns_install', PLUGIN / 'scripts/install-codex.py')
FE = module('hns_fe', PLUGIN / 'scripts/fe-design.py')
BRIDGE = module('hns_bridge', PLUGIN / 'templates/hooks/scripts/codex-hook.py')

class Fixtures(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='hns-fixture-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)

    def write(self, path, text):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
        return dest

    def hook(self, event, data=None, **env):
        payload = dict(cwd=str(self.root), hook_event_name=event, **(data or {}))
        result = subprocess.run(['python3', str(self.root / '.codex/hooks/hns/codex-hook.py'), event],
                                input=json.dumps(payload), text=True, capture_output=True,
                                cwd=self.root, env=dict(os.environ, **env))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout) if result.stdout.strip() else None

    def install(self, tier='enforce', agents=True):
        return INSTALL.install(self.root, tier, agents)

    def test_install_preserves_mixed_handlers_and_claude_config(self):
        sentinel = {'type': 'command', 'command': 'echo retained'}
        old = {'custom': True, 'hooks': {'PreToolUse': [{'matcher': 'Bash', 'custom': 7, 'hooks': [sentinel]}]}}
        self.write('.codex/hooks.json', json.dumps(old))
        self.write('.codex/config.toml', '# existing project config\n')
        self.write('.claude/settings.local.json', '{"keep": true}\n')
        self.write('.claude/hooks/hns/compile-changed.sh', 'preserve wrapper\n')
        self.write('.claude/hns-hooks.env', 'HNS_COMPILE_CMD="true"\nHNS_HOOK_TIER=enforce\n')
        protected = {str(f.relative_to(self.root)): f.read_bytes() for f in self.root.rglob('*') if f.is_file() and '.git' not in f.parts}
        self.install()
        config = json.loads((self.root / '.codex/hooks.json').read_text())
        mixed = config['hooks']['PreToolUse'][-1]
        mixed['hooks'].insert(0, sentinel)
        (self.root / '.codex/hooks.json').write_text(json.dumps(config))
        self.install()
        self.install()
        config = json.loads((self.root / '.codex/hooks.json').read_text())
        self.assertTrue(config['custom'])
        for event, groups in config['hooks'].items():
            managed = [h for g in groups for h in g['hooks'] if '/.codex/hooks/hns/codex-hook.py' in h.get('command', '')]
            self.assertEqual(len(managed), 1, event)
        self.assertEqual(sum(h == sentinel for g in config['hooks']['PreToolUse'] for h in g['hooks']), 2)
        for path, content in protected.items():
            if path != '.codex/hooks.json':
                self.assertEqual((self.root / path).read_bytes(), content, path)
        self.assertFalse(any('trust' in str(f) for f in self.root.rglob('*')))
        roles = list((self.root / '.codex/agents').glob('*.toml'))
        self.assertEqual(len(roles), 6)
        for role in roles:
            data = tomllib.loads(role.read_text())
            self.assertTrue(data['developer_instructions'])
            if role.stem == 'hns-implementer': self.assertEqual(data['model'], 'gpt-6.1-sol')
            else: self.assertNotIn('model', data)

    def test_install_rejects_unmanaged_collision_before_writes(self):
        self.write('.codex/agents/hns-verifier.toml', 'name="custom"\n')
        with self.assertRaisesRegex(ValueError, 'unmanaged'):
            self.install()
        self.assertFalse((self.root / '.codex/hooks.json').exists())
        self.assertFalse((self.root / '.codex/hooks/hns').exists())
        self.assertEqual((self.root / '.codex/agents/hns-verifier.toml').read_text(), 'name="custom"\n')

    def test_install_rejects_malformed_config_and_symlink(self):
        self.write('.codex/hooks.json', '{broken')
        with self.assertRaises(ValueError): self.install()
        (self.root / '.codex/hooks.json').unlink()
        with tempfile.TemporaryDirectory() as outside:
            (self.root / '.codex/hooks').symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'symlink'): self.install()
            self.assertEqual(list(Path(outside).iterdir()), [])

    def test_reinstall_preserves_existing_env_tier(self):
        self.write('.codex/hns-hooks.env', 'HNS_HOOK_TIER=feedback\nHNS_COMPILE_CMD="false"\n')
        self.install(tier='enforce')
        self.assertEqual(json.loads((self.root / '.codex/hooks.json').read_text())['hooks']['Stop'], [])
        self.assertIn('HNS_HOOK_TIER=feedback', (self.root / '.codex/hns-hooks.env').read_text())

    def test_explicit_agent_model(self):
        INSTALL.install(self.root, agents=True, implementation_model='explicit-user-model')
        data = tomllib.loads((self.root / '.codex/agents/hns-implementer.toml').read_text())
        self.assertEqual(data['model'], 'explicit-user-model')
        self.assertNotIn('model_reasoning_effort', data)

    def test_commit_compile_failure_success_and_non_commit(self):
        self.install()
        payload = {'tool_name': 'Bash', 'tool_input': {'command': 'git commit -m fixture'}}
        failure = self.hook('PreToolUse', payload, HNS_HOOK_TIER='enforce', HNS_COMPILE_CMD='false')
        self.assertEqual(failure['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertIsNone(self.hook('PreToolUse', payload, HNS_HOOK_TIER='enforce', HNS_COMPILE_CMD='true'))
        for command in ['echo "git commit -m fixture"', 'git status', 'git -C elsewhere commit -m x']:
            payload['tool_input']['command'] = command
            self.assertIsNone(self.hook('PreToolUse', payload, HNS_HOOK_TIER='enforce', HNS_COMPILE_CMD='false'))
        self.assertTrue(BRIDGE.is_git_commit('git commit -m "message with ; punctuation"'))
        self.assertFalse(BRIDGE.is_git_commit('git status && git commit -m x'))

    def test_claude_env_compile_fallback(self):
        self.write('.claude/hns-hooks.env', 'HNS_COMPILE_CMD="false"\n')
        self.install()
        result = self.hook('PreToolUse', {'tool_name': 'Bash', 'tool_input': {'command': 'git commit -m fixture'}})
        self.assertEqual(result['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_scope_warning_staged_fixture_only(self):
        self.install()
        self.write('build/fixture.txt', 'synthetic\n')
        subprocess.run(['git', 'add', '-f', 'build/fixture.txt'], cwd=self.root, check=True)
        result = self.hook('PreToolUse', {'tool_name': 'Bash', 'tool_input': {'command': 'git commit -am fixture'}}, HNS_HOOK_TIER='feedback', HNS_COMPILE_CMD='true')
        self.assertIn('build/fixture.txt', result['hookSpecificOutput']['additionalContext'])
        self.assertTrue((self.root / 'build/fixture.txt').exists())

    def test_session_and_precompact_schema(self):
        self.install()
        self.assertIsNone(self.hook('SessionStart', {'source': 'startup'}))
        self.write('docs/specs/synthetic/context/progress.md', 'fixture progress\n')
        result = self.hook('SessionStart', {'source': 'compact'})
        self.assertEqual(result['hookSpecificOutput']['hookEventName'], 'SessionStart')
        self.assertIn('현재 요청과 같은 작업', result['hookSpecificOutput']['additionalContext'])
        result = self.hook('PreCompact', {'trigger': 'auto'})
        self.assertIn('systemMessage', result)
        self.assertNotIn('hookSpecificOutput', result)
        self.assertNotIn('continue', result)

    def test_edit_patch_and_quoted_filename(self):
        self.install()
        target = "src/name';touch injected;'.ts"
        self.write(target, 'fixture\n')
        result = self.hook('PostToolUse', {'tool_name': 'apply_patch', 'tool_input': {'command': '*** Begin Patch\n*** Update File: ' + target + '\n@@\n-old\n+new\n*** End Patch'}}, HNS_HOOK_TIER='feedback', HNS_LINT_CMD='test -f {file} && false')
        self.assertEqual(result['hookSpecificOutput']['hookEventName'], 'PostToolUse')
        self.assertFalse((self.root / 'injected').exists())
        self.assertIsNone(self.hook('PostToolUse', {'tool_name': 'Bash', 'tool_input': {'command': 'echo x'}}, HNS_LINT_CMD='false'))

    def test_stop_conservative_success_and_recursion(self):
        self.install()
        blocked = self.hook('Stop', {'last_assistant_message': 'Tests passed.'})
        self.assertEqual(blocked['decision'], 'block')
        for message in ['Tests failed.', 'I will verify the build.', '구현 완료', '테스트 미실행', 'Tests passed? Please confirm.', '$ pytest\n3 passed\nTests passed.']:
            self.assertEqual(self.hook('Stop', {'last_assistant_message': message}), {}, message)
        self.assertEqual(self.hook('Stop', {'last_assistant_message': 'Tests passed.', 'stop_hook_active': True}), {})

    def test_fe_actual_package_discovery_exemptions_and_gates(self):
        self.write('sample-fe/package.json', json.dumps({'name': 'sample-fe', 'dependencies': {'react': '*'}, 'scripts': {'lint:ui-copy': 'node scripts/lint-ui-copy.mjs'}}))
        self.write('sample-fe/scripts/lint-ui-copy.mjs', '// gate\n')
        self.write('sample-fe/src/Example.tsx', '<img src="fixture.png" />\n')
        self.write('sample-fe/src/style.css', '/* fe-design-exempt: A-1 — fixture */\na {border-left: 4px solid red; transition: width 1s;}\n')
        self.write('sample-fe/node_modules/ignored/package.json', '{malformed')
        with tempfile.TemporaryDirectory() as outside:
            (self.root / 'sample-fe/src/escape').symlink_to(outside, target_is_directory=True)
            Path(outside, 'external.tsx').write_text('<img/>')
            report = FE.scan(self.root, 'sample-fe')
        self.assertEqual(report['packages'], ['sample-fe'])
        self.assertEqual(report['files'], 2)
        self.assertTrue(report['copy_gates'])
        self.assertNotIn('A-1', [f['rule'] for f in report['findings']])
        self.assertIn('E-6', [f['rule'] for f in report['findings']])
        self.assertIn('A-8', [f['rule'] for f in report['findings']])
        self.assertEqual(report['candidate_score'], 100 - 3 * report['counts']['FAIL'] - report['counts']['WARN'])
        self.assertTrue(all(f['line'] > 0 for f in report['findings']))
        self.assertIn('E-4 label association', report['manual_rules'])

    def test_fe_fix_viewport_only_preserves_directives_and_source(self):
        self.write('sample-fe/package.json', '{"dependencies":{"vite":"*"}}')
        html = self.write('sample-fe/index.html', '<meta name="viewport" content="width=device-width,user-scalable=no,initial-scale=1">\n<script>const x="user-scalable=no";</script>')
        source = self.write('sample-fe/src/config.ts', 'const x="user-scalable=no";')
        FE.scan(self.root, fix=True)
        self.assertIn('width=device-width, initial-scale=1', html.read_text())
        self.assertIn('const x="user-scalable=no"', html.read_text())
        self.assertIn('user-scalable=no', source.read_text())

    def test_fe_target_skips_hidden_worktrees_symlink_source_and_noop_fix(self):
        self.write('sample-fe/package.json', '{"dependencies":{"react":"*"}}')
        self.write('sample-fe/src/ok.tsx', '<img alt="fixture"/>')
        self.write('.hidden/work/sample-fe/package.json', '{malformed')
        self.write('separate/.git', 'gitdir: fixture')
        self.write('separate/sample-fe/package.json', '{malformed')
        report = FE.scan(self.root, 'sample-fe')
        self.assertEqual(report['packages'], ['sample-fe'])
        self.assertEqual(report['files'], 1)
        # No target also prunes hidden/nested repositories before reading manifests.
        self.assertEqual(FE.scan(self.root)['packages'], ['sample-fe'])
        html = self.write('sample-fe/index.html', '<meta NAME="viewport" content="width=device-width; initial-scale=1">')
        original = html.read_bytes()
        FE.scan(self.root, fix=True)
        self.assertEqual(html.read_bytes(), original)
        with tempfile.TemporaryDirectory() as outside:
            self.write('linked-fe/package.json', '{"dependencies":{"react":"*"}}')
            (self.root / 'linked-fe/src').symlink_to(outside, target_is_directory=True)
            Path(outside, 'external.tsx').write_text('<img/>')
            self.assertEqual(FE.scan(self.root, 'linked-fe')['files'], 0)

    def test_claude_shared_script_direct(self):
        script = PLUGIN / 'templates/hooks/scripts/commit-gate.sh'
        payload = json.dumps({'tool_input': {'command': 'git commit -m fixture'}})
        result = subprocess.run(['bash', str(script)], input=payload, text=True, capture_output=True,
                                env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root), HNS_HOOK_TIER='enforce', HNS_COMPILE_CMD='false'))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_kb_codex_local_env_read_only(self):
        vault = self.root / 'fixture-vault'
        self.write('fixture-vault/wiki/index.md', '# Fixture index\n')
        self.write('.codex/hns-hooks.env', 'HNS_KB_PATH="' + str(vault) + '"\n')
        before = (vault / 'wiki/index.md').read_bytes()
        result = subprocess.run(['bash', str(PLUGIN / 'skills/kb/kb-search.sh'), '--status'], text=True, capture_output=True,
                                env=dict(os.environ, HNS_PROJECT_DIR=str(self.root), HNS_RUNTIME='codex', HNS_KB_PATH=''))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('fixture-vault', result.stdout)
        self.assertEqual((vault / 'wiki/index.md').read_bytes(), before)

    def test_fe_empty_not_pass(self):
        self.write('empty-fe/package.json', '{"dependencies":{"react":"*"}}')
        result = subprocess.run(['python3', str(PLUGIN / 'scripts/fe-design.py'), str(self.root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)['files'], 0)

class Contracts(unittest.TestCase):
    def test_public_names_and_manual_policies(self):
        names = {p.parent.name for p in (PLUGIN / 'skills').glob('*/SKILL.md')}
        self.assertEqual(len(names), 25)
        policies = []
        for name in names:
            path = PLUGIN / 'skills' / name
            if 'disable-model-invocation: true' in (path / 'SKILL.md').read_text():
                policies.append(name)
                self.assertEqual((path / 'agents/openai.yaml').read_text(), 'policy:\n  allow_implicit_invocation: false\n')
        self.assertEqual(set(policies), {'init', 'doc-gen', 'setup-hooks', 'health-mode', 'audit', 'diet', 'gc', 'evolve'})

    def test_light_high_risk_and_block_contracts(self):
        start = (PLUGIN / 'skills/start/SKILL.md').read_text()
        self.assertIn('A query needs\nno additional HNS references', start)
        self.assertIn('**Small change**', start)
        self.assertIn('**Feature / high risk**', start)
        review = (PLUGIN / 'skills/spec-review/SKILL.md').read_text()
        self.assertIn('6개 전체', review)
        self.assertIn('진행 중단', review)
        self.assertIn('최대 2회', review)
        self.assertIn('심판', review)
        pipeline = (PLUGIN / 'references/feature-pipeline.md').read_text()
        self.assertIn('BLOCK stops immediately', pipeline)
        self.assertNotIn('BLOCK → 2', start)
        self.assertIn('--deep', (PLUGIN / 'skills/shape-spec/SKILL.md').read_text())

    def test_docs_default_read_only_and_no_fixed_test_counts(self):
        validate = (PLUGIN / 'skills/validate/SKILL.md').read_text()
        self.assertIn('`--docs`는 index·lock·문서를 쓰지 않는다', validate)
        for value in ['Kotest', 'Kafka', 'JavaLanguageVersion', 'ApiResponse<T>']:
            self.assertNotIn(value, validate)
        for path in ['agents/implementer.md', 'skills/create-tasks/SKILL.md']:
            text = (PLUGIN / path).read_text()
            self.assertNotIn('2–8', text)
            self.assertNotIn('16–34', text)

if __name__ == '__main__':
    unittest.main()

#!/usr/bin/env python3
"""Read-only deterministic candidate scan, not a visual/design-quality verdict."""
import argparse
import json
import os
from pathlib import Path
import re

EXCLUDE = {'.git', '.codex', '.claude', 'node_modules', 'dist', 'build', 'coverage', '.next', 'vendor'}
SUFFIXES = {'.tsx', '.jsx', '.css', '.ts', '.html'}
RULES = [
    ('A-1', 'FAIL', r'border-(?:left|right)\s*:\s*[2-9]px'),
    ('A-2', 'FAIL', r'(?:-webkit-)?background-clip\s*:\s*text'),
    ('A-4', 'FAIL', r'(?:transition|animation)[^;\n]*(?:bounce|elastic)'),
    ('A-5', 'WARN', r'background[^;\n]*(?:#000000\b|#000\b|rgb\(0,\s*0,\s*0\))'),
    ('A-6', 'WARN', r'font-family[^;\n]*(?:Inter|Roboto|Open Sans|Lato|Montserrat)'),
    ('A-8', 'FAIL', r'transition\s*:[^;\n]*(?:width|height|padding|margin)'),
    ('A-9', 'WARN', r'Powered by AI|AI-powered|✨\s*AI'),
    ('A-10', 'FAIL', r'(?:animation|box-shadow)[^;\n]*\bglow\b'),
    ('A-12', 'WARN', r'blur-3xl[^\n]*rounded-full|rounded-full[^\n]*blur-3xl'),
    ('B-2', 'WARN', r'font-size\s*:\s*\d+(?:\.\d+)?px'),
    ('B-3', 'WARN', r'line-height\s*:\s*(?:0\.\d+|1(?:\.[0-2]\d*)?)(?:\s*[;}]|\s*$)'),
    ('B-6', 'FAIL', r'user-scalable\s*=\s*no'),
    ('C-1', 'WARN', r'(?:color|background)[^;\n]*#(?:333|666|999|ccc|808080|a0a0a0)\b'),
    ('D-1', 'WARN', r'z-index\s*:\s*9{3,}\b'),
    ('E-1', 'FAIL', r'outline\s*:\s*(?:none|0)(?:\s*[;}]|\s*$)'),
]

def walk_files(root):
    if root.is_symlink():
        return
    for directory, dirs, files in os.walk(root, followlinks=False):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE and not d.startswith('.')
                         and not (base / d).is_symlink() and not (base / d / '.git').exists())
        for name in sorted(files):
            file = base / name
            if not file.is_symlink():
                yield file

def discover(root, target=None):
    packages = []
    direct = root / target if target else None
    if direct and direct.is_dir() and not direct.is_symlink() and direct.resolve().is_relative_to(root) and (direct / 'package.json').is_file():
        manifests = [direct / 'package.json']
    else:
        manifests = (file for file in walk_files(root) if file.name == 'package.json')
    for manifest in manifests:
        rel = manifest.relative_to(root)
        if any(part in EXCLUDE for part in rel.parts) or manifest.is_symlink():
            continue
        data = json.loads(manifest.read_text())
        deps = set(data.get('dependencies', {})) | set(data.get('devDependencies', {}))
        folder = manifest.parent
        if not (deps & {'react', 'vue', 'svelte', 'next', 'vite', '@angular/core', 'astro'} or
                (folder / 'src').is_dir() and any(f.suffix == '.tsx' for f in walk_files(folder / 'src'))):
            continue
        if target and target not in {folder.name, str(folder.relative_to(root)), data.get('name')}:
            continue
        packages.append((folder, data))
    return packages

def scan(root, target=None, fix=False):
    findings, files, gates = [], set(), []
    packages = discover(root, target)
    for folder, package in packages:
        gates.extend({'cwd': str(folder.relative_to(root)), 'script': name, 'command': command}
                     for name, command in package.get('scripts', {}).items()
                     if re.search(r'(?:ui[-:]?copy|copy[-:]?lint)', name, re.I))
        for gate in sorted((folder / 'scripts').glob('lint-ui-copy.*')):
            gates.append({'cwd': str(folder.relative_to(root)), 'path': str(gate.relative_to(root))})
        candidates = list(walk_files(folder / 'src')) if (folder / 'src').is_dir() else []
        candidates += [folder / 'index.html']
        for file in sorted(candidates):
            if (not file.is_file() or file.is_symlink() or file.suffix not in SUFFIXES or
                    any(x in EXCLUDE for x in file.relative_to(folder).parts) or file in files):
                continue
            files.add(file)
            source = file.read_text()
            if fix and file.suffix == '.html':
                # Alter only viewport meta content. Keep separators between all
                # remaining directives and never touch JS/CSS/text literals.
                def viewport(match):
                    tag = match.group()
                    if not re.search(r'\bname\s*=\s*([\'"])viewport\1', tag, re.I):
                        return tag
                    def content(value):
                        if not re.search(r'(?:^|[,;])\s*user-scalable\s*=\s*no\s*(?:$|[,;])', value.group(2), re.I):
                            return value.group(0)
                        directives = re.split(r'[,;]', value.group(2))
                        kept = [d.strip() for d in directives if not re.fullmatch(r'\s*user-scalable\s*=\s*no\s*', d, re.I)]
                        return 'content=' + value.group(1) + ', '.join(kept) + value.group(1)
                    return re.sub(r'\bcontent\s*=\s*([\'"])(.*?)\1', content, tag, flags=re.I | re.S)
                changed = re.sub(r'<meta\b[^>]*>', viewport, source, flags=re.I | re.S)
                if changed != source:
                    file.write_text(changed)
                    source = changed
            exemptions = set(re.findall(r'fe-design-exempt:\s*([A-H]-\d+)\s*(?:—|-)\s*\S', source))
            def add(rule, severity, offset, context='candidate; confirm against project rules'):
                if rule not in exemptions:
                    findings.append({'rule': rule, 'severity': severity,
                                     'file': str(file.relative_to(root)),
                                     'line': source.count('\n', 0, offset) + 1,
                                     'context': context})
            for rule, severity, pattern in RULES:
                for match in re.finditer(pattern, source, flags=re.I):
                    add(rule, severity, match.start())
            for match in re.finditer(r'<img\b[^>]*>', source, re.I | re.S):
                if not re.search(r'\balt\s*=', match.group(), re.I) and '{...' not in match.group():
                    add('E-6', 'FAIL', match.start())
            blurs = list(re.finditer(r'backdrop-filter\s*:\s*blur', source, re.I))
            if len(blurs) >= 3:
                add('A-7', 'WARN', blurs[0].start())
            if re.search(r'\b(?:animation|transition)\s*:', source) and 'prefers-reduced-motion' not in source:
                add('G-1', 'WARN', 0, 'reduced motion may be defined in another file')
    counts = {severity: sum(f['severity'] == severity for f in findings) for severity in ('FAIL', 'WARN', 'INFO')}
    return {'packages': [str(f.relative_to(root)) for f, _ in packages], 'files': len(files),
            'findings': findings, 'counts': counts,
            'candidate_score': max(0, 100 - counts['FAIL'] * 3 - counts['WARN']),
            'copy_gates': gates, 'manual_review': 'required unless --auto-only; no visual quality score',
            'manual_rules': ['A-3 palette context', 'A-11 repeated rounding', 'B-1 body font size', 'B-4 text width', 'B-5 heading order', 'C-2 contrast', 'C-3 color-only status', 'C-4 dark mode', 'D-2 spacing tokens', 'D-3 nested cards', 'D-4 gap', 'E-2 states', 'E-3 touch size', 'E-4 label association', 'E-5 button hierarchy', 'F-1 mobile layout', 'F-2 hover reliance', 'F-3 safe area', 'G-2 easing intent', 'H-3 copy versus behavior']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.')
    parser.add_argument('--target')
    parser.add_argument('--auto-only', action='store_true')
    parser.add_argument('--fix', action='store_true')
    args = parser.parse_args()
    report = scan(Path(args.root).resolve(), args.target, args.fix)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['packages'] and report['files'] else 1

if __name__ == '__main__':
    raise SystemExit(main())

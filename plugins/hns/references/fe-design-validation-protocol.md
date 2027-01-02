# FE design validation protocol

The executable pattern rules, candidate score and package discovery are defined
in `scripts/fe-design.py`. Run locally through validate-fe-design; do not copy
regex tables or independently recompute scores in prompts.

Use project DESIGN.md, design/copy conventions and existing gates as authority.
Every confirmed finding needs file:line, relevant project rule and a code snippet.
Candidates can be false positives; contrast, labels and behavior need context.
The candidate score counts scanner hits, not visual fidelity or completeness.
Exemptions require a rule identifier and reason. --fix implements only the
explicitly supported viewport fix. Human-readable copy retains H-1/H-2/H-3 checks
in the skill. Actual package directories come from package.json/dependencies and
source trees rather than guessed frontend/ directory names.

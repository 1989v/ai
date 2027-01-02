# Feature pipeline

1. `hns:shape-spec`: ask only unresolved decisions, reuse code and prior answers.
2. `hns:write-spec`: requirements, scope, ACs and open questions in spec.md.
3. Check applicable project ADR rules. Required ADRs precede implementation;
   conflicts stop for a decision. Do not ask to waive a mandatory project rule.
4. `hns:spec-review`: independent risk-relevant dimensions, then verdict judge.
   Maintained BLOCK stops immediately. REVISE only: at most two targeted rounds.
5. `hns:create-tasks`: dependencies, ownership, AC-based tests, concrete checks.
6. Confirm implementation only if this scope has not already been approved.
   Use Task-Group by default; parallel/Step only when their benefit is concrete.
7. `hns:implement-tasks`: analyze once, integrate all groups, one verification
   owner. Code validation, drift and docs checks share this evidence; do not run
   them again at the end of start. Mandatory checks still apply to --no-validate.
8. Report changed scope, command/result evidence, independent verdict and remaining
   limitations. `--wrapup` invokes hns:wrapup only when requested.

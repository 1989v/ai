# Shared work and verification contract

- Analyze existing code/dependencies once and hand over the summary, file
  ownership and API contracts. Recheck only changed context or a new failure.
- Reuse relevant loaded project docs, glossary and KB results. Search a configured
  read-only KB once per question/topic; read at most three relevant pages. Search
  again only for a new decision not covered by the prior result. Never write KB.
- Before work, record minimum checks, expected evidence and attempt limit. Honor
  stricter user/project stop conditions. If actual remaining quota is below the
  user's threshold, stop all loops/workers, preserve files and pending checks;
  never estimate a quota. If unknown, report that and do not start long loops.
- Reuse explicit scope approval; do not ask again per group. Stop for unresolved
  `pre-impl`, scope/design expansion, project-required ADR conflict or maintained
  BLOCK. A BLOCK stops immediately; only REVISE may be corrected and reviewed,
  at most twice. Two consecutive attempts without demonstrated improvement stop
  the loop; re-scoring, a new agent or a new session does not reset the counter.
- Tests follow acceptance criteria, failures and regression risk, without fixed
  counts. Preserve tests; never weaken assertions to pass. A pure documentation
  edit needs relevant documentation checks, not an unrelated full build.
- During implementation, write focused tests but defer their execution until the
  complete requested change is integrated, unless a mandatory project check or a
  concrete new blocker requires earlier execution. Record `implemented; awaiting
  integrated verification`; do not claim verified completion for an untested step.
- Designate one integrated verification owner. Plan commands from project gates,
  ACs and changed dependencies. Reuse evidence for the same code, environment,
  command and scope. Store command, result lines, exit code, revision/diff identity
  and scope. Re-run only after relevant edits, integration changes or insufficient
  evidence; compaction, role handoff and a new session alone do not invalidate it.
- Do not let a start/verify/validate/verifier wrapper run the same checks again.
  A missing command is UNVERIFIED, not PASS; `--no-validate` skips optional extra
  validation only and cannot waive mandatory checks or invent success evidence.
- High-risk changes require a fresh independent reviewer using diff, spec,
  relevant standards and `docs/checks/`. Findings go to an independent verdict
  judge; the author never dismisses them. No reviewer capability means stop this
  gate. Ordinary lint and mechanical checks are not independent review.
- Preserve approval, privacy, publishing and computer-use gates. HNS does not
  automatically authorize tools, external transmission or deployment.

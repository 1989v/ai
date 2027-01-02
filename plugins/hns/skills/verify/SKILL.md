---
name: verify
description: Use when implementation needs evidence for its acceptance criteria.
argument-hint: "[spec path]"
---

# /hns:verify

Read [runtime](../../references/runtime.md) and the [verification contract](../../references/work-contract.md).
Input: spec path or clearly bounded change. Output: command/result evidence in
`verifications/final-verification.md` (link from status.md), or a scoped report
when no spec exists.

1. Read applicable project instructions, standards and ACs. Discover the existing
   lint/build/test/architecture/copy gates from project docs and build files.
2. Compare code, environment and scope with prior evidence. Reuse valid results;
   state why any needed result is stale or missing before running it again.
3. One owner runs the minimum relevant mandatory checks plus AC/regression checks.
   Record commands, exit status, exact result lines, revision/diff and scope.
4. FAIL blocks a verified-success claim; missing/unexecuted checks are UNVERIFIED.
   Fix only the authorized problem and rerun affected checks within stop limits.
5. A required independent review remains separate from execution evidence. Pass
   its findings to the verdict judge; maintained BLOCK stops immediately.

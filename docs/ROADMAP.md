# SafeStop roadmap

The first prototype keeps the name SafeStop and the installation down to
[one file](../skills/safestop/SKILL.md). The original concept is preserved
in the [idea log](IDEAS.md).

## Phase 0 — Preserve the idea
- [x] Record original motivation and discussions (2026-12-28).
- [x] Document desired proactive wrap-up behavior.
- [x] Separate feasible Skill instructions from unavailable host signals.

## Phase 1 — Research
- [x] Review [skill formats and host support](FEASIBILITY.md).
- [x] Distinguish host-visible budget signals from information a skill can use.
- [x] Define [safety and recovery acceptance criteria](../evals/README.md).
- [x] Choose the prototype name and instruction-only scope.

## Phase 2 — Minimal prototype
- [x] Draft and validate `SKILL.md`. Check local Codex discovery.
- [x] Specify checkpoint cadence and safe-stop triggers.
- [x] Specify the handoff format and resume verification.
- [x] Walk through code-editing and file-management workflows.

## Phase 3 — Evaluation
- [x] Simulate interrupted writes to a data file and a checkpoint.
- [x] Record [guided outcomes and text sizes](../evals/README.md).
- [x] Document limitations and examples.
- [ ] Compare fresh-session recovery with and without the skill across repeated
      trials. Record lost work, unsafe actions, elapsed time and total tokens.
- [ ] Test real warning delivery and abrupt session termination in multiple
      hosts. Report the exact clients and versions tested.

Optional host integrations remain an open question. Any future experiment
should preserve the standalone skill and document signal provenance.

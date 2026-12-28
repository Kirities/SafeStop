# Feasibility and limitations

## What a pure Skill can plausibly do

- Instruct an agent to split tasks into bounded, verifiable phases.
- Request periodic checkpoint and handoff notes while it is still running.
- Define a graceful wrap-up procedure triggered by **observable** limits, explicit user deadlines, or task milestones.
- Discourage new risky operations during wrap-up.
- Require state verification when resuming.

## What it cannot guarantee

- Reading ChatGPT's actual five-hour remaining allowance without a host-provided signal.
- Knowing exactly when the next model call will be blocked.
- Executing after the host has stopped the agent.
- Atomicity or rollback of arbitrary file writes and external commands.
- Stopping external processes automatically merely because model generation stopped.
- Preserving all unsaved reasoning or context.

## Research directions

1. **Pure instruction-only baseline:** Can checkpoint-first rules materially improve resumability?
2. **Budget-aware optional mode:** What reliable signals, if any, are exposed by different hosts?
3. **Failure testing:** Interrupt an agent between stages and during writes; measure recoverability and data integrity.
4. **Cost/overhead:** Compare checkpoint frequency with added tokens and time.

## Terminology

- **Graceful wrap-up:** Work performed *before* execution ends.
- **Checkpoint:** A verified, durable record of a completed stage.
- **Handoff:** A readable summary of the state and next actions.
- **Recovery:** Re-inspection and continuation after an interruption.

No technical design is finalized as of 2026-12-28.

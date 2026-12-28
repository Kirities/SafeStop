# Idea log — 2026-12-28

## Origin

The initial question: when a model hits a five-hour usage cap during a long-running task, does it abruptly stop, and could that harm files or ongoing work?

This led to a proposed skill tentatively named **SafeStop** (name provisional; alternatives welcome), initially described as “安全停止”.

## Core product intuition

The key is **proactive stage-level wrap-up when remaining capacity is getting low**, not merely recovery after an interruption.

Desired sequence:
- Detect credible signs of approaching a resource or session limit.
- Switch from normal execution to a dedicated **safe wrap-up mode**.
- Do not begin new long or destructive steps.
- Finish or safely leave the current atomic stage, where possible.
- Record verified work, modified files, uncommitted Git changes, running processes if observable, and unfinished steps.
- Leave a concise, actionable continuation note.

## Design possibilities discussed (not decisions)

**Predictive Stop:** Use remaining quota, token budget, context budget, or time if the environment exposes reliable information. Example thresholds of 20% and 5% were used only as illustrations, **not real accessible ChatGPT quota values**.

**Continuous Safety / Checkpoint-first:** When the limit cannot be read, break work into small stages and create frequent lightweight checkpoints so unexpected interruptions lose less work.

**Handoff / Recovery:** Provide a short resume document with current state, what was verified, risks, and the next action; verify reality on restart instead of blindly trusting the handoff.

**Skill-only priority:** Favor a single portable SKILL.md and instructions, with no required daemon, scripts, hooks, or external API. Runtime integrations are a possible research topic, not an agreed dependency.

## Unresolved questions

- Can any supported host expose trustworthy remaining session quota or context budget to the model?
- What signals can a pure Skill actually observe, without hallucinating its own remaining budget?
- How often should checkpoints occur without excessive token or time cost?
- How should the skill behave during a partially completed file write or command?
- What is a minimal, cross-platform handoff format?
- How can the project demonstrate benefits without promising guaranteed safe shutdown?
- Which name is most memorable and distinctive?

This document preserves the initial thinking without locking in an implementation.

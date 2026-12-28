# SafeStop

**A graceful stopping and handoff skill for AI agents.**

> Concept record — 2026-12-28. This is an idea under exploration, not a working safety guarantee.

## Why this exists

Long-running AI agents can hit usage limits, context limits, output limits, interruptions, or other execution boundaries while editing code, files, and projects. A sudden stop can leave unfinished work, unclear state, or risky partial changes.

**Original idea:** Build a lightweight, easy-to-install, **pure Skill** that encourages an agent to detect when it may need to stop, stop starting new work, organize progress, perform stage-level wrap-up, and leave a clear handoff for the next session.

## Desired behavior

1. Work in small, verifiable stages.
2. If a reliable budget/limit signal is available, start graceful wrap-up *before* the limit.
3. Otherwise, maintain lightweight checkpoints throughout work rather than waiting for a warning.
4. During wrap-up: avoid new risky operations, preserve verified progress, note pending changes, and write a recovery handoff.
5. On resumption: inspect the actual state before continuing.

## Important limitation

A plain Skill **cannot assume access to ChatGPT's five-hour remaining usage allowance**. The model may not receive any exact remaining quota or advance stop signal. Instructions alone cannot run after execution is cut off, ensure atomic file writes, or guarantee a clean shutdown.

This project must not claim to predict quota exhaustion or prevent all damage. Any budget-aware trigger depends on information the host environment actually exposes.

## Status

**Concept / Research.** No final architecture or implementation has been selected. We prefer pure Skill portability and minimal installation friction, while exploring what can be achieved without external scripts, hooks, or services.

See [Ideas](docs/IDEAS.md), [Feasibility](docs/FEASIBILITY.md), and [Roadmap](docs/ROADMAP.md).

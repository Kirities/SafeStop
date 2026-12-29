<h1 align="center">
  <img src="assets/safestop-lockup.svg" alt="SafeStop" width="144">
</h1>

<p align="center">
  <strong>Pause here. Pick up here.</strong><br>
  A single-file skill for AI agents to checkpoint work, hand off and resume.
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="skills/safestop/SKILL.md">Read the skill</a> ·
  <a href="evals/preview.md">Example handoff</a>
</p>

An export stops halfway through the second batch. The newest note says
`complete`, but it ends mid-sentence. Which files can the next session trust?

SafeStop asks the agent to find the last intact checkpoint, confirm that the
old writer has exited, and compare the results with their sources. The agent
can then keep the verified first batch and finish just the missing work.

## Install

Choose your client and place [SKILL.md](skills/safestop/SKILL.md) at the
matching path. The [safestop folder](skills/safestop/) is the entire skill.
It needs no dependencies, hooks or background services.

| Client | File path from the project root | How to invoke |
| --- | --- | --- |
| Codex CLI | `.agents/skills/safestop/SKILL.md` | `$safestop` |
| Claude Code | `.claude/skills/safestop/SKILL.md` | `/safestop` |
| GitHub Copilot with agent skills | `.github/skills/safestop/SKILL.md` | Ask to use the `safestop` skill |

Restart the client if the skill doesn't appear. Local Codex discovery was
tested. Other clients and cloud environments may have different skill policies.

For a client that imports ZIP files, package just the skill from a checkout
containing it. Run this from the repository root, choosing an unused output name.

```sh
git archive --format=zip --output=../safestop.zip HEAD:skills safestop
```

## Try a handoff

In a test project, use the following Codex prompts in **two chats with the
same workspace**. Adjust the invocation for your client.

**First chat**

> $safestop Inspect the top-level layout. Hand off before looking up the test
> command. Write only private notes in `.safestop/demo/`.

**New chat**

> $safestop Resume from `.safestop/demo/`. Recheck the layout, then find the
> documented test command and cite its source. Do not run tests or change files.

To explore the interrupted export, download or clone this repository and open
[`docs/guide.html`](docs/guide.html) locally. Choose **Interrupt** and open
`0002.md`. The walkthrough uses built-in samples and works offline.

## When to stop

| Situation | Agent behavior |
| --- | --- |
| No reliable warning | Work in small batches. Checkpoint after verification and before risky steps. |
| Handoff request, credible warning or approaching deadline | Defer new work. Reserve time for checks and save a handoff if permitted. |
| Immediate stop or no more tool calls | Make no further calls, even to write a note. |
| Resume | Treat the note as evidence. Verify current files, Git changes, jobs and side effects before acting. |

With permission, the agent writes a new numbered Markdown note under
`.safestop/<task>/`. Each note records the goal, verified results, current
state, open risks and next check. Keep this folder private and out of commits.
If a safe write isn't possible, the agent can give an unsaved chat summary.

## Limits of this prototype

SafeStop has no built-in access to ChatGPT's remaining five-hour allowance.
It cannot run after a cutoff, guarantee atomic writes or automatically stop
external processes. Recovery depends on which files and records survive.
See [feasibility and host support](docs/FEASIBILITY.md).

[Recovery exercises](evals/README.md) · [Roadmap](docs/ROADMAP.md) · [Original idea](docs/IDEAS.md)

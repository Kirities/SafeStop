# Feasibility and limitations

## What the prototype can observe

SafeStop uses a single [Agent Skills](https://agentskills.io/specification)
directory named `safestop`. Its `SKILL.md` contains a name, description and
instructions. It requests no tools or privileges. The agent can use only
information and actions its host makes available in that run.

### Host documentation reviewed on 2026-12-29

| Surface | What is documented | Consequence for SafeStop |
| --- | --- | --- |
| [OpenAI skills](https://developers.openai.com/codex/skills/) | Codex can discover local skills in `.agents/skills`. Standalone skill availability depends on the client. | Invoke the skill explicitly for a trial. Copying a folder to one machine does not install it on every client. |
| [ChatGPT and Codex usage](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) | The user can inspect usage in settings or with `/status` in Codex CLI. Windows vary by plan. | A user-visible meter does not establish what the model can read. Never assume a universal five-hour allowance. |
| [Codex App Server](https://developers.openai.com/codex/app-server/) | Clients can receive `account/rateLimits/updated` or request `account/rateLimits/read`. An active thread has separate token usage events. | A host could supply a current, scoped warning. The skill does not call account APIs. Context usage and account limits measure different things. |
| [Claude Code skills](https://code.claude.com/docs/en/skills) and [status line](https://code.claude.com/docs/en/statusline) | The CLI supports project skills. Optional rate-limit and context fields can be supplied to a status-line command. | The status-line command is a separate consumer. The skill does not assume access to its input. |
| [GitHub Copilot skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | Supported clients can load project skills from several locations including `.github/skills`. | Folder support suffices to try the format. It says nothing about warning delivery. |

Only local Codex discovery was checked directly. The other entries describe
documentation, and support can change. See the [trial notes](../evals/README.md).

### When a signal is useful

If a user sets a threshold, the reading must be current and match the
relevant account, resource, window and units. A reset timestamp alone cannot
say how much work will fit. Even a reliable percentage cannot predict the cost
of the next action. When information is missing, continue in bounded stages.

With a known clock and a deadline, compare the remaining time to the next
stage **plus verification and handoff**. For example, one minute cannot
accommodate a five-minute export. Save a [handoff](../evals/preview.md) if
permitted. A hard stop takes priority over any final write.

## What a pure Skill can do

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

## What survives an interruption

Only records actually retained by the host are available next time. Numbered
files keep an earlier checkpoint available when a later write is interrupted.
The final marker can reveal a missing tail. A complete-looking record can
still be inaccurate, stale or malicious. Verify current files and external
effects before continuing.

Local notes can be lost with an ephemeral workspace. A dot-prefixed folder
can still be included by Git, sync clients and archives. Choose a private
location, exclude it from what you share, or use chat only. The skill never
needs credentials, a background service, hooks or an account integration.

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

The [original questions](IDEAS.md) remain the starting point for further trials.

---
name: tmux-peer-agent
description: Delegate reviews, tasks, or supervised long-running goals to a peer agent in tmux.
---

# Tmux Peer Agent

## Choose a mode

- `review` (default) asks for a read-only critique of a plan or design.
- `task` delegates bounded work in the shared worktree.
- `goal` pairs Codex and AGY for a long-running native goal. The requester owns tracking and independent acceptance. Follow [Supervised goals](references/goals.md).

## Dispatch

Run from the delivery worktree. Use the absolute path to this skill directory for `<skill-dir>`. The script stores each round's brief and result under `.peer-agent/<session>/` in the Git root and adds that directory to the local Git exclude file.

```bash
python3 <skill-dir>/scripts/peer_agent.py send --mode task --session <slug> --message-file - <<'BRIEF'
<deliverable, files the peer owns, acceptance check>
BRIEF
python3 <skill-dir>/scripts/peer_agent.py wait --session <slug>
```

The script appends the peer's reporting protocol. Reuse the session slug for follow-ups. Use an explicit slug when waiting on concurrent sessions.

For review and task, Codex defaults to Claude Code. Claude Code and AGY default to Codex. A request for Gemini selects `--agent agy`. When the user names a pane, use `--pane <target>` and preserve its session and model. Outside tmux, supply `--target` or `--pane`. A fresh session can use `--new-pane` to skip automatic reuse of an idle marked pane. Launch overrides use `PEER_AGENT_CODEX_CMD`, `PEER_AGENT_CLAUDE_CMD`, or `PEER_AGENT_AGY_CMD` and must start an interactive CLI.

## Review

Give the peer the material to inspect, the questions to resolve, and any settled decisions. Check each blocker or major finding against the code. Mark it ACCEPTED with the fix, REJECTED with evidence, or DEFERRED with the decision the user needs to make. Edit code only when the user authorized it.

On REVISE, return the decisions and changed files in the same session. Report minor findings at handoff. Stop on APPROVE, BLOCKED, only deferred items, repeated disagreement without new evidence, or three rounds unless the user set another limit.

## Task

Give the peer exclusive ownership of the named files until its report arrives. Check its diff and run the acceptance command yourself. For PARTIAL or failed verification, send the failing case and expected result in the same session and identify work already accepted. Stop after verified delivery, a blocker requiring the user, or three rounds.

## Waiting and intervention

| `wait` exit | Requester action |
| --- | --- |
| 0 | Read the result and apply the mode's acceptance rules. |
| 2 | Inspect the error, including whether the pane still exists. |
| 3 | Check progress and wait again if work continues. |
| 4 | The pane went idle without a result. Read its tail for a question, permission prompt, or human intervention before sending more input. |
| 5 | The report header is invalid. Treat the round as unfinished. |

Use `peek --session <slug>` to read the pane at any time. The user's instructions in the peer pane take precedence.

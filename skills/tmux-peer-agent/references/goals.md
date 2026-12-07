# Supervised goals

Start from either Codex or AGY. The requester owns acceptance and the peer owns delivery. Use the same outcome and acceptance check in the requester's goal and the first nonblank line of the delivery brief. The script uses that line to open every peer goal, including correction rounds. If success is unclear, use `define-goal` to sharpen the objective before dispatch. Ask only when the missing detail changes the outcome or its verification.

## Dispatch

Use the requester's current native goal if it covers supervision. In Codex, create the acceptance objective with the native goal tool when the user requests a goal. In AGY, the user can start the workflow directly with `/goal Use tmux-peer-agent to delegate <outcome> to Codex and independently verify <acceptance check>`. If native activation is unavailable in the current requester session, disclose that and supervise in the active session. Preserve any unrelated active goal.

From the delivery worktree, pass the task brief on stdin:

```bash
python3 <skill-dir>/scripts/peer_agent.py send --mode goal --session <slug> --message-file - <<'BRIEF'
<Outcome> is complete when <check in the target environment> produces <expected result>.
<Worktree, scope, constraints and authorized external actions>.
BRIEF
```

Goal mode chooses AGY for a Codex requester and Codex for an AGY requester. First dispatch opens a fresh pane unless the user selected one. For a selected pane, inspect its current goal, working directory and pending input first. Resolve an unrelated active goal or a human takeover before dispatch. Check the pane after sending: confirm that the CLI accepted the goal and started on the intended request. If dispatch was interrupted, inspect the recorded request, report and pane before retrying.

## Track

Use the user's interval, default 10 minutes. Choose the wake-up mechanism available to the requester:

- **Codex:** run `peer_agent.py wait --session <slug>` through the shell tool. Pass `--timeout <seconds>` for a custom interval. Keep the yielded command attached to the active turn and collect its result. A report or idle pane can return early. Timeout is a checkpoint. The shell command cannot restart a closed requester.
- **AGY:** schedule one native reminder for the interval. Include the session slug, worktree, and the specific result to inspect next. On wake, inspect the current round report and pane. Schedule the next reminder after this inspection if work remains. When native scheduling is unavailable, use the attached wait above.

Inspect the actual artifact or running verification alongside `peek --session <slug>`. Healthy progress needs no message. For an idle pane, determine whether the peer needs input, stopped at a permission prompt, or received newer human instructions. Only resolve blockers inside the user's scope. Respect human overrides.

For an unfinished native goal, supply the missing fact or correction in the same pane, keeping the existing round and report path. On Codex, if the goal remains stalled after the clarification, submit `/goal resume` as a separate command. On AGY, answer in the existing conversation and inspect whether work continues. If its goal has ended, issue a fresh scoped goal for the remaining work. Confirm resumption by observing new work on the correction or an active goal indicator. A sent keystroke alone proves only delivery.

## Accept or return

Read the actual changes in the delivery worktree and run an independent check against the original acceptance criteria. Check the diff against the applicable AGENTS.md instructions and referenced design principles. If the peer kept an extra layer, inspect what failed when it was removed. Treat a report or native completion indicator as a request for acceptance. A report can arrive while the CLI is finishing its turn. Wait for the peer to return to its prompt before sending feedback. If a finished goal needs another correction, use `send --mode goal` with the same session and a feedback brief containing the failing case, evidence, and expected result. Each send starts a native delivery goal for that round; preserve work already accepted.

Continue while an authorized step advances the original goal. The ordinary task mode's three-round limit applies only to ordinary tasks. At acceptance, close the requester's native goal and report the verified outcome and remaining limitations. For a genuine human decision, report the blocker and what would resume the work.

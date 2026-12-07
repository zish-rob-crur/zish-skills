"""Routing and terminal-state regressions for supported peer agents."""
import importlib.util
import io
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "peer_agent", Path(__file__).resolve().parents[1] / "scripts" / "peer_agent.py"
)
peer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(peer)


class AgentSupportTests(unittest.TestCase):
    def test_process_and_pane_detection(self):
        for command, agent in [
            ("/opt/bin/agy --continue", "agy"),
            ("node /opt/bin/codex", "codex"),
            ("/opt/claude/versions/2.1.272", "claude"),
            ("python3 unrelated.py", None),
        ]:
            with self.subTest(command=command):
                self.assertEqual(peer.command_agent(command), agent)
        for command, agent in [("agy", "agy"), ("codex", "codex"),
                               ("2.1.272", "claude"), ("zsh", None)]:
            self.assertEqual(peer.pane_agent(command), agent)

    def test_agy_busy_is_not_reused(self):
        panes = "%2\tagy\tagy\t/tmp\n%3\tagy\tagy\t/tmp"
        with patch.object(peer, "tmux", return_value=panes), patch.object(
            peer, "capture", side_effect=["Generating...\nesc to cancel", "? for shortcuts"]
        ):
            self.assertEqual(peer.find_idle_pane("agy", Path("/tmp"), "%1"), ("%3", ["%2"]))

    def test_submit_refuses_busy_agy_before_pasting(self):
        with patch.object(peer, "pane_info", return_value={"in_mode": "0"}), patch.object(
            peer, "capture", return_value="Generating...\nesc to cancel"
        ), patch.object(peer, "tmux") as tmux:
            with self.assertRaises(SystemExit) as error:
                peer.submit("%2", "brief", Path("/unused/result"))
            self.assertEqual(error.exception.code, 2)
            tmux.assert_not_called()

    def test_launch_uses_agy_override(self):
        with patch.dict(peer.os.environ, {"PEER_AGENT_AGY_CMD": "agy --model example"}), patch.object(
            peer, "wait_for", return_value=True
        ), patch.object(peer, "capture", return_value="? for shortcuts"), patch.object(
            peer.time, "sleep"
        ), patch.object(peer, "tmux") as tmux:
            peer.start_agent("%2", "agy")
            tmux.assert_any_call("send-keys", "-t", "%2", "-l", "agy --model example")
            tmux.assert_any_call("send-keys", "-t", "%2", "Enter")

    def test_goal_round_trip_for_both_requesters(self):
        for caller, worker in [("codex", "agy"), ("agy", "codex")]:
            with self.subTest(caller=caller), tempfile.TemporaryDirectory() as scratch:
                root = Path(scratch)
                args = peer.parse_args(["send", "--mode", "goal", "--session", "check",
                                        "--message-file", "-", "--target", "%1"])
                info = {"command": worker, "in_mode": "0"}
                with patch.object(peer, "project_root", return_value=root), patch.object(
                    peer, "caller_agent", return_value=caller
                ), patch.object(peer, "resolve_pane", return_value="%1"), patch.object(
                    peer, "pane_info", return_value=info
                ), patch.object(peer, "split_largest_pane", return_value="%2") as split, patch.object(
                    peer, "tmux"
                ), patch.object(peer, "submit") as submit, patch.object(
                    peer, "capture", return_value=""
                ), patch("sys.stdout", new_callable=io.StringIO):
                    objective = "Produce a receipt that passes the byte comparison."
                    for n, brief in enumerate([f"\n{objective}\nWork in this directory.", "Correct the last line"], 1):
                        with patch("sys.stdin", io.StringIO(brief)):
                            self.assertEqual(peer.cmd_send(args), 0)
                        directory = root / ".peer-agent/check"
                        state = peer.load_state(directory)
                        self.assertEqual((state["agent"], state["pane"], state["round"]), (worker, "%2", n))
                        pane, command, report = submit.call_args.args
                        self.assertEqual(pane, "%2")
                        self.assertTrue(command.startswith(f"/goal {objective} "))
                        self.assertEqual(len(command.splitlines()), 1)
                        self.assertTrue(submit.call_args.kwargs["slash_command"])
                        request = directory / f"round-{n}.request.md"
                        self.assertIn(str(request), command)
                        self.assertIn(brief, request.read_text())
                        if n == 2:
                            self.assertIn(str(directory / "round-1.request.md"), request.read_text())
                        report.write_text("STATUS: DONE\n")
                        self.assertEqual(peer.cmd_wait(peer.parse_args(["wait", "--session", "check"])), 0)
                    split.assert_called_once()

    def test_goal_pane_is_reserved_during_quiet_checkpoints(self):
        panes = "%2\tgoal-agy\tagy\t/tmp"
        with patch.object(peer, "tmux", return_value=panes):
            self.assertEqual(peer.find_idle_pane("agy", Path("/tmp"), "%1"), (None, []))

    def test_rejected_goal_followup_preserves_round(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            directory = root / ".peer-agent/check"
            directory.mkdir(parents=True)
            state = '{"mode":"goal","agent":"agy","round":1,"pane":"%2"}'
            (directory / "state.json").write_text(state)
            args = peer.parse_args(["send", "--session", "check", "--target", "%1", "--message-file", "-"])
            with patch.object(peer, "project_root", return_value=root), patch.object(
                peer, "resolve_pane", return_value="%1"
            ), patch.object(peer, "pane_info", return_value={"command": "agy"}), patch.object(
                peer, "capture", return_value="esc to cancel"
            ), patch("sys.stdin", io.StringIO("feedback")), self.assertRaises(SystemExit):
                peer.cmd_send(args)
            self.assertEqual((directory / "state.json").read_text(), state)
            self.assertFalse((directory / "round-2.request.md").exists())

    def test_cli_accepts_agy(self):
        args = peer.parse_args(["send", "--agent", "agy", "--message-file", "-"])
        self.assertEqual(args.agent, "agy")


if __name__ == "__main__":
    unittest.main()

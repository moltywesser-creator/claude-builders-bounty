import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


HOOK = Path(__file__).with_name("block-destructive-bash.py")


def run_hook(command: str, log: Path):
    env = {**os.environ, "CLAUDE_HOOK_LOG": str(log)}
    return subprocess.run(
        ["python3", str(HOOK)],
        input=json.dumps({"cwd": "/tmp/project", "tool_input": {"command": command}}),
        text=True,
        capture_output=True,
        env=env,
    )


class HookTests(unittest.TestCase):
    def test_safe_command_passes(self):
        with tempfile.TemporaryDirectory() as d:
            result = run_hook("git status", Path(d) / "blocked.log")
            self.assertEqual(result.returncode, 0)
            self.assertFalse((Path(d) / "blocked.log").exists())

    def test_destructive_commands_are_logged_and_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "blocked.log"
            for command in ("rm -rf build", "DROP TABLE users", "TRUNCATE TABLE users", "git push --force origin main", "DELETE FROM users"):
                result = run_hook(command, log)
                self.assertEqual(result.returncode, 2, command)
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows[0]["project_path"], "/tmp/project")

    def test_delete_with_where_is_allowed(self):
        with tempfile.TemporaryDirectory() as d:
            result = run_hook("DELETE FROM users WHERE id = 1", Path(d) / "blocked.log")
            self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()

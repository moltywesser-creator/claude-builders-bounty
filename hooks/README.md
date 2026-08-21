# Destructive-command PreToolUse Hook

This hook rejects only the destructive Bash patterns listed in bounty #3 and
allows normal commands to pass through unchanged. Blocked attempts are recorded
as one JSON object per line in `~/.claude/hooks/blocked.log`.

## Install

```bash
mkdir -p ~/.claude/hooks && cp hooks/block-destructive-bash.py ~/.claude/hooks/
```

Add this command to the `PreToolUse` hook for the Bash tool in your Claude Code
settings:

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/block-destructive-bash.py"}]
    }]
  }
}
```

Exit status 2 blocks the tool call; exit status 0 permits it. The hook does not
execute or modify the command it inspects.

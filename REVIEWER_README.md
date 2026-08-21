# Claude PR Reviewer

`claude-review` accepts a GitHub pull-request URL and prints a structured
Markdown review containing a summary, risks, improvement suggestions, and a
Low/Medium/High confidence score. It uses the GitHub API and does not modify
the repository or the pull request.

## Usage

```bash
./claude-review --pr https://github.com/owner/repo/pull/123
```

For private repositories, set `GITHUB_TOKEN` to a token with read access. An
offline diff can be reviewed with `--diff-file` for testing.

## Verification

```bash
python3 -m unittest -v test_claude_review.py
```

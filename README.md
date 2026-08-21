# Git Changelog Generator

`changelog.sh` creates a structured `CHANGELOG.md` from Git history after the
latest tag. It categorises commits into **Added**, **Fixed**, **Changed**, and
**Removed**, and includes short commit links for traceability.

## Usage

```bash
chmod +x changelog.sh
./changelog.sh --repo /path/to/project --output CHANGELOG.md
```

To choose a different baseline explicitly:

```bash
./changelog.sh --repo . --since v1.2.0 --output dist/CHANGELOG.md
```

If no tag exists, the complete reachable history is used. Commit prefixes such
as `feat:`, `fix:`, and `remove:` are recognised; other commits are placed in
`Changed`.

## Requirements

- Bash 4+
- Git 2.20+

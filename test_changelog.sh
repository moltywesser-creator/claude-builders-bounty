#!/usr/bin/env bash
set -euo pipefail

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git -C "$tmp" init -q
git -C "$tmp" config user.email test@example.invalid
git -C "$tmp" config user.name Tester
printf 'base\n' > "$tmp/file"
git -C "$tmp" add file && git -C "$tmp" commit -qm 'chore: initial'
git -C "$tmp" tag v1.0.0
printf 'new\n' >> "$tmp/file"
git -C "$tmp" add file && git -C "$tmp" commit -qm 'feat: add example'
git -C "$tmp" commit --allow-empty -qm 'fix: correct example'
git -C "$tmp" commit --allow-empty -qm 'remove: obsolete example'
./changelog.sh --repo "$tmp" --output "$tmp/CHANGELOG.md"
grep -q '## Added' "$tmp/CHANGELOG.md"
grep -q 'add example' "$tmp/CHANGELOG.md"
grep -q '## Fixed' "$tmp/CHANGELOG.md"
grep -q 'correct example' "$tmp/CHANGELOG.md"
grep -q '## Removed' "$tmp/CHANGELOG.md"
grep -q 'obsolete example' "$tmp/CHANGELOG.md"
! grep -q 'initial' "$tmp/CHANGELOG.md"
echo 'ok'

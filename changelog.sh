#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: changelog.sh [--repo PATH] [--output PATH] [--since TAG]

Generate a structured CHANGELOG.md from commits after the latest tag.
EOF
}

repo='.'
output='CHANGELOG.md'
since=''
while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo) repo=${2:?missing path}; shift 2;;
    --output) output=${2:?missing path}; shift 2;;
    --since) since=${2:?missing tag}; shift 2;;
    -h|--help) usage; exit 0;;
    *) printf 'Unknown option: %s\n' "$1" >&2; usage >&2; exit 2;;
  esac
done

git -C "$repo" rev-parse --git-dir >/dev/null
if [[ -z "$since" ]]; then
  since=$(git -C "$repo" describe --tags --abbrev=0 2>/dev/null || true)
fi

range='HEAD'
if [[ -n "$since" ]]; then range="$since..HEAD"; fi

declare -a added=() fixed=() changed=() removed=()
while IFS=$'\t' read -r hash subject; do
  [[ -z "$hash" ]] && continue
  short=${hash:0:8}
  clean=${subject#*: }
  lower=$(printf '%s' "$subject" | tr '[:upper:]' '[:lower:]')
  entry="- ${clean} ([${short}](${hash}))"
  case "$lower" in
    feat:*|add:*|added:*|*' add '*|*' new '*) added+=("$entry");;
    fix:*|fixed:*|bug:*|*fix*|*bug*) fixed+=("$entry");;
    remove:*|removed:*|delete:*|deleted:*|*remove*|*delete*) removed+=("$entry");;
    *) changed+=("$entry");;
  esac
done < <(git -C "$repo" log "$range" --pretty=format:'%H%x09%s%x0a' --no-merges)

mkdir -p "$(dirname "$output")"
{
  printf '# Changelog\n\n'
  printf 'Generated from `%s` on %s.\n\n' "${since:-repository history}" "$(date -u +%Y-%m-%d)"
  for section in Added Fixed Changed Removed; do
    printf '## %s\n\n' "$section"
    case "$section" in
      Added) items=("${added[@]-}");;
      Fixed) items=("${fixed[@]-}");;
      Changed) items=("${changed[@]-}");;
      Removed) items=("${removed[@]-}");;
    esac
    if ((${#items[@]})); then printf '%s\n' "${items[@]}"; else printf '%s\n' '- None.'; fi
    printf '\n'
  done
} > "$output"
printf 'Wrote %s\n' "$output"

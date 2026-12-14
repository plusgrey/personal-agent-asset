#!/usr/bin/env bash
# Run Pi with this repository's skills without installing them globally.
set -euo pipefail

usage() {
  printf '%s\n' \
    'Usage: ./scripts/pi-assistant.sh [--lang en|zh_cn] [--work] [-- PI_ARGS...]' \
    'Starts Pi in the current directory using one locale of this repository.' \
    'Default: only read, grep, find, and ls tools. --work adds edit, write, and bash.' \
    'Extensions and MCP are off by default. These flags are not a sandbox.'
}

die() { printf 'error: %s\n' "$*" >&2; exit 1; }

locale=en
tool_list=read,grep,find,ls
while [ "$#" -gt 0 ]; do
  case "$1" in
    --lang)
      [ "$#" -ge 2 ] || die '--lang requires en or zh_cn'
      locale="$2"; shift ;;
    --lang=*) locale="${1#*=}" ;;
    --work) tool_list=read,grep,find,ls,edit,write,bash ;;
    -h|--help) usage; exit 0 ;;
    --) shift; break ;;
    *) die "unknown option '$1'; put Pi arguments after --" ;;
  esac
  shift
done

case "$locale" in en|zh_cn) ;; *) die "unsupported language '$locale'" ;; esac
command -v pi >/dev/null 2>&1 || die 'Pi is not on PATH; see https://pi.dev/docs/latest'

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
exec pi --no-skills --skill "$repo_root/skills/$locale" \
  --no-extensions --no-mcp --tools "$tool_list" "$@"

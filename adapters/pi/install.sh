# shellcheck shell=bash
# Pi adapter. Sourced by install.sh.
PI_AGENT_DIR="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"

adapter_name()   { echo "Pi ($(pretty "$PI_AGENT_DIR"))"; }
adapter_detect() { command -v pi >/dev/null 2>&1 || [ -d "$PI_AGENT_DIR" ]; }

pi_remove_skill_links() {
  local dest name
  for dest in "$PI_AGENT_DIR"/skills/*; do
    [ -L "$dest" ] || continue
    name="${dest##*/}"
    case "$(readlink "$dest")" in
      "$REPO_ROOT/skills/en/$name"|"$REPO_ROOT/skills/zh_cn/$name") ;;
      *) continue ;;
    esac
    if [ "$ACTION" = uninstall ] || [ ! -f "$SKILLS_ROOT/$name/SKILL.md" ]; then
      uninstall_item "" "$dest"
    fi
  done
}

adapter_apply() {
  info "skills ($ASSET_LANG)"
  if [ "$ACTION" = install ]; then
    [ -d "$SKILLS_ROOT" ] || die "missing skill directory: $SKILLS_ROOT"
    sync_children "$SKILLS_ROOT" "$PI_AGENT_DIR/skills"
  fi
  pi_remove_skill_links
  info "instructions"; sync_item "$REPO_ROOT/AGENTS.md" "$PI_AGENT_DIR/AGENTS.md"
}

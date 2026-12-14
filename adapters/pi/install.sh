# shellcheck shell=bash
# Pi adapter. Sourced by install.sh.
PI_AGENT_DIR="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"

adapter_name()   { echo "Pi ($(pretty "$PI_AGENT_DIR"))"; }
adapter_detect() { command -v pi >/dev/null 2>&1 || [ -d "$PI_AGENT_DIR" ]; }

adapter_apply() {
  info "skills ($ASSET_LANG)"; sync_children "$SKILLS_ROOT" "$PI_AGENT_DIR/skills"
  info "instructions"; sync_item "$REPO_ROOT/AGENTS.md" "$PI_AGENT_DIR/AGENTS.md"
}

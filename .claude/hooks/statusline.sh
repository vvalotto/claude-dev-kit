#!/bin/bash
# Statusline: proyecto | branch de git | perfil del Dev Kit activo
cat >/dev/null # descarta el JSON de stdin, no lo necesitamos

dir=$(basename "$PWD")
branch=$(git branch --show-current 2>/dev/null)

profile=""
if [ -f ".claude/config.json" ]; then
  profile=$(jq -r '.profile // empty' .claude/config.json 2>/dev/null)
fi

CYAN='\033[36m'
YELLOW='\033[33m'
GREEN='\033[32m'
DIM='\033[2m'
RESET='\033[0m'

line="${CYAN}📁 $dir${RESET}"
[ -n "$branch" ] && line="$line ${DIM}|${RESET} ${YELLOW}🌿 $branch${RESET}"
[ -n "$profile" ] && line="$line ${DIM}|${RESET} ${GREEN}🔧 $profile${RESET}"

echo -e "$line"

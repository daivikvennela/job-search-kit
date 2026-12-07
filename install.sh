#!/bin/sh
# Link each skill into the user skill folders. Does not copy your profile.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
for dest in "$HOME/.claude/skills" "$HOME/.cursor/skills" "$HOME/.agents/skills"; do
  mkdir -p "$dest"
  for skill in "$ROOT"/skills/*; do
    [ -d "$skill" ] || continue
    name=$(basename "$skill")
    ln -sfn "$skill" "$dest/$name"
    echo "$dest/$name"
  done
done

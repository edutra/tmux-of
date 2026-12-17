#!/usr/bin/env bash
set -eu
dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
printf -v script '%q' "$dir/scripts/open_file.py"
if ! command -v python3 >/dev/null || ! command -v xdg-open >/dev/null; then
    tmux display-message 'tmux-of requer python3 e xdg-open'
    exit 1
fi

# Reuse tmux-od's table without replacing its directory shortcut.
tmux bind-key o switch-client -T tmux-od
tmux bind-key -T tmux-od o select-pane -t :.+
tmux bind-key -T tmux-od Escape switch-client -T root
tmux bind-key -T tmux-od Any switch-client -T root
tmux bind-key -T tmux-od f display-popup -E -w 68 -h 13 -b rounded \
    -T ' Abrir arquivo ' -d '#{pane_current_path}' "python3 $script"

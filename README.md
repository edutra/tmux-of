# tmux-of

Press **prefix → o → f** to open a file with its default desktop application. The popup starts in the active pane’s working directory and inherits your tmux popup style. The default prefix is **Ctrl+b**.

## Installation

You need Linux with a graphical session, tmux 3.3 or later, Bash, Python 3.9 or later with curses, and `xdg-open` from xdg-utils. Tested with tmux 3.8.

Add this line before [TPM](https://github.com/tmux-plugins/tpm) starts. If you also use [tmux-od](https://github.com/edutra/tmux-od), list tmux-of after it.

```tmux
set -g @plugin 'edutra/tmux-of'
```

Reload your tmux configuration and press **prefix → I** (uppercase I). For a manual installation, clone the repository and add the following line to your tmux configuration, adjusting the path to your checkout.

```tmux
run-shell '~/Projects/tmux-of/of.tmux'
```

## Finding and opening files

From a pane in `~/Projects`, type `test.html` and press **Enter** to open `~/Projects/test.html`. From another directory, enter the full path or use `~/Projects/test.html`. Relative paths such as `./` and `../` work too. Type spaces directly, without quotes.

Suggestions show entries in the current directory that start with the text you have typed. Start a name with a dot to include hidden entries.

| Key | Action |
| --- | --- |
| Tab | Complete the selected entry or the shared prefix. If the prefix cannot be extended, use the first match. |
| Ctrl+n or ↓ | Select the next suggestion. |
| Ctrl+p or ↑ | Select the previous suggestion. |
| Ctrl+h | Go up one level from the directory being listed. |
| Ctrl+l | Enter the selected directory or open the selected file. With no selection, use the exact path or the first match. |
| Enter | Enter a directory or open a file with `xdg-open`. |
| ← / →, Home / End | Move the text cursor. |
| Ctrl+u | Clear the input. |
| Esc | Close the popup. |

The plugin shares the `tmux-od` key table. Use **prefix → o → o** to select the next pane. With tmux-od installed, **prefix → o → d** opens the file manager.

Applications launch on the tmux server’s machine. Over SSH, the server needs access to a graphical session. The popup reports immediate launch errors. Application errors can also occur after the popup closes.

## Tests

Run `python3 tests/test_popup.py`. The tests use isolated tmux servers and a temporary stand-in for `xdg-open`.

## License

[MIT](LICENSE)

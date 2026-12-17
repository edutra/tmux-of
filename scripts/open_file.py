"""Complete local paths in a tmux popup and open files via the desktop."""
import curses
import os
import subprocess
import unicodedata
from pathlib import Path


def suggestions(text):
    base, prefix = os.path.split(text)
    directory = os.path.expanduser(base or ".")
    with os.scandir(directory) as entries:
        names = [entry.name + ("/" if entry.is_dir() else "")
                 for entry in entries if entry.name.startswith(prefix)
                 and (prefix or not entry.name.startswith("."))]
    return sorted(names, key=str.casefold)


def complete(text, names, index):
    if not names:
        return text
    prefix = text[:len(text) - len(os.path.basename(text))]
    common = os.path.commonprefix(names)
    if index < 0 and len(common) > len(os.path.basename(text)):
        return prefix + common
    return prefix + names[max(0, index)]


def go_up(text):
    # The last component is a filter unless the path ends in a slash.
    directory = os.path.dirname(text) or "."
    parent = os.path.normpath(os.path.join(os.path.expanduser(directory), ".."))
    if parent == ".":
        return ""
    return parent.rstrip("/") + "/"


def launch(path):
    # The application must survive the popup's terminal closing.
    proc = subprocess.Popen(["xdg-open", str(path.absolute())],
                      stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        code = proc.wait(timeout=0.25)
    except subprocess.TimeoutExpired:
        return
    if code:
        raise OSError("Falha ao abrir com xdg-open")


def width(text):
    return sum(0 if unicodedata.combining(c) else
               2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def clean(text):
    return "".join(c if c.isprintable() else "?" for c in text)


def clip(text, size):
    for i, c in enumerate(text):
        size -= width(c)
        if size < 0:
            return text[:i]
    return text


def draw(win, text, cursor, names, selected, error):
    win.erase()
    h, w = win.getmaxyx()
    if h < 5 or w < 12:
        win.addnstr(0, 0, "Amplie o terminal", max(0, w - 1))
        win.refresh()
        return
    size = w - 4
    cwd = str(Path.cwd())
    if Path.cwd().is_relative_to(Path.home()):
        cwd = "~" + cwd[len(str(Path.home())):]
    win.addnstr(0, 2, clip(clean(cwd), size), size, curses.A_DIM)
    before = clean(text[:cursor])
    while width(before) >= size - 2:
        before = before[1:]
    win.addnstr(2, 2, "› " + before + clip(clean(text[cursor:]), size - 2 - width(before)), size, curses.A_BOLD)
    rows = h - 5
    start = max(0, selected - rows + 1)
    for i, name in enumerate(names[start:start + rows], start):
        style = curses.A_REVERSE if i == selected else curses.A_NORMAL
        win.addnstr(4 + i - start, 2, clip(clean(name).ljust(size), size), size, style)
    hint = error or "Tab completar  ^N/^P mover  ^H subir  ^L/Enter abrir  Esc sair"
    win.addnstr(h - 1, 2, clip(clean(hint), size), size, curses.A_BOLD if error else curses.A_DIM)
    win.move(2, 4 + width(before))
    win.refresh()


def popup(win):
    curses.set_escdelay(30)
    text, cursor, selected, error = "", 0, -1, ""
    previous = None
    while True:
        if previous != text:
            previous, selected, error = text, -1, ""
            try:
                names = suggestions(text)
            except OSError as exc:
                names, error = [], str(exc)
        draw(win, text, cursor, names, selected, error)
        key = win.get_wch()
        if key in ("\x1b", "\x03"):
            return
        if key in (curses.KEY_DOWN, curses.KEY_UP, "\x0e", "\x10") and names:
            forward = key in (curses.KEY_DOWN, "\x0e")  # Ctrl+N
            if selected < 0:
                selected = 0 if forward else len(names) - 1
            else:
                selected = (selected + (1 if forward else -1)) % len(names)
            error = ""
        elif key == "\t":
            text = "~/" if text == "~" else complete(text, names, selected)
            cursor = len(text)
        elif key == "\x08":  # Ctrl+H
            text = go_up(text)
            cursor, previous = len(text), None
        elif key in ("\n", "\r", curses.KEY_ENTER, "\x0c"):
            # Ctrl+L also accepts the first match for keyboard-only traversal.
            if key == "\x0c" and selected < 0 and names and (
                not text or text.endswith("/") or not os.path.exists(os.path.expanduser(text))
            ):
                selected = 0
            if selected >= 0:
                text = complete(text, names, selected)
                cursor, selected = len(text), -1
            try:
                path = Path(text).expanduser()
                if not text:
                    error = "Digite um caminho ou selecione um arquivo"
                elif path.is_dir():
                    text = text.rstrip("/") + "/"
                    cursor, previous = len(text), None
                elif path.is_file():
                    launch(path)
                    return
                else:
                    error = "Arquivo não encontrado"
            except (OSError, RuntimeError) as exc:
                error = str(exc)
        elif key == curses.KEY_LEFT:
            cursor = max(0, cursor - 1)
        elif key == curses.KEY_RIGHT:
            cursor = min(len(text), cursor + 1)
        elif key in (curses.KEY_HOME, "\x01"):
            cursor = 0
        elif key in (curses.KEY_END, "\x05"):
            cursor = len(text)
        elif key in (curses.KEY_BACKSPACE, "\x7f") and cursor:
            text = text[:cursor - 1] + text[cursor:]
            cursor -= 1
        elif key == curses.KEY_DC:
            text = text[:cursor] + text[cursor + 1:]
        elif key == "\x15":
            text, cursor = "", 0
        elif isinstance(key, str) and key.isprintable():
            text = text[:cursor] + key + text[cursor:]
            cursor += 1


if __name__ == "__main__":
    try:
        curses.wrapper(popup)
    except KeyboardInterrupt:
        pass

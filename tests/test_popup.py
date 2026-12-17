import os
import shlex
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PopupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.cwd = self.base / "projeto á & b"
        self.cwd.mkdir()
        (self.cwd / "src").mkdir()
        self.log = self.base / "result"
        opener = self.base / "xdg-open"
        opener.write_text('#!/bin/sh\nprintf "%s" "$1" > "$RESULT"\n')
        opener.chmod(0o755)
        self.env = dict(os.environ, PATH=f"{self.base}:{os.environ['PATH']}",
                        RESULT=str(self.log), TERM="xterm-256color")
        self.env.pop("TMUX", None)
        self.env.pop("TMUX_PANE", None)
        for server in ("inner", "outer"):
            self.tm(server, "new-session", "-d", "-x", "100", "-y", "30",
                    "-c", self.cwd, "sleep 90")
            self.addCleanup(self.tm, server, "kill-server")
        self.tm("inner", "run-shell", shlex.quote(str(ROOT / "of.tmux")))
        self.tm("outer", "respawn-pane", "-k",
                f"env -u TMUX tmux -S {self.base}/inner attach")
        self.wait_for("[0]")
        self.open_popup()

    def tm(self, server, *args):
        return subprocess.check_output(["tmux", "-S", self.base / server,
                                        "-f", "/dev/null", *args], env=self.env, text=True)

    def send(self, *keys):
        self.tm("outer", "send-keys", *keys)

    def wait_for(self, token, present=True):
        for _ in range(80):
            screen = self.tm("outer", "capture-pane", "-p")
            if (token in screen) == present:
                return
            time.sleep(0.03)
        self.fail(f"{token!r} present={present}: {screen.strip()}")

    def open_popup(self):
        self.send("C-b", "o", "f")
        self.wait_for("Tab completar")
        self.wait_for(self.cwd.name)

    def test_paths(self):
        for name in ("index.html", "á b.png", "foo;$(echo ok).pdf", "texto.txt"):
            path = self.cwd / "src" / name
            path.touch()
            self.send("sr", "Tab")
            self.wait_for("src/")
            self.tm("outer", "send-keys", "-l", name)
            self.send("Enter")
            self.wait_for("Abrir arquivo", False)
            self.wait_for("Tab completar", False)
            self.assertEqual(self.log.read_text(), str(path))
            time.sleep(0.12)
            self.open_popup()

    def test_error_cancel(self):
        self.send("ausente", "Enter")
        self.wait_for("Arquivo não encontrado")
        self.wait_for("ausente")
        self.send("Escape")
        self.wait_for("Tab completar", False)
        self.assertFalse(self.log.exists())

    def test_ctrl_navigation(self):
        for name in ("a.txt", "b.txt", "c.txt"):
            (self.cwd / "src" / name).touch()
        self.send("src/")
        self.wait_for("c.txt")
        self.send("C-p", "Tab")
        self.wait_for("src/c.txt")
        self.send("C-u", "src/", "C-n", "C-n", "C-n", "C-p", "Enter")
        self.wait_for("Tab completar", False)
        self.assertEqual(self.log.read_text(), str(self.cwd / "src" / "b.txt"))

    def test_ctrl_h_l(self):
        folder = self.cwd / "src" / "sub"
        folder.mkdir()
        path = self.cwd / "src" / "teste.txt"
        path.touch()
        self.send("C-l")
        self.wait_for("src/")
        self.send("C-n", "C-l")
        self.wait_for("src/sub/")
        self.send("C-h")
        self.wait_for("teste.txt")
        self.wait_for("src/sub/", False)
        self.send("C-p", "C-l")
        self.wait_for("Tab completar", False)
        self.assertEqual(self.log.read_text(), str(path))

    def test_backspace_and_parent(self):
        self.send("src/x", "BSpace")
        self.wait_for("› src/")
        self.wait_for("src/x", False)
        self.send("C-h")
        self.wait_for("› src/", False)
        self.send("C-h")
        self.wait_for("› ../")
        self.send("Escape")
        self.wait_for("Tab completar", False)

    def test_selection(self):
        path = self.cwd / "src" / "arquivo.txt"
        path.touch()
        self.send("Down", "Enter")
        self.wait_for("arquivo.txt")
        self.send("Down", "Enter")
        self.wait_for("Tab completar", False)
        self.assertEqual(self.log.read_text(), str(path))


if __name__ == "__main__":
    unittest.main()

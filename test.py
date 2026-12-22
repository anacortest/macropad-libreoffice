"""Test all suite profiles together in an isolated Linux mock session."""
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from build import ROOT, SUITE, build


def test(platform):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, HOME=tmp, XDG_RUNTIME_DIR=tmp, XDG_DATA_HOME=tmp,
                   XDG_STATE_HOME=tmp, XDG_CONFIG_HOME=tmp)
        config = Path(tmp) / "config.json"
        config.write_text(json.dumps(dict(version=1, instances=[dict(id="rail")],
                                          panels=dict(default_root=dict(title="Desktop", buttons=[])))))
        daemon = subprocess.Popen(["macro-deckd", "--mock", "--headless", "--config", config], env=env)
        endpoint = str(Path(tmp) / "macro-deck.sock")

        def ctl(*args, fail=False):
            result = subprocess.run(["macro-deckctl", *args], env=env, text=True,
                                    capture_output=True, timeout=10)
            assert bool(result.returncode) == fail, (args, result.stderr)
            return result.stdout

        def focus(attrs, expected):
            with socket.socket(socket.AF_UNIX) as sock:
                sock.settimeout(4)
                sock.connect(endpoint)
                message = json.dumps(dict(id=1, cmd="focus_window", **attrs)) + "\n"
                sock.sendall(message.encode())
                with sock.makefile("rb") as stream:
                    reply = json.loads(stream.readline())
                assert "error" not in reply, reply
            stack = json.loads(ctl("state", "rail"))["stack"]
            assert stack == [expected], (attrs, stack)

        try:
            for _ in range(200):
                if Path(endpoint).exists():
                    break
                time.sleep(.02)
            for app in SUITE["apps"]:
                path = ROOT / "dist" / platform / (app + ".macrodeck")
                before = config.read_bytes()
                assert "Ctrl+S" in ctl("import-profile", path, fail=True)
                assert config.read_bytes() == before
                ctl("import-profile", path, "--approve")
                ctl("import-profile", path, "--approve", fail=True)
            ctl("reload-config")
            cfg = json.loads(config.read_text())
            for app, spec in SUITE["apps"].items():
                root = SUITE["id"] + "_" + app + "_root"
                for sample in spec["examples"]:
                    focus(sample, root)

                def exercise(rows):
                    for button in rows:
                        reply = json.loads(ctl("trigger-button", "rail", button["id"]))
                        action = button["action"]
                        if action["type"] == "stack_op":
                            exercise(cfg["panels"][action["panel"]]["buttons"])
                            ctl("stack-op", "rail", "home")
                        else:
                            assert action["type"] == "shortcut" and reply["codes"], button

                exercise(cfg["profiles"][root]["toolbar"])
                exercise(cfg["panels"][root]["buttons"])
            for sample in SUITE["non_matches"]:
                focus(sample, "default_root")
            print(platform, "approval, matching, navigation and shortcuts passed")
        finally:
            daemon.terminate()
            daemon.wait(timeout=4)


if __name__ == "__main__":
    build()
    for theme in ("gnome", "windows"):
        test(theme)

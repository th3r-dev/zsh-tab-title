#!/usr/bin/env python3
"""Open every case in a real terminal, read the titles back and take a screenshot."""
import argparse
import csv
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPT = "ready>"
DEFAULT_CWD = "projects/web-shop/frontend-app"
KITTY_OPTIONS = [
    "allow_remote_control=yes", "shell_integration=disabled", "tab_bar_edge=top",
    "tab_bar_min_tabs=1", "tab_bar_style=separator", "tab_separator='  |  '",
    "tab_title_template={index}: {title}", "font_size=13", "remember_window_size=no",
    "initial_window_width=1240", "initial_window_height=200", "background=#1e1e2e",
    "active_tab_background=#f9e2af", "active_tab_foreground=#11111b",
    "inactive_tab_background=#45475a", "inactive_tab_foreground=#ffffff",
    "update_check_interval=0", "enable_audio_bell=no", "cursor_blink_interval=0",
]


def squeeze(text):
    return " ".join(text.split())


def output(*command, env=None):
    done = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
    return done.stdout


def wait_for(check, timeout):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.2)
    return False


def write_shell(folder, tab, plugin):
    folder.mkdir(parents=True)
    lines = list(tab["rc"])
    if tab.get("plugin", True):
        lines.append(f"source {shlex.quote(str(plugin))}")
    shown = "\n".join(lines) or "# plugin not loaded"
    (folder / "shown").write_text(shown + "\n")
    (folder / ".zshrc").write_text(f"{shown}\nPROMPT='{PROMPT} '\ncat $ZDOTDIR/shown\n")
    term = f"export TERM={shlex.quote(tab['term'])}\n" if "term" in tab else ""
    shell = folder / "zsh"
    shell.write_text(f"#!/bin/sh\nexport ZDOTDIR={shlex.quote(str(folder))}\n{term}exec /usr/bin/zsh\n")
    shell.chmod(0o755)
    return [str(shell)]


class Kitty:
    def __init__(self, work, display):
        self.work, self.display = work, display
        self.socket = f"unix:{work}/kitty.sock"
        self.env = {**os.environ, "DISPLAY": display}

    def start(self, command, cwd):
        options = [part for option in KITTY_OPTIONS for part in ("-o", option)]
        log = open(self.work / "kitty.log", "w")
        self.process = subprocess.Popen(
            ["kitty", "--config", "NONE", *options, "--listen-on", self.socket,
             "--directory", str(cwd), *command], env=self.env, stdout=log, stderr=log)

    def remote(self, *command):
        return output("kitty", "@", "--to", self.socket, *command, env=self.env)

    def windows(self):
        listing = self.remote("ls")
        if not listing:
            return []
        return [tab["windows"][0] for os_window in json.loads(listing) for tab in os_window["tabs"]]


class KittyTabs:
    def __init__(self, kitty):
        self.kitty = kitty

    def open(self, index, command, cwd):
        if index == 0:
            self.kitty.start(command, cwd)
            wait_for(self.kitty.windows, 30)
        else:
            self.kitty.remote("launch", "--type=tab", f"--cwd={cwd}", *command)

    def text(self, index):
        windows = self.kitty.windows()
        return self.kitty.remote("get-text", f"--match=id:{windows[index]['id']}") if index < len(windows) else ""

    def type(self, index, line):
        self.kitty.remote("send-text", f"--match=id:{self.kitty.windows()[index]['id']}", line + "\\r")

    def titles(self):
        return [window["title"] for window in self.kitty.windows()]


class Multiplexer(KittyTabs):
    def text(self, index):
        return super().text(0)

    def open(self, index, command, cwd):
        if index == 0:
            self.kitty.start(self.first(command), cwd)
            wait_for(self.kitty.windows, 30)
        else:
            self.add(command, cwd)


class Tmux(Multiplexer):
    def first(self, command):
        config = self.kitty.work / "tmux.conf"
        config.write_text("set -g allow-rename on\nset -g window-status-separator ' | '\n"
                          "set -g window-status-format '#I: #W'\nset -g window-status-current-format '#I: #W'\n"
                          "set -g status-right ''\n")
        self.base = ["tmux", "-S", str(self.kitty.work / "tmux.sock")]
        return [*self.base, "-f", str(config), "new-session", shlex.join(command)]

    def add(self, command, cwd):
        output(*self.base, "new-window", "-c", str(cwd), shlex.join(command))

    def titles(self):
        return output(*self.base, "list-windows", "-F", "#W").splitlines()


class Screen(Multiplexer):
    def first(self, command):
        config = self.kitty.work / "screenrc"
        config.write_text("startup_message off\nhardstatus alwayslastline '%w'\n")
        self.name = self.kitty.work.name
        return ["screen", "-c", str(config), "-S", self.name, *command]

    def add(self, command, cwd):
        output("screen", "-S", self.name, "-X", "screen", *command)

    def titles(self):
        return [output("screen", "-S", self.name, "-p", str(index), "-Q", "title") for index in range(2)]


class Zellij(Multiplexer):
    def first(self, command):
        self.name = self.kitty.work.name
        config = self.kitty.work / "zellij.kdl"
        config.write_text("show_startup_tips false\nshow_release_notes false\n"
                          f"default_shell {json.dumps(command[0])}\n")
        return ["zellij", "--config", str(config), "--session", self.name]

    def add(self, command, cwd):
        output("zellij", "--session", self.name, "action", "new-tab", "--cwd", str(cwd), "--", *command)

    def titles(self):
        return output("zellij", "--session", self.name, "action", "query-tab-names").splitlines()


HOSTS = {"kitty": KittyTabs, "tmux": Tmux, "screen": Screen, "zellij": Zellij}


def run_case(case, options):
    work = Path(tempfile.mkdtemp(prefix=f"{case['id']}-"))
    read_end, write_end = os.pipe()
    xvfb = subprocess.Popen(["Xvfb", "-displayfd", str(write_end), "-screen", "0", "1240x200x24"],
                            pass_fds=[write_end], stderr=subprocess.DEVNULL)
    os.close(write_end)
    with os.fdopen(read_end) as pipe:
        display = f":{pipe.readline().strip()}"
    kitty = Kitty(work, display)
    host = HOSTS[case.get("host", "kitty")](kitty)
    ready = []
    try:
        for index, tab in enumerate(case["tabs"]):
            cwd = Path.home() / tab.get("cwd", DEFAULT_CWD)
            folder = work / f"tab{index}"
            host.open(index, write_shell(folder, tab, options.plugin), cwd)
            is_ready = wait_for(lambda: PROMPT in host.text(index), options.timeout)
            if is_ready and "run" in tab:
                host.type(index, tab["run"])
                is_ready = wait_for(lambda: f"{PROMPT} {tab['run']}" in host.text(index), options.timeout)
            ready.append(is_ready)
        expected = [tab["expect"] for tab in case["tabs"]]
        wait_for(lambda: [squeeze(title) for title in host.titles()] == expected, options.timeout if all(ready) else 1)
        time.sleep(1)
        actual = [squeeze(title) for title in host.titles()]
        subprocess.run(["import", "-display", display, "-window", "root", "-strip",
                        str(options.out / "img" / f"{case['id']}.png")], check=True, timeout=30)
    finally:
        if hasattr(kitty, "process"):
            kitty.process.terminate()
            kitty.process.wait(10)
        xvfb.terminate()
        xvfb.wait(10)
    rows = []
    for index, tab in enumerate(case["tabs"]):
        title = actual[index] if index < len(actual) else ""
        rows.append({
            "case": case["id"], "tab": index + 1, "claim": case["claim"],
            "setting": "; ".join(tab["rc"]) or ("none" if tab.get("plugin", True) else "plugin not loaded"),
            "command": tab.get("run", ""), "expected": tab["expect"],
            "actual": title if ready[index] else f"not ready: {title}",
            "status": "PASS" if ready[index] and title == tab["expect"] else "FAIL",
            "screenshot": f"img/{case['id']}.png",
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", help="case ids to run; every case when empty")
    parser.add_argument("--plugin", type=Path, default=HERE.parent / "zsh-tab-title.plugin.zsh")
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=45)
    options = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_text())
    unknown = set(options.cases) - {case["id"] for case in cases}
    if unknown:
        parser.error(f"unknown case: {', '.join(sorted(unknown))}")
    chosen = [case for case in cases if not options.cases or case["id"] in options.cases]
    (options.out / "img").mkdir(parents=True, exist_ok=True)
    for case in chosen:
        for tab in case["tabs"]:
            cwd = Path.home() / tab.get("cwd", DEFAULT_CWD)
            cwd.mkdir(parents=True, exist_ok=True)
            (cwd / "app.log").write_text("server started\n")
    with ThreadPoolExecutor(options.jobs) as pool:
        rows = [row for result in pool.map(lambda case: run_case(case, options), chosen) for row in result]
    if not options.cases:
        with open(options.out / "results.csv", "w", newline="") as file:
            writer = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for row in rows:
        print(f"{row['status']}  {row['case']}/{row['tab']}  expected={row['expected']!r}  actual={row['actual']!r}")
    return any(row["status"] == "FAIL" for row in rows)


if __name__ == "__main__":
    sys.exit(main())

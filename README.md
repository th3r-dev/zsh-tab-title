# ZSH Tab Title

**IMPORTANT:** Since May/2024 the default branch has changed from `master` to `main`. If you have this plugin installed or have cloned this repository before this date, you need to update your local repository to use the new branch. You can do this by executing the following command in the repository folder:

```sh
git branch -m master main
git fetch origin

git branch -u origin/main main
```

Or uninstalling the plugin and installing it again.

**======**

[![GitHub version](https://badge.fury.io/gh/trystan2k%2Fzsh-tab-title.svg)](https://badge.fury.io/gh/trystan2k%2Fzsh-tab-title)

![Build](https://github.com/trystan2k/zsh-tab-title/workflows/CI-workflow/badge.svg)

A zsh plugin that allows you to set a terminal header like any of PROMPT

A ZSH plugin that automatically sets terminal tab titles based on current location and task.

This is a maintained fork of [trystan2k/zsh-tab-title](https://github.com/trystan2k/zsh-tab-title). It is completely based on [oh-my-zsh](https://github.com/ohmyzsh/ohmyzsh/blob/master/lib/termsupport.zsh) term support library.

## Installation

### Using [zinit](https://github.com/zdharma/zinit)

Add `zinit light th3r-dev/zsh-tab-title` into `.zshrc`

### Using [zpm](https://github.com/zpm-zsh/zpm)

Add `zpm load th3r-dev/zsh-tab-title` into `.zshrc`

### Using [oh-my-zsh](https://github.com/robbyrussell/oh-my-zsh)

Execute `git clone https://github.com/th3r-dev/zsh-tab-title ~/.oh-my-zsh/custom/plugins/zsh-tab-title`. Add `zsh-tab-title` into plugins array in `.zshrc`

### Using [antigen](https://github.com/zsh-users/antigen)

Add `antigen bundle th3r-dev/zsh-tab-title` into `.zshrc`

### Using [zgen](https://github.com/tarjoilija/zgen)

Add `zgen load th3r-dev/zsh-tab-title` into `.zshrc`

### Evidence

![Five kitty tabs titled via-zinit, via-zpm, via-antigen, via-zgen and via-oh-my-zsh/app](evidence/img/install.png)

One tab per plugin manager, in the order zinit, zpm, antigen, zgen, oh-my-zsh. Each one downloaded the plugin from GitHub and set its own title. Oh My Zsh alone would cut the last title to 15 characters.

## Configuration

Every screenshot below is a real terminal. Tab 1 runs the plugin without the setting. Tab 2, the open one, runs it with the setting printed on its first line. [How the evidence is made](#evidence-for-every-feature) explains how to run it yourself.

The plugin sends two titles: a short **tab title** (folder or command) and a longer **window title** (prefix, full path, suffix). The terminal decides which one it shows on a tab.

### DEFAULT

With no settings, the tab shows the current folder while idle and the command name while a command runs.

![Tab 1 shows ..-shop/frontend-app, tab 2 shows tail](evidence/img/default.png)

Tab 1 is idle. Tab 2 is running `tail -f app.log`.

### DISABLE

You can disable the plugin adding

```sh
ZSH_TAB_TITLE_DISABLE_AUTO_TITLE=true
```

![Tab 1 shows ..-shop/frontend-app, tab 2 shows zsh](evidence/img/disable.png)

Tab 2 keeps the title the terminal gave it, `zsh`.

### CURRENT FOLDER

You can display in the tab title, just the last folder you are in. So for example, if you are at `/home/user/zsh-tab-title`, the tab will only display `zsh-tab-title`. The default behavior, it will show the complete path, truncated at 20 chars. To enable current folder only, do:

```sh
ZSH_TAB_TITLE_ONLY_FOLDER=true
```

![Tab 1 shows ..-shop/frontend-app, tab 2 shows frontend-app](evidence/img/only-folder.png)

`..-shop/frontend-app` becomes `frontend-app`.

### TRUNCATE WORKING DIRECTORY IN IDLE TITLE

Change the amount of characters to which the current working directory should be truncated in the idle tab title if `ZSH_TAB_TITLE_ONLY_FOLDER=false.`

```sh
ZSH_TAB_TITLE_IDLE_CWD_TRUNCATE_LENGTH=40
```

The default is 20.

![Tab 1 shows ..-shop/frontend-app, tab 2 shows ~/projects/web-shop/frontend-app](evidence/img/truncate.png)

At 40 characters the whole path fits.

### CONCAT FOLDER AND PROCESS

When executing a command, it is showed in the tab title. You can setup to concatenate the current folder to it, so it can display, for example, `zsh-tab-title:ls`, when doing a `ls` in `/home/user/zsh-tab-title`. To enable concat folder and process, do:

```sh
ZSH_TAB_TITLE_CONCAT_FOLDER_PROCESS=true
```

![Tab 1 shows tail, tab 2 shows frontend-app:tail](evidence/img/concat.png)

Both tabs run `tail -f app.log`. `tail` becomes `frontend-app:tail`.

### FULL COMMAND

Enable to show the full command being run with it's arguments in the tab title. For example, ``nano .zshrc`` will show ``nano .zshrc`` instead of just ``nano``. Default is to display only the command without it's arguments.

```sh
ZSH_TAB_TITLE_ENABLE_FULL_COMMAND=true
```

![Tab 1 shows tail, tab 2 shows tail -f app.log](evidence/img/full-command.png)

Both tabs run `tail -f app.log`. `tail` becomes `tail -f app.log`.

### PREFIX

The prefix can be configured using the variable `ZSH_TAB_TITLE_PREFIX` and it will be added **before** the current folder, in the window title. For example:

```sh
ZSH_TAB_TITLE_PREFIX='%n@%m - '
```

Use zsh prompt codes such as `%n` (user) and `%m` (host). A variable in single quotes, such as `'$USER'`, is shown as it is written.

![Tab 1 shows demo@mypc: and the path, tab 2 shows demo@mypc - and the path](evidence/img/prefix.png)

`demo@mypc:` becomes `demo@mypc -`.

By default, if no value is informed, it is used the value `%n@%m:` which will show the user name and computer name, separated by @. For example: `trystan2k@MyPC: /home/trystan2k`. This default value can be disabled if variable `ZSH_TAB_TITLE_DEFAULT_DISABLE_PREFIX` is set to true. For example:

```sh
ZSH_TAB_TITLE_DEFAULT_DISABLE_PREFIX=true
```

![Tab 1 shows demo@mypc: and the path, tab 2 shows only the path](evidence/img/no-prefix.png)

`demo@mypc:` is gone.

### SUFFIX

The suffix can be configured using the variable `ZSH_TAB_TITLE_SUFFIX` and it will be added **after** the current folder, in the window title. For example:

```sh
ZSH_TAB_TITLE_SUFFIX='- %n'
```

![Tab 1 ends with the path, tab 2 ends with - demo](evidence/img/suffix.png)

`- demo` is added at the end.

This variable has no default value, so if nothing is informed, no suffix is added

### ADDITIONAL TERMS

By default the tab title is set for iTerm, Hyper, and where ``$TERM`` is set to one of ``cygwin,xterm*,putty*,rxvt*,ansi,screen*,tmux*``
Additional $TERMS to set the tab title for can be configured with the variable ``ZSH_TAB_TITLE_ADDITIONAL_TERMS``. For example:

```sh
ZSH_TAB_TITLE_ADDITIONAL_TERMS='alacritty|foot'
```

This variable has no default value.

![Tab 1 shows zsh, tab 2 shows demo@mypc: and the path](evidence/img/additional-terms.png)

Both tabs use `TERM=foot`. The plugin does nothing in tab 1 and sets the title in tab 2.

## Terminal multiplexers

### tmux

tmux ignores titles from programs unless `allow-rename` is on. Add this to `~/.tmux.conf`:

```sh
set -g allow-rename on
```

![tmux status bar with window 0 zsh and window 1 ..-shop/frontend-app](evidence/img/tmux.png)

Both tmux windows load the plugin. Window 0 has `allow-rename off`, window 1 has it on.

### GNU Screen

No setting is needed.

![GNU Screen status line with zsh on the left and ..-shop/frontend-app next to it](evidence/img/screen.png)

The left window, `zsh`, runs without the plugin. The window marked `1*` runs with it.

### Zellij

No setting is needed. The plugin renames the tab and the pane.

![Zellij tab bar with Tab #1 and ..-shop/frontend-app](evidence/img/zellij.png)

`Tab #1` runs without the plugin, the second tab with it.

## Evidence for every feature

Each case in [`evidence/cases.json`](evidence/cases.json) opens real tabs in a container, reads the titles back from the terminal, compares them with the expected title and takes the screenshot. The results are in [`evidence/results.csv`](evidence/results.csv), and [`evidence/flow.md`](evidence/flow.md) shows the steps.

```sh
podman build -t zsh-tab-title-evidence evidence
podman run --rm --init --hostname mypc -v "$PWD:/repo" zsh-tab-title-evidence
```

Add a case name, such as `only-folder`, to run one case. The command exits with 1 when a title is wrong.

The screenshots use the maintainer's own colours and Powerlevel10k prompt, from [`evidence/theme`](evidence/theme). The font is DejaVu Sans Mono.

Tested with kitty 0.41.1, tmux 3.5a, GNU Screen 4.09.01, Zellij 0.46.1 and zsh 5.9 on Debian. iTerm2, Hyper and Apple Terminal don't run on Linux, so they have no evidence here.

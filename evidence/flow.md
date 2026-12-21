# How the evidence is made

```mermaid
flowchart TD
  A[cases.json] --> B{case names given?}
  B -- yes --> C[only those cases]
  B -- no --> D[every case]
  C & D --> E[start Xvfb and kitty per case]
  E --> F[open one tab per row, each with its own .zshrc]
  F --> G{prompt and command on screen?}
  G -- no, timed out --> X[FAIL: not ready]
  G -- yes --> H[read the title back from the terminal]
  H --> I{title equals expected?}
  I -- no, timed out --> Y[FAIL: actual title recorded]
  I -- yes --> J[PASS]
  X & Y & J --> K[screenshot, row in results.csv]
  K --> L{any FAIL?}
  L -- yes --> M[exit 1]
  L -- no --> N[exit 0]
```

| Value | Source | Default |
|---|---|---|
| cases, settings, expected titles | `cases.json` | none |
| plugin under test | `--plugin` | `zsh-tab-title.plugin.zsh` of this checkout |
| terminal colours, prompt | `theme/kitty.conf`, `theme/p10k.zsh` | none |
| output folder | `--out` | `evidence/` |
| cases at once | `--jobs` | 4 |
| wait per title | `--timeout` | 45 seconds |

The titles are read from the program that shows them: `kitty @ ls`, `tmux list-windows`,
`screen -Q windows`, `zellij action query-tab-names`. Runs of spaces are collapsed before comparing.

# Solvamath

[![CI](https://github.com/Mark44928/Solvamath/actions/workflows/ci.yml/badge.svg)](https://github.com/Mark44928/Solvamath/actions/workflows/ci.yml)
[![Pages](https://img.shields.io/badge/site-GitHub%20Pages-7DBBFF)](https://mark44928.github.io/Solvamath/)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Textual](https://img.shields.io/badge/Textual-1.0%2B-5e5ce6)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A full-featured terminal math puzzle game built with **Python** and **Textual**.
Eight puzzle families, four run modes, four difficulties, a timer, streaks,
hints, achievements and a persistent local record — all in a fast TUI.

![Solvamath menu](docs/menu.png)

## Install

```bash
pipx install git+https://github.com/Mark44928/Solvamath
solvamath
```

Or use the prefix-aware installer:

```bash
git clone https://github.com/Mark44928/Solvamath
cd Solvamath
bash install.sh
solvamath
```

It creates an isolated venv and links into `$PREFIX/bin` on Termux or
`~/.local/bin` on Linux. `--prefix DIR` overrides the launcher directory;
`--uninstall` removes the link and managed venv.

Or from a clone:

```bash
git clone https://github.com/Mark44928/Solvamath
cd Solvamath
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
solvamath
```

## Play

| Mode | What changes |
|---|---|
| **Campaign** | 10 puzzles, three lives, timed |
| **Daily** | 10 puzzles, seeded by today's date, shared by everyone |
| **Endless** | Keep solving until the lives run out |
| **Zen** | 10 puzzles, no timer, no death |

Difficulties range from **Easy** to **Expert**. They change the number ranges,
puzzle mix, time limit and scoring. Themes: **Greenit**, **Bluney**, **Yellen**, **Nord**,
**Dracula**, **Gruvbox**, **Catppuccin**, **Tokyo Night** and **Mono**.

## Puzzle families

- **Equation** — solve for x.
- **Missing number** — find the hidden operand.
- **Operators** — fill the gaps in a left-to-right expression.
- **Sequence** — continue an arithmetic, geometric or square sequence.
- **True or false** — check an arithmetic statement.
- **Percent** — take a percentage of a number (Normal and Hard).
- **Prime step** — find the next prime.
- **Make 24** — use all four numbers exactly once to reach 24.

Every answer is checked locally. Make 24 expressions are parsed by a small
AST-based evaluator; arbitrary code and names are rejected. No `eval()`.

## Scoring

Correct answers earn difficulty points and a time bonus. Streaks multiply the
reward up to **×5**. A hint halves that puzzle's reward. A wrong answer or a
timeout costs one life and resets the streak.

In timed modes the game bar shows the seconds left as text (not colour alone)
and turns red in the last quarter of the round. Correct answers report how
many seconds they took, and streak milestones (3, 5, 10) earn praise in the
feedback line; the status line grows a flame per streak answer.

The menu keeps your best score, solved count and active theme. The results
screen grades the run, breaks it down by puzzle family and lists earned
badges. The Stats screen shows an accuracy bar, recent-form sparkline, mode
split, top scores and achievement badges. Data is stored
atomically in `~/.local/share/solvamath/state.json` (or under `$XDG_DATA_HOME`
when set).

## Controls

| Key | Action |
|---|---|
| `ENTER` | submit answer |
| `H` | hint |
| `K` | skip |
| `ESC` | back to menu |
| `T` | cycle theme |
| `X` | cycle difficulty |
| `CTRL+Q` | quit |

> H / K (and T / X on the menu) are priority keybinds: they fire even while
> the answer box is focused, so you never have to click away to hint or skip.

## CLI

```bash
solvamath --daily             # today's seeded run
solvamath --difficulty hard   # launch with a difficulty
solvamath --theme bluney      # launch with a theme
solvamath --stats             # print stats and exit
solvamath --seed 1234         # deterministic puzzle sequence for testing
solvamath --repl              # practice puzzles in a terminal REPL
solvamath --list-themes       # print available themes and exit
```

## Development

```bash
make check
```

Runs Ruff, the full test suite, the CLI version check and a headless stats
smoke test. The game core has no Textual imports and is tested separately.

## Screenshots

| Menu | Puzzle |
|---|---|
| ![Menu](docs/menu.png) | ![Game](docs/game.png) |

## 🛠️ More from Mark44928

- [SnakTUI](https://github.com/Mark44928/SnakTUI) — terminal Snake with ghosts and daily runs
- [CalculaHTML](https://github.com/Mark44928/CalculaHTML) — offline browser calculator
- [Plusalator](https://github.com/Mark44928/Plusalator) — C++17 calculator REPL
- [Pythonator](https://github.com/Mark44928/Pythonator) — pure-Python calculator REPL
- [Plusafetch](https://github.com/Mark44928/Plusafetch) — C++23 system fetch
- [pkg-manager](https://github.com/Mark44928/Easy-Termux-Package-Manager) — Termux package manager
- [NoNameOS](https://github.com/Mark44928/NoNameOS) — single-file C++ OS simulation
- [Greenit](https://github.com/Mark44928/Greenit) · [Bluney](https://github.com/Mark44928/Bluney) · [Yellen](https://github.com/Mark44928/Yellen) — terminal theme families
- [Fluffless Prompt](https://github.com/Mark44928/FlufflessPrompt) — quiet Oh My Zsh theme with Git state and exit codes
- [Weatui](https://github.com/Mark44928/Weatui) — friendly Open-Meteo weather TUI
- [Android9-audios](https://github.com/Mark44928/Android9-audios) — stock Android sounds
- [Anti-bloatware](https://github.com/Mark44928/debloat-android-tv) — Android TV cleanup
- [android12-fastfetch](https://github.com/Mark44928/android12-fastfetch) — Android fetch config

## License

MIT.

---

<div align="center">
<img width="100%" src="https://api.star-history.com/svg?repos=Mark44928/Solvamath&amp;type=Date" alt="Star history" />
</div>

---

**More projects:** [Mark44928's hub](https://mark44928.github.io/Mark44928/) — a family of mostly small tools for Termux, Linux, and the terminal; a few TUIs lean on Textual or FTXUI.

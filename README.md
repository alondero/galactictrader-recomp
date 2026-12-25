# Galactic Trader for Windows and Linux (static recompilation)

Galactic Trader 1.13 is a shareware trading game for the Macintosh.
This project translates the original 68000 program ahead of time into C and links it with a
reimplementation of the classic Macintosh Toolbox. No emulator runs at play time.

The shared recompiler and runtime are [Centris](https://github.com/alondero/centris), included
here as the `centris/` submodule. This repository keeps only what is specific to this game.

## Playing

    galactictrader.exe [--scale N] [--data-dir DIR]       (Windows)
    ./galactictrader [--scale N] [--data-dir DIR]         (Linux)

- Ctrl+N starts a new game.
- Buy cargo with Ctrl+B, click a planet on the map to set the destination, and leave orbit with
  Ctrl+E. Sell where the price is higher.
- The Skill Level menu sets the difficulty before a game starts.
- `--scale N` sets how many screen pixels draw each Mac pixel. The Command key is **Ctrl**.
- The game's documents and its saved files are in `GalacticTraderData`, next to the program. Keep the two
  together.

The Linux build needs SDL 2, FreeType, fontconfig and, for the Open and Save dialogs, `zenity` or
`kdialog`:

```bash
sudo apt-get install libsdl2-2.0-0 libfreetype6 fontconfig zenity
```

## Bring your own game files

This repository does not contain Galactic Trader. The build needs your own copy of the original,
`Galactic_Trader_1.13.sit` (130,487 bytes), in the project folder. A copy somewhere else can be named in
`game.local.toml`:

```toml
[source]
archive = "/copies/Galactic_Trader_1.13.sit"
```

The `CENTRIS_SOURCE` environment variable and `--source PATH` do the same for one build. `game.toml`
holds the SHA-256 of the program that is expected inside, so another release is rejected.

The archive, extracted resources, generated C, the finished program and its data folder are all
git-ignored. Do not commit them.

## Building

Needs Python 3.11 or later and a C compiler: MinGW-w64 gcc on Windows; gcc or clang with
`pkg-config libsdl2-dev libfreetype-dev unar` on Debian and Ubuntu.

On Windows, from PowerShell:

```powershell
git submodule update --init --recursive
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m centris build .
```

On Linux:

```bash
git submodule update --init --recursive
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m centris build .
```

The game warns about memory with more than 256 colours, so `game.toml` sets an 8-bit screen.

## Tests

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python -m ruff check .
```

The tests check the recompiler's reading of the program and play the real game with scripts,
without a window: a new game of several trading rounds: buying cargo, travelling, selling it and
travelling again.

## Releases

*Actions > Release > Run workflow* builds, tests and packages the game for Windows x64 and Linux
x64 and publishes both as a GitHub release. It asks for a version tag such as `v1.0.0`.

The workflow gets the original game from the release tagged `original-files` in this repository, so
that the archive never enters the git history. This has to be set up once: under *Releases > Draft a
new release*, create the tag `original-files`, attach `Galactic_Trader_1.13.sit`, tick *Set as a pre-release* and
publish it.

**The packages contain the original game's code and data. Keep this repository private.** The
workflow refuses to run if the repository is public.

## Updating Centris

```powershell
.venv\Scripts\python tools\bump_centris.py --dry-run
.venv\Scripts\python tools\bump_centris.py --branch --commit
```

This moves the submodule to the newest `main`, rebuilds from scratch and runs the tests and `ruff`.

## Layout

| Path | Contents |
| --- | --- |
| `centris/` | Centris submodule: the generic recompiler and Toolbox runtime |
| `game.toml` | This game's configuration: names, source files and runtime settings |
| `tests/test_game.py` | Recompiler checks and scripted runs of the game |
| `tools/package.py` | Puts a finished build into a release archive |
| `tools/bump_centris.py` | Moves the submodule forward and checks the result |
| `.github/workflows/release.yml` | The release pipeline |

Centris stays generic: nothing about this game belongs in the submodule.

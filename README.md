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

## Centris updates

Every day the "Update centris" workflow looks for a newer Centris that passed its own checks. It builds and tests the game with
it, and commits it to `main` if everything works. If not, the game keeps its version and an issue links to the failed run. It can
also be started by hand under Actions. Players get the update with the next release.

## Releases

The [releases page](https://github.com/alondero/galactictrader-recomp/releases) has ready-made builds for Windows, Linux and Android. They leave out the
original's pictures, sounds, text and other data, so you need your own copy of `Galactic_Trader_1.13.sit`:

1. Unpack the download.
2. Put `Galactic_Trader_1.13.sit` in its folder, still packed.
3. Start the game. The first start reads your copy, which can take a minute.

On Android (5.0 or later, 64-bit ARM), install the `.apk` instead. It asks for `Galactic_Trader_1.13.sit` when it first starts. Its icon is the
original's, the only picture from it that the app holds.

v0.0.1 predates these builds and holds only source code.

Maintainers publish a release with *Actions > Release > Run workflow*, which asks for a version tag such as `v1.0.0`. The
workflow builds and tests the game, checks that none of the original's data is in the executable, and checks that the
download plays like the ordinary build once completed. It takes the original from a private repository, which needs the
first two of these settings under *Settings > Secrets and variables > Actions*:

- the variable `ORIGINALS_REPO`: the private repository with `Galactic_Trader_1.13.sit` in its root, as `owner/name`;
- the secret `ORIGINALS_PAT`: a fine-grained token that can only read the contents of that repository;
- the secret `ANDROID_KEYSTORE`: the key that signs the Android app, as a keystore file in base64;
- the secret `ANDROID_KEYSTORE_PASSWORD`: its password.

Make the keystore once and keep a copy of it: Android installs an update only if it has the same key.

```sh
keytool -genkeypair -keystore release.keystore -storetype PKCS12 -alias release -keyalg RSA -keysize 4096 -validity 20000 -dname "CN=release"
base64 -w0 release.keystore
```

**Do not share the result of an ordinary `centris build`: it contains the original's data.** To make a build you can
share, run `python -m centris package . v1.0.0` (needs `pip install pyinstaller`).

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
| `tools/bump_centris.py` | Moves the submodule forward and checks the result |
| `.github/workflows/release.yml` | The release pipeline |

Centris stays generic: nothing about this game belongs in the submodule.

## Licence

The code in this repository is released under the MIT licence; see [LICENSE](LICENSE). The licence does not cover
Galactic Trader itself, which belongs to its owners and is not included. This project is not affiliated with or
endorsed by them or by Apple Inc.

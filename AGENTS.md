# Working on pdbv

Notes for coding agents, and for people who want to know how the work is done here. The [README](README.md) explains what the program does and how to use it.

pdbv is a viewer for protein structures, written entirely in [Blood](https://github.com/anomalyco/blood) with OpenGL 3.3. It runs on Linux (X11) and macOS.

## Commands

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood check                  # types and ownership, quick
blood test                   # all tests; -k NAME for some
blood lint --dead            # compare with main: older findings are known
blood build -o build/pdbv
blood build --target macos-arm64 --emit ir -o DIR    # on Linux: does the macOS code compile?
build/pdbv --fetch 1HEL
```

`ci/versions.sh` has the version of Blood that CI uses. `blood guide` explains the language, and `blood show NAME` a symbol.

Before a commit: `check`, `test`, `lint` and `build` pass, the macOS code compiles, and what changed on the screen has been looked at.

## Looking at the result

- Tests don't show whether something looks right. Take a picture, open it and look at it.
- `build/pdbv FILE --headless --spin 4 --shot picture.png` makes a picture without opening a window; `--spin N` turns the molecule for N images and then quits, which is when the picture is saved. On Linux it still needs an X display, which can be a virtual one (`xvfb-run -a`). `--atoms` and `--plots` show more.
- To try the mouse, keys and dialogs, use a virtual display such as Xvfb with `WAYLAND_DISPLAY` unset. Don't open windows on the user's screen or pages in their browser.
- Set `XDG_CONFIG_HOME`, `XDG_DATA_HOME` and `XDG_CACHE_HOME` to temporary folders, so that the user's settings, bookmarks and maps stay as they are. `ci/try.sh` does this.
- A new config folder counts as a first run and opens the help.
- Try both dark and `--light`, and more than one structure. Useful entries: 1HEL (small, one chain, fourfold screw axis), 4INS (chains that belong together, threefold axes), 5LTP (six copies in the file), 3POZ (ligand), 1CRN (tiny).

## Where things are

| Folder | |
| --- | --- |
| `src/main.blood` | start and command line |
| `src/chem` | reading PDB and mmCIF, the model, bonds, folds, hydrogen bonds, copies |
| `src/density` | electron density maps, space groups, symmetry elements |
| `src/surface` | molecular surface, charges and potential |
| `src/plots` | Ramachandran, chi and B-factor data |
| `src/paper` | finding residues in the text of articles |
| `src/net` | downloads, with libcurl |
| `src/gfx`, `src/win` | geometry and matrices; OpenGL, fonts, bindings to the system |
| `src/app` | `View`: what is shown, and everything that can be done with it (`Action`) |
| `src/desk` | the window: `State`, messages, layout, commands, tips, help |
| `movies` | the movies of the README, and the script that records them |
| `ci` | setup, packaging and checks for GitHub Actions |

Tests are beside the code, in `*_tests.blood`.

- An action goes into `Action` (`src/app/action.blood`) and `View.act`. Keys, menus, buttons and the command search all use it.
- A new feature usually also needs: a command in `src/desk/commands.blood`, a tip in `tips.blood`, its keys and use in `help.blood`, undo if it adds something, a place in bookmarks if it is part of a view, and the README. A test fails when a key is missing from the help.
- What a file, a bookmark or an article says is not to be trusted: check it, and leave out what makes no sense.
- Old bookmarks and settings have to keep working.

## Blood

- A closure that captures can't be stored in a `let`. Pass it straight to a call.
- `priv` is private to the file, but names have to be unique in the whole namespace, tests included.
- `Map.get`, `find` and `rfind` fail when there is nothing: use `??`.
- The same `mut` place can't be passed twice in one call. Copy to a local first.
- Every function lists its `needs`, up to `main`.
- Nested arrays of integers need a type: `[1i32, 0, 0]`.
- Colors are `0xBBGGRR`. Matrices are column-major, and `a.mul(b)` applies `b` first.
- The `ui` package reports the release of a key (`KeyUp`) only on macOS. On Linux, a key that is held can only be told by its repeats, and on Wayland these only come in a poll that finds nothing waiting (see `State.tick_laser` and the second poll in `src/desk/main.blood`).

## Style

- Follow the code around it: short doc comments that say what something is for, in plain words, and no comments that repeat the code.
- Text on the screen is short and in plain English.
- The README uses a neutral or passive voice, not "I" and not the author in the third person. The author is named once.
- Sources of tables and methods are credited in `NOTICE.md`. The license is GPL-3.0-only, so anything added has to be compatible.
- State limits openly: what is an approximation, what is not drawn, what has not been tried.

## Git and GitHub

- `main` is what is published. Work on a new branch and commit there, then ask before merging, pushing, closing an issue or deleting a branch. Merge with `--ff-only`.
- For a larger feature, propose a plan first. Some start as an issue.
- A commit message has a short title that says what the program does now, then why and how in a few lines. Commits by Claude end with a `Co-Authored-By` line.
- Add files by name (`git add src README.md`), not `git add -A`: structures (`*.cif.gz`) that belong to the user may lie in the folder.
- Never put personal details in commits, issues or requests to other services.
- `install.sh` replaces the user's installed program. Run it only when asked.
- when the prompt begins with "new feature", create a github issue first, ask questions if necessary and update the issue with the understanding
- all commits for an issue should reference the issue

CI checks, tests, builds and draws a structure on Linux and macOS for every push. When the macOS job is cancelled after 15 minutes with "not acquired by Runner", GitHub had no free Mac: run it again later with `gh run rerun ID --failed`. Until it has passed, say that the change has not been tested on macOS.

## Releases

Only when asked.

1. Change the version in `package.blood`, `src/main.blood` and the About text in `src/desk/state.blood`.
2. Merge and push `main`, and wait until both CI jobs pass.
3. Push the tag `vX.Y.Z`. This publishes the release at once, with the packages.
4. Improve the generated notes with `gh release edit`.

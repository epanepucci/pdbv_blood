# pdbv in Blood

A viewer for protein structures in PDB files. This is a rewrite of
[pdbv](../pdbv) in [Blood](https://github.com/anomalyco/blood). It has no C code of its own:
it calls X11, OpenGL 3.3 (GLX), FreeType and fontconfig directly.

## Build and run

You need Blood 0.0.26, Clang, and the development packages of libX11, libGL, FreeType and
fontconfig. It runs on 64-bit Linux, under X11 or Xwayland.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood build -o build/pdbv
blood test
build/pdbv -f protein.pdb
```

Run `build/pdbv` without arguments for the options, and press F10 in the window for the keys.

| Mouse | |
| --- | --- |
| Left click | pick an atom |
| Left drag | draw a figure, after pressing 1, 2 or 3 |
| Right click | menu |
| Right drag | rotate |
| Shift + right drag | pan |
| Wheel | zoom |
| Shift + wheel | thickness of the visible slab |
| Ctrl + middle drag | move in depth |

`PDBV_SAMPLES` sets the antialiasing (4 by default, 0 for none). `PDBV_VSYNC=0` stops waiting
for the screen's refresh.

Blood warns that Clang 23.1.6 can miscompile loops. Use Clang 23.1.8 or later, or name another
one with `BLOOD_CC`.

## Files it writes

- `<file>_pdbv`: saved work, next to the PDB file. The original program can read it, and the
  other way round.
- In the current directory: `pdbv_N.rgb` (image), `<name>_pdbvN.pdb` (range of residues),
  `pdbv_chi12.dat` and `pdbv_bfactor.dat`.

## Source

- `src/chem`: reading PDB files, atom types, geometry, bonds
- `src/plots`: Ramachandran, chi and B-factor data
- `src/gfx`: matrices and meshes
- `src/win`: the C functions, windows and events, OpenGL, fonts
- `src/app`: the viewer's state and actions, menus, saved files, the main loop

## Differences from the original

- The mouse buttons do other things; see the table above.
- The At.1 to At.4 lines appear once atoms are picked, and measuring asks for enough picks.
- `-b` colours the main window too.
- The chi and B-factor plots handle residues numbered 1000 and up.
- Dumps and images skip file names that already exist.
- The text colour menu gives the colour it names.
- Unknown options are an error.

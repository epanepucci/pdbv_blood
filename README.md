<img src="assets/logo.svg" alt="The pdbv logo: a six-membered ring with a tail, like the letter p" width="112">

# pdbv

A viewer for protein structures in PDB and mmCIF files.

![The kinase domain of EGFR (3POZ) turning in pdbv: first as its trace, then as ribbons, and last with its surface colored by charge](movies/overview.webp)

Author: Ezequiel Panepucci, [MAX IV Laboratory](https://www.maxiv.lu.se/), Lund University, Sweden

pdbv is written in [Blood](https://github.com/anomalyco/blood) and has no C code of its own: it calls OpenGL 3.3, libcurl and the libraries of each system directly: X11, FreeType and fontconfig on Linux, Core Text on macOS. It is free software under the [GPL 3.0](#license).

## History

- **1992–1995:** pdbv was written in C and IRIS GL for Silicon Graphics workstations, at the Institute of Physics of São Carlos, University of São Paulo, Brazil. The oldest date in its source is 15 June 1992.
- **2 June 1995:** it was announced on the newsgroup `bionet.molec-model` as a "PDB viewer for SGI IRIX 4.0.5 or later". It already had the four-atom buffer, the sphere of atoms around a picked one, and the Ramachandran plot.
- **March 1998:** the last dated changes were made to the IRIX version.
- **December 2026:** the C program was ported to Linux, over a small layer that stands in for IRIS GL, and then rewritten in Blood as version 2.0. New are mmCIF files, downloads, electron density, ribbons, a new interface, and current reference data for the plots.

"The original" below is the C program.

## Developed by Claude

The Blood version was developed by [Claude](https://claude.com/claude-code), Anthropic's AI model, working in Claude Code. The Blood code, its tests and this documentation were written by Claude, under the direction of the author, who decided what the program should do and tried it out. The work was based on the original C program, whose design and commands live on here.

## Collaborate

Collaboration is welcome, whether on the code, on using pdbv in teaching or research, or on new ideas. The author can be contacted through [GitHub](https://github.com/epanepucci) or by opening an issue in this repository. Bug reports are welcome too: please name the PDB entry, and say what was done and what was seen.

## Install

[Releases](https://github.com/epanepucci/pdbv_blood/releases) have a package for each system. Between releases, each run of [Build](https://github.com/epanepucci/pdbv_blood/actions/workflows/build.yml) keeps what it built for a while; downloading that takes a GitHub account.

- **Linux** (64-bit Intel or AMD, with glibc 2.35 or later, such as Ubuntu 22.04): unpack `pdbv-…-linux-x86_64.tar.gz` and run `./install.sh` in its folder, or just `./pdbv`. It needs a Vulkan driver, OpenGL, and X11 or Xwayland, and these libraries, which desktops usually have: libX11, libxcb, libwayland-client, libxkbcommon, FreeType, HarfBuzz, fontconfig and libcurl.
- **macOS** (15 or later, Apple Silicon): unpack `pdbv-…-macos-arm64.zip` and move `pdbv.app` to Applications. It isn't signed with an Apple developer account, so macOS refuses to open it the first time; "Open Anyway" in System Settings, Privacy & Security allows it. From a terminal, the program is `pdbv.app/Contents/MacOS/pdbv`. The macOS version is new and has mostly been tried by automatic tests, so reports are very welcome.

Reading PDF files needs `pdftotext`: from the package `poppler-utils` on Linux, or with `brew install poppler` on macOS.

## Build and run

On Linux, building takes Blood 0.0.26, Clang 23.1.8 or later, [wgpu-native](https://github.com/gfx-rs/wgpu-native/releases) v29 with its headers in `/usr/local/include` and its library in `/usr/local/lib`, and the development packages of libX11, libGL, FreeType, fontconfig, HarfBuzz, Wayland, xkbcommon, XCB and libcurl. `ci/setup-linux.sh` installs all of them on a throwaway Ubuntu machine. On macOS it takes Blood and Xcode or its command line tools, 16.3 or later.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood build -o build/pdbv
blood test
build/pdbv protein.pdb
build/pdbv --fetch 3POZ
```

`build/pdbv --help` lists the options. "Help" in the toolbar, F10 or ? explains the use, the keys and the mouse, each on a tab. It opens by itself the first time that pdbv runs, which is when there is no `~/.config/pdbv` yet. Ctrl K searches the commands. On macOS, the command key takes the place of Ctrl.

"Take a tour!" in the help, or "Take the tour" in the search, shows what the program can do in 13 steps. It opens the entry 3POZ and goes through styles, ligands, plots, surfaces and bookmarks. Next and Back, or the arrow keys, go from step to step, and Escape ends it. The molecule can be turned meanwhile. What was open comes back at the end, and the bookmarks of the tour are not saved. The entry is fetched the first time and kept in `~/.cache/pdbv`.

| Mouse | |
| --- | --- |
| Left click | pick an atom |
| Left drag | rotate (outside of the ball: roll), or draw a figure after pressing 1, 2 or 3 |
| Double click | center on an atom |
| Middle click | the same, without selecting it |
| Right click | menu |
| Right drag | rotate, in the same way |
| Shift + left or right drag, or middle drag | pan |
| Ctrl + drag | move in depth |
| Wheel, or two fingers on a trackpad | zoom |
| Shift + wheel | thickness of the visible slab |
| Ctrl + wheel | contour level of the electron density |

Nothing needs a middle button. Two fingers do all that the wheel does, also with Shift and Ctrl, and on plots and the sequence.

To install pdbv for yourself, build it and run `./install.sh`. It copies `build/pdbv` to `~/.local/bin`, so that `pdbv` works in any folder if that is in your `PATH`, and it writes an icon and an entry for the applications of the desktop in `~/.local/share`. Wayland desktops take the icon of a window from there. Run it again after each build to install the new version. `./install.sh --remove` deletes all three.

Blood warns that Clang 23.1.6 can miscompile loops. `BLOOD_CC` names another Clang.

`movies/record.py` records the movies of this page again, on a hidden display, for when the interface has changed. It runs on Linux and takes ffmpeg, and Xvfb or mutter with Xwayland.

GitHub Actions checks, tests and builds each push on both systems, and draws a structure to a picture. Pushing a tag such as `v2.0.0`, with the same version in `package.blood`, makes a release.

## Files and the Protein Data Bank

It opens PDB files and mmCIF files, also when gzip has packed them. Large structures only come as mmCIF; they start zoomed out so that all of them is visible.

"Open", Ctrl O and F lead to one dialog for files and for the Protein Data Bank. What you type decides:

- Nothing yet: the recent files come first, then the current folder.
- A PDB code, such as `3POZ` or `pdb_00003poz`, or the pasted address of an entry's page: files that are this entry come first, then "Fetch 3POZ".
- A part of a name: the recent files and those of the folder that have it. Titles of recent files count too.
- A path that starts with `/` or `~/`: the list follows it from folder to folder.

A fetched entry comes from the RCSB. The file is kept in the current folder, for example as `3POZ.cif.gz`. If it is already there, that file is opened. Only the code is sent.

The last 15 files are remembered in `~/.config/pdbv/recent`. `pdbv` without a file starts with the dialog that lists them.

Hydrogens are not read. Where a residue was refined in more than one conformation, the first one
that the file gives for that residue is shown, and the others are left out; "About this structure"
says so. The letter is chosen for each residue on its own, so a fragment that a pipeline refined as
the changed state, under a letter of its own, is shown like anything else.

## Copies of the molecule

Crystals often have several copies of a molecule beside each other (the "asymmetric unit"), and files have all of them. 5LTP, for example, has six. When an mmCIF file lists several assemblies that have no chain in common, each is a molecule or complex of its own, and pdbv opens with the first one only.

- "Copies", near the top of the side panel, goes to another one, with its own ligands and waters, or shows all. Files with many copies have a list there.
- Everything else is then about this copy: the sequence, plots, surfaces, neighbours, hydrogen bonds and the files that are written. Contacts between copies need "All". The summary behind the name still counts what the whole file has.
- Files whose chains belong together, and those that list no assemblies, such as PDB files, open whole. "Chains" in the same place shows one chain. Sugars and ligands with a chain name of their own go with the nearest chain.
- Ctrl K and `-a` find residues of the other copies by their full name, such as `100E`, and show that copy.
- Selected atoms and measurements stay when their atoms are still there. Bookmarks remember the copy; older ones show all.
- `--copy 2` starts with the second copy, and `--copy all` with everything.

Only atoms in the file are shown. Copies that symmetry would add are not made.

## Electron density

![Choosing the drug of 3POZ in the list of ligands, zooming in on it, adding its neighbours, and turning on the 2Fo-Fc electron density](movies/ligand.webp)

M shows the 2Fo-Fc map in blue, at 1.5 sigma. Shift M shows the difference map Fo-Fc: green (+3 sigma) where the model lacks something, red (-3 sigma) where it has too much. The side panel changes the levels, and how far the contours reach.

- The contours follow the middle of the window. Center on an atom and zoom in to see them well.
- Maps come from the coefficients that the RCSB computes for its validation reports. They are kept in `~/.cache/pdbv`.
- Levels are in sigma, the deviation over the whole unit cell.
- Only crystal structures have these maps. The map has to fit the open file: it needs the same unit cell, and 2Fo-Fc needs density at the atoms.
- A map takes about 0.1 s to make. For the largest crystals it can take some seconds, during which the window waits.

### Map files

"Open a map file" in Ctrl K reads a map that is already on a grid, as CCP4 and MRC files hold it:
the event maps of a fragment screen, or anything a refinement program wrote. It takes the place of
the 2Fo-Fc map, or of the difference map with the second command, and the panel names it after its
file. Levels stay in sigma, here the deviation of the file's own values about their mean.

- `.ccp4`, `.mrc` and `.map`, gzipped or not; the values as bytes, as whole numbers of two bytes,
  or as numbers of four (modes 0, 1, 2 and 6), either way round, with the axes in any order.
- The map has to belong to the same crystal: its cell is compared with the open structure's.
- The grid is laid over the whole unit cell. A file that covers only a part of it, as a map around
  one molecule does, leaves the rest at its mean.
- A file without the `MAP` mark that every CCP4 and MRC file carries is refused.
- Nothing is written back: pdbv only reads maps.

## Unit cell and symmetry

![The unit cell and symmetry elements of 1HEL, and three copies of the molecule made by clicking a fourfold screw axis](movies/crystal.webp)

Structures from X-ray diffraction have "Crystal" in the side panel, with the name of the space group.

- "Unit cell" draws the cell that has the middle of the molecule in it. The edges a (red), b (green) and c (blue) start at its origin, o. The view goes back until all of the cell can be seen, and Space then does the same.
- "Symmetry elements" adds the axes that go through this cell, its faces included: solid lines are rotation axes, and dashed ones screw axes. The ends have the signs of the International Tables (a lens for 2, a triangle for 3, a square for 4, a hexagon for 6) and the symbol, such as 2₁. Each order has its own colour. Cells with more than 90 axes have no symbols.
- Centres of symmetry are small crosses. They, mirror planes and glide planes only occur in crystals of both hands of a molecule; the planes aren't drawn.
- The axes are worked out from the operations of the space group, of which pdbv knows the 92 that crystals in the Protein Data Bank have.

Click a symmetry element to copy the molecule with it. The one under the pointer is marked.

- Each click adds the next molecule around the axis: one for 2, two for 3, and so on. When all are there, one more click takes them away. On a screw axis, which goes on without end, each is the one nearest to the first.
- The message has the operation, such as `-x+1/2, -y, z+1/2`.
- A copy has everything that is shown of the molecule, in a tinted colour, and follows every change. It is only a picture: atoms can be selected in the first molecule only. Density is not copied.
- "Remove" in the side panel takes all of them away, and U the last one. When most of a copy would be out of sight, the view goes back until there is room for all copies around that axis; Space does the same. They stay when the symmetry elements are hidden.

### Symmetry related neighbours

"Show symmetry related neighbour" in Ctrl K shows what the rest of the crystal has near the selected atom: every residue, ligand, ion and water of a symmetry copy with an atom within 5 Å of it.

- They are sticks in a purple tint with their names, and waters are balls. The message counts them. The view stays where it is.
- All operations of the space group count, and the same molecule in the next cells. An atom on a symmetry axis isn't its own neighbour.
- "Symmetry distance" under "Display" sets another distance, from 1 to 20 Å, and changes what is shown at once.
- For another atom, the new ones replace those shown before; U goes back. "Crystal: remove the symmetry related neighbours" in Ctrl K takes them away.
- When only one copy of several in the file is shown, the symmetry copies of all of them count. The other copies in the file itself don't, because the symmetry of the crystal doesn't relate them: "All" under "Copies" shows those.
- Their atoms can't be selected or measured.

Bookmarks remember all of this.

## Fragment screening campaigns

In a crystallographic fragment screen, one crystal form of a protein is soaked with a library of
small fragments, one fragment per crystal, and a dataset is collected from each. What reaches the
scientist is a folder of refined structures of the same protein, a few percent of which hold a bound
fragment. The questions that follow are about the whole set: where fragments bound, how many at each
place, and what the fragments of one site have in common.

"Open a campaign" in Ctrl K reads such a folder, and `pdbv --campaign DIR` opens one at once. The
ligands that all the datasets bound are then shown together, in blue, on one structure.

- Every `.pdb`, `.ent` and `.cif` file, gzipped or not, in the folder and one level down, is read in
  the order of its name. A dataset goes by the name of its file, or of its folder when the files are
  all called `refine.pdb` or the like, as pipelines write them.
- The first file is the reference: the copy of the protein that everything is shown on. Opening a
  structure first, or naming it on the command line, makes that one the reference instead.
- A hit is a ligand or a sugar with two atoms or more. Waters, single atoms such as ions, and the
  usual solvents, salts, buffers and cryoprotectants (`DMS`, `GOL`, `EDO`, `SO4`, `MPD`, `EPE` and
  about thirty others) are not hits.
- The datasets are taken to be in the same frame, which is checked: the unit cell has to be within
  2% and 2°, and the C-alphas of the same chains and numbers within 2 Å. A dataset that isn't is
  moved there, first by an operation of the space group with the cells between, and then by a
  least-squares fit of its C-alphas. The list says how many don't fit even so; their fragments are
  shown all the same, because a missing hit is worse than a crooked one.
- Each fragment is then placed on the copy of the protein that it touches, which needn't be the one
  its own file has.
- Fragments whose middles are within 7 Å of one another make a site. Sites are numbered by how many
  fragments they hold, and named by the residues that line them. "Site distance" under "Display"
  sets another distance, and groups them again at once.
- "Hits" in the toolbar lists the sites and what bound at each, with the dataset, the ligand and its
  occupancy. A click goes to one and zooms in on it; "Previous" and "Next" step through them. The
  view only moves and zooms, never turns, so one fragment can be compared with the next. The message
  names the residues that the fragment touches, and "Residues around it" adds them to the picture. U
  goes back a step, and Space shows the whole molecule again.
- Ctrl K finds a hit by its dataset or its ligand, such as `5RG1` or `T9J`.
- The fragments are a picture only: their atoms can't be selected or measured, and the structure
  that is open is the only one whose atoms can.
- A `.csv` beside the models, or one level down, is read as the pipeline's own table: the dataset
  by a column called `dtag`, `dataset`, `crystal`, `sample`, `name` or `file`, and what it made of
  it by `ligand confidence`, `verdict`, `hit`, `status` or `ligand placed`, with the compound by
  `compound`, `ligand`, `fragment` or `smiles`. What it says about a dataset is shown with the hit.
  Rows that name no dataset of the folder are counted and left alone, since a file is not to be
  trusted over what is actually there.
- The scientist's own verdict — hit, maybe, no — and a remark go with each hit, from the panel or
  Ctrl K. They are kept in `~/.local/share/pdbv/campaigns`, beside the bookmarks: **nothing is ever
  written in the campaign's folder**.
- "Write a table" puts all of it in `<folder>_hits.csv`, in the folder pdbv was started in: the
  dataset, the ligand, the site and what lines it, the occupancy, the B-factor, the resolution, how
  the dataset was brought into the frame, what the pipeline said, the verdict, the remark, and every
  residue the fragment touches. Such a file is not read back in as a pipeline's table.
- Bookmarks keep the campaign's folder and which hit or site was shown, and find it again when the
  same campaign is open.
- Going to a hit shows the map of its dataset, when one lies beside the model: a file of the
  dataset's own folder, or one in the folder of the campaign whose name begins with the dataset's.
  A name with `event` in it comes first, since that is the map a fragment was found in, and such a
  map means nothing away from the fragment it was made for.
- The files are read ten at a time, between drawings, so the window stays alive and the count rises
  while a large campaign comes in. Forty datasets of 2,700 atoms take about 0.3 s. Only the
  fragments are kept, a few thousand atoms for hundreds of datasets, so the protein of each dataset
  costs nothing after it has been read.

What this does not do: it reads what a pipeline has already refined, and nothing else. It does not
read a [PanDDA](https://github.com/ConorFWild/pandda_2_gemmi) folder layout, does not compute event
maps or any other density (it only shows the map files that are there), does not score how well a
fragment fits its density, does not align different proteins or crystal forms, and does not judge a
hit.

## Ribbons

G shows the protein as ribbons: flat bands for helices, arrows for strands and a tube for the rest. They can be coloured by structure, chain, position in the chain (rainbow) or B-factor.

The program finds helices and strands itself, from the hydrogen bonds of the main chain (Kabsch and Sander, 1983). It doesn't read `HELIX` and `SHEET` records, which often count one more residue at each end. 3-10 helices and strands of two residues are drawn as tubes, and so is a model with only C-alphas. Nucleic acids have no ribbons.

## Surface

K shows the surface of the protein: what a ball the size of water (1.4 Å) can touch. It is calculated in the background when a file opens, so it is usually there at once. Shift K shows the surface of everything else: ligands, sugars, ions, DNA and RNA, but not water. That one is calculated when it is first shown.

- "Color", "B-factor" and "Charge" in the side panel choose what a surface is coloured by, and show it: one colour, the B-factor of the nearest atom, or the electrostatic potential. "Display" has the same choice, and the colours and the transparency.
- Of a transparent surface only the nearest layer shows. Clicks go through it, to the atoms.
- The surface is found on a grid of 0.5 Å, or a wider one for very large structures. With 14 processor cores, a protein of 2,400 atoms takes 0.1 s and one of 32,500 atoms 1.4 s.
- Of files with several models, such as those of NMR structures, the first one counts.

"Charge" shows the electrostatic potential next to the surface, from red (negative) to blue (positive). It is an approximation, to look at and not to quote:

- It follows Coulomb's law with a dielectric that is 4 times the distance, 1.4 Å outside of the surface, as [ChimeraX](https://www.cgl.ucsf.edu/chimerax/docs/user/commands/coulombic.html) does. It takes no account of salt or of the shape of the protein. For that, the Poisson-Boltzmann equation has to be solved, for example with [APBS](https://apbs.readthedocs.io/).
- The charges are the PARSE set (Sitkoff, Sharp and Honig, 1994). The program places the hydrogens itself.
- Histidines count as neutral. Modified residues count with their main chain only, and incomplete side chains not at all. The end of a chain is charged where the file has its last oxygen, and the start if its residue has number 1 or lower.
- Ligands and ions are left out, also where they touch the protein.

## Display settings

"Display" in the toolbar opens a panel with sliders.

- How dragging rotates:
  - "Axes": left and right turn about the vertical axis of the screen, up and down about the horizontal one.
  - "Axes + roll": the same, and a drag that starts near the edge of the view rolls the model, like turning a steering wheel.
  - "Arcball" (at the start): the mouse holds a ball around the model (Shoemake, 1992). Dragging back to where it began brings the old view back, and outside of the ball it rolls. The model turns by twice the angle on the ball.
  - X, Y and Z choose a single axis for all three, and B goes back to both.
- The colour and the transparency of the surfaces, and the potential that has the full red or blue.
- Spheres: for no atoms, for water (at the start), for all single atoms such as ions, or for every atom. Single atoms that are not spheres are crosses, as in the original.
- How thick sticks are, and how large the balls between them.
- The size of the spheres is a part of each atom's van der Waals radius (Bondi, 1964). 20% makes balls and sticks, 100% fills the space. Elements that have no such radius get 2 Å.
- The width of lines and the size of labels.
- The thickness of ribbons, the widths of helices, strands and arrows, and how smooth they are.
- How strongly things fade with depth, and how strong the highlights are.
- How far the sphere around a selection reaches, and how far neighbours are looked for, in the molecule and in the crystal.

The settings stay when another file is opened, and after quitting, in `~/.config/pdbv/display`. "Reset" goes back to the start. Bookmarks don't record them, and `-r` and `-n` only count for one run.

## Ligands and residues

Ligands and sugars are sticks when a file opens, and ions are balls. What they are comes from the file: from the table of compounds in mmCIF files, and from `HETNAM` in PDB files.

- The sequence names them (`03P`, `SO4`): ligands in orange, sugars in green, ions in purple. Many waters in a row are one cell, such as "126 waters", which a click opens and closes. DNA and RNA have their letters.
- "Ligands" beside the sequence lists them by name. Ctrl K finds them by name, also by a part of the full one, such as "sulfate".
- The residue of the selected atom can be lines, sticks, or balls and sticks. The buttons are under "Selected" in the side panel, and also in the menus. Shift R goes from one to the next, R shows lines, and Ctrl R hides the residue. Each residue keeps its own style; F5 hides them all.
- Shift O adds the neighbours of the selected residue, ligand, sugar, ion or water: every residue and water with an atom within 4 Å of any of its atoms. New ones are lines, and those shown already keep their style. U takes them away again. The up and down arrows set another distance, and so does "Display".
- Bonds of these residues come from the table in mmCIF files. In PDB files, atoms closer than 2.04 Å are bonded, which misses those of iodine.

## Bookmarks

![Keeping a view of the drug with a note, then going back through the bookmarks before it](movies/bookmarks.webp)

Ctrl B keeps the view you see: the selected atoms, center, orientation, zoom and slab, and which objects are shown. The dialog asks for a name, whether to keep the measurements as well (with labels, hydrogen bonds, drawings and texts), and for a note.

- "Bookmarks" in the toolbar lists those of the open structure. A click goes there. "Edit" changes the name and the note, and "Update" replaces the view by the one you see. Ctrl K finds bookmarks by name or note.
- Drag a bookmark up or down to change the order. "Previous" and "Next", or the keys `,` and `.`, go through them in this order.
- The bookmark that you go to shows its whole note in an inset over the molecule. It grows with the text, and scrolls when the text is too long. Escape closes it.
- A bookmark with measurements replaces those on the screen; U brings the old ones back. One without leaves them alone.
- Electron density that a bookmark shows is fetched if it isn't there yet.

They are JSON files in `~/.local/share/pdbv/bookmarks`, one for each structure. The PDB code decides, so `3poz.pdb` and `3POZ.cif.gz` have the same bookmarks. Files without a code go by their path, and lose their bookmarks when they are moved. Atoms go by name; measurements of atoms that a file doesn't have are left out, which the program says.

### Recording a motion

A new bookmark shows its note over the molecule, and there "Record motion" records how the molecule is turned, moved and zoomed from that view on, and how the slab changes. This is optional, and can also be done later.

- Hold L while moving the mouse to show a laser pointer. It works with and without a mouse button, so one can point while turning the molecule.
- "Stop" or Escape ends the recording and saves it. Two minutes is the longest. What is shown can't be changed in the meantime, and clicks select nothing.
- "Play" goes to the bookmark and shows the motion. Using the mouse, a key or a button stops it.
- "Record again" replaces the motion, and "Delete" takes it away. "Undo" in the list of bookmarks brings the last one back. "Update" also takes the motion away, because it started from the old view.
- The laser pointer is saved in relation to the molecule, so it points at the same atoms in a window of another size.
- On Linux the program can only tell that L is released when it stops repeating. The laser pointer stays on for a quarter of a second longer, or for 0.9 seconds after a short press, and needs the repeat of keys to be on in the settings of the desktop. On macOS the laser pointer has not been tried.

### Sending them to someone else

"Export" in the list saves all bookmarks of the structure, with their motions and in their order, as `<name>_bookmarks.json` in the current folder. Only the name of the structure's file is written, not its folder.

Whoever gets the file opens it with "Open", or with `pdbv 3POZ_bookmarks.json`. Its bookmarks are added to their own, and the first one is shown. If the structure isn't open, pdbv looks for it in the current folder and among the recent files, and otherwise fetches it from the Protein Data Bank. A structure without a PDB code has to be sent too, with the same file name, and opened first or along with the bookmarks: `pdbv model.pdb model_bookmarks.json`.

## Bookmarks from papers

"Papers" in the list of bookmarks, or "Bookmarks from papers and PDFs" in Ctrl K, looks for the places that an article writes about.

- "Get the main paper" gets the paper that the file names from PubMed Central. Only its PubMed number or DOI is sent. Many papers aren't free to use there; then only the abstract comes, which hardly ever names residues.
- "Add a PDF" reads an article from a file. Several can be added, also other papers about the structure. Besides PDF files, it takes plain text and the XML of PubMed Central. Files are read on this computer only.
- "Ligand sites" needs no article: it takes the residues within 4 Å of each ligand, or 3.2 Å of a metal. Salts and buffers are left out, and so are the same sites in other copies of a chain.

The list shows what was found, with the sentence and the section or page. Untick what isn't needed; the rest become bookmarks with the sentence as their note. They are listed under the name of the article, and "Delete all" removes those of one article. Your own bookmarks are never touched.

This works by fixed rules, without a language model:

- Names such as `Asp171`, `D171`, `aspartate 171` and `D297A` count if the structure has that residue with that number, or if the file says that it was mutated. Methods and references are skipped.
- A place is a group of residues that one paragraph names and whose C-alphas are within 14 Å of one of them. A residue that is named at least 4 times can be a place alone. The 12 places that are named most are kept for each article.
- An article that numbers residues differently from the file, or writes about several proteins, can lead to wrong places. The sentence in the note helps to check that.
- Pages that are scanned pictures have no text to read.

Reading PDF files needs `pdftotext`, from the package `poppler-utils`.

## The sphere

A shows the atoms around the selected one, Ctrl A whole residues and Shift A side chains. While this sphere is shown, centering on another atom moves it there. F4 hides it.

## Hydrogen bonds

H shows the hydrogen bonds of the selected residue with all others, with their distances. Ctrl H removes them.

- One atom has to be able to give a hydrogen and the other to take one. The atoms are 2.3 to 3.5 Å apart, and the angle at the acceptor is at least 90°.
- Where the atoms around fix the hydrogen, as in the main chain, it has to be within 2.5 Å of the acceptor, with an angle of at least 120° at the hydrogen (Baker and Hubbard, 1984). For OH, water and lysine only the angle at the heavier atom counts.
- Oxygens and nitrogens of ligands count as both, because files don't say which have hydrogens. So does either nitrogen of a histidine. Neighbours in the crystal are not looked at.

## Plots

- The wheel zooms a plot around the pointer, and dragging with the left button moves it. "Whole plot" in its menu ends the zoom. The B-factor plot zooms along the sequence only.
- A click on a residue selects it, centers the molecule on it, shows the atoms up to 10 Å around it (the sphere object, which F4 hides), and zooms until they fill the window. `-r` or the left and right arrow keys set another distance.
- "Reset", or Space, shows the whole molecule again.

## Ramachandran plot

![Clicking the outlier in the Ramachandran plot, which brings its residue into view](movies/plot.webp)

The regions come from the [Top8000 reference data](https://github.com/rlabduke/reference_data) of the Richardson Lab at Duke University (CC BY 4.0), with MolProbity's limits. The validation reports of the Protein Data Bank use the same. There are six classes of residue with regions of their own: glycine, isoleucine and valine, residues before a proline, trans and cis prolines, and all others.

- It opens with all residues. "Clear" in its menu leaves only those you pick next.
- The line above the plot counts the favored, allowed and outlier residues of the whole structure. Each one is judged by its own class.
- Outliers are red dots, glycines cyan dots and the rest yellow crosses. Click one to select it; the text below the plot gives its angles and verdict.
- With all classes in one plot, the regions behind are the general ones, so a glycine may lie outside them and still be favored. "Residues" in the plot's menu shows one class with its own regions.

## Chi plot

Each point is a side chain, by its first two angles; those with only one are in a row above the frame. The large crosses are where atoms eclipse each other, which side chains avoid.

- Red dots are rotamer outliers: combinations of angles that fewer than 0.3% of good side chains have. Up to four angles count, so an outlier can lie among good points. The text below the plot gives them all.
- The limits and the data are those of MolProbity and the validation reports of the Protein Data Bank (Top8000, as above).
- The angles are the standard ones. A side chain with missing atoms gets no verdict, and glycine and alanine have no angles.
- "Only" in the menu shows one kind of residue.

## B-factor plot

The plot shows the mean B-factor of each residue; its menu adds the side chains, C-alphas and backbone. Click a point to select the residue.

- "Color by B-factor" colours the first line from blue (the lowest C-alpha of the structure) to red (the highest), as the ribbons do.
- "Average at this resolution" shows the average of X-ray structures at the same resolution, and a band that holds half of them. The text above the plot says where this structure stands among them.

The averages come from the 157,261 X-ray structures with protein in the Protein Data Bank that state their mean B-factor (December 2026). They are in `src/plots/typical.blood`: for example 21.9 Å² at 1.5 Å, 33.5 at 2.0, 48.9 at 2.5 and 68.3 at 3.0. These means are over all atoms, water and ligands included. No average is shown for other methods, or beyond 4.65 Å.

## The window

The interface is made with Blood's `ui` package. `--light` starts it in light colours.

- The toolbar measures between the selected atoms, opens the plots and changes the colours. A button is dim until enough atoms are selected.
- Rest the pointer on a button, switch or slider to see what it does and its keys.
- The panel on the left turns objects on and off, sets the slab and the line width, and describes the selected atoms.
- Under the name of the structure are its size and resolution. A click on the name shows what the file says about it: authors and dates, the method, resolution and R values, the crystal, molecules and organisms, ligands, and the publication. The journal and the DOI (or the PubMed number, without a DOI) are links that open the paper in the browser. What a file doesn't say is left out. Escape closes it.
- The strip at the bottom is the sequence. Click a residue to go to it, and use the wheel to move along.
- Plots open on the right. Click a point to select its atom, and use Options for the plot's menu.
- Ctrl K searches all commands and the residues: type `718A` to go to one. Ctrl O opens a file or fetches one.
- A right click on an atom opens a menu for it. The mouse and the keys otherwise work as above, except that Escape only closes things and Ctrl Q quits.
- "Save image" writes `pdbv_N.png`, twice as fine as the screen.

On Linux, the molecule is drawn with OpenGL through X, so a Wayland desktop needs Xwayland. Without wgpu-native the build works, but its window can't open. None of this applies to macOS.

## Files it writes

- In your home folder: `~/.local/share/pdbv/bookmarks` (bookmarks), `~/.config/pdbv` (display settings and recent files) and `~/.cache/pdbv` (maps, and the structure of the tour).
- In the current directory: `pdbv_N.png` (image), `<name>_pdbvN.pdb` (range of residues; `.cif` when chain names are too long for a PDB file),
  `<code>.cif.gz` (fetched entries), `<name>_bookmarks.json` (exported bookmarks),
  `pdbv_chi12.dat` and `pdbv_bfactor.dat`.

## Source

- `src/chem`: reading PDB and mmCIF files, atom types, geometry, bonds, helices and strands, ribbons
- `src/surface`: molecular surfaces, charges and the electrostatic potential
- `src/density`: crystal symmetry, Fourier transform, contours
- `src/net`: downloads from the Protein Data Bank and PubMed Central
- `src/plots`: Ramachandran, chi and B-factor data
- `src/gfx`: matrices and meshes
- `src/win`: the C functions, OpenGL, fonts
- `src/paper`: articles as text, the residues they name, and the places these make
- `src/app`: the viewer's state and actions, menus, bookmarks
- `src/desk`: the interface

[AGENTS.md](AGENTS.md) has notes for working on the code, for coding agents and people.

## Differences from the original

- Bookmarks take the place of saved work. `_pdbv` files are neither read nor written, and the ten custom objects that only such a file could define are gone.
- The mouse buttons do other things; see the table above.
- The At.1 to At.4 lines appear once atoms are picked, and measuring asks for enough picks.
- The Ramachandran plot has the Top8000 regions in place of PROCHECK's, and no theoretical ones.
- A click in a plot always moves the molecule there. Centering on the whole molecule also resets the zoom.
- Ligands are shown from the start, and residues can be sticks or balls and sticks. The original draws lines only.
- Angles have an arc, and the numbers of measurements move aside when they would cover another label. The original writes an angle on top of the atom's label.
- H shows the hydrogen bonds of the whole residue and checks who gives the hydrogen and the angles. The original shows everything within 2.3 to 3.3 Å of one atom.
- The chi plot has the standard angles. The original takes the smallest one where a side chain forks.
- The window is a new one, with a toolbar, panels and a command search in place of the pop-up menus. The option `-b` for its colour and the ten views on the keypad are gone.
- The chi and B-factor plots handle residues numbered 1000 and up.
- There is no "Scan Protein", which stepped through all residues of one kind. Ctrl K and the sequence go to a residue.
- Dumps and images skip file names that already exist.
- Choosing a text colour gives the colour it names.
- Unknown options are an error.

## License

Copyright (C) 1992–2026 Ezequiel Panepucci

pdbv is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License, version 3, as published by the Free Software Foundation. It comes WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. The full text is in [LICENSE](LICENSE).

The tables behind the Ramachandran and chi plots come from the Top8000 data of the Richardson Lab at Duke University, under CC BY 4.0. [NOTICE.md](NOTICE.md) has the credits and the papers to cite.

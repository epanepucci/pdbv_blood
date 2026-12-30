# Credits and notices

pdbv is Copyright (C) 1992–2026 Ezequiel Panepucci, and licensed under the GNU General Public License, version 3 (see [LICENSE](LICENSE)). It contains data made by others, which is listed here.

## Ramachandran and rotamer tables

`src/plots/rama_tables.blood` and `src/plots/rota_tables.blood` are made from the [Top8000 reference data](https://github.com/rlabduke/reference_data), which were produced in the Richardson Lab at Duke University.

- Copyright (c) 2016–2026 David C. Richardson, Jane S. Richardson, and contributors.
- Licensed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0), which comes without warranties.
- Changed for pdbv: the values of the contour grids are rounded to at most 90 levels, very small ones are left out, and the grids are packed into text. The authors have not endorsed pdbv or these changes.

If you publish results from these plots, please cite:

- Ramachandran regions: Williams CJ, Headd JJ, Moriarty NW, Prisant MG, Videau LL, Deis LN, Verma V, Keedy DA, Hintze BJ, Chen VB, Jain S, Lewis SM, Arendall WB, Snoeyink J, Adams PD, Lovell SC, Richardson JS, Richardson DC (2018) MolProbity: More and better reference data for improved all-atom structure validation. *Protein Science* 27(1):293–315. https://doi.org/10.1002/pro.3330
- Rotamers: Hintze BJ, Lewis SM, Richardson JS, Richardson DC (2016) MolProbity's ultimate rotamer-library distributions for model validation. *Proteins* 84(9):1177–1189. https://doi.org/10.1002/prot.25039

## Average B-factors

The averages in `src/plots/typical.blood` were counted for pdbv from entries of the [Protein Data Bank](https://www.wwpdb.org/), found with the search service of the [RCSB PDB](https://www.rcsb.org/) in December 2026.

## Atomic charges

The charges in `src/surface/charges.blood` are the PARSE set, checked against the table that comes with [PDB2PQR](https://github.com/Electrostatics/pdb2pqr) (BSD license). Please cite: Sitkoff D, Sharp KA, Honig B (1994) Accurate calculation of hydration free energies using macroscopic solvent models. *Journal of Physical Chemistry* 98(7):1978–1988.

## Methods

- Helices and strands: Kabsch W, Sander C (1983) *Biopolymers* 22:2577–2637.
- Hydrogen bonds: Baker EN, Hubbard RE (1984) *Progress in Biophysics and Molecular Biology* 44:97–179.
- Atom radii: Bondi A (1964) *Journal of Physical Chemistry* 68:441–451; calcium from Mantina M et al. (2009) *Journal of Physical Chemistry A* 113:5806–5812.
- Molecular surfaces: from two fields of distances on a grid, as in Xu D, Zhang Y (2009) *PLoS ONE* 4(12):e8140; the triangles are a surface net, after Gibson SFF (1998) *MICCAI '98*, LNCS 1496:888–898.

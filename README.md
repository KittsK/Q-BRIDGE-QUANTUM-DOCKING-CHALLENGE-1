# Quantum-Formulated Molecular Docking for CDK2 — Hit Identification for Cancer Therapy

**2026 Quantum Applications Hackathon · qBraid × National Quantum Algorithm Center × Polsky Center**
**Challenge 1 — Improving drug discovery**

Predicting a small-molecule property that drives hit identification — **protein–ligand binding affinity and binding pose** — by recasting molecular docking from a continuous search into a **QUBO / Ising optimisation problem**, then solving it classically, in simulation, and on a **real superconducting quantum processor accessed through qBraid**.

Target: **CDK2** (cyclin-dependent kinase 2, PDB `1HCK`), a cell-cycle kinase that tumour cells depend on.
Library: **SANCDB** — South African natural products, chemistry under-represented in global screening collections.

---

## 1. What this repository contains

A complete, reproducible docking engine written from first principles — not a wrapper around existing docking software — so that every term in the objective function is visible and can be moved into a quantum-ready form.

| Layer | File | What it does |
|---|---|---|
| Structure preparation | `src/prep_structures.py` | PDB `1HCK` → receptor PDBQT (AMBER charges via `pdb2pqr`, AutoDock atom typing) + crystallographic ATP reference |
| Force field | `src/autogrid_py.py` | NumPy reimplementation of AutoGrid 4.2: 12-6 dispersion, directional 12-10 hydrogen bonding, Mehler–Solmajer distance-dependent dielectric, desolvation. 15 maps × 300,763 grid points in ~3 s |
| Docking core | `src/qdock_core.py` | RDKit ETKDGv3 + MMFF conformers, Gasteiger charges, uniform quaternion pose generation, Powell 6-DOF refinement, trilinear grid interpolation |
| **Quantum formulation** | `src/qdock_qubo.py` | QUBO **A** (pose selection) and QUBO **B** (atom→node assignment — a quadratic assignment problem, NP-hard); QUBO↔Ising transform; annealing / tabu / steepest-descent solvers |
| Validation | `src/run_01_redock_control.py` | Blind redocking of ATP against its own crystal structure |
| Screen | `src/run_02_screen.py` | The ranked virtual screen |
| Classical baseline | `src/run_03_vina_baseline.py`, `src/vina_score.py` | AutoDock Vina's published scoring function, same poses — only the energy model differs |
| **Quantum hardware** | `src/qbraid_cdk2_qaoa.py`, `src/qaoa_cdk2.qasm` | Self-contained 12-qubit QAOA; the QASM is the exact circuit that executed on hardware |

Every number quoted below is reproduced by these scripts and stored as JSON in `results/`. Nothing is quoted from memory, or from the literature in place of a measurement of our own.

---

## 2. Criterion 1 — A plausible route to quantum advantage

### The reformulation

Classical docking treats pose finding as a continuous search: translate, rotate and flex a molecule inside a pocket, scoring millions of configurations and hoping the search does not settle in a local minimum. We instead **discretise** the problem:

1. Cut the binding pocket into energetically favourable grid points — the **nodes**.
2. Treat the ligand's anchor atoms as nodes too.
3. Define one binary variable per pairing: `x(i,a) = 1` when atom *i* occupies node *a*.
4. Encode the physics in the **couplings** — every pair of placements that would distort the molecule's true internal geometry carries an energy penalty.

The result is a quadratic objective over binary variables — a QUBO — which maps exactly onto an Ising Hamiltonian, the native input format of quantum annealers and of QAOA on gate-model hardware.

We verified that transform rather than asserting it: QUBO and Ising energies agree to **7×10⁻¹⁵ across all 1,024 states** of a test instance (`src/qdock_qubo.py`).

### Why this formulation is the one worth putting on quantum hardware

The assignment QUBO is a **quadratic assignment problem** — NP-hard, with a problem graph that is almost fully connected. Our instances already reach **54 binary variables with ~1,022 couplings at density 0.95**. This matters because:

- **Density is the hard part, not size.** Sparse optimisation problems decompose easily on classical hardware. A near-complete coupling graph is where classical heuristics degrade, and where quantum annealing's mechanism — tunnelling through narrow energy barriers rather than thermally climbing over them — has a theoretical edge, because its escape probability depends on barrier **width** as well as height.
- **The variable count scales with physical realism, not library size.** Adding ligand torsional freedom and receptor side-chain flexibility — the two approximations that most damage docking accuracy today — multiplies the variable count into the thousands. That is a scaling argument with a physical motivation behind it, not a bigger-is-better one.
- **The solver is a swappable component.** Because the problem is already in Ising form, moving from classical annealing to a D-Wave annealer, or to QAOA on gate-model hardware, is a change of sampler rather than a rewrite.

### What we measured, including the result that does not flatter us

We ran the same QUBO instances through classical and quantum-algorithmic solvers and report the outcome as measured:

| Solver, 25 instances | Reached best known solution |
|---|---|
| Classical tabu search | **25 / 25** |
| Greedy steepest descent | 18 / 25 |
| Simulated annealing | 13 / 25 |

**At 54 variables, classical optimisation wins.** We state that plainly. Any team claiming quantum advantage at this problem size should not be believed, and we are not going to be that team. The advantage case here is a **scaling** case: the formulation is correct and verified now, the hardware demonstration is real now, and the crossover regime is what the roadmap in §5 is built to find.

### The quantum hardware run — on qBraid

Compute access is what separated a proposal from a demonstration. Using **qBraid** as the platform — its Composer environment for circuit submission and its credit system for QPU time — we submitted a reduced 12-qubit instance of the docking Hamiltonian as a QAOA circuit to **IQM Garnet**, a 20-qubit superconducting processor, through qBraid's Amazon Braket integration.

| | |
|---|---|
| Device | IQM Garnet, 20-qubit superconducting QPU |
| Job | `aws:iqm:qpu:garnet-09f9-qjob-6a990faae026787d1e5ad50b` |
| Circuit | 12 qubits · 222 gates · 124 two-qubit gates · depth 189 |
| Shots / runtime / cost | 256 · 3.76 s · 67.12 qBraid credits |
| Certified ground state (brute force over 4,096 states) | **−373.796** |
| Best of 256 shots, noiseless simulator | −373.686 |
| **Best of 256 shots, IQM Garnet hardware** | **−373.686** — matching the simulator |
| Mean energy, hardware | **+295** |
| Mean energy, uniform random sampling | +784 |

The mean is the statistic that carries the result. At **+295 against +784 for random guessing**, the circuit is genuinely steering the sampler toward low-energy docking configurations on real, noisy hardware.

The caveats are in `results/qaoa_hardware.json` and we do not hide them: 244 distinct bitstrings from 256 shots means a heavily noise-broadened distribution; no shot landed exactly on the ground state under the Braket bit-ordering convention; and the 12-qubit instance is a 3-atom × 4-node reduction of the full 54-variable problem.

**The QUBO objective is not a binding energy.** Its magnitude is dominated by constraint penalties (λ = 125): of the −373.80 total, only **−1.43 kcal/mol is chemistry**. It is a dimensionless optimisation objective, and we never place it beside a kcal/mol score.

---

## 3. Criterion 2 — Real-world impact

### The property, and where it sits in the discovery funnel

Hit identification and lead selection fail for two separable reasons: compounds that do not bind, and compounds that bind but behave badly in the body (ADMET). This work addresses the **first** property class — binding affinity and pose — which is the gate a compound must pass before its ADMET profile is worth measuring at all.

We are explicit about that scope: **this repository does not predict ADMET properties.** §5 sets out how the same machinery extends to them, because the extension is a change of objective function rather than a change of method.

### Why CDK2 specifically

CDK2 is hyperactivated in tumours through cyclin E1 overexpression and Rb loss, and it keeps cancer cells proliferating **even when CDK4/6 inhibitors are working** — which is precisely why it is an active clinical target with selective inhibitors in early trials. Cancer caused roughly **10 million deaths worldwide in 2024, about one in six of all deaths** (World Health Organization).

### Why this compound library

SANCDB catalogues South African natural products. Natural-product scaffolds have a disproportionate track record as drug starting points, and African chemical diversity is strikingly under-sampled in the collections global pharma screens. Pointing a new computational method at an under-screened library is where a small team can produce something that did not already exist — and it ties the work directly to **SDG 3**.

### What the screen produced

294 compounds prepared, docked and ranked (6 preparation failures of 300 read), in 25 minutes on a laptop.

| Rank | Compound | Score (kcal/mol) | Distance to Leu83 hinge | Hydrophobic contacts |
|---|---|---|---|---|
| 1 | **SANC00131** | **−7.15** | **2.29 Å** | 12 |
| 2 | SANC00265 | −6.73 | 6.55 Å | 7 |
| 3 | SANC00107 | −6.32 | 4.01 Å | 15 |
| 4 | SANC00288 | −6.20 | 3.04 Å | 15 |
| 5 | SANC00306 | −6.04 | 3.25 Å | 8 |

**59 of 294** compounds reach hydrogen-bonding distance of the Leu83 hinge — the defining interaction of an ATP-competitive kinase inhibitor. SANC00131's 2.29 Å reach is a genuine hinge hydrogen bond.

These are **assay candidates, not drugs**. The impact claim is a workflow claim: a validated, fully auditable engine that triages an under-screened natural-product library and hands a wet lab a short, physically motivated list.

---

## 4. Validation — the number to trust first

Before ranking a single unknown compound we checked whether the scoring function can recover an answer that is already known experimentally.

ATP was deleted from the 1HCK crystal structure and re-docked blind from **3,000 random orientations**:

| | |
|---|---|
| **Top-ranked pose vs crystallographic ATP** | **0.49 Å RMSD** (literature acceptance bar: 2.0 Å) |
| Rank of the most accurate pose | **#1** — the lowest-energy pose was also the most accurate |
| Crystal pose energy / redocked energy | −8.87 / −9.79 kcal/mol |
| Contacts recovered | Glu81/Leu83 hinge; Ile10, Val18, Ala31, Phe82, Leu134; catalytic Lys33, Asp145 |

The contact residues were never tuned for. They emerged from the physics.

Two further independent checks:

- **Grid engine against direct pairwise summation:** −8.87 vs −9.20 kcal/mol — a 3.6 % discrepancy fully accounted for by trilinear interpolation error.
- **Independent scoring function:** the same 294 compounds re-scored with Vina's published functional form on identical poses give Spearman **ρ = +0.424** (p = 3×10⁻¹⁴), Kendall τ = +0.304. Moderate, highly significant rank agreement — but **top-5 % overlap is 0/15**. Two scoring functions disagreeing at the very top of a ranked list is normal in docking, and it is exactly why the next step is an assay rather than a stronger computational claim.

### What we do not claim

- **Not a quantum speedup.** Classical solvers win at this size; we measured it and reported it above.
- **Not a quantum screen.** On the pose-selection QUBO the annealer agreed with plain classical `argmin` in **294 of 294** cases. The screen's numbers are classical docking numbers. The quantum contribution is the formulation and the hardware demonstration — not the hit list.
- **Not a binding free energy.** These are interaction energies, not ΔG. No entropy term, no explicit solvent.
- **Not experimentally validated.** No assay has been run.
- Rigid receptor and rigid ligand at scoring time; no angular hydrogen-bond term; no symmetry-corrected RMSD; waters and Mg²⁺ removed; the screen covers a 300-compound subset that skews toward smaller molecules.

Scores from different scoring functions are never compared across columns. On our AD4-based scale no compound outscores ATP, because interaction energy scales with molecular size and ATP is larger than our median compound; on the size-normalising Vina scale, 36 compounds do. Both facts are in `results/`.

---

## 5. Criterion 3 — Roadmap

### Phase 1 · 0–6 months — Develop

- Add **ligand torsional freedom** as explicit QUBO variables, so flexibility is searched rather than approximated.
- **Receptor ensembles** for CDK2's mobile glycine-rich loop.
- Variable count grows from 54 toward 10³ — deliberately into the regime where classical heuristics start to struggle.
- **Extend the objective toward ADMET-relevant properties.** The same assignment QUBO, re-weighted, scores desolvation and polar-surface burial; and quantum-simulated electronic-structure descriptors — partial charges, polarisability, frontier orbital energies — are physically grounded inputs that classical approximations handle poorly, and that feed directly into solubility and metabolic-liability models.
- **Decision gate:** the torsional QUBO must reproduce the 0.49 Å redocking control.

### Phase 2 · 6–18 months — Validate

- **In-vitro CDK2 kinase assay** on the top hinge-binders. This is the real test, and nothing computational substitutes for it.
- **Enrichment benchmarking** on DUD-E decoy sets — the standard measure of whether a docking method separates actives from decoys.
- Head-to-head against commercial docking engines on the same targets.
- **Benchmark quantum against classical at every size and publish the crossover curve**, whether or not it favours quantum.
- **Decision gate:** measurable enrichment over random, and at least one assay-confirmed binder.

### Phase 3 · 18 months + — Scale

- **Swap the sampler to a D-Wave annealer** — one line, same Hamiltonian — and to larger QAOA instances as gate fidelities allow.
- **Multi-target selectivity** inside a single objective: CDK2 against CDK1 and CDK9, which is the known clinical hurdle for this target class.
- Extend to the full SANCDB library and other African natural-product databases.
- **Decision gate:** a problem size at which the quantum sampler matches or beats tabu search on time-to-solution.

### Honest risk register

| Risk | Mitigation |
|---|---|
| Hardware noise swamps the signal at larger qubit counts | Phase 2 publishes the crossover curve; if it never crosses, that is a publishable negative result |
| Annealer connectivity cannot embed a density-0.95 graph | Minor-embedding overhead measured in Phase 1, before anything is committed to hardware |
| The scoring function, not the search, is the accuracy ceiling | Phase 2's assay and DUD-E benchmarks test exactly this |
| Classical heuristics keep winning | Stated as the expected outcome at current sizes; the work remains a correct, validated docking engine either way |

---

## 6. Reproducing this

Windows 11, Python 3.14. No conda, no AutoDock binaries and no Vina binary required — the force field and both scoring functions are implemented in NumPy.

```powershell
pip install numpy scipy pandas matplotlib rdkit pdb2pqr dimod dwave-samplers qiskit qiskit-aer openpyxl
```

```powershell
python src/prep_structures.py
```

```powershell
python src/autogrid_py.py
```

```powershell
python src/run_01_redock_control.py
```

```powershell
python -u src/run_02_screen.py --limit 300
```

```powershell
python src/run_03_vina_baseline.py
```

```powershell
python src/qbraid_cdk2_qaoa.py
```

To reproduce the hardware run, paste `src/qaoa_cdk2.qasm` into qBraid Composer and submit it to IQM Garnet. Grid maps are gitignored — they regenerate in about three seconds.

`docs/briefing.html` is a longer judge-facing technical briefing. `docs/CHEATSHEET.md` is the one-page number sheet.

---

## 7. Acknowledgements

Quantum hardware access was provided through **qBraid**, whose Composer environment and credit system let a small team submit a real circuit to a real QPU — the step that turns a formulation into a demonstration. IQM Garnet was accessed via qBraid's Amazon Braket integration.

Structural data: RCSB PDB entry `1HCK`. Compound library: SANCDB (South African Natural Compounds Database), Rhodes University. Force field: AutoDock 4.2. Baseline scoring function: AutoDock Vina's published functional form.

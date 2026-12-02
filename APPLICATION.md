# Hackathon application text

Paste-ready copy for the 2026 Quantum Applications Hackathon application page
(qBraid × National Quantum Algorithm Center × Polsky Center), Challenge 1 —
Improving drug discovery.

**Use the first version below.** The longer ones are kept in case the form allows
more room, or for a follow-up submission.

---

## Primary version (~230 words)

**Quantum-formulated molecular docking for hit identification**

Hit identification turns on a property that is hard to predict and expensive to
measure: how strongly, and in what geometry, a molecule binds its target. We change
that property's mathematical form. Rather than searching a pocket continuously and
hoping the optimiser escapes local minima, we discretise the binding site into a graph
of favourable nodes and ask which ligand atom belongs on which node. Docking becomes a
**QUBO**, which maps exactly onto an **Ising Hamiltonian** — the native input of
quantum annealers and QAOA. We verified that transform to 7×10⁻¹⁵, and built the force
field from scratch in NumPy so every term is auditable rather than hidden in a docking
binary.

Applied to **CDK2** — a kinase that keeps tumour cells dividing even when CDK4/6
inhibitors work — and to **South African natural products (SANCDB)**, the pipeline was
validated against an experimental answer first: ATP re-docked blind into its own
crystal structure landed **0.49 Å** from the observed pose, against a 2.0 Å literature
bar. It then ranked 294 compounds, 59 reaching hinge hydrogen-bonding distance.

**qBraid made the quantum half real.** Through its Composer environment and credits we
ran a 12-qubit instance of the docking Hamiltonian as QAOA on **IQM Garnet**, a
superconducting QPU. Mean energy **+295 against +784** for random sampling — genuine
algorithmic signal on noisy hardware.

We claim no speedup: classical tabu search wins 25/25 at 54 variables, and we report
it. The case is scaling — ligand torsions and receptor flexibility push the problem
into thousands of variables while the solver stays a one-line swap. Roadmap: grow the
problem, validate in a CDK2 kinase assay and DUD-E benchmarks, then publish the
crossover curve wherever it falls.

---

## Long version (~450 words)

**Quantum-formulated molecular docking for hit identification**

Hit identification fails on a property that is expensive to measure and hard to
predict: how strongly, and in what geometry, a small molecule binds its protein
target. We attack that property by changing its mathematical form. Instead of treating
docking as a continuous search — sliding and rotating a molecule through a pocket
while hoping the optimiser avoids local minima — we discretise the binding site into
a graph of favourable nodes and ask which ligand atom belongs on which node. That
single reframing turns docking into a **QUBO**, which maps exactly onto an **Ising
Hamiltonian**: the native input format of quantum annealers and of QAOA on gate-model
hardware. We verified the transform rather than assuming it, confirming QUBO–Ising
energy agreement to 7×10⁻¹⁵ across every state of a test instance.

We built the whole engine from first principles — AutoDock 4.2 force field
reimplemented in NumPy, RDKit conformer generation, quaternion pose sampling — so that
every term in the objective is visible and movable into quantum-ready form, rather
than hidden inside a black-box docking binary.

Applied to **CDK2**, a kinase that keeps tumour cells dividing even when CDK4/6
inhibitors are working, we screened **South African natural products from SANCDB** — a
library global screening has barely touched. The pipeline was validated first against
an experimental answer: ATP removed from its own crystal structure and re-docked blind
from 3,000 orientations returned a top-ranked pose **0.49 Å** from the crystallographic
position, against a 2.0 Å literature bar, with the lowest-energy pose also being the
most accurate. The screen then ranked 294 compounds, 59 of which reach
hydrogen-bonding distance of the Leu83 hinge that defines ATP-competitive inhibition.

**qBraid is what made the quantum half real rather than theoretical.** Through qBraid's
Composer environment and credit system we submitted a 12-qubit instance of the docking
Hamiltonian as a QAOA circuit to **IQM Garnet**, a 20-qubit superconducting processor,
via qBraid's Amazon Braket integration — 222 gates, depth 189, 256 shots, 3.76 seconds.
The best shot matched the noiseless simulator and came within 0.03 % of the certified
ground state, and the mean energy of +295 against +784 for random sampling shows the
circuit steering toward good docking configurations on real, noisy hardware.

We make no quantum speedup claim, and we measured why: at 54 variables, classical tabu
search reaches the best solution 25 times out of 25. Our advantage case is a scaling
case. The assignment QUBO is NP-hard with a coupling density of 0.95 — the regime where
classical heuristics degrade — and adding the physical realism docking most needs,
ligand torsions and receptor flexibility, drives the variable count into the thousands
while the solver stays a one-line swap. The roadmap is therefore to grow the problem
deliberately (0–6 months), validate in a CDK2 kinase assay and on DUD-E enrichment
benchmarks (6–18 months), and publish the quantum-classical crossover curve wherever it
falls (18 months+).

---

## Short version (~180 words)

**Quantum-formulated molecular docking for hit identification**

We recast molecular docking — predicting how strongly and in what geometry a drug
candidate binds its target — from a continuous search into a **QUBO/Ising optimisation
problem**, the native format of quantum annealers and QAOA. The binding pocket becomes
a graph of nodes, ligand atoms become binary assignment variables, and the physics
lives in the couplings. We built the force field and docking engine from scratch in
NumPy so every term is auditable.

Applied to **CDK2** and **South African natural products (SANCDB)**, the pipeline first
reproduced an experimentally known answer: blind ATP redocking landed **0.49 Å** from
the crystal pose, against a 2.0 Å acceptance bar. It then ranked 294 compounds, 59
reaching hinge hydrogen-bonding distance.

Using **qBraid** for compute access, we ran the same Hamiltonian as a 12-qubit QAOA
circuit on **IQM Garnet**, a real superconducting QPU — mean energy +295 against +784
for random sampling, so the circuit carries genuine algorithmic signal on noisy
hardware.

No speedup is claimed: classical tabu search still wins at 54 variables, and we report
that. The case is scaling — adding ligand torsions and receptor flexibility pushes the
problem into the thousands of variables, where the solver remains a one-line swap.

---

## One-line summary

Molecular docking recast as an Ising Hamiltonian, validated to 0.49 Å against a crystal
structure, screened across 294 South African natural products against CDK2, and run on
a real superconducting QPU through qBraid.

---

## Notes on scope, for the team

The challenge text leads with ADMET as its motivating example. This project predicts
**binding affinity and pose**, not ADMET properties. That is still squarely inside the
stated ask — "predicting small-molecule properties that inform hit identification or
lead selection" — and binding is the gate a compound passes before ADMET is worth
measuring. Do not let the application or the talk imply otherwise; the ADMET extension
belongs in the roadmap, where README §5 puts it. A quantum-literate judging panel will
reward the precision and punish the overclaim.

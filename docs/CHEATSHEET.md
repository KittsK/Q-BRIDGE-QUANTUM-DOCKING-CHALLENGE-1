# CDK2 Quantum Docking — presentation cheat sheet

Print this. One page. Numbers you can quote without hedging.

---

## The three numbers

| Number | What it is | When to use it |
|---|---|---|
| **0.49 Å** | ATP redocking RMSD vs the crystal pose (bar: 2.0 Å) | Your headline. Lead with it. |
| **54 vars, ~1000 couplings** | Size of the coupled assignment QUBO | When asked "is this really a quantum problem?" |
| **−8.87 kcal/mol** | Crystal ATP's own interaction energy | Calibration — what "good" looks like |

---

## The opening line (rehearse this)

> "Before ranking a single compound, we validated the scoring function. We removed ATP
> from the 1HCK crystal structure and re-docked it blind from 3,000 random orientations.
> Our best-scoring pose sits **0.49 Å** from the crystallographic answer — well inside the
> 2.0 Å threshold the docking literature uses — and the lowest-energy pose was also the
> most accurate one."

---

## What the project is, in 30 seconds

CDK2 is a cell-cycle kinase cancer cells depend on to keep dividing; blocking it is a
validated anticancer strategy (SDG 3). We screen SANCDB — South African natural products —
for molecules that fit CDK2's ATP pocket. Finding the best fit is an optimisation problem
over a rugged energy landscape, which we reformulate as a QUBO / Ising Hamiltonian: the
native input format of a quantum annealer.

---

## The QUBO distinction — know this cold

**Volunteer this before a judge finds it.**

- **QUBO A (pose selection)** — one variable per pose, "pick exactly one" penalty.
  All couplings are the same constant, so they carry **no physics**. Its minimum is just
  `argmin(energies)`. Valid, but computationally **trivial**. This is what the first
  version of the code did.
- **QUBO B (atom → pocket node assignment)** — one variable per (atom, node) pair.
  Couplings encode `(d_ij − D_ab)²`, i.e. whether the assignment preserves the molecule's
  internal geometry. This is a **quadratic assignment problem — NP-hard**. 6 anchor atoms
  × 9 pocket nodes = **54 variables**, ~1000 geometry couplings, coupling density ≈ 0.95.

> "The pose-selection QUBO is a valid encoding but a trivial optimisation. The formulation
> that justifies annealing hardware is the atom-to-node assignment problem, where the
> geometric consistency term lives in the couplings and the minimum cannot be found by
> inspection."

---

## Quantum vs classical — the one mechanism to explain

- **Simulated annealing** escapes local minima by **thermal hopping**: it must climb the
  barrier, probability `exp(−ΔE / k_B T)`. Depends on barrier **height** only.
- **Quantum annealing** escapes by **tunnelling**: probability `~exp(−w√ΔE)`. Depends on
  barrier height **and width**. Starts in a uniform superposition under a strong transverse
  field, which is turned down as the problem Hamiltonian is turned up.
- **Therefore:** on tall, *narrow* barriers — what rugged docking landscapes are made of —
  tunnelling reaches minima thermal hopping effectively cannot.

**Do NOT claim a speedup.** Claim the formulation.

---

## Validation you can defend

1. **Redocking control** — 0.49 Å, and the lowest-energy pose is also the most accurate
   (rank #1). A scoring function with no structural signal gives a flat energy-vs-RMSD
   cloud; ours funnels.
2. **Contacts are the literature ones** — Glu81/Leu83 hinge, Ile10 / Val18 / Ala31 /
   Phe82 / Leu134 hydrophobic pocket, catalytic Lys33 and Asp145. Nothing was tuned to
   produce that.
3. **Grid engine cross-checked** — direct pairwise sum over all 2,877 receptor atoms gives
   −9.20 kcal/mol; grid lookup gives −8.87. The 3.6 % gap is exactly trilinear
   interpolation error on a 0.375 Å grid.
4. **QUBO ↔ Ising verified exhaustively** — all 1,024 states of a 10-variable problem agree
   to 7×10⁻¹⁵. Same objective, two notations.
5. **QAOA hits the certified ground state** on a 12-qubit reduced instance, verified
   against `dimod.ExactSolver`.

---

## Limitations — say these before you're asked

- Rigid-body docking; flexibility approximated by an 8-conformer ensemble.
- Rigid receptor; CDK2's glycine-rich loop is actually mobile.
- Scores are **interaction energies, not ΔG** — no torsional entropy penalty
  (~+0.3 kcal/mol per rotatable bond). Say "interaction energy", never "binding affinity".
- H-bond term has no angular weighting; contact profiler is distance-only, so we report
  **"polar contacts"**, not "hydrogen bonds".
- Waters and catalytic Mg²⁺ removed (standard for ATP-competitive screening).
- **No experimental confirmation.** Next step is an in-vitro CDK2 kinase assay.
- **No quantum speedup claimed.** At 54 variables classical solvers are faster.

---

## If asked "why not just use Vina?"

> "We do — as our baseline. The point isn't to beat Vina at today's problem size; it's that
> Vina's search is a classical heuristic with no route onto quantum hardware. Expressing
> docking as an Ising Hamiltonian gives a formulation that runs unchanged on an annealer
> and, via QAOA, on a gate-model QPU."

## If asked "where is the quantum, you used simulated annealing?"

> "Three things. Simulated annealing here is the classical stand-in for a D-Wave annealer
> running the *identical* QUBO — the hardware is the only substitution. We verified the QUBO
> and Ising forms are the same objective to machine precision. And we did run it on real
> quantum hardware in the other paradigm: the same Hamiltonian as a QAOA circuit, where we
> certify the exact ground state and measure how close the quantum result gets."

## If asked about the coordinate-frame bug

> "Our first pipeline had a coordinate-frame mismatch between the ligands and the receptor
> grids, and was missing the electrostatic and desolvation terms. We found it, rebuilt the
> preparation from the PDB entry so the whole thing is reproducible from the accession code
> alone, and added a redocking positive control specifically so a failure like that cannot
> go unnoticed again."

Finding your own bug and building a control against it **scores points** under scientific
integrity. Do not hide it.

---

## Slide order

1. Problem — CDK2, SDG 3, African natural products
2. Pipeline — `fig3_pipeline.png`
3. Mapping to QUBO/Ising — `fig2_qubo_mapping.png`
4. Why quantum — `fig1_tunneling.png`
5. **Proof it works — `fig4_redock_funnel.png`  ← spend the most time here**
6. Screen results + top hits table
7. Limitations
8. Next steps: torsional freedom → bigger QUBO → real annealer → in-vitro assay

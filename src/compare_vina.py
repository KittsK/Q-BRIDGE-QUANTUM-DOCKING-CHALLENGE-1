"""
compare_vina.py
===============
Head-to-head against the classical (Vina) hit list.

The two result sets cannot simply be joined on name. The Vina spreadsheet labels
compounds `sanc_N`, where N is the 1-based position of the molecule in
sancdb_prepared_3d.sdf -- not a SANCDB accession. Confirmed because `sanc_327`
lands on the molecule at index 326, which our pipeline auto-named `SANC_00326`
(the SDF's own title line for it is blank). Many SDF titles are SMILES strings
rather than accessions, which is why name-based joining fails.

Only 7 of the 52 Vina compounds fall inside the 300-molecule subset our screen
covered, so instead of joining we rescore ALL 52 with our AutoDock4 pipeline and
compare directly.

    python compare_vina.py
"""

import multiprocessing as mp
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_02_screen import _init_worker, _process_one, read_molblocks

VINA_XLSX = r"C:\Users\EngageAI\Downloads\1HCK_Detailed_Classical_Hits.xlsx"
SDF = r"C:\Users\EngageAI\Downloads\CDK2_Project\sancdb_prepared_3d.sdf"
MAPS = r"C:\Users\EngageAI\Downloads\CDK2_Project"
RECEPTOR = r"C:\Users\EngageAI\Downloads\CDK2_Project\1HCK_rec.pdbqt"
OUT = "results/vina_vs_ours.csv"


def main():
    vina = pd.read_excel(VINA_XLSX)
    vina["sdf_index"] = [int(re.search(r"(\d+)", s).group(1)) - 1
                         for s in vina["Ligand_ID"]]

    blocks = read_molblocks(SDF, limit=0)
    print(f"SDF: {len(blocks)} molecules; Vina list: {len(vina)} compounds")

    bad = vina[(vina.sdf_index < 0) | (vina.sdf_index >= len(blocks))]
    if len(bad):
        print(f"  {len(bad)} Vina rows fall outside the SDF and are dropped")
        vina = vina.drop(bad.index)

    tasks = [(int(i), blocks[int(i)]) for i in vina["sdf_index"]]
    print(f"Rescoring {len(tasks)} compounds with the AutoDock4 pipeline...")

    worker_args = (MAPS, "1HCK_atp", RECEPTOR, 0.0, 6, 48, 3, 2026)
    jobs = max(1, (os.cpu_count() or 2) - 1)
    rows, failed = {}, []
    ctx = mp.get_context("spawn")
    with ctx.Pool(jobs, initializer=_init_worker, initargs=worker_args) as pool:
        for status, payload in pool.imap_unordered(_process_one, tasks, chunksize=2):
            if status == "ok":
                rows[payload["_idx"]] = payload
            else:
                failed.append(payload)

    print(f"  scored {len(rows)}, failed {len(failed)}")

    recs = []
    for _, v in vina.iterrows():
        i = int(v["sdf_index"])
        r = rows.get(i)
        recs.append({
            "Compound": v["Ligand_ID"],
            "Vina_kcal_mol": round(float(v["Delta_G_kcal_mol"]), 3),
            "Ours_kcal_mol": (round(float(r["Score_kcal_mol"]), 3) if r else None),
            "sdf_index": i,
            "Our_polar_contacts": (r["Polar_contacts"] if r else None),
            "Our_hydrophobic_contacts": (r["Hydrophobic_contacts"] if r else None),
            "Our_hinge_dist_A": (r["Min_dist_to_hinge_A"] if r else None),
        })

    df = pd.DataFrame(recs).sort_values("Vina_kcal_mol").reset_index(drop=True)
    both = df.dropna(subset=["Ours_kcal_mol"])

    os.makedirs("results", exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"\n-> {OUT}  ({len(df)} rows, {len(both)} scored by both)")

    if len(both) >= 5:
        from scipy.stats import kendalltau, spearmanr
        rho, p_rho = spearmanr(both["Vina_kcal_mol"], both["Ours_kcal_mol"])
        tau, p_tau = kendalltau(both["Vina_kcal_mol"], both["Ours_kcal_mol"])
        print("\n" + "=" * 60)
        print(f"  n compared        : {len(both)}")
        print(f"  Spearman rho      : {rho:+.3f}   (p = {p_rho:.3g})")
        print(f"  Kendall tau       : {tau:+.3f}   (p = {p_tau:.3g})")
        print(f"  Vina  mean/min    : {both['Vina_kcal_mol'].mean():.2f} / "
              f"{both['Vina_kcal_mol'].min():.2f}")
        print(f"  Ours  mean/min    : {both['Ours_kcal_mol'].mean():.2f} / "
              f"{both['Ours_kcal_mol'].min():.2f}")
        k = max(1, len(both) // 4)
        a = set(both.nsmallest(k, "Vina_kcal_mol")["Compound"])
        b = set(both.nsmallest(k, "Ours_kcal_mol")["Compound"])
        print(f"  top-{k} overlap     : {len(a & b)}/{k}")
        print("=" * 60)

    print("\n" + df.head(20).to_string(index=False))


if __name__ == "__main__":
    mp.freeze_support()
    main()

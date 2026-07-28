"""
Scénarios prédéfinis pour le plan triennal de reprise d'AFEP-3.0.

Usage :
    python -m simulation.scenarios            # affiche les trois scénarios
    python -m simulation.scenarios --json     # sortie JSON (pour outillage)
"""

import json
import sys
from dataclasses import asdict

from .model import Params, simulate, usd


SCENARIOS = {
    "A_prudent": Params(
        total_members=350, entry_weeks=26, loan_size=60000,
        annual_borrow_rate=0.085, default_frac=0.08, lgd=0.6,
        weekly_saving=300, slots_per_group=6,
    ),
    "B_montee": Params(
        total_members=1400, entry_weeks=104, loan_size=90000,
        annual_borrow_rate=0.085, default_frac=0.10, lgd=0.6,
        weekly_saving=300, slots_per_group=6,
    ),
    "C_stress": Params(
        total_members=1400, entry_weeks=104, loan_size=120000,
        annual_borrow_rate=0.085, default_frac=0.15, lgd=0.7,
        weekly_saving=300, slots_per_group=6,
    ),
}

# Postes hors modèle (opérations), à renseigner par l'équipe. Ordres de grandeur
# indicatifs sur 3 ans — À REMPLACER par un budget réel.
OPERATIONS_ESTIMATE_FCFA = {
    "plateforme_et_dev": 30_000_000,
    "formation_et_animation": 45_000_000,
    "phase0_recensement": 12_000_000,
    "juridique_cooperative": 15_000_000,
    "terrain_et_personnel": 60_000_000,
}


def line(label, fcfa):
    return f"    {label:28s}: {fcfa:>15,.0f} FCFA  ({usd(fcfa):>9,.0f} $)"


def show():
    for name, p in SCENARIOS.items():
        r = simulate(p)
        print("=" * 68)
        print(name)
        print("=" * 68)
        print(f"  Membres {r.total_members} | Groupes {r.groups} | "
              f"Prêt {p.loan_size:,.0f} | Défaut {p.default_frac:.0%}")
        print(line("Fonds rotatif (cœur)", r.working_capital))
        print(line("Provision de défaut (risque)", r.default_provision))
        print(line("Backing épargne (100 %)", r.peak_savings))
        print(line("Enveloppe crédit", r.lending_envelope))
        cov = "∞" if r.coverage_ratio == float("inf") else f"{r.coverage_ratio:.2f}"
        verdict = "AUTO-SOUTENABLE" if r.coverage_ratio >= 1 else "TOP-UP REQUIS"
        print(f"    couverture marge/pertes     : {cov}  -> {verdict}")
        print(f"    tient après retrait total   : {r.holds_after_total_withdrawal}")
        print()

    ops = sum(OPERATIONS_ESTIMATE_FCFA.values())
    rB = simulate(SCENARIOS["B_montee"])
    print("=" * 68)
    print("ENVELOPPE TRIENNALE RECOMMANDÉE (scénario B, provisionné au stress)")
    print("=" * 68)
    rC = simulate(SCENARIOS["C_stress"])
    financial = rB.working_capital + rC.default_provision + rB.peak_savings \
        + rB.working_capital * SCENARIOS["B_montee"].scale_headroom
    print(line("Capital financier (crédit)", financial))
    print(line("Opérations (à chiffrer)", ops))
    print(line("TOTAL indicatif", financial + ops))
    print("\n  NB : 'Opérations' domine le budget et doit être remplacé par un")
    print("  chiffrage réel. Le capital financier est robuste ; l'enveloppe")
    print("  globale dépend surtout du déploiement terrain.")


def as_json():
    out = {}
    for name, p in SCENARIOS.items():
        r = simulate(p)
        d = {k: v for k, v in asdict(r).items() if not k.startswith("series")}
        d["params"] = asdict(p)
        out[name] = d
    out["operations_estimate_fcfa"] = OPERATIONS_ESTIMATE_FCFA
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if "--json" in sys.argv:
        as_json()
    else:
        show()

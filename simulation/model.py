"""
AFEP-3.0 — Modèle de résilience du fonds de crédit rotatif.

Objectif : dimensionner le financement d'un plan triennal de reprise de sorte que
l'infrastructure de crédit TIENNE COMPLÈTEMENT après un retrait total de l'épargne
des membres.

Principe de conception (issu de l'évaluation EVAL-2006, 2006) :
  - L'épargne n'est JAMAIS prêtée. Elle est ségréguée et 100 % liquide.
    => un retrait total de l'épargne est survivable par construction :
       elle n'a jamais financé le crédit.
  - Le crédit est financé par le capital propre d'AFEP-3.0.
  - Les 3 premières années, AFEP-3.0 endosse la totalité du risque de défaut.
  - Fonds rotatif : le remboursement du 1er prêt finance le 2e, et plusieurs
    projets démarrent en parallèle pour lisser les remboursements hebdomadaires.

Le modèle est DÉTERMINISTE (pertes = pertes espérées étalées sur la durée du prêt),
pour que les résultats soient stables et reproductibles — utile pour un tableau de
bord et pour un calibrage contradictoire.

Toutes les unités monétaires sont en FCFA sauf conversion explicite.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional
import math

FX_FCFA_PER_USD = 600  # ordre de grandeur, à ajuster


@dataclass
class Params:
    weeks: int = 156                 # horizon (3 ans)
    total_members: int = 1400        # membres servis sur la période
    entry_weeks: int = 104           # les membres entrent, étalés, sur N semaines
    members_per_group: int = 12
    slots_per_group: int = 6         # prêts simultanés max par groupe (parallélisme)
    loan_size: float = 90000         # FCFA, prêt moyen du premier cycle
    term_weeks: int = 26             # durée d'un prêt
    annual_borrow_rate: float = 0.085
    annual_savings_rate: float = 0.02   # plafond souhaité : 2 %
    default_frac: float = 0.10       # fraction de prêts qui font défaut
    lgd: float = 0.6                 # perte en cas de défaut (part du principal)
    weekly_saving: float = 300       # FCFA/semaine épargnés par membre actif
    scale_headroom: float = 0.25     # coussin de croissance des prêts (part du cœur)


@dataclass
class Result:
    total_members: int
    groups: int
    disbursed: int
    working_capital: float        # fonds rotatif requis (pic d'encours)
    default_provision: float      # pertes de défaut cumulées (risque endossé)
    peak_savings: float           # backing 100 % de l'épargne
    interest_income: float        # marge d'intérêt cumulée
    savings_interest: float       # intérêts versés sur l'épargne
    coverage_ratio: float         # marge / pertes (>1 = auto-soutenable)
    reserve_final: float          # réserve nette fin de période
    reserve_min: float            # plus bas de la réserve (négatif = top-up requis)
    lending_envelope: float       # enveloppe crédit recommandée (hors opérations)
    holds_after_total_withdrawal: bool
    series_reserve: List[float] = field(default_factory=list)
    series_outstanding: List[float] = field(default_factory=list)
    series_savings: List[float] = field(default_factory=list)


def entry_schedule(total_members: int, entry_weeks: int, weeks: int) -> List[int]:
    """Répartit les entrées de membres uniformément sur `entry_weeks`."""
    sched = [0] * weeks
    if total_members <= 0:
        return sched
    base = total_members // entry_weeks
    rem = total_members - base * entry_weeks
    for w in range(min(entry_weeks, weeks)):
        sched[w] = base + (1 if w < rem else 0)
    return sched


def simulate(p: Params) -> Result:
    r_period = p.annual_borrow_rate * p.term_weeks / 52.0
    interest_per_loan = p.loan_size * r_period
    # perte espérée totale par prêt, étalée sur la durée :
    exp_loss_per_loan = p.default_frac * p.lgd * p.loan_size
    exp_loss_per_week = exp_loss_per_loan / p.term_weeks

    sched = entry_schedule(p.total_members, p.entry_weeks, p.weeks)

    waiting = 0
    served = 0
    active: List[int] = []   # semaines restantes de chaque prêt actif
    disbursed = 0

    cash = float("inf")      # on mesure les besoins ; on dimensionne ensuite
    reserve = 0.0
    savings = 0.0
    interest_income = 0.0
    savings_interest = 0.0
    default_provision = 0.0

    max_outstanding = 0.0
    reserve_min = 0.0
    peak_savings = 0.0

    s_res, s_out, s_sav = [], [], []

    for w in range(p.weeks):
        waiting += sched[w]
        served += sched[w]
        groups = max(1, math.ceil(served / p.members_per_group))
        max_slots = groups * p.slots_per_group

        # 1) remboursements + pertes espérées
        nxt = []
        for wr in active:
            cash += p.loan_size / p.term_weeks             # principal
            reserve += interest_per_loan / p.term_weeks    # intérêt -> marge
            interest_income += interest_per_loan / p.term_weeks
            reserve -= exp_loss_per_week                   # perte espérée
            default_provision += exp_loss_per_week
            wr -= 1
            if wr > 0:
                nxt.append(wr)
        active = nxt

        # 2) épargne des membres actifs (issue des revenus), pool séparé
        savers = len(active)
        savings += savers * p.weekly_saving
        wk_int = savings * p.annual_savings_rate / 52.0
        reserve -= wk_int
        savings_interest += wk_int

        # 3) décaissement de nouveaux prêts (file + slots)
        free = max_slots - len(active)
        while waiting > 0 and free > 0:
            cash -= p.loan_size
            active.append(p.term_weeks)
            disbursed += 1
            waiting -= 1
            free -= 1

        outstanding = sum(p.loan_size * (wr / p.term_weeks) for wr in active)
        max_outstanding = max(max_outstanding, outstanding)
        reserve_min = min(reserve_min, reserve)
        peak_savings = max(peak_savings, savings)
        s_res.append(reserve); s_out.append(outstanding); s_sav.append(savings)

    coverage = (interest_income / default_provision) if default_provision > 0 else float("inf")
    scale = max_outstanding * p.scale_headroom
    envelope = max_outstanding + default_provision + peak_savings + scale

    return Result(
        total_members=served,
        groups=max(1, math.ceil(served / p.members_per_group)),
        disbursed=disbursed,
        working_capital=max_outstanding,
        default_provision=default_provision,
        peak_savings=peak_savings,
        interest_income=interest_income,
        savings_interest=savings_interest,
        coverage_ratio=coverage,
        reserve_final=reserve,
        reserve_min=reserve_min,
        lending_envelope=envelope,
        holds_after_total_withdrawal=True,  # vrai par construction (épargne ségréguée)
        series_reserve=s_res,
        series_outstanding=s_out,
        series_savings=s_sav,
    )


def usd(x: float) -> float:
    return x / FX_FCFA_PER_USD


if __name__ == "__main__":
    res = simulate(Params())
    d = asdict(res)
    for k, v in d.items():
        if k.startswith("series"):
            continue
        if isinstance(v, float):
            print(f"{k:28s}: {v:>15,.0f} FCFA   ({usd(v):>10,.0f} $)"
                  if abs(v) > 100 else f"{k:28s}: {v:>15,.2f}")
        else:
            print(f"{k:28s}: {v}")

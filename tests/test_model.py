"""
Tests de non-régression pour le modèle de résilience.
Exécuter :  python3 -m pytest tests/ -q   ou   python3 tests/test_model.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.model import Params, simulate, entry_schedule


def test_entry_schedule_sums_to_total():
    s = entry_schedule(1400, 104, 156)
    assert sum(s) == 1400
    assert all(x >= 0 for x in s)


def test_holds_after_total_withdrawal_is_structural():
    # Invariant central : vrai quelles que soient les valeurs, par construction.
    for members in (100, 700, 3000):
        for default in (0.0, 0.1, 0.25):
            r = simulate(Params(total_members=members, default_frac=default))
            assert r.holds_after_total_withdrawal is True


def test_rolling_fund_is_capital_efficient():
    # Le fonds rotatif doit être bien inférieur au total prêté (effet du roulement).
    p = Params(total_members=1400, loan_size=90000, slots_per_group=6)
    r = simulate(p)
    total_lent = r.disbursed * p.loan_size
    assert r.working_capital < total_lent * 0.5


def test_coverage_falls_below_one_under_stress():
    # À fort défaut, la marge ne couvre plus les pertes -> top-up requis.
    r = simulate(Params(default_frac=0.15, loan_size=120000, lgd=0.7))
    assert r.coverage_ratio < 1.0
    assert r.reserve_min < 0


def test_coverage_healthy_at_low_default():
    r = simulate(Params(default_frac=0.05, loan_size=60000))
    assert r.coverage_ratio > 1.0


def test_zero_savings_yields_zero_backing():
    r = simulate(Params(weekly_saving=0))
    assert r.peak_savings == 0


def _run_all():
    fns = [v for k, v in globals().items() if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"ok  {fn.__name__}")
    print(f"\n{len(fns)} tests passés.")


if __name__ == "__main__":
    _run_all()

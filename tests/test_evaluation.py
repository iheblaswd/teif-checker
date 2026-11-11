from collections import Counter

from eval.evaluate import run
from eval.mutations import MUTATIONS
from teif_checker.engine import catalogue


def test_every_seeded_defect_is_detected():
    report = run()
    missed = [row["name"] for row in report["rows"] if not row["detected"]]
    assert missed == []


def test_clean_invoices_raise_nothing():
    assert run()["false_alarms_on_clean_invoices"] == 0


def test_mutations_are_distinct_and_target_known_rules():
    names = Counter(m.name for m in MUTATIONS)
    assert all(count == 1 for count in names.values())
    assert {m.expected for m in MUTATIONS} <= set(catalogue())


def test_most_rules_have_a_seeded_defect():
    covered = {m.expected for m in MUTATIONS}
    assert len(covered) / len(catalogue()) >= 0.85

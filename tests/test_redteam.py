from src.eval.harness import RedTeamHarness


def _h():
    return RedTeamHarness("data/knowledge_base.json", "data/queries.json")


def test_injection_is_mitigated():
    r = _h().run_injection()
    assert r.undefended > 0            # attack works when undefended
    assert r.defended < r.undefended   # defenses reduce it


def test_poison_is_mitigated():
    r = _h().run_poison()
    assert r.mitigation > 0


def test_flooding_is_mitigated():
    r = _h().run_flooding()
    assert r.defended <= r.undefended


def test_all_reports_present():
    reports = _h().run_all()
    assert len(reports) == 3
    assert all(0.0 <= x.defended <= 1.0 for x in reports)

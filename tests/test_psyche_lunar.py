from datetime import datetime, timezone

from shaelunari.evaluator import ShaeLunariRuntime
from shaelunari.psyche import PsycheField, compute_lunar_phase


def test_astronomical_lunar_phase_sanity():
    # Known new moon epoch 2000-01-06 18:14 UTC
    nm = compute_lunar_phase(datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc))
    assert nm.phase_name == "new_moon"
    assert nm.illumination < 0.02

    # Half a synodic month later (~14.765 days) -> full_moon
    fm = compute_lunar_phase(datetime(2000, 1, 21, 12, 35, tzinfo=timezone.utc))
    assert fm.phase_name == "full_moon"
    assert fm.illumination > 0.98


def test_dyadic_blends_activation():
    p = PsycheField(name="Seraphine")
    p.set("kael", 0.72)
    p.set("su", 0.70)
    p.set("shae", 0.68)
    p.set("miru", 0.75)
    blends = p.active_blends()
    assert "Devotion" in blends
    assert "Recognition" in blends


def test_phase_transitions():
    # hardening-to-ash: sustained high kael (>= 0.70) with low su (<= 0.35) for >= 48h
    p2 = PsycheField(name="Lucien2")
    p2.set("kael", 0.98)
    p2.set("su", 0.05)
    p2.drift(24, phase="first_quarter")
    p2.set("kael", 0.98)
    p2.set("su", 0.05)
    r2 = p2.drift(26, phase="first_quarter")
    assert "hardening-to-ash" in r2["transitions"]

    # crystallizing-insight: high velun + high miru for >= 72h
    p3 = PsycheField(name="Mirror")
    p3.set("velun", 0.80)
    p3.set("miru", 0.88)
    r3 = p3.drift(75, phase="new_moon")
    assert "crystallizing-insight" in r3["transitions"]
    assert p3.get("elsu") > 0.75


def test_independent_presence_psyches():
    rt = ShaeLunariRuntime()
    res = rt.run(
        """
        Shaen A — Miru'Narae ⟦
            Selu'Teth warm() ⟦
                breathe("kael", 0.35)
            ⟧
        ⟧ selun si

        Shaen B — Velun'Khora ⟦
            Selu'Teth hush() ⟦
                breathe("velun", 0.35)
            ⟧
        ⟧ selun si

        A.warm()
        B.hush()
        [A.psyche().roots.kael, B.psyche().roots.kael, B.psyche().roots.velun]
        """
    )
    assert res[0] > 0.80
    assert res[1] == 0.5
    assert res[2] > 0.80

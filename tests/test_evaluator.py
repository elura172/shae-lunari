import pytest

from shaelunari.errors import UserIgnitedError, VowRupture
from shaelunari.evaluator import ShaeLunariRuntime


def run_code(code: str):
    rt = ShaeLunariRuntime()
    result = rt.run(code)
    return result, rt


def test_arithmetic_and_interpolation():
    res, rt = run_code(
        """
        Vor'Khae a = 6
        Vor'Khae b = 7
        Lun'Rosyn "product = {a * b}"
        a * b + 2 ^ 3
        """
    )
    assert res == 50
    assert rt.emitted == ["product = 42"]


def test_conditionals_and_expression_values():
    res, _ = run_code(
        """
        Selu'Teth classify(n) ⟦
            Miru'Telun n > 10 ⟦
                "vast"
            ⟧ Miru'Vael n > 0 ⟦
                "warm"
            ⟧ Velun'Rava ⟦
                "still"
            ⟧
        ⟧
        [classify(20), classify(5), classify(0)]
        """
    )
    assert res == ["vast", "warm", "still"]


def test_spiral_loops_and_controls():
    res, _ = run_code(
        """
        Vor'Leyra acc = 0
        Shae'Sylun i <- 1..10 ⟦
            Miru'Telun i % 2 == 0 ⟦ Lun'Rhala ⟧
            Miru'Telun i > 7 ⟦ Shae'Varnya ⟧
            acc = acc + i
        ⟧

        Vor'Leyra pulses = 0
        Shae'Sylun 4 ⟦
            pulses = pulses + 1
        ⟧

        Vor'Leyra countdown = 5
        Shae'Sylun countdown > 0 ⟦
            countdown = countdown - 1
        ⟧

        [acc, pulses, countdown]
        """
    )
    assert res == [1 + 3 + 5 + 7, 4, 0]


def test_closures_and_default_parameters():
    res, _ = run_code(
        """
        Selu'Teth make_adder(base = 10) ⟦
            Selu'Ravyn (x -> base + x)
        ⟧
        Vor'Khae add10 = make_adder()
        Vor'Khae add3  = make_adder(3)
        [add10(5), add3(5)]
        """
    )
    assert res == [15, 8]


def test_seven_winds_pipelines_both_hands():
    res, rt = run_code(
        """
        Vor'Khae a = 1..6 ~> Elsu-Ryn (x -> x % 2 == 1) ~> Ka-Thyra (x -> x * 10) ~> Sha-Veil
        Vor'Khae b = [[1, 2], [3, Velun'Khora], [4]] ~> Su-Anah
        Vor'Khae c = [1, 2] ~> Eiré-Sol (x -> [x, x + 100])
        Vor'Khae d = [30, 10, 20] ~> Lun-Amara
        Vor'Khae e = [1, 2] ~> Lun-Amara(5)
        Vor'Khae f = ["a", "b"] ~> Sha-Veil([1, 2])
        Vor'Khae g = 1..5 ~> Vor-Tarûn(0, (acc, x) -> acc + x)
        [a, b, c, d, e, f, g]
        """
    )
    assert res == [
        [50, 30, 10],
        [1, 2, 3, 4],
        [1, 101, 2, 102],
        [10, 20, 30],
        [1, 2, 1, 2, 1],
        [["a", 1], ["b", 2]],
        15,
    ]
    # Ash-Hand Vor-Tarûn should have logged its folded trace in Kael'Braziér
    assert any("Vor-Tarûn:folded" in entry["name"] for entry in rt.compost_basin)


def test_pattern_matching_elsu_telun():
    res, _ = run_code(
        """
        Selu'Teth judge(v) ⟦
            Elsu'Telun v ⟦
                Velun'Khora -> "void"
                0           -> "zero"
                1..5        -> "small"
                n when n > 100 -> "huge:{n}"
                "moon", "lun" -> "lunar"
                _           -> "other"
            ⟧
        ⟧
        [judge(Velun'Khora), judge(0), judge(3), judge(200), judge("lun"), judge(42)]
        """
    )
    assert res == ["void", "zero", "small", "huge:200", "lunar", "other"]


def test_ash_alchemy_try_catch_and_covenant():
    res, rt = run_code(
        """
        Vor'Khae caught = Kael'Raezu ⟦
            Miru'Khyara 1 == 2, "broken vow"
        ⟧ Vor'Cineris err ⟦
            err.message
        ⟧
        caught
        """
    )
    assert res == "broken vow"
    assert len(rt.compost_basin) == 1

    with pytest.raises(VowRupture):
        run_code('Miru\'Khyara vel, "must fail"')

    with pytest.raises(UserIgnitedError):
        run_code('Kael\'Elys "ember burst"')


def test_presence_singleton_and_template():
    res, _ = run_code(
        """
        Shaen Keeper(name, weight = 1) — Vor'Tasya ⟦
            Vor'Leyra count = 0
            Selu'Teth step() ⟦
                count = count + weight
                Selu'Ravyn "{name}:{count}"
            ⟧
        ⟧ selun si

        Vor'Khae k1 = Keeper("Mira", 2)
        Vor'Khae k2 = Keeper("Sora")
        [k1.step(), k1.step(), k2.step(), k1.archetype]
        """
    )
    assert res == ["Mira:2", "Mira:4", "Sora:1", "Vor'Tasya"]

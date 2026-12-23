import pytest

from shaelunari.errors import AnchorError, CinerisError
from shaelunari.evaluator import ShaeLunariRuntime


def test_kael_lucien_linear_burn_on_read():
    rt = ShaeLunariRuntime()
    res = rt.run(
        """
        Kael'Lucien ember = "only once"
        Vor'Khae captured = ember
        captured
        """
    )
    assert res == "only once"
    assert len(rt.compost_basin) == 1
    assert rt.compost_basin[0]["name"] == "ember"

    # Reading the linear binding a second time must fail with CinerisError
    with pytest.raises(CinerisError):
        rt.run("ember")


def test_miru_thesyn_preserves_without_burning():
    rt = ShaeLunariRuntime()
    res = rt.run(
        """
        Kael'Lucien secret = [1, 2, 3]
        Vor'Khae silk_copy = Miru'Thesyn(secret)
        Vor'Khae burned_val = secret
        [silk_copy, burned_val]
        """
    )
    assert res == [[1, 2, 3], [1, 2, 3]]
    assert len(rt.compost_basin) == 1

    with pytest.raises(CinerisError):
        rt.run("secret")


def test_vor_khae_immutability():
    rt = ShaeLunariRuntime()
    with pytest.raises(AnchorError):
        rt.run(
            """
            Vor'Khae stone = 10
            stone = 20
            """
        )


def test_shae_illun_lazy_prophecy_memoization():
    rt = ShaeLunariRuntime()
    res = rt.run(
        """
        Vor'Leyra calls = 0
        Selu'Teth compute() ⟦
            calls = calls + 1
            Selu'Ravyn 107 * 2
        ⟧
        Shae'Illun future = compute()
        Vor'Khae before = calls
        Vor'Khae first = future
        Vor'Khae second = future
        [before, first, second, calls]
        """
    )
    assert res == [0, 214, 214, 1]


def test_distill_ash_transmutes_compost_to_elsu():
    rt = ShaeLunariRuntime()
    elsu_before = rt.psyche.get("elsu")
    res = rt.run(
        """
        Kael'Lucien a = "grief"
        Kael'Lucien b = "old map"
        Vor'Khae _x = a
        Vor'Khae _y = b
        distill_ash()
        """
    )
    assert res["composted_count"] == 2
    assert rt.compost_basin == []
    assert rt.psyche.get("elsu") > elsu_before

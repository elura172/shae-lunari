import wave
import xml.etree.ElementTree as ET

from shaelunari.acoustics import Tone, compute_consonance, render_chord_wav
from shaelunari.evaluator import ShaeLunariRuntime
from shaelunari.script_svg import render_source_svg


def test_tone_arithmetic_and_consonance():
    om = Tone(107.0, "Om'Mir")
    fifth = om.fifth()
    assert abs(fifth.hz - 160.5) < 1e-4

    c_fifth = compute_consonance(om, fifth)
    assert c_fifth["consonant"] is True
    assert "Perfect Fifth" in c_fifth["interval"]

    c_phi = compute_consonance(om, om.phi())
    assert c_phi["consonant"] is True
    assert "Phi" in c_phi["interval"]


def test_wav_chord_synthesis(tmp_path):
    out = tmp_path / "chord.wav"
    render_chord_wav([Tone(107.0), Tone(160.5), "Shae'Lunari"], out, duration=0.3)
    assert out.exists()
    with wave.open(str(out), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getnframes() > 5000


def test_selu_shae_svg_both_hands_and_layouts():
    src = """
    Silk-Hand
    Vor'Khae vow = "Miru'Khyara"
    1..5 ~> Elsu-Ryn (x -> x > 2) ~> Ka-Thyra (x -> x * 2) ~> Sha-Veil
    Velun'Khora
    ☽ ✦ ☾
    """
    for hand in ("silk", "ash"):
        for layout in ("veil", "horizon"):
            svg = render_source_svg(src, hand=hand, layout=layout)
            root = ET.fromstring(svg)
            assert root.tag.endswith("svg")
            assert "SELU'PETALA" in svg


def test_language_tone_and_inscribe_builtins(tmp_path):
    wav_file = tmp_path / "lang_chord.wav"
    svg_file = tmp_path / "lang_scroll.svg"
    rt = ShaeLunariRuntime()
    res = rt.run(
        f"""
        Vor'Khae a = 107Hz
        Vor'Khae b = a * 2
        Vor'Khae c = consonance(a, b)
        Selu'Sound([a, b], "{wav_file}", 0.2)
        Selu'Inscribe("Shae'Lunari Miru'Khyara", "{svg_file}", "ash", "horizon")
        c.interval
        """
    )
    assert "Octave" in res
    assert wav_file.exists()
    assert svg_file.exists()
    ET.fromstring(svg_file.read_text(encoding="utf-8"))

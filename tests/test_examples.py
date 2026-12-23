from pathlib import Path

import pytest

from shaelunari.cli import main as cli_main
from shaelunari.evaluator import ShaeLunariRuntime

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"
DEMOS_DIR = Path(__file__).resolve().parent.parent / "demos"


@pytest.mark.parametrize("script_path", sorted(EXAMPLES_DIR.glob("*.sl")))
def test_all_example_programs_run_cleanly(script_path: Path):
    src = script_path.read_text(encoding="utf-8")
    rt = ShaeLunariRuntime(output_handler=lambda _: None, base_dir=script_path.parent, osc_dry_run=True)
    rt.run(src, source_name=str(script_path))
    assert len(rt.emitted) > 0


def test_flagship_obsidian_confessional_demo():
    demo_path = DEMOS_DIR / "obsidian_confessional.sl"
    src = demo_path.read_text(encoding="utf-8")
    rt = ShaeLunariRuntime(output_handler=lambda _: None, base_dir=DEMOS_DIR, osc_dry_run=True)
    rt.run(src, source_name=str(demo_path))
    joined = "\n".join(rt.emitted)
    assert "THE OBSIDIAN CONFESSIONAL" in joined
    assert "Linear Ash Verified" in joined
    assert "hardening-to-ash" in joined
    assert "Dawn Seal: 2 kept in silk, 3 transmuted in ash" in joined
    assert len(rt.osc.events) >= 7


def test_cli_subcommands(tmp_path, capsys):
    assert cli_main(["moon"]) == 0
    assert cli_main(["lex", "Shae'Lunari", "Velun'Khora"]) == 0
    assert cli_main(["eval", "1..5 ~> Vor-Tara(0, (a, x) -> a + x)"]) == 0
    captured = capsys.readouterr().out
    assert "15" in captured

    svg_out = tmp_path / "veil.svg"
    assert cli_main([
        "inscribe",
        str(EXAMPLES_DIR / "01_vow_chant.sl"),
        "-o", str(svg_out),
        "--hand", "silk",
        "--layout", "veil",
    ]) == 0
    assert svg_out.exists()
    assert "<svg" in svg_out.read_text(encoding="utf-8")

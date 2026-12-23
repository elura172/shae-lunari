"""
Command-line interface for Shae'Lunari (`shaelunari` / `sl`).
"""

from __future__ import annotations

import argparse
import dataclasses
import sys
from pathlib import Path
from typing import List, Optional

from .errors import ShaeLunariError
from .evaluator import ShaeLunariRuntime, format_value
from .lexer import Lexer
from .osc import DEFAULT_OSC_HOST, DEFAULT_OSC_PORT
from .parser import parse_source
from .psyche import LUNAR_AMPLIFICATION, compute_lunar_phase
from .repl import format_glyph_card, start_repl
from .script_svg import render_source_svg
from .studio import launch_studio


def _pretty_ast(node: object, indent: int = 0) -> str:
    pad = "  " * indent
    if dataclasses.is_dataclass(node):
        cls_name = type(node).__name__
        fields = [f for f in dataclasses.fields(node) if f.name != "span"]
        if not fields:
            return f"{pad}{cls_name}()"
        lines = [f"{pad}{cls_name}("]
        for f in fields:
            val = getattr(node, f.name)
            if dataclasses.is_dataclass(val):
                lines.append(f"{pad}  {f.name}=")
                lines.append(_pretty_ast(val, indent + 2))
            elif isinstance(val, list):
                if not val:
                    lines.append(f"{pad}  {f.name}=[]")
                else:
                    lines.append(f"{pad}  {f.name}=[")
                    for item in val:
                        lines.append(_pretty_ast(item, indent + 2))
                    lines.append(f"{pad}  ]")
            else:
                lines.append(f"{pad}  {f.name}={val!r}")
        lines.append(f"{pad})")
        return "\n".join(lines)
    return f"{pad}{node!r}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="shaelunari",
        description="Shae'Lunari — Moon-Breath Veil-Script Programming Language & Selu'Shae Compiler",
    )
    sub = p.add_subparsers(dest="command")

    # run
    p_run = sub.add_parser("run", help="Execute a Shae'Lunari (.sl) source file")
    p_run.add_argument("file", help="Path to .sl script")
    p_run.add_argument("--weather", action="store_true", help="Display final 9-root emotional weather")
    p_run.add_argument("--moon", default=None, help="Override lunar phase (e.g. full_moon, new_moon)")
    p_run.add_argument("--trace", action="store_true", help="Print breath execution trace")
    p_run.add_argument("--real-sleep", action="store_true", help="Sleep real seconds on Velun'Khora(secs)")
    p_run.add_argument("--osc-host", default=DEFAULT_OSC_HOST, help="SuperCollider OSC host (default 127.0.0.1)")
    p_run.add_argument("--osc-port", type=int, default=DEFAULT_OSC_PORT, help="SuperCollider OSC UDP port (default 57120)")
    p_run.add_argument("--osc-dry-run", action="store_true", help="Record OSC packets without sending UDP")

    # eval
    p_eval = sub.add_parser("eval", help="Evaluate inline Shae'Lunari source code")
    p_eval.add_argument("code", help="Shae'Lunari code snippet")
    p_eval.add_argument("--weather", action="store_true", help="Display final 9-root emotional weather")
    p_eval.add_argument("--moon", default=None, help="Override lunar phase")

    # studio
    p_studio = sub.add_parser("studio", help="Launch the live browser Veil Studio playground")
    p_studio.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1)")
    p_studio.add_argument("--port", type=int, default=7107, help="Port (default 7107)")
    p_studio.add_argument("--no-browser", action="store_true", help="Do not auto-open browser window")

    # repl
    p_repl = sub.add_parser("repl", help="Start the interactive Shae'Lunari REPL")
    p_repl.add_argument("--moon", default=None, help="Override lunar phase")

    # inscribe
    p_ins = sub.add_parser("inscribe", help="Compile a .sl file (or phrase) into a Selu'Shae calligraphic SVG plate")
    p_ins.add_argument("source", help="Path to .sl file or literal Shae'Lunari phrase")
    p_ins.add_argument("-o", "--output", default=None, help="Output SVG path")
    p_ins.add_argument("--hand", choices=["silk", "ash"], default="silk", help="Calligraphic hand")
    p_ins.add_argument("--layout", choices=["veil", "horizon"], default="veil", help="Vertical Veil or Horizon Thread")
    p_ins.add_argument("--title", default=None, help="Custom SVG plate title")

    # lex
    p_lex = sub.add_parser("lex", help="Inspect braided glyph morphology of Shae'Lunari words")
    p_lex.add_argument("words", nargs="+", help="One or more Shae'Lunari compounds (e.g. Shae'Lunari Miru'Khyara)")

    # tokens
    p_tok = sub.add_parser("tokens", help="Display lexer token stream for a .sl file")
    p_tok.add_argument("file", help="Path to .sl file")

    # ast
    p_ast = sub.add_parser("ast", help="Display parsed AST for a .sl file")
    p_ast.add_argument("file", help="Path to .sl file")

    # moon
    sub.add_parser("moon", help="Display current astronomical lunar phase and root amplifications")

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        return start_repl()

    if args.command == "repl":
        return start_repl(lunar_phase=args.moon)

    if args.command == "studio":
        launch_studio(host=args.host, port=args.port, open_browser=not args.no_browser)
        return 0

    if args.command == "moon":
        reading = compute_lunar_phase()
        mods = LUNAR_AMPLIFICATION[reading.phase_name]
        print(f"{reading.glyph} {reading.phase_name.replace('_', ' ').title()}  "
              f"(illumination {reading.illumination:.1%}, lunar age {reading.age_days}d)")
        print("  Root Amplifications:")
        for root, mult in mods.items():
            bar = "█" * int(round(mult * 10))
            print(f"    {root:<6} ×{mult:.2f}  {bar}")
        return 0

    if args.command == "lex":
        for w in args.words:
            print(format_glyph_card(w))
            print()
        return 0

    if args.command == "run":
        path = Path(args.file)
        if not path.exists():
            print(f"[Selu'Fracture] File not found: {path}", file=sys.stderr)
            return 1
        src = path.read_text(encoding="utf-8")
        rt = ShaeLunariRuntime(
            lunar_phase=args.moon,
            real_sleep=args.real_sleep,
            trace_breaths=args.trace,
            base_dir=path.resolve().parent,
            osc_host=args.osc_host,
            osc_port=args.osc_port,
            osc_dry_run=args.osc_dry_run,
        )
        try:
            rt.run(src, source_name=str(path))
        except ShaeLunariError as err:
            print(err.format_diagnostic(), file=sys.stderr)
            return 1
        if args.trace and rt.breath_log:
            print("\n⟁ Breath Trace:")
            for entry in rt.breath_log:
                print(f"  · {entry}")
        if args.weather:
            print()
            print(rt.psyche.format_weather())
        return 0

    if args.command == "eval":
        rt = ShaeLunariRuntime(lunar_phase=args.moon)
        try:
            res = rt.run(args.code, source_name="<eval>")
            if res is not None and not rt.emitted:
                print(format_value(res))
        except ShaeLunariError as err:
            print(err.format_diagnostic(), file=sys.stderr)
            return 1
        if args.weather:
            print()
            print(rt.psyche.format_weather())
        return 0

    if args.command == "tokens":
        path = Path(args.file)
        src = path.read_text(encoding="utf-8")
        try:
            tokens = Lexer(src, source_name=str(path)).tokenize()
        except ShaeLunariError as err:
            print(err.format_diagnostic(), file=sys.stderr)
            return 1
        for tok in tokens:
            print(f"{tok.span.line:>3}:{tok.span.column:<3} {tok.type.name:<15} {tok.lexeme!r}")
        return 0

    if args.command == "ast":
        path = Path(args.file)
        src = path.read_text(encoding="utf-8")
        try:
            tree = parse_source(src, source_name=str(path))
        except ShaeLunariError as err:
            print(err.format_diagnostic(), file=sys.stderr)
            return 1
        print(_pretty_ast(tree))
        return 0

    if args.command == "inscribe":
        src_path = Path(args.source)
        if src_path.exists() and src_path.is_file():
            content = src_path.read_text(encoding="utf-8")
            default_out = src_path.with_suffix(".svg")
            title = args.title or f"SELU'SHAE — {src_path.stem.upper()}"
        else:
            content = args.source
            default_out = Path("inscription.svg")
            title = args.title or "SELU'SHAE — LIVING GLYPH PLATE"
        out_path = Path(args.output) if args.output else default_out
        svg = render_source_svg(content, hand=args.hand, layout=args.layout, title=title)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(svg, encoding="utf-8")
        print(f"☽ ✦ ☾  Inscribed {args.hand}-hand {args.layout} plate -> {out_path}")
        return 0

    return 0

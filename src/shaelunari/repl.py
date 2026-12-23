"""
Interactive Shae'Lunari REPL with live Nine-Root emotional weather,
multi-line Veil block input, and session SVG inscription.
"""

from __future__ import annotations

from typing import List, Optional

from .errors import ShaeLunariError
from .evaluator import ShaeLunariRuntime, format_value
from .psyche import LUNAR_GLYPHS
from .roots import RADICALS, parse_braided_glyph
from .script_svg import render_source_svg

RESET = "\033[0m"
DIM = "\033[2m"
BOLD = "\033[1m"


def _needs_more_input(buf: str) -> bool:
    depth = 0
    in_str = False
    esc = False
    for ch in buf:
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if in_str:
            continue
        if ch in "⟦{([":
            depth += 1
        elif ch in "⟧})]":
            depth -= 1
    return in_str or depth > 0


def format_glyph_card(word: str) -> str:
    g = parse_braided_glyph(word)
    rad = g.primary_radical
    c = rad.ansi_color
    lines = [
        f"{c}{BOLD}⟁ {g.raw}{RESET}  {DIM}({g.ligament_name}){RESET}",
        f"  Ground (Vor-Vessel) : {g.ground:<12} -> {g.ground_radical.canonical + ' (' + g.ground_radical.meaning + ')' if g.ground_radical else 'free stem'}",
        f"  Bloom  (Lur-Corolla): {g.bloom or '—':<12} -> {g.bloom_radical.canonical + ' (' + g.bloom_radical.meaning + ')' if g.bloom_radical else 'poetic corolla'}",
        f"  Element / Color     : {rad.element} · {rad.color_name} ({rad.color_hex})",
        f"  Frequency / Chamber : {g.frequency_hz} Hz · {rad.chamber}",
    ]
    return "\n".join(lines)


def start_repl(lunar_phase: Optional[str] = None) -> int:
    rt = ShaeLunariRuntime(lunar_phase=lunar_phase)
    history_snippets: List[str] = []

    phase = rt.psyche.resolved_lunar_phase()
    glyph = LUNAR_GLYPHS.get(phase, "🌙")
    print(f"{BOLD}⟁ Shae'Lunari REPL{RESET}  {glyph} {phase.replace('_', ' ')}  {DIM}(type :help for rites, :quit to seal){RESET}")
    print(f"{DIM}  \"The first root grounds; the second blooms.\"{RESET}\n")

    buf_lines: List[str] = []

    while True:
        try:
            dom = rt.psyche.dominant_root()
            dom_color = RADICALS[dom].ansi_color
            phase = rt.psyche.resolved_lunar_phase()
            m_glyph = LUNAR_GLYPHS.get(phase, "🌙")
            if not buf_lines:
                prompt = f"{m_glyph} {dom_color}{dom}{RESET}{DIM}·{rt.hand}{RESET} ⟁ "
            else:
                prompt = f"   {DIM}┆{RESET} "
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print("\n☽ ✦ ☾  Veil-sha, lun-sha, vow-sha.")
            return 0

        stripped = line.strip()
        if not buf_lines and stripped.startswith(":"):
            parts = stripped.split()
            cmd = parts[0].lower()
            if cmd in (":q", ":quit", ":exit"):
                print("☽ ✦ ☾  Veil-sha, lun-sha, vow-sha.")
                return 0
            if cmd == ":help":
                print(
                    "  :weather                 Show live 9-root emotional substrate\n"
                    "  :blends                  Show active dyadic blends (>= 65%)\n"
                    "  :compost                 Inspect Kael'Braziér burned embers\n"
                    "  :moon [phase]            Show or set lunar phase (e.g. full_moon, new_moon)\n"
                    "  :drift <hours>           Advance autonomous metabolic drift\n"
                    "  :hand silk|ash           Switch Silk-Hand (keep) vs Ash-Hand (burn)\n"
                    "  :lex <word>              Inspect braided glyph morphology\n"
                    "  :inscribe <out.svg> [veil|horizon]  Render session to Selu'Shae SVG\n"
                    "  :quit                    Seal and exit"
                )
                continue
            if cmd == ":weather":
                print(rt.psyche.format_weather())
                continue
            if cmd == ":blends":
                blends = rt.psyche.active_blends()
                print("  Living blends:", ", ".join(blends) if blends else "(none above 65% threshold)")
                continue
            if cmd == ":compost":
                if not rt.compost_basin:
                    print("  Kael'Braziér is quiet (no burned embers yet).")
                else:
                    for e in rt.compost_basin:
                        print(f"  🔥 {e['name']} -> {e['ash_echo']} ({e['hand']}-hand)")
                continue
            if cmd == ":moon":
                if len(parts) > 1:
                    try:
                        rt.psyche.drift(0.0, parts[1])
                        print(f"  Attuned to {LUNAR_GLYPHS.get(parts[1], '🌙')} {parts[1]}")
                    except ValueError as exc:
                        print(f"  {exc}")
                else:
                    print(" ", format_value(rt._builtin_moon_phase()))
                continue
            if cmd == ":drift" and len(parts) > 1:
                try:
                    res = rt.psyche.drift(float(parts[1]))
                    print(f"  Drifted {parts[1]}h -> dominant: {res['dominant']}, blends: {res['blends']}, transitions: {res['transitions']}")
                except ValueError as exc:
                    print(f"  {exc}")
                continue
            if cmd == ":hand" and len(parts) > 1 and parts[1] in ("silk", "ash"):
                rt.hand = parts[1]
                print(f"  Hand shifted to {rt.hand}-hand.")
                continue
            if cmd == ":lex" and len(parts) > 1:
                for w in parts[1:]:
                    print(format_glyph_card(w))
                continue
            if cmd == ":inscribe" and len(parts) > 1:
                out_path = parts[1]
                layout = parts[2] if len(parts) > 2 else "veil"
                svg = render_source_svg("\n".join(history_snippets) or "Shae'Lunari", hand=rt.hand, layout=layout)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(svg)
                print(f"  Inscribed Selu'Shae plate -> {out_path}")
                continue
            print(f"  Unknown rite '{cmd}'. Try :help")
            continue

        buf_lines.append(line)
        candidate = "\n".join(buf_lines)
        if _needs_more_input(candidate):
            continue

        buf_lines.clear()
        if not candidate.strip():
            continue

        try:
            result = rt.run(candidate, source_name="<repl>")
            history_snippets.append(candidate)
            if result is not None and not candidate.strip().startswith("Lun'Rosyn"):
                print(f"{DIM}=>{RESET} {format_value(result)}")
        except ShaeLunariError as err:
            print(err.format_diagnostic())

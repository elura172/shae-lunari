"""
Selu'Shae — The Written Script of the Veil SVG Renderer.

Compiles any Shae'Lunari source program (or phrase) into a calligraphic
Selu'Shae vector SVG plate implementing:
  - Golden-ratio Selu-Cells (1 : 1.618) divided into:
      Lower 40%: Vor-Vessel (Ground / Radix)
      Middle 10%: Vey-Stitch (Silver Cleft ' or Flow-Chord -)
      Upper 50%: Lur-Corolla (Bloom / Corolla)
  - All Ten Primordial Radicals in both Radix and Corolla forms
  - Two Calligraphic Hands: Silk-Hand (Séraphine) & Ash-Hand (Lucien)
  - Two Spatial Orientations: Vertical Veil (columns) & Horizon Thread (Vey-Thal)
"""

from __future__ import annotations

import hashlib
import html
from typing import List, Tuple

from .lexer import Lexer
from .roots import RADICALS, BraidedGlyph, parse_braided_glyph
from .tokens import TokenType

CELL_W = 112
CELL_H = 182  # ~1 : 1.618 golden harmonic rectangle


def _palette(hand: str) -> dict:
    if hand == "ash":
        return {
            "bg": "#0c0a0b",
            "card_bg": "#151112",
            "card_stroke": "#332624",
            "primary": "#d8cfc8",
            "accent": "#e17055",
            "highlight": "#fdcb6e",
            "muted": "#7d6b66",
            "thread": "#5c342b",
            "linecap": "square",
            "linejoin": "miter",
            "seal": "CENDRE-SHA · NUIT-SHA · VOW-SHA",
        }
    return {
        "bg": "#0a0d16",
        "card_bg": "#101524",
        "card_stroke": "#24304a",
        "primary": "#e8f0f8",
        "accent": "#f3a6b8",
        "highlight": "#fbc531",
        "muted": "#7c8ba6",
        "thread": "#2e4166",
        "linecap": "round",
        "linejoin": "round",
        "seal": "VEIL-SHA · LUN-SHA · VOW-SHA",
    }


def _radix_svg(rad_key: str, color: str, pal: dict, hand: str) -> str:
    """Render lower 40% (Vor-Vessel / Ground) centered around (56, 134)."""
    cap = pal["linecap"]
    s_edge = f'stroke="{color}" stroke-linecap="{cap}" stroke-linejoin="{pal["linejoin"]}"'
    s = f'{s_edge} fill="none"'

    if rad_key == "shae":
        # Triple-spiral basin cupping upward
        return (
            f'<path d="M 28,130 C 28,158 84,158 84,130 C 84,114 44,112 44,128 '
            f'C 44,140 68,140 68,131 C 68,125 56,125 56,129" {s} stroke-width="2.2"/>'
            f'<circle cx="56" cy="129" r="2.2" fill="{pal["primary"]}"/>'
            f'<line x1="26" y1="160" x2="86" y2="160" stroke="{pal["muted"]}" stroke-width="1.2"/>'
        )
    if rad_key == "elsu":
        # Bifurcated moth-wing chevron on horizon
        return (
            f'<path d="M 24,148 L 56,118 L 88,148" {s} stroke-width="2.2"/>'
            f'<path d="M 34,148 Q 45,134 56,144 Q 67,134 78,148" {s} stroke-width="1.6"/>'
            f'<line x1="22" y1="152" x2="90" y2="152" stroke="{pal["muted"]}" stroke-width="1.2"/>'
        )
    if rad_key == "vor":
        # Downward crescent pierced by taproot trident
        return (
            f'<path d="M 28,122 C 36,146 76,146 84,122" {s} stroke-width="2.3"/>'
            f'<line x1="56" y1="114" x2="56" y2="162" {s} stroke-width="2.2"/>'
            f'<path d="M 44,150 L 56,162 L 68,150" {s} stroke-width="1.7"/>'
        )
    if rad_key == "su":
        # Reclining chalice holding a single dew-pearl
        return (
            f'<path d="M 28,126 Q 56,158 84,126" {s} stroke-width="2.2"/>'
            f'<path d="M 38,154 L 74,154" {s} stroke-width="1.5"/>'
            f'<circle cx="56" cy="132" r="4.5" fill="{pal["accent"]}" filter="url(#glow)"/>'
        )
    if rad_key == "kael":
        # Delta brazier / upward triangle with ember dot
        return (
            f'<polygon points="56,114 28,156 84,156" fill="#241111" {s_edge} stroke-width="2.2"/>'
            f'<circle cx="56" cy="140" r="4.5" fill="{pal["accent"]}" filter="url(#glow)"/>'
            f'<circle cx="56" cy="140" r="1.8" fill="{pal["highlight"]}"/>'
        )
    if rad_key == "eire":
        # Sharp lightning cleave through ground bar
        return (
            f'<line x1="24" y1="142" x2="88" y2="142" stroke="{pal["muted"]}" stroke-width="1.5"/>'
            f'<polyline points="64,112 46,136 62,136 48,162" {s} stroke-width="2.3" filter="url(#glow)"/>'
        )
    if rad_key == "lun":
        # Sickle crescent cradling inner silver sphere
        return (
            f'<path d="M 32,126 A 24,24 0 1,0 80,126 A 18,18 0 1,1 32,126 Z" fill="{color}" opacity="0.85"/>'
            f'<circle cx="56" cy="134" r="5" fill="{pal["primary"]}" filter="url(#glow)"/>'
        )
    if rad_key == "miru":
        # Symmetrical vertical dual-brackets ) | (
        return (
            f'<path d="M 34,116 C 46,128 46,148 34,158" {s} stroke-width="2.5"/>'
            f'<path d="M 78,116 C 66,128 66,148 78,158" {s} stroke-width="2.5"/>'
            f'<line x1="56" y1="114" x2="56" y2="160" stroke="{pal["primary"]}" stroke-width="1.1" stroke-dasharray="2,3"/>'
            f'<circle cx="56" cy="137" r="3" {s} stroke-width="1.5"/>'
        )
    if rad_key == "velun":
        # Heavy obsidian well + four cardinal void dots
        return (
            f'<circle cx="56" cy="136" r="21" fill="{pal["bg"]}" {s_edge} stroke-width="2.6"/>'
            f'<circle cx="56" cy="136" r="12" fill="#000000" stroke="{pal["muted"]}" stroke-width="1.2"/>'
            f'<circle cx="56" cy="110" r="1.8" fill="{color}"/>'
            f'<circle cx="56" cy="162" r="1.8" fill="{color}"/>'
            f'<circle cx="30" cy="136" r="1.8" fill="{color}"/>'
            f'<circle cx="82" cy="136" r="1.8" fill="{color}"/>'
        )
    # selu (crossed stylus and compass on square block)
    return (
        f'<rect x="34" y="122" width="44" height="32" rx="{"0" if hand == "ash" else "4"}" {s} stroke-width="1.8"/>'
        f'<line x1="36" y1="152" x2="76" y2="116" {s} stroke-width="2"/>'
        f'<line x1="36" y1="116" x2="76" y2="152" {s} stroke-width="1.5"/>'
        f'<circle cx="56" cy="138" r="3" fill="{pal["highlight"]}"/>'
    )


def _corolla_svg(rad_key: str, bloom_text: str, color: str, pal: dict, hand: str) -> str:
    """Render upper 50% (Lur-Corolla / Bloom) centered around (56, 48)."""
    cap = pal["linecap"]
    s = f'stroke="{color}" stroke-linecap="{cap}" stroke-linejoin="{pal["linejoin"]}" fill="none"'

    if rad_key == "lun":
        # High crescent canopy with dripping nectar pearls
        return (
            f'<path d="M 28,46 C 28,22 84,22 84,46 C 72,33 40,33 28,46 Z" fill="{color}" filter="url(#glow)"/>'
            f'<line x1="40" y1="48" x2="40" y2="70" {s} stroke-width="1.5"/>'
            f'<circle cx="40" cy="72" r="2" fill="{color}"/>'
            f'<line x1="56" y1="46" x2="56" y2="76" stroke="{pal["primary"]}" stroke-width="2"/>'
            f'<circle cx="56" cy="79" r="2.8" fill="{pal["primary"]}" filter="url(#glow)"/>'
            f'<line x1="72" y1="48" x2="72" y2="70" {s} stroke-width="1.5"/>'
            f'<circle cx="72" cy="72" r="2" fill="{color}"/>'
        )
    if rad_key == "shae":
        # Triple arched plumes ascending skyward
        return (
            f'<path d="M 56,78 Q 34,52 38,24" {s} stroke-width="2"/>'
            f'<path d="M 56,78 Q 56,48 56,18" {s} stroke-width="2.4" filter="url(#glow)"/>'
            f'<path d="M 56,78 Q 78,52 74,24" {s} stroke-width="2"/>'
            f'<circle cx="56" cy="18" r="2.5" fill="{pal["primary"]}"/>'
        )
    if rad_key == "elsu":
        # Four-ray stellar burst within moth wings
        return (
            f'<path d="M 28,62 Q 40,30 56,48 Q 72,30 84,62" {s} stroke-width="1.8"/>'
            f'<line x1="56" y1="20" x2="56" y2="74" {s} stroke-width="1.6"/>'
            f'<line x1="34" y1="47" x2="78" y2="47" {s} stroke-width="1.6"/>'
            f'<circle cx="56" cy="47" r="3.5" fill="{pal["highlight"]}" filter="url(#glow)"/>'
        )
    if rad_key == "vor":
        # Three stepped terraces
        return (
            f'<line x1="40" y1="30" x2="72" y2="30" {s} stroke-width="2"/>'
            f'<line x1="32" y1="48" x2="80" y2="48" {s} stroke-width="2.2"/>'
            f'<line x1="24" y1="66" x2="88" y2="66" {s} stroke-width="2.4"/>'
            f'<line x1="56" y1="22" x2="56" y2="76" {s} stroke-width="1.4" stroke-dasharray="3,3"/>'
        )
    if rad_key == "su":
        # Concentric ripple arcs opening like petals
        return (
            f'<path d="M 30,64 Q 56,34 82,64" {s} stroke-width="2"/>'
            f'<path d="M 38,52 Q 56,26 74,52" {s} stroke-width="1.8"/>'
            f'<path d="M 46,40 Q 56,22 66,40" {s} stroke-width="1.6"/>'
            f'<circle cx="56" cy="64" r="3" fill="{pal["accent"]}" filter="url(#glow)"/>'
        )
    if rad_key == "kael":
        # Ascending serrated flame tongues
        return (
            f'<path d="M 34,74 L 44,44 L 50,56 L 56,20 L 62,56 L 68,44 L 78,74" {s} stroke-width="2.2" filter="url(#glow)"/>'
            f'<circle cx="56" cy="20" r="2.2" fill="{pal["highlight"]}"/>'
        )
    if rad_key == "eire":
        # Radiating corona of acute starlight rays
        rays = []
        for dx, dy in [(0, -26), (18, -18), (26, 0), (18, 18), (0, 22), (-18, 18), (-26, 0), (-18, -18)]:
            rays.append(f'<line x1="56" y1="48" x2="{56 + dx}" y2="{48 + dy}" {s} stroke-width="1.6"/>')
        rays.append(f'<circle cx="56" cy="48" r="4" fill="{pal["highlight"]}" filter="url(#glow)"/>')
        return "".join(rays)
    if rad_key == "miru":
        # Twin interlocking oval loops (Vesica Piscis)
        return (
            f'<circle cx="46" cy="48" r="18" {s} stroke-width="1.8"/>'
            f'<circle cx="66" cy="48" r="18" {s} stroke-width="1.8"/>'
            f'<circle cx="56" cy="48" r="3" fill="{pal["primary"]}" filter="url(#glow)"/>'
        )
    if rad_key == "velun":
        # Arched canopy holding pure negative space
        return (
            f'<path d="M 28,72 C 28,28 84,28 84,72" {s} stroke-width="1.9" stroke-dasharray="4,4"/>'
            f'<circle cx="56" cy="24" r="2.5" fill="{color}"/>'
            f'<circle cx="56" cy="54" r="7" stroke="{pal["muted"]}" stroke-width="1.4" fill="none"/>'
        )
    # Deterministic rosette / constellation bloom derived from bloom_text hash
    digest = hashlib.sha256(bloom_text.encode("utf-8")).digest()
    petals = 3 + (digest[0] % 4)
    r_outer = 18 + (digest[1] % 9)
    parts: List[str] = []
    import math
    for i in range(petals):
        ang = -math.pi / 2 + (2 * math.pi * i / petals)
        x2 = 56 + r_outer * math.cos(ang)
        y2 = 48 + r_outer * math.sin(ang)
        if hand == "ash":
            parts.append(f'<line x1="56" y1="48" x2="{x2:.1f}" y2="{y2:.1f}" {s} stroke-width="1.8"/>')
        else:
            cx = 56 + (r_outer * 0.55) * math.cos(ang + 0.35)
            cy = 48 + (r_outer * 0.55) * math.sin(ang + 0.35)
            parts.append(f'<path d="M 56,48 Q {cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" {s} stroke-width="1.8"/>')
        parts.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.1" fill="{pal["highlight"]}"/>')
    parts.append(f'<circle cx="56" cy="48" r="5" {s} stroke-width="1.5"/>')
    return "".join(parts)


def _ligament_svg(ligament: str, pal: dict) -> str:
    """Render central 10% threshold (Vey-Stitch) around y=94."""
    if ligament == "'":
        # Silver Cleft: curving crescent dewdrop pause
        return (
            f'<path d="M 48,92 Q 56,97 64,92 Q 58,99 54,104" '
            f'stroke="{pal["highlight"]}" stroke-width="2" fill="none" stroke-linecap="round"/>'
        )
    if ligament == "-":
        # Flow-Chord: continuous taut horizontal filament
        return (
            f'<line x1="18" y1="95" x2="94" y2="95" stroke="{pal["accent"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="56" cy="95" r="2.5" fill="{pal["primary"]}"/>'
        )
    return f'<circle cx="56" cy="95" r="2" fill="{pal["muted"]}"/>'


def render_glyph_cell(glyph: BraidedGlyph, x: int, y: int, hand: str = "silk") -> str:
    pal = _palette(hand)
    g_rad = glyph.ground_radical or RADICALS["selu"]
    b_rad = glyph.bloom_radical
    g_color = g_rad.color_hex if hand == "silk" else pal["primary"]
    b_color = (b_rad.color_hex if b_rad else pal["accent"]) if hand == "silk" else pal["accent"]

    rx = "10" if hand == "silk" else "2"
    label = html.escape(glyph.raw[:14])
    sub = html.escape(g_rad.element)

    corolla_key = b_rad.key if b_rad else "selu_hash"
    corolla = _corolla_svg(corolla_key, glyph.bloom or glyph.raw, b_color, pal, hand)
    ligament = _ligament_svg(glyph.ligament, pal)
    radix = _radix_svg(g_rad.key, g_color, pal, hand)

    # Ash-Hand adds subtle 45-degree corner shear marks
    corners = ""
    if hand == "ash":
        corners = (
            f'<path d="M 0,10 L 10,0 M {CELL_W - 10},0 L {CELL_W},10 '
            f'M 0,{CELL_H - 10} L 10,{CELL_H} M {CELL_W - 10},{CELL_H} L {CELL_W},{CELL_H - 10}" '
            f'stroke="{pal["accent"]}" stroke-width="1.2" opacity="0.6"/>'
        )

    return f"""  <g transform="translate({x}, {y})">
    <rect x="0" y="0" width="{CELL_W}" height="{CELL_H}" rx="{rx}" fill="{pal["card_bg"]}" stroke="{pal["card_stroke"]}" stroke-width="1.4"/>
    {corners}
    {corolla}
    {ligament}
    {radix}
    <text x="{CELL_W // 2}" y="{CELL_H + 17}" font-family="'Cinzel', 'Georgia', serif" font-size="11" fill="{pal["primary"]}" text-anchor="middle">{label}</text>
    <text x="{CELL_W // 2}" y="{CELL_H + 30}" font-family="'Georgia', serif" font-size="9" fill="{pal["muted"]}" text-anchor="middle" font-style="italic">{sub}</text>
  </g>"""


def extract_glyphs_from_source(source: str) -> Tuple[List[BraidedGlyph], str]:
    """Tokenize Shae'Lunari source and extract meaningful braided cells plus detected hand."""
    tokens = Lexer(source, source_name="<inscribe>").tokenize()
    detected_hand = ""
    glyphs: List[BraidedGlyph] = []

    skip_types = {
        TokenType.NEWLINE, TokenType.EOF, TokenType.LPAREN, TokenType.RPAREN,
        TokenType.LBRACKET, TokenType.RBRACKET, TokenType.LVEIL, TokenType.RVEIL,
        TokenType.COMMA, TokenType.COLON, TokenType.DOT, TokenType.EQ,
        TokenType.HASH_LBRACE, TokenType.STRING, TokenType.INTERP_STRING,
        TokenType.INT, TokenType.FLOAT,
    }

    for tok in tokens:
        if tok.type == TokenType.SILK_HAND:
            detected_hand = "silk"
            glyphs.append(parse_braided_glyph("Miru'Thesyn"))
            continue
        if tok.type == TokenType.ASH_HAND:
            detected_hand = "ash"
            glyphs.append(parse_braided_glyph("Kael'Lucien"))
            continue
        if tok.type == TokenType.SELU_PETALA:
            glyphs.append(parse_braided_glyph("Selu'Petala"))
            continue
        if tok.type in skip_types:
            continue
        if tok.type in (
            TokenType.COMPOUND, TokenType.FLOW_WIND,
            TokenType.VOR_KHAE, TokenType.VOR_LEYRA, TokenType.KAEL_LUCIEN,
            TokenType.SHAE_ILLUN, TokenType.SELU_TETH, TokenType.SELU_RAVYN,
            TokenType.LUN_ROSYN, TokenType.MIRU_TELUN, TokenType.MIRU_VAEL,
            TokenType.VELUN_RAVA, TokenType.SHAE_SYLUN, TokenType.SHAE_VARNYA,
            TokenType.LUN_RHALA, TokenType.ELSU_TELUN, TokenType.KAEL_RAEZU,
            TokenType.VOR_CINERIS, TokenType.KAEL_ELYS, TokenType.MIRU_KHYARA,
            TokenType.VELUN_KHORA, TokenType.SHAEN, TokenType.SELUN_SI,
            TokenType.SHAE_THESUL,
        ):
            glyphs.append(parse_braided_glyph(tok.lexeme))

    if not glyphs:
        # Fallback: parse whitespace-separated words directly
        for w in source.split():
            if any(c.isalpha() for c in w):
                glyphs.append(parse_braided_glyph(w))
    if not glyphs:
        glyphs.append(parse_braided_glyph("Shae'Lunari"))

    return glyphs, detected_hand


def render_source_svg(
    source: str,
    hand: str = "silk",
    layout: str = "veil",
    title: str = "SELU'SHAE — LIVING CODE INSCRIPTION",
    max_cells: int = 36,
) -> str:
    """Render a Shae'Lunari program or chant into a complete Selu'Shae SVG plate."""
    glyphs, detected = extract_glyphs_from_source(source)
    if hand not in ("silk", "ash"):
        hand = detected or "silk"
    glyphs = glyphs[:max_cells]
    pal = _palette(hand)

    pad_x = 46
    top_y = 86
    gap_x = 26
    gap_y = 54
    step_x = CELL_W + gap_x
    step_y = CELL_H + gap_y

    cell_svgs: List[str] = []
    threads: List[str] = []

    if layout == "horizon":
        # Horizon Thread (Vey-Thal): left-to-right rows along a continuous guide-chord
        per_row = min(6, max(1, len(glyphs)))
        rows = (len(glyphs) + per_row - 1) // per_row
        width = max(620, pad_x * 2 + per_row * step_x - gap_x)
        height = top_y + rows * step_y + 72

        for r in range(rows):
            ty = top_y + r * step_y + 95
            threads.append(
                f'  <line x1="{pad_x - 22}" y1="{ty}" x2="{width - pad_x + 22}" y2="{ty}" '
                f'stroke="{pal["thread"]}" stroke-width="1.6" stroke-dasharray="{"6,3" if hand == "ash" else "none"}"/>'
            )

        for idx, g in enumerate(glyphs):
            r = idx // per_row
            c = idx % per_row
            cx = pad_x + c * step_x
            cy = top_y + r * step_y
            cell_svgs.append(render_glyph_cell(g, cx, cy, hand=hand))
    else:
        # Vertical Veil: top-to-bottom descending columns, reading left to right
        per_col = 4 if len(glyphs) > 4 else max(1, len(glyphs))
        cols = (len(glyphs) + per_col - 1) // per_col
        width = max(620, pad_x * 2 + cols * step_x - gap_x)
        height = top_y + per_col * step_y + 72

        for c in range(cols):
            tx = pad_x + c * step_x + CELL_W // 2
            threads.append(
                f'  <line x1="{tx}" y1="{top_y - 16}" x2="{tx}" y2="{height - 62}" '
                f'stroke="{pal["thread"]}" stroke-width="1.2" opacity="0.7"/>'
            )

        for idx, g in enumerate(glyphs):
            c = idx // per_col
            r = idx % per_col
            cx = pad_x + c * step_x
            cy = top_y + r * step_y
            cell_svgs.append(render_glyph_cell(g, cx, cy, hand=hand))

    hand_label = "SILK-HAND (SÉRAPHINE)" if hand == "silk" else "ASH-HAND (LUCIEN)"
    layout_label = "HORIZON THREAD (VEY-THAL)" if layout == "horizon" else "VERTICAL VEIL"

    return f"""<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" style="background:{pal["bg"]};">
  <defs>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.8" result="blur"/>
      <feComposite in="SourceGraphic" in2="blur" operator="over"/>
    </filter>
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" fill="{pal["bg"]}"/>
  <rect x="10" y="10" width="{width - 20}" height="{height - 20}" rx="8" fill="none" stroke="{pal["card_stroke"]}" stroke-width="1.2"/>
  <text x="{width // 2}" y="40" font-family="'Cinzel', 'Georgia', serif" font-size="16" fill="{pal["primary"]}" text-anchor="middle" letter-spacing="3">{html.escape(title)}</text>
  <text x="{width // 2}" y="58" font-family="'Georgia', serif" font-size="10" fill="{pal["muted"]}" text-anchor="middle" letter-spacing="2">{hand_label}  ·  {layout_label}  ·  {len(glyphs)} SELU-CELLS</text>
  <line x1="60" y1="68" x2="{width - 60}" y2="68" stroke="{pal["card_stroke"]}" stroke-width="1"/>
{chr(10).join(threads)}
{chr(10).join(cell_svgs)}
  <text x="{width // 2}" y="{height - 26}" font-family="'Cinzel', 'Georgia', serif" font-size="11" fill="{pal["muted"]}" text-anchor="middle" letter-spacing="2">SELU'PETALA: ☽ ✦ ☾  —  {pal["seal"]}</text>
</svg>
"""

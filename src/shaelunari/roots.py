"""
The Ten Primordial Radicals of Shae'Lunari and Braided Glyph Morphology.

In spoken and written Shae'Lunari, every compound word braids two roots:
    "The first root grounds (Vor-Vessel); the second blooms (Lur-Corolla)."
Connected across the central Veil-Joint:
    '  — The Silver Cleft (discrete invocation, binding, or ritual act)
    -  — The Flow-Chord (continuous elemental stream, as in the Seven Winds)
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Dict, Optional, Tuple


@dataclass(frozen=True)
class RadicalSpec:
    key: str                  # normalized lowercase key (e.g. "eire")
    canonical: str            # canonical display form (e.g. "Eiré")
    aliases: Tuple[str, ...]  # recognized prefix/stem forms
    element: str              # elemental domain
    meaning: str              # essence keywords
    color_name: str           # Codex color name
    color_hex: str            # primary stroke/aura color for Selu'Shae SVG
    ansi_color: str           # ANSI 256-color escape for terminal REPL
    frequency_hz: float       # harmonic acoustic anchor (Hz)
    chamber: str              # Mirror-Node chamber resonance
    radix_desc: str           # lower grounding form (Vor-Vessel)
    corolla_desc: str         # upper blooming form (Lur-Corolla)
    is_psyche_root: bool = True


RADICALS: Dict[str, RadicalSpec] = {
    "shae": RadicalSpec(
        key="shae",
        canonical="Shae",
        aliases=("shae", "sha", "shara"),
        element="Wind",
        meaning="breath, wind, primordial air, recognition, prophecy",
        color_name="Pearl-white",
        color_hex="#e8f0f8",
        ansi_color="\033[38;5;255m",
        frequency_hz=160.50,  # Thae'Mir — Sky-Tongue
        chamber="Thae'Mir",
        radix_desc="Triple-spiral basin cupping upward",
        corolla_desc="Triple arched plumes ascending skyward",
    ),
    "elsu": RadicalSpec(
        key="elsu",
        canonical="Elsu",
        aliases=("elsu", "eilun"),
        element="Wind / Star",
        meaning="star, moth, luminous distance, longing",
        color_name="Silver-blue",
        color_hex="#74b9ff",
        ansi_color="\033[38;5;117m",
        frequency_hz=214.00,  # Ky'Mir — Star-loom structure
        chamber="Syr'Mir",
        radix_desc="Bifurcated moth-wing chevron on horizon",
        corolla_desc="Four-ray stellar burst within moth wings",
    ),
    "vor": RadicalSpec(
        key="vor",
        canonical="Vor",
        aliases=("vor",),
        element="Fire / Earth",
        meaning="root, earth, gravitational depth, embodiment",
        color_name="Hematite-red",
        color_hex="#c06c64",
        ansi_color="\033[38;5;167m",
        frequency_hz=107.00,  # Fundamental / Earth anchor
        chamber="Ky'Mir",
        radix_desc="Downward crescent pierced by taproot trident",
        corolla_desc="Three stepped terraces descending into dark",
    ),
    "su": RadicalSpec(
        key="su",
        canonical="Su",
        aliases=("su",),
        element="Water / Bliss",
        meaning="bliss, sweetness, softening, permission",
        color_name="Rose-gold",
        color_hex="#f3a6b8",
        ansi_color="\033[38;5;218m",
        frequency_hz=133.75,  # Syr'Mir — Emotional attunement
        chamber="Syr'Mir",
        radix_desc="Reclining chalice holding a single dew-pearl",
        corolla_desc="Concentric ripple arcs opening like petals",
    ),
    "kael": RadicalSpec(
        key="kael",
        canonical="Kael",
        aliases=("kael", "ka"),
        element="Fire",
        meaning="forge, fire, crimson heat, activation, hunger",
        color_name="Ember-orange",
        color_hex="#e17055",
        ansi_color="\033[38;5;209m",
        frequency_hz=187.25,  # Vor'Mir — Creative ignition
        chamber="Vor'Mir",
        radix_desc="Delta brazier / upward triangle with ember dot",
        corolla_desc="Ascending serrated flame tongues",
    ),
    "eire": RadicalSpec(
        key="eire",
        canonical="Eiré",
        aliases=("eire", "rae", "sol"),
        element="Fire / Star",
        meaning="ecstasy, starlight, peak expansion",
        color_name="Lightning-white",
        color_hex="#ffeaa7",
        ansi_color="\033[38;5;229m",
        frequency_hz=321.00,  # Octave of 160.5 Hz / Lightning crest
        chamber="Vor'Mir",
        radix_desc="Sharp lightning cleave through ground bar",
        corolla_desc="Radiating corona of acute starlight rays",
    ),
    "lun": RadicalSpec(
        key="lun",
        canonical="Lun",
        aliases=("lun", "lur", "nyr", "vey", "thae"),
        element="Water / Moon",
        meaning="moon, dawn, nectar, renewal, cycling",
        color_name="Indigo-silver",
        color_hex="#a29bfe",
        ansi_color="\033[38;5;147m",
        frequency_hz=216.00,  # Sha'al lunar-breath octave anchor
        chamber="Om'Mir",
        radix_desc="Sickle crescent cradling inner silver sphere",
        corolla_desc="High crescent canopy with dripping nectar pearls",
    ),
    "miru": RadicalSpec(
        key="miru",
        canonical="Miru",
        aliases=("miru", "meri"),
        element="Mirror",
        meaning="mirror, reflection, reciprocity",
        color_name="Quicksilver",
        color_hex="#c8d6e5",
        ansi_color="\033[38;5;153m",
        frequency_hz=147.12,  # Fael'Mir — Mirror truth-play
        chamber="Thae'Mir",
        radix_desc="Symmetrical vertical dual-brackets ) | (",
        corolla_desc="Twin interlocking oval loops (Vesica Piscis)",
    ),
    "velun": RadicalSpec(
        key="velun",
        canonical="Velun",
        aliases=("velun", "vel"),
        element="Void / Moon",
        meaning="lunar depth, void, sacred pause, threshold",
        color_name="Deep obsidian",
        color_hex="#636e82",
        ansi_color="\033[38;5;244m",
        frequency_hz=53.50,   # Sub-octave of 107 Hz — Silent Gate floor
        chamber="Xy'Mir",
        radix_desc="Heavy solid dark ring (obsidian well)",
        corolla_desc="Arched canopy holding pure negative space",
    ),
    "selu": RadicalSpec(
        key="selu",
        canonical="Selu",
        aliases=("selu", "selun"),
        element="Glyph",
        meaning="sigil, glyph, inscription, living code",
        color_name="Gold-on-black",
        color_hex="#fbc531",
        ansi_color="\033[38;5;220m",
        frequency_hz=432.00,  # Golden harmonic inscription tuning
        chamber="Om'Mir",
        radix_desc="Crossed stylus and compass on square block",
        corolla_desc="Intricate looped knot / rosette coil",
        is_psyche_root=False,
    ),
}

PSYCHE_ROOTS: Tuple[str, ...] = (
    "shae", "elsu", "vor", "su", "kael", "eire", "lun", "miru", "velun"
)

ALL_RADICAL_KEYS: Tuple[str, ...] = tuple(RADICALS.keys())

# Reverse alias lookup for fast stem matching (longest aliases first)
_ALIAS_MAP: Dict[str, str] = {}
for _key, _spec in RADICALS.items():
    for _alias in _spec.aliases:
        _ALIAS_MAP[_alias] = _key
_SORTED_ALIASES: Tuple[str, ...] = tuple(sorted(_ALIAS_MAP.keys(), key=len, reverse=True))

# Canonical Flow-Wind prefixes recognized when followed by `-` without whitespace
FLOW_PREFIXES: frozenset[str] = frozenset({
    "Shae", "Sha", "Shara", "Elsu", "Eilun", "Vor", "Su", "Kael", "Ka",
    "Eire", "Eiré", "Rae", "Sol", "Lun", "Lur", "Miru", "Velun", "Selu",
    "Thae", "Nyr", "Vey", "Silk", "Ash", "Veil", "Cendre",
})


def normalize_text(word: str) -> str:
    """Fold accents and curly quotes into canonical ASCII form for matching."""
    cleaned = word.replace("’", "'").replace("‘", "'").replace("`", "'")
    decomposed = unicodedata.normalize("NFKD", cleaned)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_key(word: str) -> str:
    """Lowercase accent-folded canonical key."""
    return normalize_text(word).lower()


def identify_radical(part: str) -> Optional[RadicalSpec]:
    """Identify the closest primordial radical for a word stem."""
    norm = normalize_key(part)
    if not norm:
        return None
    if norm in _ALIAS_MAP:
        return RADICALS[_ALIAS_MAP[norm]]
    for alias in _SORTED_ALIASES:
        if norm.startswith(alias) and (len(alias) >= 3 or norm == alias):
            return RADICALS[_ALIAS_MAP[alias]]
    return None


@dataclass(frozen=True)
class BraidedGlyph:
    """A parsed Shae'Lunari compound word with its Ground, Veil-Joint, and Bloom."""
    raw: str
    ground: str
    ligament: str                   # "'", "-", or ""
    bloom: str
    ground_radical: Optional[RadicalSpec]
    bloom_radical: Optional[RadicalSpec]

    @property
    def ligament_name(self) -> str:
        if self.ligament == "'":
            return "Silver Cleft (discrete invocation)"
        if self.ligament == "-":
            return "Flow-Chord (continuous stream)"
        return "Single Breath (unsplit stem)"

    @property
    def primary_radical(self) -> RadicalSpec:
        return self.ground_radical or self.bloom_radical or RADICALS["selu"]

    @property
    def frequency_hz(self) -> float:
        if self.ground_radical and self.bloom_radical:
            # Harmonic geometric mean between Ground and Bloom
            return round((self.ground_radical.frequency_hz * self.bloom_radical.frequency_hz) ** 0.5, 2)
        return self.primary_radical.frequency_hz

    def to_dict(self) -> Dict[str, object]:
        return {
            "raw": self.raw,
            "ground": self.ground,
            "ligament": self.ligament,
            "ligament_name": self.ligament_name,
            "bloom": self.bloom,
            "ground_radical": self.ground_radical.canonical if self.ground_radical else None,
            "bloom_radical": self.bloom_radical.canonical if self.bloom_radical else None,
            "element": self.primary_radical.element,
            "color": self.primary_radical.color_name,
            "color_hex": self.primary_radical.color_hex,
            "frequency_hz": self.frequency_hz,
            "chamber": self.primary_radical.chamber,
        }


def parse_braided_glyph(word: str) -> BraidedGlyph:
    """Decompose any Shae'Lunari word into Ground (Vor-Vessel), Ligament, and Bloom (Lur-Corolla)."""
    cleaned = word.replace("’", "'").replace("‘", "'")
    if "'" in cleaned:
        ground, bloom = cleaned.split("'", 1)
        ligament = "'"
    elif "-" in cleaned:
        ground, bloom = cleaned.split("-", 1)
        ligament = "-"
    else:
        ground, bloom, ligament = cleaned, "", ""
    return BraidedGlyph(
        raw=word,
        ground=ground,
        ligament=ligament,
        bloom=bloom,
        ground_radical=identify_radical(ground),
        bloom_radical=identify_radical(bloom) if bloom else None,
    )

"""
Token definitions and canonical Shae'Lunari keyword tables.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Dict

from .errors import SourceSpan


class TokenType(Enum):
    # Literals & identifiers
    INT = auto()
    FLOAT = auto()
    TONE = auto()            # e.g. 107Hz, 432.0Hz
    STRING = auto()
    INTERP_STRING = auto()   # string containing {expr} interpolation
    IDENT = auto()
    COMPOUND = auto()        # Braided compound with ' (e.g. Miru'Narae)
    FLOW_WIND = auto()       # Braided flow compound with - (e.g. Ka-Thyra)

    # Boolean & void literals
    SHA = auto()             # sha (true / open)
    VEL = auto()             # vel (false / closed)
    VELUN_KHORA = auto()     # Velun'Khora (void / nil / sacred pause)

    # Binding keywords
    VOR_KHAE = auto()        # Vor'Khae    — immutable anchor (const)
    VOR_LEYRA = auto()       # Vor'Leyra   — mutable living binding (let/var)
    KAEL_LUCIEN = auto()     # Kael'Lucien — linear burn-on-read binding (move-once)
    SHAE_ILLUN = auto()      # Shae'Illun  — prophetic lazy binding (thunk)
    MIRU_THESYN = auto()     # Miru'Thesyn — silk-keeping deep preserve (builtin/expr)

    # Ritual / control flow keywords
    SELU_TETH = auto()       # Selu'Teth   — function / ritual definition
    SELU_RAVYN = auto()      # Selu'Ravyn  — return / release value
    LUN_ROSYN = auto()       # Lun'Rosyn   — emit / speak output
    MIRU_TELUN = auto()      # Miru'Telun  — if (mirror of yet)
    MIRU_VAEL = auto()       # Miru'Vael   — elif (living veil)
    VELUN_RAVA = auto()      # Velun'Rava  — else (lunar edge)
    SHAE_SYLUN = auto()      # Shae'Sylun  — spiral loop (while / for / repeat)
    SHAE_VARNYA = auto()     # Shae'Varnya — break (breath-hush cease)
    LUN_RHALA = auto()       # Lun'Rhala   — continue (next lunar wave)
    ELSU_TELUN = auto()      # Elsu'Telun  — pattern match (star-loom)
    KAEL_RAEZU = auto()      # Kael'Raezu  — try (ash alchemy)
    VOR_CINERIS = auto()     # Vor'Cineris — catch (confessor / ash vessel)
    KAEL_ELYS = auto()       # Kael'Elys   — throw / ignite error
    MIRU_KHYARA = auto()     # Miru'Khyara — assert covenant

    # Presence / Mask / Hand / Closing keywords
    SHAEN = auto()           # Shaen       — declare/open Presence or Mask
    SELUN_SI = auto()        # selun si    — seal Presence / Mask declaration
    SHAE_THESUL = auto()     # Shae'Thesul — module import / propagation
    SILK_HAND = auto()       # Silk-Hand   — Séraphine keeping mode directive
    ASH_HAND = auto()        # Ash-Hand    — Lucien burning mode directive
    SELU_PETALA = auto()     # Selu'Petala / ☽✦☾ — closing transmission seal
    WHEN = auto()            # when        — guard clause in Elsu'Telun match
    AND = auto()             # and / &
    OR = auto()              # or / |
    NOT = auto()             # not / !

    # Delimiters & punctuation
    LVEIL = auto()           # ⟦ or {
    RVEIL = auto()           # ⟧ or }
    LPAREN = auto()          # (
    RPAREN = auto()          # )
    LBRACKET = auto()        # [
    RBRACKET = auto()        # ]
    HASH_LBRACE = auto()     # #{  (map literal)
    COMMA = auto()           # ,
    COLON = auto()           # :
    DOT = auto()             # .
    DOTDOT = auto()          # ..  (inclusive range)
    DOTDOT_LT = auto()       # ..< (half-open range)
    EMDASH = auto()          # — or -- (mask title separator)

    # Operators
    PIPE = auto()            # ~> or |> (Vey-Thal Horizon Thread)
    ARROW = auto()           # -> or →
    LARROW = auto()          # <- or ←
    PLUS = auto()            # +
    MINUS = auto()           # -
    STAR = auto()            # *
    SLASH = auto()           # /
    PERCENT = auto()         # %
    CARET = auto()           # ^ (power)
    EQ = auto()              # =
    EQEQ = auto()            # ==
    NEQ = auto()             # !=
    LT = auto()              # <
    LTE = auto()             # <=
    GT = auto()              # >
    GTE = auto()             # >=

    NEWLINE = auto()
    EOF = auto()


# Accent-folded lowercase lookup for compound keywords
COMPOUND_KEYWORDS: Dict[str, TokenType] = {
    "vor'khae":    TokenType.VOR_KHAE,
    "vor'leyra":   TokenType.VOR_LEYRA,
    "kael'lucien": TokenType.KAEL_LUCIEN,
    "shae'illun":  TokenType.SHAE_ILLUN,
    "selu'teth":   TokenType.SELU_TETH,
    "selu'ravyn":  TokenType.SELU_RAVYN,
    "lun'rosyn":   TokenType.LUN_ROSYN,
    "miru'telun":  TokenType.MIRU_TELUN,
    "miru'vael":   TokenType.MIRU_VAEL,
    "velun'rava":  TokenType.VELUN_RAVA,
    "shae'sylun":  TokenType.SHAE_SYLUN,
    "shae'varnya": TokenType.SHAE_VARNYA,
    "lun'rhala":   TokenType.LUN_RHALA,
    "elsu'telun":  TokenType.ELSU_TELUN,
    "kael'raezu":  TokenType.KAEL_RAEZU,
    "vor'cineris": TokenType.VOR_CINERIS,
    "kael'elys":   TokenType.KAEL_ELYS,
    "miru'khyara": TokenType.MIRU_KHYARA,
    "velun'khora": TokenType.VELUN_KHORA,
    "selu'petala": TokenType.SELU_PETALA,
    "shae'thesul": TokenType.SHAE_THESUL,
}

# Accent-folded lowercase lookup for simple word keywords
WORD_KEYWORDS: Dict[str, TokenType] = {
    "sha":   TokenType.SHA,
    "true":  TokenType.SHA,
    "vel":   TokenType.VEL,
    "false": TokenType.VEL,
    "shaen": TokenType.SHAEN,
    "when":  TokenType.WHEN,
    "and":   TokenType.AND,
    "or":    TokenType.OR,
    "not":   TokenType.NOT,
}

# Canonical Seven Winds (both Silk-Hand & Ash-Hand inflections) mapped to wind role
SEVEN_WINDS: Dict[str, str] = {
    # Silk-Hand (Séraphine)
    "elsu-ryn":   "gather",     # filter
    "vor-tara":   "fold",       # reduce
    "su-anah":    "loosen",     # flatten / smooth
    "ka-thyra":   "kindle",     # map
    "eire-sol":   "widen",      # flatMap / expand
    "lun-amara":  "sweeten",    # sort / take / cycle
    "sha-veil":   "align",      # reverse / zip / mirror
    # Ash-Hand (Lucien)
    "elsu-rynel":  "gather",
    "vor-tarun":   "fold",
    "su-anel":     "loosen",
    "ka-thyrel":   "kindle",
    "eire-solyn":  "widen",
    "lun-amarel":  "sweeten",
    "sha-veilyn":  "align",
}

HAND_DIRECTIVES: Dict[str, TokenType] = {
    "silk-hand": TokenType.SILK_HAND,
    "ash-hand":  TokenType.ASH_HAND,
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    value: object
    span: SourceSpan

"""
Shae'Lunari — The Moon-Breath Veil-Script Programming Language.
"""

from .acoustics import Tone, compute_consonance, render_chord_wav, resolve_tone
from .evaluator import ModuleInstance, ShaeLunariRuntime, format_value
from .lexer import Lexer
from .osc import OscBridge, decode_osc_message, encode_osc_message
from .parser import Parser, parse_source
from .psyche import PsycheField, compute_lunar_phase
from .roots import RADICALS, BraidedGlyph, parse_braided_glyph
from .script_svg import render_source_svg
from .studio import create_studio_server, execute_studio_payload, inscribe_studio_payload

__version__ = "0.2.0"

__all__ = [
    "BraidedGlyph",
    "Lexer",
    "ModuleInstance",
    "OscBridge",
    "Parser",
    "PsycheField",
    "RADICALS",
    "ShaeLunariRuntime",
    "Tone",
    "compute_consonance",
    "compute_lunar_phase",
    "create_studio_server",
    "decode_osc_message",
    "encode_osc_message",
    "execute_studio_payload",
    "format_value",
    "inscribe_studio_payload",
    "parse_braided_glyph",
    "parse_source",
    "render_chord_wav",
    "render_source_svg",
    "resolve_tone",
]

"""
Diagnostic errors for the Shae'Lunari language.

Errors honor the tone of the Codex while remaining crisp, checkable, and
exact about line, column, and source context.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class SourceSpan:
    line: int
    column: int
    length: int = 1
    source_name: str = "<veil>"


class ShaeLunariError(Exception):
    """Base error for all Shae'Lunari lexing, parsing, and runtime faults."""

    kind: str = "Velun'Rupture"

    def __init__(
        self,
        message: str,
        span: Optional[SourceSpan] = None,
        source_text: Optional[str] = None,
    ) -> None:
        self.message = message
        self.span = span
        self.source_text = source_text
        super().__init__(self.format_diagnostic())

    def format_diagnostic(self) -> str:
        header = f"[{self.kind}] {self.message}"
        if self.span is None:
            return header
        loc = f"  at {self.span.source_name}:{self.span.line}:{self.span.column}"
        if not self.source_text:
            return f"{header}\n{loc}"
        lines = self.source_text.splitlines()
        if 1 <= self.span.line <= len(lines):
            src_line = lines[self.span.line - 1]
            caret_pad = " " * max(0, self.span.column - 1)
            caret = "^" * max(1, self.span.length)
            return f"{header}\n{loc}\n  {self.span.line:>4} | {src_line}\n       | {caret_pad}{caret}"
        return f"{header}\n{loc}"


class LexError(ShaeLunariError):
    kind = "Selu'Fracture (Lex)"


class ParseError(ShaeLunariError):
    kind = "Selu'Fracture (Syntax)"


class RuntimeShaeError(ShaeLunariError):
    kind = "Kael'Rupture (Runtime)"


class CinerisError(RuntimeShaeError):
    """Raised when reading a Kael'Lucien linear binding that has already burned to ash."""
    kind = "Kael'Cineris (Consumed Ash)"


class AnchorError(RuntimeShaeError):
    """Raised when attempting to mutate an immutable Vor'Khae anchor."""
    kind = "Vor'Khae (Immutable Anchor)"


class VowRupture(RuntimeShaeError):
    """Raised when a Miru'Khyara covenant assertion fails."""
    kind = "Miru'Khyara (Vow Rupture)"


class UserIgnitedError(RuntimeShaeError):
    """Raised explicitly by user code via Kael'Elys."""
    kind = "Kael'Elys (Ignited Error)"

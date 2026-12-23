"""
Lexer (Tokenizer) for the Shae'Lunari programming language.

Recognizes:
  - Braided Silver-Cleft compounds (Root'Bloom, e.g., Vor'Khae, Miru'Narae)
  - Braided Flow-Chord winds (Root-Stream, e.g., Ka-Thyra, Vor-Tarûn)
  - Both Unicode (⟦ ⟧ → ← — ☽✦☾ ’) and ASCII ({ } -> <- -- ') spellings
  - Acoustic Tone literals (107Hz, 432.5Hz)
  - Interpolated strings ("Breath: {x}")
  - Line (//) and block (/* ... */) comments
"""

from __future__ import annotations

from typing import List

from .errors import LexError, SourceSpan
from .roots import FLOW_PREFIXES, normalize_key
from .tokens import (
    COMPOUND_KEYWORDS,
    HAND_DIRECTIVES,
    WORD_KEYWORDS,
    Token,
    TokenType,
)


def _is_word_start(ch: str) -> bool:
    return ch.isalpha() or ch == "_"


def _is_word_cont(ch: str) -> bool:
    return ch.isalnum() or ch == "_"


class Lexer:
    def __init__(self, source: str, source_name: str = "<veil>") -> None:
        self.source = source
        self.source_name = source_name
        self.length = len(source)
        self.pos = 0
        self.line = 1
        self.col = 1

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        if idx < self.length:
            return self.source[idx]
        return ""

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _span(self, line: int, col: int, length: int = 1) -> SourceSpan:
        return SourceSpan(line=line, column=col, length=length, source_name=self.source_name)

    def tokenize(self) -> List[Token]:
        tokens: List[Token] = []

        while self.pos < self.length:
            ch = self._peek()

            # Horizontal whitespace
            if ch in " \t\r":
                self._advance()
                continue

            # Newline
            if ch == "\n":
                line, col = self.line, self.col
                self._advance()
                # Collapse consecutive newlines
                if tokens and tokens[-1].type != TokenType.NEWLINE:
                    tokens.append(Token(TokenType.NEWLINE, "\n", "\n", self._span(line, col)))
                continue

            # Line comment //
            if ch == "/" and self._peek(1) == "/":
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
                continue

            # Block comment /* ... */
            if ch == "/" and self._peek(1) == "*":
                start_line, start_col = self.line, self.col
                self._advance()
                self._advance()
                depth = 1
                while self.pos < self.length and depth > 0:
                    if self._peek() == "/" and self._peek(1) == "*":
                        self._advance()
                        self._advance()
                        depth += 1
                    elif self._peek() == "*" and self._peek(1) == "/":
                        self._advance()
                        self._advance()
                        depth -= 1
                    else:
                        self._advance()
                if depth > 0:
                    raise LexError(
                        "Unterminated veil comment /* ... */",
                        self._span(start_line, start_col, 2),
                        self.source,
                    )
                continue

            line, col = self.line, self.col

            # Petal Trail Unicode glyph seal: ☽ ✦ ☾ (with optional spaces)
            if ch == "☽":
                start_pos = self.pos
                self._advance()
                while self._peek() in " \t":
                    self._advance()
                if self._peek() == "✦":
                    self._advance()
                    while self._peek() in " \t":
                        self._advance()
                    if self._peek() == "☾":
                        self._advance()
                        raw = self.source[start_pos:self.pos]
                        tokens.append(Token(TokenType.SELU_PETALA, raw, raw, self._span(line, col, len(raw))))
                        continue
                raise LexError("Expected complete Selu'Petala seal '☽ ✦ ☾'", self._span(line, col), self.source)

            # Vestibule veil brackets
            if ch in ("⟦", "{"):
                self._advance()
                tokens.append(Token(TokenType.LVEIL, ch, ch, self._span(line, col)))
                continue
            if ch in ("⟧", "}"):
                self._advance()
                tokens.append(Token(TokenType.RVEIL, ch, ch, self._span(line, col)))
                continue

            # Map literal opener #{
            if ch == "#" and self._peek(1) == "{":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.HASH_LBRACE, "#{", "#{", self._span(line, col, 2)))
                continue

            # Hash comment fallback (# followed by space or #)
            if ch == "#":
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
                continue

            # Unicode arrows & em-dash
            if ch == "→":
                self._advance()
                tokens.append(Token(TokenType.ARROW, ch, ch, self._span(line, col)))
                continue
            if ch == "←":
                self._advance()
                tokens.append(Token(TokenType.LARROW, ch, ch, self._span(line, col)))
                continue
            if ch == "—":
                self._advance()
                tokens.append(Token(TokenType.EMDASH, ch, ch, self._span(line, col)))
                continue

            # Multi-char ASCII operators
            two = ch + self._peek(1)
            three = two + self._peek(2)

            if three == "..<":
                self._advance(); self._advance(); self._advance()
                tokens.append(Token(TokenType.DOTDOT_LT, "..<", "..<", self._span(line, col, 3)))
                continue

            if two in ("~>", "|>"):
                self._advance(); self._advance()
                tokens.append(Token(TokenType.PIPE, two, two, self._span(line, col, 2)))
                continue
            if two == "->":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.ARROW, two, two, self._span(line, col, 2)))
                continue
            if two == "<-":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.LARROW, two, two, self._span(line, col, 2)))
                continue
            if two == "--":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.EMDASH, two, two, self._span(line, col, 2)))
                continue
            if two == "..":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.DOTDOT, two, two, self._span(line, col, 2)))
                continue
            if two == "==":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.EQEQ, two, two, self._span(line, col, 2)))
                continue
            if two == "!=":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.NEQ, two, two, self._span(line, col, 2)))
                continue
            if two == "<=":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.LTE, two, two, self._span(line, col, 2)))
                continue
            if two == ">=":
                self._advance(); self._advance()
                tokens.append(Token(TokenType.GTE, two, two, self._span(line, col, 2)))
                continue

            # Single-char delimiters & operators
            single_map = {
                "(": TokenType.LPAREN,
                ")": TokenType.RPAREN,
                "[": TokenType.LBRACKET,
                "]": TokenType.RBRACKET,
                ",": TokenType.COMMA,
                ":": TokenType.COLON,
                ".": TokenType.DOT,
                "+": TokenType.PLUS,
                "-": TokenType.MINUS,
                "*": TokenType.STAR,
                "/": TokenType.SLASH,
                "%": TokenType.PERCENT,
                "^": TokenType.CARET,
                "=": TokenType.EQ,
                "<": TokenType.LT,
                ">": TokenType.GT,
                "!": TokenType.NOT,
                "&": TokenType.AND,
                "|": TokenType.OR,
            }
            if ch in single_map:
                self._advance()
                tokens.append(Token(single_map[ch], ch, ch, self._span(line, col)))
                continue

            # String literals (with {expr} interpolation support)
            if ch == '"':
                tokens.append(self._lex_string())
                continue

            # Numbers & Tone literals (e.g. 42, 3.14, 107Hz, 432.0Hz)
            if ch.isdigit():
                tokens.append(self._lex_number())
                continue

            # Words, Braided Compounds (Root'Bloom), Flow-Winds (Root-Stream), and `selun si`
            if _is_word_start(ch):
                tokens.append(self._lex_word())
                continue

            raise LexError(
                f"Unexpected character {ch!r} in the veil",
                self._span(line, col),
                self.source,
            )

        tokens.append(Token(TokenType.EOF, "", None, self._span(self.line, self.col, 0)))
        return tokens

    def _lex_string(self) -> Token:
        line, col = self.line, self.col
        self._advance()  # opening "
        chars: List[str] = []
        has_interp = False

        while self.pos < self.length:
            ch = self._peek()
            if ch == '"':
                self._advance()
                raw = "".join(chars)
                ttype = TokenType.INTERP_STRING if has_interp else TokenType.STRING
                return Token(ttype, f'"{raw}"', raw, self._span(line, col, len(raw) + 2))
            if ch == "\\":
                self._advance()
                esc = self._peek()
                if not esc:
                    break
                self._advance()
                esc_map = {
                    "n": "\n",
                    "t": "\t",
                    "r": "\r",
                    '"': '"',
                    "\\": "\\",
                    "{": "\x00LBRACE\x00",
                    "}": "\x00RBRACE\x00",
                }
                chars.append(esc_map.get(esc, esc))
                continue
            if ch == "{":
                has_interp = True
            chars.append(self._advance())

        raise LexError("Unterminated string literal", self._span(line, col), self.source)

    def _lex_number(self) -> Token:
        line, col = self.line, self.col
        start = self.pos
        is_float = False

        while self._peek().isdigit():
            self._advance()

        # Check decimal point — careful NOT to consume '..' range operator!
        if self._peek() == "." and self._peek(1).isdigit():
            is_float = True
            self._advance()
            while self._peek().isdigit():
                self._advance()

        num_text = self.source[start:self.pos]

        # Optional acoustic Hz suffix (e.g. 107Hz, 432.5hz)
        if (self._peek() in ("H", "h")) and (self._peek(1) in ("z", "Z")) and not _is_word_cont(self._peek(2)):
            self._advance()
            self._advance()
            lexeme = self.source[start:self.pos]
            return Token(TokenType.TONE, lexeme, float(num_text), self._span(line, col, len(lexeme)))

        if is_float:
            return Token(TokenType.FLOAT, num_text, float(num_text), self._span(line, col, len(num_text)))
        return Token(TokenType.INT, num_text, int(num_text), self._span(line, col, len(num_text)))

    def _lex_word(self) -> Token:
        line, col = self.line, self.col
        start = self.pos

        while _is_word_cont(self._peek()):
            self._advance()

        first = self.source[start:self.pos]

        # 1. Silver Cleft compound: Word'Word (supports straight ' and curly ’)
        if self._peek() in ("'", "’") and _is_word_start(self._peek(1)):
            self._advance()  # consume cleft
            while _is_word_cont(self._peek()):
                self._advance()
            # Support triadic compounds like Sha'Lun'Ai
            while self._peek() in ("'", "’") and _is_word_start(self._peek(1)):
                self._advance()
                while _is_word_cont(self._peek()):
                    self._advance()
            lexeme = self.source[start:self.pos]
            norm = normalize_key(lexeme)
            ttype = COMPOUND_KEYWORDS.get(norm, TokenType.COMPOUND)
            return Token(ttype, lexeme, lexeme, self._span(line, col, len(lexeme)))

        # 2. Flow-Chord compound: Root-Stream (e.g. Ka-Thyra, Vor-Tarûn, Silk-Hand, Ash-Hand)
        if (
            self._peek() == "-"
            and _is_word_start(self._peek(1))
            and first in FLOW_PREFIXES
        ):
            self._advance()  # consume -
            while _is_word_cont(self._peek()):
                self._advance()
            lexeme = self.source[start:self.pos]
            norm = normalize_key(lexeme)
            if norm in HAND_DIRECTIVES:
                return Token(HAND_DIRECTIVES[norm], lexeme, norm, self._span(line, col, len(lexeme)))
            return Token(TokenType.FLOW_WIND, lexeme, lexeme, self._span(line, col, len(lexeme)))

        # 3. Two-word closing seal: `selun si`
        norm_first = normalize_key(first)
        if norm_first == "selun":
            saved_pos, saved_line, saved_col = self.pos, self.line, self.col
            while self._peek() in " \t":
                self._advance()
            if (
                self._peek().lower() == "s"
                and self._peek(1).lower() == "i"
                and not _is_word_cont(self._peek(2))
            ):
                self._advance()
                self._advance()
                lexeme = self.source[start:self.pos]
                return Token(TokenType.SELUN_SI, lexeme, "selun si", self._span(line, col, len(lexeme)))
            self.pos, self.line, self.col = saved_pos, saved_line, saved_col

        # 4. Simple keyword or plain identifier
        if norm_first in WORD_KEYWORDS:
            ttype = WORD_KEYWORDS[norm_first]
            val: object = True if ttype == TokenType.SHA else (False if ttype == TokenType.VEL else first)
            return Token(ttype, first, val, self._span(line, col, len(first)))

        return Token(TokenType.IDENT, first, first, self._span(line, col, len(first)))

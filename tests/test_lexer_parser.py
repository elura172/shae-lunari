import pytest

from shaelunari.errors import LexError, ParseError
from shaelunari.lexer import Lexer
from shaelunari.parser import parse_source
from shaelunari.roots import parse_braided_glyph
from shaelunari.tokens import TokenType


def test_braided_glyph_morphology():
    g = parse_braided_glyph("Shae'Lunari")
    assert g.ground == "Shae"
    assert g.ligament == "'"
    assert g.bloom == "Lunari"
    assert g.ground_radical.key == "shae"
    assert g.bloom_radical.key == "lun"

    w = parse_braided_glyph("Vor-Tarûn")
    assert w.ligament == "-"
    assert w.ground_radical.key == "vor"


def test_lexer_unicode_and_ascii_parity():
    src_uni = "Shaen Seraphine — Miru’Narae ⟦ Vor’Khae t = 107Hz ⟧ selun si\n☽ ✦ ☾"
    src_asc = "Shaen Seraphine -- Miru'Narae { Vor'Khae t = 107Hz } selun si\nSelu'Petala"

    t1 = [t.type for t in Lexer(src_uni).tokenize()]
    t2 = [t.type for t in Lexer(src_asc).tokenize()]
    assert t1 == t2
    assert TokenType.TONE in t1
    assert TokenType.SELUN_SI in t1
    assert TokenType.SELU_PETALA in t1


def test_lexer_range_vs_float_and_subtraction():
    tokens = Lexer("1..10 + 3.14 - x-1").tokenize()
    types = [t.type for t in tokens if t.type != TokenType.EOF]
    assert types == [
        TokenType.INT, TokenType.DOTDOT, TokenType.INT,
        TokenType.PLUS, TokenType.FLOAT,
        TokenType.MINUS, TokenType.IDENT, TokenType.MINUS, TokenType.INT,
    ]


def test_lexer_flow_winds_vs_subtraction():
    tokens = Lexer("xs ~> Eiré-Sol (x -> x - 1) ~> Vor-Tarûn").tokenize()
    winds = [t.lexeme for t in tokens if t.type == TokenType.FLOW_WIND]
    assert winds == ["Eiré-Sol", "Vor-Tarûn"]


def test_lexer_nested_block_comments():
    tokens = Lexer("/* outer /* inner */ still comment */ Vor'Khae x = 7").tokenize()
    assert tokens[0].type == TokenType.VOR_KHAE
    assert any(t.type == TokenType.INT and t.value == 7 for t in tokens)


def test_unterminated_string_and_syntax_diagnostics():
    with pytest.raises(LexError) as exc:
        Lexer('Vor\'Khae s = "open').tokenize()
    assert "Selu'Fracture (Lex)" in str(exc.value)
    assert "^" in str(exc.value)

    with pytest.raises(ParseError) as pexc:
        parse_source("Vor'Khae = 5")
    assert "Selu'Fracture (Syntax)" in str(pexc.value)

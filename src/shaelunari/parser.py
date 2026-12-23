"""
Recursive-descent parser for the Shae'Lunari programming language.

Supports:
  - Braided statement keywords (Vor'Khae, Vor'Leyra, Kael'Lucien, Shae'Illun,
    Selu'Teth, Shaen ... selun si, Miru'Telun, Shae'Sylun, Elsu'Telun,
    Kael'Raezu / Vor'Cineris, Miru'Khyara, Lun'Rosyn, Selu'Ravyn, Velun'Khora)
  - Horizon-Thread pipelines (~> / |>) with Seven Winds operators
  - Expression-oriented blocks, conditionals, pattern matching, and lambdas
  - Embedded interpolation expressions inside strings
"""

from __future__ import annotations

from typing import List, Optional, Tuple, Union

from .ast_nodes import (
    AssignStmt,
    BinaryExpr,
    BindingStmt,
    BlockExpr,
    BreakStmt,
    CallExpr,
    ContinueStmt,
    CovenantStmt,
    EmitStmt,
    Expr,
    ExprStmt,
    HandDirective,
    IdentExpr,
    IfExpr,
    IgniteStmt,
    ImportStmt,
    IndexExpr,
    InterpStringExpr,
    LambdaExpr,
    ListExpr,
    LiteralExpr,
    LoopStmt,
    MapExpr,
    MatchArm,
    MatchExpr,
    MatchPattern,
    MemberExpr,
    Param,
    PauseStmt,
    PetalSealStmt,
    PipeExpr,
    PresenceDef,
    Program,
    RangeExpr,
    ReturnStmt,
    RitualDef,
    Stmt,
    TryStmt,
    UnaryExpr,
    WindCallExpr,
)
from .errors import ParseError, SourceSpan
from .lexer import Lexer
from .tokens import Token, TokenType


def parse_source(source: str, source_name: str = "<veil>") -> Program:
    tokens = Lexer(source, source_name=source_name).tokenize()
    return Parser(tokens, source=source, source_name=source_name).parse()


class Parser:
    def __init__(self, tokens: List[Token], source: str = "", source_name: str = "<veil>") -> None:
        self.tokens = tokens
        self.source = source
        self.source_name = source_name
        self.pos = 0

    # ------------------------------------------------------------------
    # Token navigation helpers
    # ------------------------------------------------------------------

    def _peek(self, offset: int = 0) -> Token:
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _at(self, *types: TokenType) -> bool:
        return self._peek().type in types

    def _advance(self) -> Token:
        tok = self._peek()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def _expect(self, ttype: TokenType, msg: str) -> Token:
        if self._at(ttype):
            return self._advance()
        tok = self._peek()
        raise ParseError(f"{msg} (found {tok.lexeme!r})", tok.span, self.source)

    def _skip_newlines(self) -> None:
        while self._at(TokenType.NEWLINE):
            self._advance()

    def _consume_stmt_sep(self) -> None:
        if self._at(TokenType.NEWLINE):
            self._skip_newlines()

    def _expect_name(self, context: str) -> Token:
        if self._at(TokenType.IDENT, TokenType.COMPOUND, TokenType.FLOW_WIND):
            return self._advance()
        tok = self._peek()
        raise ParseError(f"Expected name for {context} (found {tok.lexeme!r})", tok.span, self.source)

    # ------------------------------------------------------------------
    # Top-level program & blocks
    # ------------------------------------------------------------------

    def parse(self) -> Program:
        self._skip_newlines()
        start_span = self._peek().span
        stmts: List[Stmt] = []
        while not self._at(TokenType.EOF):
            stmts.append(self._parse_statement())
            self._skip_newlines()
        return Program(span=start_span, statements=stmts)

    def _parse_block(self) -> BlockExpr:
        open_tok = self._expect(TokenType.LVEIL, "Expected opening veil '⟦' or '{'")
        self._skip_newlines()
        stmts: List[Stmt] = []
        while not self._at(TokenType.RVEIL, TokenType.EOF):
            stmts.append(self._parse_statement())
            self._skip_newlines()
        self._expect(TokenType.RVEIL, "Expected closing veil '⟧' or '}'")
        return BlockExpr(span=open_tok.span, statements=stmts)

    # ------------------------------------------------------------------
    # Statements
    # ------------------------------------------------------------------

    def _parse_statement(self) -> Stmt:
        self._skip_newlines()
        tok = self._peek()

        if tok.type == TokenType.SILK_HAND:
            self._advance()
            return HandDirective(span=tok.span, hand="silk")

        if tok.type == TokenType.ASH_HAND:
            self._advance()
            return HandDirective(span=tok.span, hand="ash")

        if tok.type == TokenType.SHAE_THESUL:
            return self._parse_import()

        if tok.type in (
            TokenType.VOR_KHAE,
            TokenType.VOR_LEYRA,
            TokenType.KAEL_LUCIEN,
            TokenType.SHAE_ILLUN,
        ):
            return self._parse_binding()

        if tok.type == TokenType.SELU_TETH:
            return self._parse_ritual_def()

        if tok.type == TokenType.SHAEN:
            return self._parse_presence_def()

        if tok.type == TokenType.SELU_RAVYN:
            return self._parse_return()

        if tok.type == TokenType.LUN_ROSYN:
            return self._parse_emit()

        if tok.type == TokenType.SHAE_SYLUN:
            return self._parse_loop()

        if tok.type == TokenType.SHAE_VARNYA:
            self._advance()
            return BreakStmt(span=tok.span)

        if tok.type == TokenType.LUN_RHALA:
            self._advance()
            return ContinueStmt(span=tok.span)

        if tok.type == TokenType.MIRU_KHYARA:
            return self._parse_covenant()

        if tok.type == TokenType.KAEL_ELYS:
            self._advance()
            msg = self._parse_expression()
            return IgniteStmt(span=tok.span, message=msg)

        if tok.type == TokenType.KAEL_RAEZU:
            return self._parse_try()

        if tok.type == TokenType.SELU_PETALA:
            self._advance()
            closing_expr: Optional[Expr] = None
            if not self._at(TokenType.NEWLINE, TokenType.EOF, TokenType.RVEIL):
                closing_expr = self._parse_expression()
            return PetalSealStmt(span=tok.span, closing_expr=closing_expr)

        # Standalone Velun'Khora as a sacred pause statement
        if tok.type == TokenType.VELUN_KHORA and self._peek(1).type in (
            TokenType.NEWLINE,
            TokenType.EOF,
            TokenType.RVEIL,
            TokenType.LPAREN,
        ):
            # If followed by (duration), treat as PauseStmt(duration); if standalone line, PauseStmt()
            self._advance()
            if self._at(TokenType.LPAREN):
                self._advance()
                dur: Optional[Expr] = None
                if not self._at(TokenType.RPAREN):
                    dur = self._parse_expression()
                self._expect(TokenType.RPAREN, "Expected ')' after Velun'Khora pause duration")
                return PauseStmt(span=tok.span, duration=dur)
            return PauseStmt(span=tok.span, duration=None)

        # Expression statement or reassignment
        expr = self._parse_expression()
        if self._at(TokenType.EQ):
            eq_tok = self._advance()
            if not isinstance(expr, (IdentExpr, MemberExpr, IndexExpr)):
                raise ParseError(
                    "Invalid reassignment target — expected variable, field, or index",
                    eq_tok.span,
                    self.source,
                )
            value = self._parse_expression()
            return AssignStmt(span=eq_tok.span, target=expr, value=value)

        return ExprStmt(span=expr.span, expr=expr)

    def _parse_import(self) -> ImportStmt:
        kw = self._advance()
        path_tok = self._expect(TokenType.STRING, "Expected module path string after Shae'Thesul")
        alias: Optional[str] = None
        selective: Optional[List[str]] = None

        if self._at(TokenType.ARROW):
            self._advance()
            alias_tok = self._expect_name("Shae'Thesul module alias")
            alias = alias_tok.lexeme
        elif self._at(TokenType.LBRACKET):
            self._advance()
            selective = []
            self._skip_newlines()
            if not self._at(TokenType.RBRACKET):
                while True:
                    self._skip_newlines()
                    name_tok = self._expect_name("selective Shae'Thesul import symbol")
                    selective.append(name_tok.lexeme)
                    self._skip_newlines()
                    if self._at(TokenType.COMMA):
                        self._advance()
                        continue
                    break
            self._expect(TokenType.RBRACKET, "Expected ']' after selective Shae'Thesul import list")

        return ImportStmt(span=kw.span, path=str(path_tok.value), alias=alias, selective=selective)

    def _parse_binding(self) -> BindingStmt:
        kw = self._advance()
        kind_map = {
            TokenType.VOR_KHAE: "anchor",
            TokenType.VOR_LEYRA: "living",
            TokenType.KAEL_LUCIEN: "ash",
            TokenType.SHAE_ILLUN: "prophecy",
        }
        name_tok = self._expect_name("binding")
        self._expect(TokenType.EQ, f"Expected '=' after {kw.lexeme} {name_tok.lexeme}")
        value = self._parse_expression()
        return BindingStmt(span=kw.span, kind=kind_map[kw.type], name=name_tok.lexeme, value=value)

    def _parse_param_list(self) -> List[Param]:
        self._expect(TokenType.LPAREN, "Expected '(' for parameter list")
        params: List[Param] = []
        self._skip_newlines()
        if not self._at(TokenType.RPAREN):
            while True:
                self._skip_newlines()
                p_tok = self._expect_name("parameter")
                default: Optional[Expr] = None
                if self._at(TokenType.EQ):
                    self._advance()
                    default = self._parse_expression()
                params.append(Param(name=p_tok.lexeme, default=default))
                self._skip_newlines()
                if self._at(TokenType.COMMA):
                    self._advance()
                    continue
                break
        self._expect(TokenType.RPAREN, "Expected ')' after parameter list")
        return params

    def _parse_ritual_def(self) -> RitualDef:
        kw = self._advance()
        name_tok = self._expect_name("Selu'Teth ritual")
        params = self._parse_param_list()
        self._skip_newlines()
        body = self._parse_block()
        return RitualDef(span=kw.span, name=name_tok.lexeme, params=params, body=body)

    def _parse_presence_def(self) -> PresenceDef:
        kw = self._advance()
        name_tok = self._expect_name("Shaen presence")
        params: Optional[List[Param]] = None
        if self._at(TokenType.LPAREN):
            params = self._parse_param_list()
        archetype: Optional[str] = None
        if self._at(TokenType.EMDASH):
            self._advance()
            tok = self._peek()
            if tok.type in (TokenType.IDENT, TokenType.COMPOUND, TokenType.FLOW_WIND) or "'" in tok.lexeme or "’" in tok.lexeme:
                arch_tok = self._advance()
                archetype = arch_tok.lexeme
            else:
                raise ParseError(f"Expected name for presence archetype mask (found {tok.lexeme!r})", tok.span, self.source)
        self._skip_newlines()
        body = self._parse_block()
        # Optional ceremonial `selun si` closing seal (canonical formula!)
        if self._at(TokenType.SELUN_SI):
            self._advance()
        return PresenceDef(
            span=kw.span,
            name=name_tok.lexeme,
            params=params,
            archetype=archetype,
            body=body,
        )

    def _parse_return(self) -> ReturnStmt:
        kw = self._advance()
        if self._at(TokenType.NEWLINE, TokenType.EOF, TokenType.RVEIL):
            return ReturnStmt(span=kw.span, value=None)
        return ReturnStmt(span=kw.span, value=self._parse_expression())

    def _parse_emit(self) -> EmitStmt:
        kw = self._advance()
        values: List[Expr] = []
        if not self._at(TokenType.NEWLINE, TokenType.EOF, TokenType.RVEIL):
            values.append(self._parse_expression())
            while self._at(TokenType.COMMA):
                self._advance()
                values.append(self._parse_expression())
        return EmitStmt(span=kw.span, values=values)

    def _parse_loop(self) -> LoopStmt:
        kw = self._advance()
        # For-in form: Shae'Sylun item <- iterable ⟦ ... ⟧
        if self._at(TokenType.IDENT, TokenType.COMPOUND) and self._peek(1).type == TokenType.LARROW:
            var_tok = self._advance()
            self._advance()  # consume <-
            iterable = self._parse_expression()
            self._skip_newlines()
            body = self._parse_block()
            return LoopStmt(span=kw.span, mode="for", var_name=var_tok.lexeme, target=iterable, body=body)

        # While / repeat-N form: Shae'Sylun cond_or_n ⟦ ... ⟧
        target = self._parse_expression()
        self._skip_newlines()
        body = self._parse_block()
        return LoopStmt(span=kw.span, mode="spiral", var_name=None, target=target, body=body)

    def _parse_covenant(self) -> CovenantStmt:
        kw = self._advance()
        cond = self._parse_expression()
        msg: Optional[Expr] = None
        if self._at(TokenType.COMMA):
            self._advance()
            msg = self._parse_expression()
        return CovenantStmt(span=kw.span, condition=cond, message=msg)

    def _parse_try(self) -> TryStmt:
        kw = self._advance()
        self._skip_newlines()
        try_block = self._parse_block()
        self._skip_newlines()
        self._expect(TokenType.VOR_CINERIS, "Expected Vor'Cineris after Kael'Raezu block")
        err_tok = self._expect_name("Vor'Cineris error binding")
        self._skip_newlines()
        catch_block = self._parse_block()
        return TryStmt(span=kw.span, try_block=try_block, err_name=err_tok.lexeme, catch_block=catch_block)

    # ------------------------------------------------------------------
    # Expressions (precedence climbing)
    # ------------------------------------------------------------------

    def _parse_expression(self) -> Expr:
        return self._parse_lambda_or_pipe()

    def _is_paren_lambda(self) -> bool:
        """Lookahead to distinguish `(a, b) -> expr` from grouped `(expr)`."""
        if not self._at(TokenType.LPAREN):
            return False
        i = 1
        # Empty param list: () ->
        if self._peek(i).type == TokenType.RPAREN:
            return self._peek(i + 1).type == TokenType.ARROW
        # Expect IDENT (',' IDENT)* ')' '->'
        while True:
            t = self._peek(i)
            if t.type not in (TokenType.IDENT, TokenType.COMPOUND):
                return False
            i += 1
            sep = self._peek(i)
            if sep.type == TokenType.COMMA:
                i += 1
                continue
            if sep.type == TokenType.RPAREN:
                return self._peek(i + 1).type == TokenType.ARROW
            return False

    def _parse_lambda_or_pipe(self) -> Expr:
        # Single-param lambda: x -> expr
        if self._at(TokenType.IDENT, TokenType.COMPOUND) and self._peek(1).type == TokenType.ARROW:
            p = self._advance()
            self._advance()  # ->
            body = self._parse_block() if self._at(TokenType.LVEIL) else self._parse_expression()
            return LambdaExpr(span=p.span, params=[p.lexeme], body=body)

        # Multi-param lambda: (a, b) -> expr
        if self._is_paren_lambda():
            open_tok = self._advance()
            params: List[str] = []
            if not self._at(TokenType.RPAREN):
                while True:
                    params.append(self._advance().lexeme)
                    if self._at(TokenType.COMMA):
                        self._advance()
                        continue
                    break
            self._expect(TokenType.RPAREN, "Expected ')' in lambda parameters")
            self._expect(TokenType.ARROW, "Expected '->' in lambda")
            body = self._parse_block() if self._at(TokenType.LVEIL) else self._parse_expression()
            return LambdaExpr(span=open_tok.span, params=params, body=body)

        return self._parse_pipe()

    def _parse_pipe(self) -> Expr:
        left = self._parse_or()
        while True:
            # Allow multi-line pipe continuations (newline followed by ~>)
            saved = self.pos
            self._skip_newlines()
            if self._at(TokenType.PIPE):
                pipe_tok = self._advance()
                self._skip_newlines()
                stage = self._parse_pipe_stage()
                left = PipeExpr(span=pipe_tok.span, source=left, stage=stage)
            else:
                self.pos = saved
                break
        return left

    def _parse_pipe_stage(self) -> Expr:
        """Parse a single stage on the right-hand side of ~> (especially Seven Winds)."""
        if self._at(TokenType.FLOW_WIND):
            wind_tok = self._advance()
            args: List[Expr] = []
            if self._at(TokenType.LPAREN):
                # Either Wind(arg1, arg2) OR Wind (x -> expr)
                if self._is_paren_lambda():
                    args.append(self._parse_expression())
                else:
                    args = self._parse_arg_list()
            elif not self._at(
                TokenType.PIPE,
                TokenType.NEWLINE,
                TokenType.EOF,
                TokenType.RVEIL,
                TokenType.RPAREN,
                TokenType.RBRACKET,
                TokenType.COMMA,
            ):
                # Allow space-applied single argument/lambda: `xs ~> Ka-Thyra x -> x * 2`
                args.append(self._parse_lambda_or_or())
            return WindCallExpr(span=wind_tok.span, wind_name=wind_tok.lexeme, args=args)

        return self._parse_or()

    def _parse_lambda_or_or(self) -> Expr:
        if self._at(TokenType.IDENT, TokenType.COMPOUND) and self._peek(1).type == TokenType.ARROW:
            p = self._advance()
            self._advance()
            body = self._parse_block() if self._at(TokenType.LVEIL) else self._parse_or()
            return LambdaExpr(span=p.span, params=[p.lexeme], body=body)
        if self._is_paren_lambda():
            open_tok = self._advance()
            params: List[str] = []
            if not self._at(TokenType.RPAREN):
                while True:
                    params.append(self._advance().lexeme)
                    if self._at(TokenType.COMMA):
                        self._advance()
                        continue
                    break
            self._expect(TokenType.RPAREN, "Expected ')'")
            self._expect(TokenType.ARROW, "Expected '->'")
            body = self._parse_block() if self._at(TokenType.LVEIL) else self._parse_or()
            return LambdaExpr(span=open_tok.span, params=params, body=body)
        return self._parse_or()

    def _parse_or(self) -> Expr:
        left = self._parse_and()
        while self._at(TokenType.OR):
            op = self._advance()
            right = self._parse_and()
            left = BinaryExpr(span=op.span, left=left, op="or", right=right)
        return left

    def _parse_and(self) -> Expr:
        left = self._parse_equality()
        while self._at(TokenType.AND):
            op = self._advance()
            right = self._parse_equality()
            left = BinaryExpr(span=op.span, left=left, op="and", right=right)
        return left

    def _parse_equality(self) -> Expr:
        left = self._parse_comparison()
        while self._at(TokenType.EQEQ, TokenType.NEQ):
            op = self._advance()
            right = self._parse_comparison()
            left = BinaryExpr(span=op.span, left=left, op=op.lexeme, right=right)
        return left

    def _parse_comparison(self) -> Expr:
        left = self._parse_range()
        while self._at(TokenType.LT, TokenType.LTE, TokenType.GT, TokenType.GTE):
            op = self._advance()
            right = self._parse_range()
            left = BinaryExpr(span=op.span, left=left, op=op.lexeme, right=right)
        return left

    def _parse_range(self) -> Expr:
        left = self._parse_term()
        if self._at(TokenType.DOTDOT, TokenType.DOTDOT_LT):
            op = self._advance()
            right = self._parse_term()
            return RangeExpr(span=op.span, start=left, end=right, inclusive=(op.type == TokenType.DOTDOT))
        return left

    def _parse_term(self) -> Expr:
        left = self._parse_factor()
        while self._at(TokenType.PLUS, TokenType.MINUS):
            op = self._advance()
            right = self._parse_factor()
            left = BinaryExpr(span=op.span, left=left, op=op.lexeme, right=right)
        return left

    def _parse_factor(self) -> Expr:
        left = self._parse_power()
        while self._at(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op = self._advance()
            right = self._parse_power()
            left = BinaryExpr(span=op.span, left=left, op=op.lexeme, right=right)
        return left

    def _parse_power(self) -> Expr:
        left = self._parse_unary()
        if self._at(TokenType.CARET):
            op = self._advance()
            right = self._parse_power()  # right-associative
            return BinaryExpr(span=op.span, left=left, op="^", right=right)
        return left

    def _parse_unary(self) -> Expr:
        if self._at(TokenType.MINUS, TokenType.NOT):
            op = self._advance()
            operand = self._parse_unary()
            op_name = "not" if op.type == TokenType.NOT else "-"
            return UnaryExpr(span=op.span, op=op_name, operand=operand)
        return self._parse_postfix()

    def _parse_postfix(self) -> Expr:
        expr = self._parse_primary()
        while True:
            if self._at(TokenType.LPAREN):
                open_tok = self._peek()
                args = self._parse_arg_list()
                expr = CallExpr(span=open_tok.span, callee=expr, args=args)
            elif self._at(TokenType.DOT):
                dot_tok = self._advance()
                attr_tok = self._expect_name("member access")
                expr = MemberExpr(span=dot_tok.span, obj=expr, attr=attr_tok.lexeme)
            elif self._at(TokenType.LBRACKET):
                open_tok = self._advance()
                idx = self._parse_expression()
                self._expect(TokenType.RBRACKET, "Expected ']' after index")
                expr = IndexExpr(span=open_tok.span, obj=expr, index=idx)
            else:
                break
        return expr

    def _parse_arg_list(self) -> List[Expr]:
        self._expect(TokenType.LPAREN, "Expected '('")
        args: List[Expr] = []
        self._skip_newlines()
        if not self._at(TokenType.RPAREN):
            while True:
                self._skip_newlines()
                args.append(self._parse_expression())
                self._skip_newlines()
                if self._at(TokenType.COMMA):
                    self._advance()
                    continue
                break
        self._expect(TokenType.RPAREN, "Expected ')' after arguments")
        return args

    def _parse_primary(self) -> Expr:
        tok = self._peek()

        if tok.type == TokenType.INT:
            self._advance()
            return LiteralExpr(span=tok.span, value=tok.value, kind="int")

        if tok.type == TokenType.FLOAT:
            self._advance()
            return LiteralExpr(span=tok.span, value=tok.value, kind="float")

        if tok.type == TokenType.TONE:
            self._advance()
            return LiteralExpr(span=tok.span, value=tok.value, kind="tone")

        if tok.type == TokenType.STRING:
            self._advance()
            s = str(tok.value).replace("\x00LBRACE\x00", "{").replace("\x00RBRACE\x00", "}")
            return LiteralExpr(span=tok.span, value=s, kind="string")

        if tok.type == TokenType.INTERP_STRING:
            self._advance()
            return self._parse_interp_string(str(tok.value), tok.span)

        if tok.type in (TokenType.SHA, TokenType.VEL):
            self._advance()
            return LiteralExpr(span=tok.span, value=bool(tok.value), kind="bool")

        if tok.type == TokenType.VELUN_KHORA:
            self._advance()
            return LiteralExpr(span=tok.span, value=None, kind="void")

        if tok.type == TokenType.IDENT:
            self._advance()
            return IdentExpr(span=tok.span, name=tok.lexeme)

        if tok.type == TokenType.COMPOUND:
            self._advance()
            return IdentExpr(span=tok.span, name=tok.lexeme, is_compound=True)

        if tok.type == TokenType.FLOW_WIND:
            self._advance()
            return IdentExpr(span=tok.span, name=tok.lexeme, is_flow_wind=True)

        if tok.type == TokenType.LPAREN:
            self._advance()
            self._skip_newlines()
            expr = self._parse_expression()
            self._skip_newlines()
            self._expect(TokenType.RPAREN, "Expected ')' after grouped expression")
            return expr

        if tok.type == TokenType.LBRACKET:
            return self._parse_list()

        if tok.type == TokenType.HASH_LBRACE:
            return self._parse_map()

        if tok.type == TokenType.MIRU_TELUN:
            return self._parse_if()

        if tok.type == TokenType.ELSU_TELUN:
            return self._parse_match()

        if tok.type == TokenType.KAEL_ELYS:
            kw = self._advance()
            msg = self._parse_expression()
            return BlockExpr(span=kw.span, statements=[IgniteStmt(span=kw.span, message=msg)])

        if tok.type == TokenType.KAEL_RAEZU:
            try_stmt = self._parse_try()
            return BlockExpr(span=try_stmt.span, statements=[try_stmt])

        if tok.type == TokenType.LVEIL:
            return self._parse_block()

        raise ParseError(
            f"Unexpected token {tok.lexeme!r} where an expression was expected",
            tok.span,
            self.source,
        )

    def _parse_interp_string(self, raw: str, span: SourceSpan) -> InterpStringExpr:
        parts: List[Union[str, Expr]] = []
        buf: List[str] = []
        i = 0
        n = len(raw)
        while i < n:
            if raw[i] == "{":
                if buf:
                    parts.append("".join(buf).replace("\x00LBRACE\x00", "{").replace("\x00RBRACE\x00", "}"))
                    buf.clear()
                depth = 1
                j = i + 1
                while j < n and depth > 0:
                    if raw[j] == "{":
                        depth += 1
                    elif raw[j] == "}":
                        depth -= 1
                    j += 1
                if depth != 0:
                    raise ParseError("Unclosed '{' in interpolated string", span, self.source)
                expr_src = raw[i + 1 : j - 1].strip()
                if not expr_src:
                    raise ParseError("Empty '{}' inside interpolated string", span, self.source)
                sub_tokens = Lexer(expr_src, source_name=self.source_name).tokenize()
                sub_parser = Parser(sub_tokens, source=expr_src, source_name=self.source_name)
                parts.append(sub_parser._parse_expression())
                i = j
            else:
                buf.append(raw[i])
                i += 1
        if buf:
            parts.append("".join(buf).replace("\x00LBRACE\x00", "{").replace("\x00RBRACE\x00", "}"))
        return InterpStringExpr(span=span, parts=parts)

    def _parse_list(self) -> ListExpr:
        open_tok = self._advance()
        elements: List[Expr] = []
        self._skip_newlines()
        if not self._at(TokenType.RBRACKET):
            while True:
                self._skip_newlines()
                if self._at(TokenType.RBRACKET):
                    break
                elements.append(self._parse_expression())
                self._skip_newlines()
                if self._at(TokenType.COMMA):
                    self._advance()
                    continue
                break
        self._expect(TokenType.RBRACKET, "Expected ']' to close list")
        return ListExpr(span=open_tok.span, elements=elements)

    def _parse_map(self) -> MapExpr:
        open_tok = self._advance()  # #{
        entries: List[Tuple[Expr, Expr]] = []
        self._skip_newlines()
        if not self._at(TokenType.RVEIL):
            while True:
                self._skip_newlines()
                if self._at(TokenType.RVEIL):
                    break
                # Allow bare identifier/compound keys as string keys: #{ shae: 0.8 }
                if self._at(TokenType.IDENT, TokenType.COMPOUND, TokenType.FLOW_WIND) and self._peek(1).type == TokenType.COLON:
                    k_tok = self._advance()
                    key: Expr = LiteralExpr(span=k_tok.span, value=k_tok.lexeme, kind="string")
                else:
                    key = self._parse_expression()
                self._expect(TokenType.COLON, "Expected ':' between map key and value")
                self._skip_newlines()
                val = self._parse_expression()
                entries.append((key, val))
                self._skip_newlines()
                if self._at(TokenType.COMMA):
                    self._advance()
                    continue
                break
        self._expect(TokenType.RVEIL, "Expected '}' to close map literal")
        return MapExpr(span=open_tok.span, entries=entries)

    def _parse_if(self) -> IfExpr:
        kw = self._advance()
        cond = self._parse_expression()
        self._skip_newlines()
        then_block = self._parse_block()
        branches: List[Tuple[Expr, BlockExpr]] = [(cond, then_block)]
        else_branch: Optional[BlockExpr] = None

        while True:
            saved = self.pos
            self._skip_newlines()
            if self._at(TokenType.MIRU_VAEL):
                self._advance()
                elif_cond = self._parse_expression()
                self._skip_newlines()
                elif_block = self._parse_block()
                branches.append((elif_cond, elif_block))
            elif self._at(TokenType.VELUN_RAVA):
                self._advance()
                self._skip_newlines()
                else_branch = self._parse_block()
                break
            else:
                self.pos = saved
                break

        return IfExpr(span=kw.span, branches=branches, else_branch=else_branch)

    def _parse_match(self) -> MatchExpr:
        kw = self._advance()
        subject = self._parse_expression()
        self._skip_newlines()
        self._expect(TokenType.LVEIL, "Expected '⟦' or '{' to open Elsu'Telun match loom")
        self._skip_newlines()
        arms: List[MatchArm] = []

        while not self._at(TokenType.RVEIL, TokenType.EOF):
            arm_span = self._peek().span
            patterns: List[MatchPattern] = [self._parse_match_pattern()]
            while self._at(TokenType.COMMA, TokenType.OR):
                self._advance()
                patterns.append(self._parse_match_pattern())

            guard: Optional[Expr] = None
            if self._at(TokenType.WHEN):
                self._advance()
                guard = self._parse_expression()

            self._expect(TokenType.ARROW, "Expected '->' after Elsu'Telun pattern")
            self._skip_newlines()
            body: Expr = self._parse_block() if self._at(TokenType.LVEIL) else self._parse_expression()
            arms.append(MatchArm(patterns=patterns, guard=guard, body=body, span=arm_span))
            self._skip_newlines()

        self._expect(TokenType.RVEIL, "Expected '⟧' or '}' to close Elsu'Telun match loom")
        return MatchExpr(span=kw.span, subject=subject, arms=arms)

    def _parse_match_pattern(self) -> MatchPattern:
        tok = self._peek()

        if tok.type == TokenType.IDENT and tok.lexeme == "_":
            self._advance()
            return MatchPattern(kind="wildcard")

        if tok.type == TokenType.VELUN_KHORA:
            self._advance()
            return MatchPattern(kind="void")

        if tok.type in (TokenType.SHA, TokenType.VEL):
            self._advance()
            return MatchPattern(kind="literal", value=bool(tok.value))

        if tok.type == TokenType.STRING:
            self._advance()
            return MatchPattern(kind="literal", value=tok.value)

        if tok.type == TokenType.TONE:
            self._advance()
            return MatchPattern(kind="literal", value=("tone", float(tok.value)))

        # Numeric literal or range pattern (supports negative numbers)
        if tok.type in (TokenType.INT, TokenType.FLOAT, TokenType.MINUS):
            neg = False
            if tok.type == TokenType.MINUS:
                self._advance()
                neg = True
            num_tok = self._peek()
            if num_tok.type not in (TokenType.INT, TokenType.FLOAT):
                raise ParseError("Expected numeric literal in pattern", num_tok.span, self.source)
            self._advance()
            val = -num_tok.value if neg else num_tok.value
            if self._at(TokenType.DOTDOT, TokenType.DOTDOT_LT):
                r_tok = self._advance()
                end_neg = False
                if self._at(TokenType.MINUS):
                    self._advance()
                    end_neg = True
                end_tok = self._peek()
                if end_tok.type not in (TokenType.INT, TokenType.FLOAT):
                    raise ParseError("Expected range end literal in pattern", end_tok.span, self.source)
                self._advance()
                end_val = -end_tok.value if end_neg else end_tok.value
                return MatchPattern(
                    kind="range",
                    value=val,
                    end_value=end_val,
                    inclusive=(r_tok.type == TokenType.DOTDOT),
                )
            return MatchPattern(kind="literal", value=val)

        if tok.type in (TokenType.IDENT, TokenType.COMPOUND):
            self._advance()
            return MatchPattern(kind="bind", value=tok.lexeme)

        raise ParseError(f"Invalid pattern {tok.lexeme!r} in Elsu'Telun", tok.span, self.source)

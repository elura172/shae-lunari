"""
Abstract Syntax Tree (AST) node definitions for Shae'Lunari.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Union

from .errors import SourceSpan


# ============================================================================
# BASE
# ============================================================================

@dataclass
class Node:
    span: SourceSpan


@dataclass
class Stmt(Node):
    pass


@dataclass
class Expr(Node):
    pass


@dataclass
class Param:
    name: str
    default: Optional[Expr] = None


# ============================================================================
# PROGRAM & BLOCKS
# ============================================================================

@dataclass
class Program(Node):
    statements: List[Stmt]


@dataclass
class BlockExpr(Expr):
    statements: List[Stmt]


# ============================================================================
# STATEMENTS
# ============================================================================

@dataclass
class HandDirective(Stmt):
    hand: str  # "silk" or "ash"


@dataclass
class ImportStmt(Stmt):
    path: str
    alias: Optional[str] = None
    selective: Optional[List[str]] = None


@dataclass
class BindingStmt(Stmt):
    kind: str  # "anchor" (Vor'Khae), "living" (Vor'Leyra), "ash" (Kael'Lucien), "prophecy" (Shae'Illun)
    name: str
    value: Expr


@dataclass
class AssignStmt(Stmt):
    target: Expr  # IdentExpr, MemberExpr, or IndexExpr
    value: Expr


@dataclass
class RitualDef(Stmt):
    name: str
    params: List[Param]
    body: BlockExpr


@dataclass
class PresenceDef(Stmt):
    name: str
    params: Optional[List[Param]]  # None => singleton presence; list => presence constructor
    archetype: Optional[str]
    body: BlockExpr


@dataclass
class ReturnStmt(Stmt):
    value: Optional[Expr]


@dataclass
class EmitStmt(Stmt):
    values: List[Expr]


@dataclass
class PauseStmt(Stmt):
    duration: Optional[Expr] = None


@dataclass
class LoopStmt(Stmt):
    mode: str                 # "for" (item <- iter) or "spiral" (cond or repeat count)
    var_name: Optional[str]
    target: Expr
    body: BlockExpr


@dataclass
class BreakStmt(Stmt):
    pass


@dataclass
class ContinueStmt(Stmt):
    pass


@dataclass
class CovenantStmt(Stmt):
    condition: Expr
    message: Optional[Expr] = None


@dataclass
class IgniteStmt(Stmt):
    message: Expr


@dataclass
class TryStmt(Stmt):
    try_block: BlockExpr
    err_name: str
    catch_block: BlockExpr


@dataclass
class PetalSealStmt(Stmt):
    closing_expr: Optional[Expr] = None


@dataclass
class ExprStmt(Stmt):
    expr: Expr


# ============================================================================
# EXPRESSIONS
# ============================================================================

@dataclass
class LiteralExpr(Expr):
    value: object
    kind: str  # "int", "float", "tone", "string", "bool", "void"


@dataclass
class InterpStringExpr(Expr):
    parts: List[Union[str, Expr]]


@dataclass
class IdentExpr(Expr):
    name: str
    is_compound: bool = False
    is_flow_wind: bool = False


@dataclass
class ListExpr(Expr):
    elements: List[Expr]


@dataclass
class MapExpr(Expr):
    entries: List[Tuple[Expr, Expr]]


@dataclass
class UnaryExpr(Expr):
    op: str
    operand: Expr


@dataclass
class BinaryExpr(Expr):
    left: Expr
    op: str
    right: Expr


@dataclass
class RangeExpr(Expr):
    start: Expr
    end: Expr
    inclusive: bool = True


@dataclass
class PipeExpr(Expr):
    source: Expr
    stage: Expr


@dataclass
class WindCallExpr(Expr):
    wind_name: str
    args: List[Expr] = field(default_factory=list)


@dataclass
class LambdaExpr(Expr):
    params: List[str]
    body: Expr  # may be a BlockExpr or single expression


@dataclass
class CallExpr(Expr):
    callee: Expr
    args: List[Expr]


@dataclass
class MemberExpr(Expr):
    obj: Expr
    attr: str


@dataclass
class IndexExpr(Expr):
    obj: Expr
    index: Expr


@dataclass
class IfExpr(Expr):
    branches: List[Tuple[Expr, BlockExpr]]
    else_branch: Optional[BlockExpr] = None


@dataclass
class MatchPattern:
    kind: str  # "wildcard", "literal", "range", "bind", "void"
    value: object = None
    end_value: object = None
    inclusive: bool = True


@dataclass
class MatchArm:
    patterns: List[MatchPattern]
    guard: Optional[Expr]
    body: Expr
    span: SourceSpan


@dataclass
class MatchExpr(Expr):
    subject: Expr
    arms: List[MatchArm]

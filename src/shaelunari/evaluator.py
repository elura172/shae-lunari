"""
Tree-walking Evaluator and Living Runtime for Shae'Lunari.

Core runtime features:
  - Four binding semantics:
      Vor'Khae    — immutable anchor
      Vor'Leyra   — mutable living root
      Kael'Lucien — linear burn-on-read ember (consumes on read into Kael'Braziér)
      Shae'Illun  — prophetic lazy thunk (evaluates once on first observation)
  - Silk-Hand (keeping) vs Ash-Hand (composting) execution modes
  - Seven Winds dataflow pipelines (~> / |>) in both Séraphine and Lucien inflections
  - First-class Shaen Presences (singletons and constructors) with independent
    Nine-Root PsycheFields
  - Pattern matching (Elsu'Telun), ash-alchemy error handling (Kael'Raezu / Vor'Cineris),
    covenant assertions (Miru'Khyara), and harmonic Tone arithmetic
"""

from __future__ import annotations

import copy
import math
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .acoustics import Tone, compute_consonance, render_chord_wav, resolve_tone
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
from .errors import (
    AnchorError,
    CinerisError,
    RuntimeShaeError,
    SourceSpan,
    UserIgnitedError,
    VowRupture,
)
from .osc import DEFAULT_OSC_HOST, DEFAULT_OSC_PORT, OscBridge
from .parser import parse_source
from .psyche import PsycheField, compute_lunar_phase
from .roots import (
    RADICALS,
    BraidedGlyph,
    normalize_key,
    parse_braided_glyph,
)
from .tokens import SEVEN_WINDS


# ============================================================================
# CONTROL-FLOW SIGNALS
# ============================================================================

class _ReturnSignal(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


class _BreakSignal(Exception):
    pass


class _ContinueSignal(Exception):
    pass


# ============================================================================
# RUNTIME OBJECTS
# ============================================================================

@dataclass
class Slot:
    kind: str  # "anchor", "living", "ash", "prophecy"
    value: Any = None
    consumed: bool = False
    thunk_expr: Optional[Expr] = None
    thunk_env: Optional["Environment"] = None
    evaluated: bool = True


class Environment:
    """Lexical scope supporting anchor, living, linear ash, and prophetic lazy slots."""

    def __init__(self, parent: Optional["Environment"] = None) -> None:
        self.parent = parent
        self.slots: Dict[str, Slot] = {}
        self._norm_index: Dict[str, str] = {}

    def define(self, name: str, slot: Slot) -> None:
        self.slots[name] = slot
        self._norm_index[normalize_key(name)] = name

    def _find_slot(self, name: str) -> Optional[Tuple["Environment", str, Slot]]:
        if name in self.slots:
            return self, name, self.slots[name]
        norm = normalize_key(name)
        if norm in self._norm_index:
            actual = self._norm_index[norm]
            return self, actual, self.slots[actual]
        if self.parent is not None:
            return self.parent._find_slot(name)
        return None

    def has_local(self, name: str) -> bool:
        return name in self.slots or normalize_key(name) in self._norm_index


@dataclass
class RitualFunction:
    name: str
    params: List[Param]
    body: Expr  # BlockExpr or single Expr (for lambdas)
    closure: Environment
    bound_presence: Optional["PresenceInstance"] = None

    def __str__(self) -> str:
        pnames = ", ".join(p.name for p in self.params)
        return f"<Selu'Teth {self.name}({pnames})>"


@dataclass
class BuiltinFunction:
    name: str
    fn: Callable[..., Any]

    def __str__(self) -> str:
        return f"<Codex {self.name}>"


@dataclass
class PresenceTemplate:
    name: str
    params: List[Param]
    archetype: Optional[str]
    body: BlockExpr
    closure: Environment

    def __str__(self) -> str:
        arch = f" — {self.archetype}" if self.archetype else ""
        return f"<Shaen Template {self.name}{arch}>"


@dataclass
class PresenceInstance:
    name: str
    archetype: Optional[str]
    env: Environment
    psyche: PsycheField

    def __str__(self) -> str:
        arch = f" — {self.archetype}" if self.archetype else ""
        return f"⟦Shaen {self.name}{arch}⟧"


@dataclass
class ModuleInstance:
    """A loaded Shae'Thesul module with its own isolated scope and exports."""
    name: str
    path: Path
    env: Environment
    psyche: PsycheField

    def __str__(self) -> str:
        return f"⟦Shae'Thesul {self.name}⟧"


# ============================================================================
# FORMATTING & TRUTHINESS
# ============================================================================

def is_truthy(val: Any) -> bool:
    if val is None or val is False:
        return False
    if isinstance(val, (int, float)):
        return val != 0
    if isinstance(val, (str, list, dict)):
        return len(val) > 0
    return True


def format_value(val: Any) -> str:
    if val is None:
        return "Velun'Khora"
    if isinstance(val, bool):
        return "sha" if val else "vel"
    if isinstance(val, float):
        if val.is_integer():
            return f"{val:.1f}"
        return f"{val:g}"
    if isinstance(val, Tone):
        return str(val)
    if isinstance(val, BraidedGlyph):
        return f"⟨{val.raw} | {val.ground} {val.ligament or '·'} {val.bloom}⟩"
    if isinstance(val, list):
        return "[" + ", ".join(format_value(v) for v in val) + "]"
    if isinstance(val, dict):
        items = ", ".join(f"{k}: {format_value(v)}" for k, v in val.items())
        return "#{" + items + "}"
    return str(val)


# ============================================================================
# EVALUATOR / RUNTIME
# ============================================================================

class ShaeLunariRuntime:
    """Stateful interpreter for Shae'Lunari programs and REPL sessions."""

    def __init__(
        self,
        lunar_phase: Optional[str] = None,
        output_handler: Optional[Callable[[str], None]] = None,
        real_sleep: bool = False,
        trace_breaths: bool = False,
        base_dir: Optional[Path] = None,
        search_paths: Optional[List[Path]] = None,
        osc_host: str = DEFAULT_OSC_HOST,
        osc_port: int = DEFAULT_OSC_PORT,
        osc_dry_run: bool = False,
    ) -> None:
        self.hand: str = "silk"  # "silk" (Séraphine keeping) or "ash" (Lucien burning)
        self.psyche: PsycheField = PsycheField(name="Shae'Lunari", lunar_phase=lunar_phase)
        self.active_psyche: PsycheField = self.psyche
        self.compost_basin: List[Dict[str, Any]] = []  # Kael'Braziér ash ledger
        self.breath_log: List[str] = []
        self.emitted: List[str] = []
        self.output_handler = output_handler
        self.real_sleep = real_sleep
        self.trace_breaths = trace_breaths
        self.source_text: str = ""
        self.base_dir: Path = base_dir or Path.cwd()
        self.search_paths: List[Path] = list(search_paths or [])
        self.stdlib_dir: Path = Path(__file__).resolve().parent / "stdlib"
        self.loaded_modules: Dict[Path, ModuleInstance] = {}
        self.loading_stack: List[Path] = []
        self.osc: OscBridge = OscBridge(host=osc_host, port=osc_port, dry_run=osc_dry_run)
        self.recorded_tones: List[float] = []
        self.global_env = Environment()
        self._install_builtins()

    # ------------------------------------------------------------------
    # Built-in Codex Standard Library
    # ------------------------------------------------------------------

    def _install_builtins(self) -> None:
        def _register(names: List[str], fn: Callable[..., Any]) -> None:
            builtin = BuiltinFunction(names[0], fn)
            for n in names:
                self.global_env.define(n, Slot(kind="anchor", value=builtin))

        # Core utilities
        _register(["len"], lambda x: len(x))
        _register(["type"], self._builtin_type)
        _register(["str"], lambda x: format_value(x))
        _register(["num"], lambda x: float(x) if isinstance(x, str) and "." in x else (x.hz if isinstance(x, Tone) else int(x) if isinstance(x, str) else float(x)))
        _register(["int"], lambda x: int(x.hz) if isinstance(x, Tone) else int(x))
        _register(["float"], lambda x: float(x.hz) if isinstance(x, Tone) else float(x))
        _register(["keys"], lambda m: list(m.keys()))
        _register(["values"], lambda m: list(m.values()))
        _register(["push"], self._builtin_push)
        _register(["join"], lambda xs, sep="": str(sep).join(format_value(x) for x in xs))
        _register(["split"], lambda s, sep=None: str(s).split(sep))
        _register(["range"], self._builtin_range)
        _register(["abs"], lambda x: abs(x))
        _register(["min"], lambda *xs: min(xs[0]) if len(xs) == 1 and isinstance(xs[0], list) else min(xs))
        _register(["max"], lambda *xs: max(xs[0]) if len(xs) == 1 and isinstance(xs[0], list) else max(xs))
        _register(["sum"], lambda xs: sum(xs))
        _register(["round"], lambda x, nd=0: round(x, int(nd)) if nd else round(x))
        _register(["sqrt"], lambda x: math.sqrt(x))
        _register(["sin"], lambda x: math.sin(x))
        _register(["cos"], lambda x: math.cos(x))
        _register(["floor"], lambda x: math.floor(x))
        _register(["ceil"], lambda x: math.ceil(x))

        # Mathematical / Sacred Constants
        self.global_env.define("pi", Slot(kind="anchor", value=math.pi))
        self.global_env.define("phi", Slot(kind="anchor", value=(1.0 + math.sqrt(5.0)) / 2.0))

        # Braided Glyph morphology inspector
        _register(["glyph", "Selu'Glyph"], lambda word: parse_braided_glyph(str(word)).to_dict())
        _register(["radicals"], lambda: {k: v.meaning for k, v in RADICALS.items()})

        # Silk-Hand preservation (note: also handled as special form for Kael'Lucien peek!)
        _register(["Miru'Thesyn", "preserve"], lambda x: copy.deepcopy(x))

        # Psyche & Lunar Engine
        _register(["psyche", "Shae'Stellara"], lambda: {
            "name": self.active_psyche.name,
            "lunar_phase": self.active_psyche.resolved_lunar_phase(),
            "dominant": self.active_psyche.dominant_root(),
            "blends": self.active_psyche.active_blends(),
            "phase": self.active_psyche.current_phase,
            "breaths": self.active_psyche.breath_count,
            "roots": self.active_psyche.as_vector(),
        })
        _register(["weather"], lambda: self.active_psyche.format_weather())
        _register(["blends"], lambda threshold=0.65: self.active_psyche.active_blends(float(threshold)))
        _register(["breathe"], lambda root, delta: self.active_psyche.breathe(str(root), float(delta)))
        _register(["drift"], lambda hours, phase=None: self.active_psyche.drift(float(hours), phase))
        _register(["moon_phase", "Lun'Phase"], self._builtin_moon_phase)
        _register(["hand"], lambda: self.hand)

        # Compost Basin (Kael'Braziér)
        _register(["compost", "Kael'Braziér", "Kael'Brazier"], lambda: list(self.compost_basin))
        _register(["distill_ash"], self._builtin_distill_ash)

        # Acoustic / Sound-Form (Selu'Sound) & SuperCollider OSC Bridge
        _register(["tone"], self._builtin_tone)
        _register(["consonance"], lambda a, b: compute_consonance(a, b))
        _register(["render_chord", "Selu'Sound"], self._builtin_render_chord)
        _register(["osc_send", "Selu'Osc"], lambda addr, args=None, host=None, port=None: self.osc.send(str(addr), args or [], host=host, port=port))
        _register(["osc_tone"], self._builtin_osc_tone)
        _register(["osc_chord"], self._builtin_osc_chord)
        _register(["osc_weather"], lambda port=None: self.osc.send_weather(self.active_psyche, port=port))
        _register(["osc_pause"], lambda dur=1.2, port=None: self.osc.send_pause(float(dur), port=port))
        _register(["osc_log"], lambda: [e.to_dict() for e in self.osc.events])

        # Visual Script Inscription (Selu'Shae SVG)
        _register(["inscribe", "Selu'Inscribe"], self._builtin_inscribe)

    def _builtin_type(self, val: Any) -> str:
        if val is None:
            return "Velun'Khora"
        if isinstance(val, bool):
            return "Sha'Vel"
        if isinstance(val, int):
            return "Vor'Num"
        if isinstance(val, float):
            return "Lur'Float"
        if isinstance(val, Tone):
            return "Selu'Tone"
        if isinstance(val, str):
            return "Shae'Word"
        if isinstance(val, list):
            return "Elsu'Stream"
        if isinstance(val, dict):
            return "Shae'Stellara"
        if isinstance(val, (RitualFunction, BuiltinFunction)):
            return "Selu'Teth"
        if isinstance(val, PresenceInstance):
            return f"Shaen({val.archetype or val.name})"
        if isinstance(val, PresenceTemplate):
            return "Shaen'Template"
        if isinstance(val, ModuleInstance):
            return f"Shae'Thesul({val.name})"
        return type(val).__name__

    def _builtin_tone(self, spec: Any) -> Tone:
        t = resolve_tone(spec)
        self.recorded_tones.append(t.hz)
        return t

    def _builtin_render_chord(self, tones: Any, path: str, duration: float = 2.5) -> str:
        seq = list(tones) if isinstance(tones, (list, tuple)) else [tones]
        for t in seq:
            self.recorded_tones.append(resolve_tone(t).hz)
        self.active_psyche.breathe("su", 0.02)
        return render_chord_wav(seq, path, float(duration))

    def _builtin_osc_tone(
        self,
        spec: Any,
        amp: float = 0.22,
        dur: float = 1.8,
        pan: float = 0.0,
        port: Optional[int] = None,
    ) -> Dict[str, Any]:
        t = resolve_tone(spec)
        self.recorded_tones.append(t.hz)
        self.active_psyche.breathe("shae", 0.02)
        return self.osc.send_tone(t, amp=float(amp), dur=float(dur), pan=float(pan), hand=self.hand, port=port)

    def _builtin_osc_chord(
        self,
        tones: Any,
        amp: float = 0.18,
        dur: float = 2.6,
        port: Optional[int] = None,
    ) -> Dict[str, Any]:
        seq = list(tones) if isinstance(tones, (list, tuple)) else [tones]
        for t in seq:
            self.recorded_tones.append(resolve_tone(t).hz)
        self.active_psyche.breathe("eire", 0.025)
        return self.osc.send_chord(seq, amp=float(amp), dur=float(dur), hand=self.hand, port=port)

    def _builtin_push(self, lst: List[Any], item: Any) -> List[Any]:
        if not isinstance(lst, list):
            raise RuntimeShaeError("push() expects a list as its first argument")
        if self.hand == "silk":
            return [*lst, item]
        lst.append(item)
        return lst

    def _builtin_range(self, start: int, end: Optional[int] = None, step: int = 1) -> List[int]:
        if end is None:
            return list(range(int(start)))
        return list(range(int(start), int(end) + 1, int(step)))

    def _builtin_moon_phase(self, set_phase: Optional[str] = None) -> Dict[str, Any]:
        if set_phase is not None:
            self.active_psyche.drift(0.0, str(set_phase))
            return {"phase": self.active_psyche.resolved_lunar_phase(), "attuned": True}
        reading = compute_lunar_phase()
        return {
            "phase": self.active_psyche.lunar_phase or reading.phase_name,
            "astronomical_phase": reading.phase_name,
            "glyph": reading.glyph,
            "illumination": reading.illumination,
            "age_days": reading.age_days,
        }

    def _builtin_distill_ash(self) -> Dict[str, Any]:
        count = len(self.compost_basin)
        names = [e["name"] for e in self.compost_basin]
        self.compost_basin.clear()
        self.active_psyche.breathe("elsu", 0.05 * min(count, 5))
        self.active_psyche.breathe("velun", -0.04 * min(count, 5))
        return {"composted_count": count, "names": names, "starlight_gain": round(0.05 * min(count, 5), 3)}

    def _builtin_inscribe(
        self,
        source_or_words: str,
        output_path: str,
        hand: Optional[str] = None,
        layout: str = "veil",
    ) -> str:
        from .script_svg import render_source_svg

        chosen_hand = hand or self.hand
        svg = render_source_svg(str(source_or_words), hand=chosen_hand, layout=str(layout))
        with open(str(output_path), "w", encoding="utf-8") as f:
            f.write(svg)
        self.active_psyche.breathe("lun", 0.03)
        return str(output_path)

    # ------------------------------------------------------------------
    # Public execution entry points
    # ------------------------------------------------------------------

    def run(self, source: str, source_name: str = "<veil>") -> Any:
        self.source_text = source
        src_path = Path(source_name)
        prev_base = self.base_dir
        if src_path.exists() and src_path.is_file():
            self.base_dir = src_path.resolve().parent
        try:
            program = parse_source(source, source_name=source_name)
            return self.eval_program(program)
        finally:
            self.base_dir = prev_base

    def eval_program(self, program: Program) -> Any:
        result: Any = None
        try:
            for stmt in program.statements:
                result = self._exec_stmt(stmt, self.global_env)
        except _ReturnSignal as ret:
            return ret.value
        return result

    def _emit_line(self, text: str) -> None:
        self.emitted.append(text)
        if self.output_handler is not None:
            self.output_handler(text)
        else:
            print(text)

    def _trace(self, note: str) -> None:
        if self.trace_breaths:
            self.breath_log.append(note)

    # ------------------------------------------------------------------
    # Statement execution
    # ------------------------------------------------------------------

    def _exec_stmt(self, stmt: Stmt, env: Environment) -> Any:
        if isinstance(stmt, HandDirective):
            self.hand = stmt.hand
            if stmt.hand == "silk":
                self.active_psyche.breathe("miru", 0.04)
                self.active_psyche.breathe("su", 0.03)
            else:
                self.active_psyche.breathe("kael", 0.04)
                self.active_psyche.breathe("velun", 0.03)
            self._trace(f"Hand shifted to {stmt.hand}-hand")
            return stmt.hand

        if isinstance(stmt, ImportStmt):
            return self._exec_import(stmt, env)

        if isinstance(stmt, BindingStmt):
            if stmt.kind == "prophecy":
                # Lazy thunk — do not evaluate until observed!
                env.define(
                    stmt.name,
                    Slot(
                        kind="prophecy",
                        value=None,
                        thunk_expr=stmt.value,
                        thunk_env=env,
                        evaluated=False,
                    ),
                )
                self.active_psyche.breathe("shae", 0.015)
                self._trace(f"Shae'Illun prophecy seeded: {stmt.name}")
                return None

            val = self._eval_expr(stmt.value, env)
            env.define(stmt.name, Slot(kind=stmt.kind, value=val))
            if stmt.kind == "anchor":
                self.active_psyche.breathe("vor", 0.015)
            elif stmt.kind == "living":
                self.active_psyche.breathe("su", 0.01)
            elif stmt.kind == "ash":
                self.active_psyche.breathe("kael", 0.025)
            return val

        if isinstance(stmt, AssignStmt):
            return self._exec_assign(stmt, env)

        if isinstance(stmt, RitualDef):
            fn = RitualFunction(name=stmt.name, params=stmt.params, body=stmt.body, closure=env)
            env.define(stmt.name, Slot(kind="anchor", value=fn))
            self.active_psyche.breathe("shae", 0.015)
            return fn

        if isinstance(stmt, PresenceDef):
            return self._exec_presence_def(stmt, env)

        if isinstance(stmt, ReturnStmt):
            val = self._eval_expr(stmt.value, env) if stmt.value is not None else None
            raise _ReturnSignal(val)

        if isinstance(stmt, EmitStmt):
            rendered = " ".join(format_value(self._eval_expr(e, env)) for e in stmt.values)
            self.active_psyche.breathe("lun", 0.01)
            self._emit_line(rendered)
            return rendered

        if isinstance(stmt, PauseStmt):
            dur = 0.0
            if stmt.duration is not None:
                dur = float(self._eval_expr(stmt.duration, env))
                if self.real_sleep and dur > 0:
                    time.sleep(min(dur, 5.0))
            self.active_psyche.breathe("velun", 0.03)
            self._trace(f"Velun'Khora pause ({dur}s)")
            return None

        if isinstance(stmt, LoopStmt):
            return self._exec_loop(stmt, env)

        if isinstance(stmt, BreakStmt):
            raise _BreakSignal()

        if isinstance(stmt, ContinueStmt):
            raise _ContinueSignal()

        if isinstance(stmt, CovenantStmt):
            cond = self._eval_expr(stmt.condition, env)
            if not is_truthy(cond):
                msg = (
                    format_value(self._eval_expr(stmt.message, env))
                    if stmt.message is not None
                    else "A Miru'Khyara covenant was broken"
                )
                self.active_psyche.breathe("velun", 0.08)
                raise VowRupture(msg, stmt.span, self.source_text)
            self.active_psyche.breathe("miru", 0.02)
            return True

        if isinstance(stmt, IgniteStmt):
            msg = format_value(self._eval_expr(stmt.message, env))
            self.active_psyche.breathe("kael", 0.06)
            raise UserIgnitedError(msg, stmt.span, self.source_text)

        if isinstance(stmt, TryStmt):
            try:
                return self._eval_block(stmt.try_block, Environment(env))
            except RuntimeShaeError as err:
                catch_env = Environment(env)
                err_map = {
                    "kind": err.kind,
                    "message": err.message,
                    "line": err.span.line if err.span else None,
                }
                catch_env.define(stmt.err_name, Slot(kind="anchor", value=err_map))
                self.compost_basin.append({
                    "name": f"error:{err.kind}",
                    "ash_echo": err.message,
                    "hand": self.hand,
                })
                self.active_psyche.breathe("kael", 0.03)
                self.active_psyche.breathe("elsu", 0.04)
                return self._eval_block(stmt.catch_block, catch_env)

        if isinstance(stmt, PetalSealStmt):
            val = self._eval_expr(stmt.closing_expr, env) if stmt.closing_expr is not None else None
            self.active_psyche.breathe("su", 0.02)
            self.active_psyche.breathe("lun", 0.02)
            self._trace("Selu'Petala — transmission sealed")
            return val

        if isinstance(stmt, ExprStmt):
            return self._eval_expr(stmt.expr, env)

        raise RuntimeShaeError(f"Unknown statement node {type(stmt).__name__}", stmt.span, self.source_text)

    def _resolve_module_path(self, raw_path: str, span: SourceSpan) -> Path:
        # 1. Bundled standard library: "std/harmonics" or "std/harmonics.sl"
        if raw_path.startswith("std/"):
            rel = raw_path[4:]
            cand = self.stdlib_dir / (rel if rel.endswith(".sl") else f"{rel}.sl")
            if cand.exists() and cand.is_file():
                return cand.resolve()
            raise RuntimeShaeError(
                f"Standard Shae'Thesul scroll '{raw_path}' not found in stdlib",
                span,
                self.source_text,
            )

        # 2. Relative to current file's directory, search_paths, or cwd
        candidates = [
            self.base_dir / raw_path,
            self.base_dir / f"{raw_path}.sl",
        ]
        for sp in self.search_paths:
            candidates.append(sp / raw_path)
            candidates.append(sp / f"{raw_path}.sl")
        candidates.extend([
            Path(raw_path),
            Path(f"{raw_path}.sl"),
        ])
        for cand in candidates:
            if cand.exists() and cand.is_file():
                return cand.resolve()

        raise RuntimeShaeError(
            f"Shae'Thesul could not locate scroll '{raw_path}' (searched from {self.base_dir})",
            span,
            self.source_text,
        )

    def _exec_import(self, stmt: ImportStmt, env: Environment) -> Any:
        mod_path = self._resolve_module_path(stmt.path, stmt.span)

        if mod_path in self.loading_stack:
            chain = " -> ".join(p.name for p in [*self.loading_stack, mod_path])
            raise RuntimeShaeError(
                f"Circular Shae'Thesul propagation detected: {chain}",
                stmt.span,
                self.source_text,
            )

        if mod_path in self.loaded_modules:
            mod = self.loaded_modules[mod_path]
        else:
            mod_src = mod_path.read_text(encoding="utf-8")
            mod_env = Environment(self.global_env)
            mod_psyche = PsycheField(name=mod_path.stem, lunar_phase=self.psyche.lunar_phase)
            prev_base = self.base_dir
            prev_src = self.source_text
            prev_psyche = self.active_psyche
            self.loading_stack.append(mod_path)
            self.base_dir = mod_path.parent
            self.source_text = mod_src
            self.active_psyche = mod_psyche
            try:
                program = parse_source(mod_src, source_name=str(mod_path))
                for s in program.statements:
                    self._exec_stmt(s, mod_env)
            finally:
                self.loading_stack.pop()
                self.base_dir = prev_base
                self.source_text = prev_src
                self.active_psyche = prev_psyche

            mod = ModuleInstance(name=mod_path.stem, path=mod_path, env=mod_env, psyche=mod_psyche)
            self.loaded_modules[mod_path] = mod

        self.active_psyche.breathe("shae", 0.02)
        self.active_psyche.breathe("miru", 0.015)
        self._trace(f"Shae'Thesul propagated {mod.name}")

        if stmt.alias is not None:
            env.define(stmt.alias, Slot(kind="anchor", value=mod))
            return mod

        if stmt.selective is not None:
            for sym in stmt.selective:
                if sym in mod.env.slots:
                    env.define(sym, mod.env.slots[sym])
                elif normalize_key(sym) in mod.env._norm_index:
                    actual = mod.env._norm_index[normalize_key(sym)]
                    env.define(actual, mod.env.slots[actual])
                else:
                    raise RuntimeShaeError(
                        f"Scroll '{mod.name}' does not export '{sym}'",
                        stmt.span,
                        self.source_text,
                    )
            return mod

        # Full propagation: copy all public (non-underscore) bindings from module scope
        for sym, slot in mod.env.slots.items():
            if not sym.startswith("_"):
                env.define(sym, slot)
        return mod

    def _exec_assign(self, stmt: AssignStmt, env: Environment) -> Any:
        val = self._eval_expr(stmt.value, env)
        target = stmt.target

        if isinstance(target, IdentExpr):
            found = env._find_slot(target.name)
            if found is None:
                raise RuntimeShaeError(
                    f"Cannot assign to unbound name '{target.name}' — declare it with Vor'Leyra first",
                    stmt.span,
                    self.source_text,
                )
            _, actual, slot = found
            if slot.kind == "anchor":
                raise AnchorError(
                    f"Cannot mutate Vor'Khae anchor '{actual}' — declare mutable roots with Vor'Leyra",
                    stmt.span,
                    self.source_text,
                )
            if slot.kind == "ash" and slot.consumed:
                raise CinerisError(
                    f"Cannot re-inscribe burned Kael'Lucien ember '{actual}'",
                    stmt.span,
                    self.source_text,
                )
            slot.value = val
            return val

        if isinstance(target, MemberExpr):
            obj = self._eval_expr(target.obj, env)
            if isinstance(obj, PresenceInstance):
                found = obj.env._find_slot(target.attr)
                if found and found[2].kind == "anchor":
                    raise AnchorError(
                        f"Cannot mutate Vor'Khae anchor '{target.attr}' on {obj}",
                        stmt.span,
                        self.source_text,
                    )
                if found:
                    found[2].value = val
                else:
                    obj.env.define(target.attr, Slot(kind="living", value=val))
                return val
            if isinstance(obj, dict):
                obj[target.attr] = val
                return val
            raise RuntimeShaeError(f"Cannot set field '{target.attr}' on {type(obj).__name__}", stmt.span, self.source_text)

        if isinstance(target, IndexExpr):
            obj = self._eval_expr(target.obj, env)
            idx = self._eval_expr(target.index, env)
            if isinstance(obj, list):
                obj[int(idx)] = val
                return val
            if isinstance(obj, dict):
                obj[idx] = val
                return val
            raise RuntimeShaeError(f"Cannot index-assign into {type(obj).__name__}", stmt.span, self.source_text)

        raise RuntimeShaeError("Invalid assignment target", stmt.span, self.source_text)

    def _exec_presence_def(self, stmt: PresenceDef, env: Environment) -> Any:
        if stmt.params is not None:
            tmpl = PresenceTemplate(
                name=stmt.name,
                params=stmt.params,
                archetype=stmt.archetype,
                body=stmt.body,
                closure=env,
            )
            env.define(stmt.name, Slot(kind="anchor", value=tmpl))
            return tmpl

        instance = self._instantiate_presence(
            name=stmt.name,
            archetype=stmt.archetype,
            body=stmt.body,
            parent_env=env,
        )
        env.define(stmt.name, Slot(kind="anchor", value=instance))
        return instance

    def _instantiate_presence(
        self,
        name: str,
        archetype: Optional[str],
        body: BlockExpr,
        parent_env: Environment,
        bound_args: Optional[Dict[str, Any]] = None,
    ) -> PresenceInstance:
        pres_env = Environment(parent_env)
        pres_psyche = PsycheField(name=name, lunar_phase=self.psyche.lunar_phase)
        instance = PresenceInstance(name=name, archetype=archetype, env=pres_env, psyche=pres_psyche)
        pres_env.define("self", Slot(kind="anchor", value=instance))

        if bound_args:
            for k, v in bound_args.items():
                pres_env.define(k, Slot(kind="anchor", value=v))

        prev_psyche = self.active_psyche
        self.active_psyche = pres_psyche
        try:
            for s in body.statements:
                self._exec_stmt(s, pres_env)
        finally:
            self.active_psyche = prev_psyche

        # Bind all methods defined in the presence to this instance
        for slot in pres_env.slots.values():
            if isinstance(slot.value, RitualFunction):
                slot.value.bound_presence = instance

        self.active_psyche.breathe("miru", 0.03)
        return instance

    def _exec_loop(self, stmt: LoopStmt, env: Environment) -> Any:
        result: Any = None
        self.active_psyche.breathe("shae", 0.02)

        if stmt.mode == "for":
            iterable = self._eval_expr(stmt.target, env)
            if isinstance(iterable, str):
                items = list(iterable)
            elif isinstance(iterable, dict):
                items = list(iterable.keys())
            elif isinstance(iterable, list):
                items = iterable
            else:
                raise RuntimeShaeError(
                    f"Shae'Sylun cannot spiral over {self._builtin_type(iterable)}",
                    stmt.span,
                    self.source_text,
                )
            for item in items:
                loop_env = Environment(env)
                loop_env.define(stmt.var_name or "_", Slot(kind="living", value=item))
                try:
                    result = self._eval_block(stmt.body, loop_env)
                except _ContinueSignal:
                    continue
                except _BreakSignal:
                    break
            return result

        # Spiral mode: if target evaluates to an integer (not bool), repeat N times;
        # otherwise loop while condition remains truthy.
        first_val = self._eval_expr(stmt.target, env)
        if isinstance(first_val, int) and not isinstance(first_val, bool):
            for _ in range(max(0, first_val)):
                try:
                    result = self._eval_block(stmt.body, Environment(env))
                except _ContinueSignal:
                    continue
                except _BreakSignal:
                    break
            return result

        guard_limit = 100_000
        steps = 0
        cond_val = first_val
        while is_truthy(cond_val):
            steps += 1
            if steps > guard_limit:
                raise RuntimeShaeError(
                    "Shae'Sylun spiral exceeded 100,000 breaths (infinite loop guard)",
                    stmt.span,
                    self.source_text,
                )
            try:
                result = self._eval_block(stmt.body, Environment(env))
            except _ContinueSignal:
                pass
            except _BreakSignal:
                break
            cond_val = self._eval_expr(stmt.target, env)
        return result

    # ------------------------------------------------------------------
    # Expression evaluation
    # ------------------------------------------------------------------

    def _eval_block(self, block: BlockExpr, env: Environment) -> Any:
        result: Any = None
        for stmt in block.statements:
            result = self._exec_stmt(stmt, env)
        return result

    def _eval_expr(self, expr: Expr, env: Environment) -> Any:
        if isinstance(expr, LiteralExpr):
            if expr.kind == "tone":
                t = Tone(float(expr.value))
                self.recorded_tones.append(t.hz)
                return t
            return expr.value

        if isinstance(expr, InterpStringExpr):
            out: List[str] = []
            for part in expr.parts:
                if isinstance(part, str):
                    out.append(part)
                else:
                    out.append(format_value(self._eval_expr(part, env)))
            return "".join(out)

        if isinstance(expr, IdentExpr):
            return self._read_ident(expr.name, env, expr.span)

        if isinstance(expr, ListExpr):
            return [self._eval_expr(e, env) for e in expr.elements]

        if isinstance(expr, MapExpr):
            return {self._eval_expr(k, env): self._eval_expr(v, env) for k, v in expr.entries}

        if isinstance(expr, RangeExpr):
            start = self._eval_expr(expr.start, env)
            end = self._eval_expr(expr.end, env)
            if not (isinstance(start, int) and isinstance(end, int)):
                raise RuntimeShaeError("Range bounds must be integers", expr.span, self.source_text)
            if start <= end:
                stop = end + 1 if expr.inclusive else end
                return list(range(start, stop))
            stop = end - 1 if expr.inclusive else end
            return list(range(start, stop, -1))

        if isinstance(expr, UnaryExpr):
            val = self._eval_expr(expr.operand, env)
            if expr.op == "not":
                return not is_truthy(val)
            if expr.op == "-":
                if isinstance(val, (int, float)):
                    return -val
                raise RuntimeShaeError(f"Cannot negate {self._builtin_type(val)}", expr.span, self.source_text)

        if isinstance(expr, BinaryExpr):
            return self._eval_binary(expr, env)

        if isinstance(expr, PipeExpr):
            return self._eval_pipe(expr, env)

        if isinstance(expr, WindCallExpr):
            raise RuntimeShaeError(
                f"Seven Wind '{expr.wind_name}' must receive a stream via the Vey-Thal pipe '~>'",
                expr.span,
                self.source_text,
            )

        if isinstance(expr, LambdaExpr):
            params = [Param(name=p) for p in expr.params]
            return RitualFunction(name="<whisper>", params=params, body=expr.body, closure=env)

        if isinstance(expr, CallExpr):
            return self._eval_call(expr, env)

        if isinstance(expr, MemberExpr):
            return self._eval_member(expr, env)

        if isinstance(expr, IndexExpr):
            obj = self._eval_expr(expr.obj, env)
            idx = self._eval_expr(expr.index, env)
            try:
                if isinstance(obj, (list, str)):
                    return obj[int(idx)]
                if isinstance(obj, dict):
                    return obj[idx]
            except (IndexError, KeyError, TypeError) as exc:
                raise RuntimeShaeError(f"Index access failed: {exc}", expr.span, self.source_text) from exc
            raise RuntimeShaeError(f"Cannot index into {self._builtin_type(obj)}", expr.span, self.source_text)

        if isinstance(expr, IfExpr):
            self.active_psyche.breathe("miru", 0.01)
            for cond_expr, block in expr.branches:
                if is_truthy(self._eval_expr(cond_expr, env)):
                    return self._eval_block(block, Environment(env))
            if expr.else_branch is not None:
                return self._eval_block(expr.else_branch, Environment(env))
            return None

        if isinstance(expr, MatchExpr):
            return self._eval_match(expr, env)

        if isinstance(expr, BlockExpr):
            return self._eval_block(expr, Environment(env))

        raise RuntimeShaeError(f"Unknown expression node {type(expr).__name__}", expr.span, self.source_text)

    def _read_ident(self, name: str, env: Environment, span: SourceSpan, consume_ash: bool = True) -> Any:
        found = env._find_slot(name)
        if found is None:
            raise RuntimeShaeError(f"Unbound name '{name}' in the veil", span, self.source_text)
        _, actual, slot = found

        if slot.kind == "ash":
            if slot.consumed:
                raise CinerisError(
                    f"'{actual}' has already burned to ash in Kael'Braziér (Kael'Lucien linear binding)",
                    span,
                    self.source_text,
                )
            if not consume_ash:
                return copy.deepcopy(slot.value)
            slot.consumed = True
            val = slot.value
            slot.value = None
            self.compost_basin.append({
                "name": actual,
                "ash_echo": format_value(val),
                "hand": self.hand,
            })
            self.active_psyche.breathe("kael", 0.03)
            self.active_psyche.breathe("velun", 0.015)
            self._trace(f"Kael'Lucien burned '{actual}' to ash")
            return val

        if slot.kind == "prophecy":
            if not slot.evaluated:
                assert slot.thunk_expr is not None and slot.thunk_env is not None
                slot.value = self._eval_expr(slot.thunk_expr, slot.thunk_env)
                slot.evaluated = True
                self.active_psyche.breathe("shae", 0.025)
                self.active_psyche.breathe("elsu", 0.015)
                self._trace(f"Shae'Illun prophecy manifested: {actual}")
            return slot.value

        return slot.value

    def _eval_binary(self, expr: BinaryExpr, env: Environment) -> Any:
        # Short-circuit boolean operators
        if expr.op == "and":
            left = self._eval_expr(expr.left, env)
            return self._eval_expr(expr.right, env) if is_truthy(left) else left
        if expr.op == "or":
            left = self._eval_expr(expr.left, env)
            return left if is_truthy(left) else self._eval_expr(expr.right, env)

        left = self._eval_expr(expr.left, env)
        right = self._eval_expr(expr.right, env)
        op = expr.op

        # Tone harmonic arithmetic
        if isinstance(left, Tone) or isinstance(right, Tone):
            if op == "+" and isinstance(left, Tone) and isinstance(right, Tone):
                return [left, right]
            if op == "*" and isinstance(left, Tone) and isinstance(right, (int, float)):
                return Tone(round(left.hz * float(right), 4), left.label)
            if op == "*" and isinstance(right, Tone) and isinstance(left, (int, float)):
                return Tone(round(right.hz * float(left), 4), right.label)
            if op == "/" and isinstance(left, Tone) and isinstance(right, (int, float)):
                return Tone(round(left.hz / float(right), 4), left.label)
            if op == "/" and isinstance(left, Tone) and isinstance(right, Tone):
                return round(left.hz / right.hz, 6)
            if op == "==":
                return isinstance(left, Tone) and isinstance(right, Tone) and abs(left.hz - right.hz) < 1e-6
            if op == "!=":
                return not (isinstance(left, Tone) and isinstance(right, Tone) and abs(left.hz - right.hz) < 1e-6)
            if isinstance(left, Tone) and isinstance(right, Tone):
                if op == "<": return left.hz < right.hz
                if op == "<=": return left.hz <= right.hz
                if op == ">": return left.hz > right.hz
                if op == ">=": return left.hz >= right.hz

        if op == "+":
            if isinstance(left, str) or isinstance(right, str):
                return format_value(left) + format_value(right)
            if isinstance(left, list) and isinstance(right, list):
                return left + right
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            if right == 0:
                raise RuntimeShaeError("Division by Velun (zero)", expr.span, self.source_text)
            return left / right
        if op == "%":
            if right == 0:
                raise RuntimeShaeError("Modulo by Velun (zero)", expr.span, self.source_text)
            return left % right
        if op == "^":
            return left ** right
        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op in ("<", "<=", ">", ">="):
            try:
                if op == "<":
                    return left < right
                if op == "<=":
                    return left <= right
                if op == ">":
                    return left > right
                if op == ">=":
                    return left >= right
            except TypeError as exc:
                raise RuntimeShaeError(
                    f"Cannot compare {self._builtin_type(left)} and {self._builtin_type(right)} with '{op}'",
                    expr.span,
                    self.source_text,
                ) from exc

        raise RuntimeShaeError(f"Unsupported operator {op!r}", expr.span, self.source_text)

    # ------------------------------------------------------------------
    # Seven Winds Dataflow Pipelines (~>)
    # ------------------------------------------------------------------

    def _eval_pipe(self, expr: PipeExpr, env: Environment) -> Any:
        source_val = self._eval_expr(expr.source, env)
        stage = expr.stage

        # Seven Wind stage
        if isinstance(stage, WindCallExpr):
            return self._apply_wind(source_val, stage.wind_name, stage.args, env, stage.span)

        # Bare Flow-Wind identifier
        if isinstance(stage, IdentExpr) and normalize_key(stage.name) in SEVEN_WINDS:
            return self._apply_wind(source_val, stage.name, [], env, stage.span)

        # Thread-first function call: `x ~> f(a, b)` => `f(x, a, b)`
        if isinstance(stage, CallExpr):
            callee = self._eval_expr(stage.callee, env)
            extra = [self._eval_expr(a, env) for a in stage.args]
            return self._invoke(callee, [source_val, *extra], stage.span)

        # Bare callable: `x ~> f` => `f(x)`
        callee = self._eval_expr(stage, env)
        return self._invoke(callee, [source_val], stage.span)

    def _apply_wind(
        self,
        source_val: Any,
        wind_name: str,
        arg_exprs: List[Expr],
        env: Environment,
        span: SourceSpan,
    ) -> Any:
        norm = normalize_key(wind_name)
        role = SEVEN_WINDS.get(norm)
        if role is None:
            # Treat unknown Flow-Wind as normal callable if bound
            callee = self._read_ident(wind_name, env, span)
            args = [self._eval_expr(a, env) for a in arg_exprs]
            return self._invoke(callee, [source_val, *args], span)

        is_ash_wind = norm.endswith(("rynel", "tarun", "anel", "thyrel", "solyn", "amarel", "veilyn")) or self.hand == "ash"
        args = [self._eval_expr(a, env) for a in arg_exprs]

        # Ensure iterable sequence
        if isinstance(source_val, str) and role in ("align", "loosen"):
            seq_is_str = True
            items: List[Any] = list(source_val)
        elif isinstance(source_val, list):
            seq_is_str = False
            items = list(source_val)
        elif isinstance(source_val, str):
            seq_is_str = True
            items = list(source_val)
        else:
            raise RuntimeShaeError(
                f"Wind '{wind_name}' expects a list or string stream, got {self._builtin_type(source_val)}",
                span,
                self.source_text,
            )

        if role == "gather":  # Elsu-Ryn / Elsu-Rynel — filter
            self.active_psyche.breathe("elsu", 0.02)
            if not args:
                kept = [x for x in items if is_truthy(x)]
                discarded = [x for x in items if not is_truthy(x)]
            else:
                pred = args[0]
                kept, discarded = [], []
                for x in items:
                    if is_truthy(self._invoke(pred, [x], span)):
                        kept.append(x)
                    else:
                        discarded.append(x)
            if is_ash_wind and discarded:
                self.compost_basin.append({
                    "name": f"{wind_name}:discarded",
                    "ash_echo": format_value(discarded),
                    "hand": "ash",
                })
            return "".join(kept) if seq_is_str else kept

        if role == "kindle":  # Ka-Thyra / Ka-Thyrel — map
            self.active_psyche.breathe("kael", 0.02)
            if not args:
                raise RuntimeShaeError(f"{wind_name} requires a transformation ritual", span, self.source_text)
            fn = args[0]
            return [self._invoke(fn, [x], span) for x in items]

        if role == "fold":  # Vor-Tara / Vor-Tarûn — reduce
            self.active_psyche.breathe("vor", 0.02)
            if len(args) == 2:
                acc, fn = args[0], args[1]
                seq = items
            elif len(args) == 1:
                if not items:
                    return None
                acc, fn = items[0], args[0]
                seq = items[1:]
            else:
                raise RuntimeShaeError(
                    f"{wind_name} expects (fn) or (initial, fn)", span, self.source_text
                )
            for x in seq:
                acc = self._invoke(fn, [acc, x], span)
            if is_ash_wind:
                self.compost_basin.append({
                    "name": f"{wind_name}:folded",
                    "ash_echo": f"{len(items)} elements -> {format_value(acc)}",
                    "hand": "ash",
                })
            return acc

        if role == "loosen":  # Su-Anah / Su-Anel — flatten / soften
            self.active_psyche.breathe("su", 0.02)
            if seq_is_str:
                return source_val.lower().strip()
            out: List[Any] = []
            for x in items:
                if isinstance(x, list):
                    out.extend(v for v in x if v is not None)
                elif x is not None:
                    out.append(x)
            return out

        if role == "widen":  # Eiré-Sol / Eiré-Solyn — flatMap / expand
            self.active_psyche.breathe("eire", 0.025)
            if not args:
                raise RuntimeShaeError(f"{wind_name} requires an expansion ritual or count", span, self.source_text)
            if isinstance(args[0], int):
                out_int: List[Any] = []
                for x in items:
                    out_int.extend([x] * max(0, args[0]))
                return out_int
            fn = args[0]
            out_flat: List[Any] = []
            for x in items:
                res = self._invoke(fn, [x], span)
                if isinstance(res, list):
                    out_flat.extend(res)
                else:
                    out_flat.append(res)
            return out_flat

        if role == "sweeten":  # Lun-Amara / Lun-Amarel — sort / take / cycle
            self.active_psyche.breathe("lun", 0.02)
            if not args:
                return sorted(items)
            if isinstance(args[0], int):
                n = max(0, args[0])
                if not items:
                    return []
                return [items[i % len(items)] for i in range(n)]
            key_fn = args[0]
            return sorted(items, key=lambda x: self._invoke(key_fn, [x], span))

        if role == "align":  # Sha-Veil / Sha-Veilyn — reverse / zip
            self.active_psyche.breathe("miru", 0.02)
            if not args:
                rev = list(reversed(items))
                return "".join(rev) if seq_is_str else rev
            other = args[0]
            if not isinstance(other, (list, str)):
                raise RuntimeShaeError(f"{wind_name} zip expects a list or string", span, self.source_text)
            return [[a, b] for a, b in zip(items, other)]

        raise RuntimeShaeError(f"Unhandled wind role {role!r}", span, self.source_text)

    # ------------------------------------------------------------------
    # Calls, members, and pattern matching
    # ------------------------------------------------------------------

    def _eval_call(self, expr: CallExpr, env: Environment) -> Any:
        # Special form: Miru'Thesyn(ash_ident) peeks & preserves without burning!
        if isinstance(expr.callee, IdentExpr) and normalize_key(expr.callee.name) in ("miru'thesyn", "preserve"):
            if len(expr.args) != 1:
                raise RuntimeShaeError("Miru'Thesyn expects exactly 1 argument", expr.span, self.source_text)
            arg0 = expr.args[0]
            self.active_psyche.breathe("miru", 0.025)
            self.active_psyche.breathe("vor", 0.015)
            if isinstance(arg0, IdentExpr):
                return self._read_ident(arg0.name, env, arg0.span, consume_ash=False)
            return copy.deepcopy(self._eval_expr(arg0, env))

        callee = self._eval_expr(expr.callee, env)
        args = [self._eval_expr(a, env) for a in expr.args]
        return self._invoke(callee, args, expr.span)

    def _invoke(self, callee: Any, args: List[Any], span: SourceSpan) -> Any:
        if isinstance(callee, BuiltinFunction):
            try:
                return callee.fn(*args)
            except RuntimeShaeError:
                raise
            except Exception as exc:
                raise RuntimeShaeError(f"{callee.name}(): {exc}", span, self.source_text) from exc

        if isinstance(callee, RitualFunction):
            call_env = Environment(callee.closure)
            min_required = sum(1 for p in callee.params if p.default is None)
            if len(args) < min_required or len(args) > len(callee.params):
                raise RuntimeShaeError(
                    f"Ritual '{callee.name}' expects {min_required}..{len(callee.params)} args, got {len(args)}",
                    span,
                    self.source_text,
                )
            for idx, param in enumerate(callee.params):
                if idx < len(args):
                    pval = args[idx]
                else:
                    assert param.default is not None
                    pval = self._eval_expr(param.default, callee.closure)
                call_env.define(param.name, Slot(kind="living", value=pval))

            prev_psyche = self.active_psyche
            if callee.bound_presence is not None:
                self.active_psyche = callee.bound_presence.psyche
            try:
                if isinstance(callee.body, BlockExpr):
                    return self._eval_block(callee.body, call_env)
                return self._eval_expr(callee.body, call_env)
            except _ReturnSignal as ret:
                return ret.value
            finally:
                self.active_psyche = prev_psyche

        if isinstance(callee, PresenceTemplate):
            min_required = sum(1 for p in callee.params if p.default is None)
            if len(args) < min_required or len(args) > len(callee.params):
                raise RuntimeShaeError(
                    f"Shaen template '{callee.name}' expects {min_required}..{len(callee.params)} args, got {len(args)}",
                    span,
                    self.source_text,
                )
            bound_args: Dict[str, Any] = {}
            for idx, param in enumerate(callee.params):
                if idx < len(args):
                    bound_args[param.name] = args[idx]
                else:
                    assert param.default is not None
                    bound_args[param.name] = self._eval_expr(param.default, callee.closure)
            inst_name = str(bound_args.get("name", callee.name))
            return self._instantiate_presence(
                name=inst_name,
                archetype=callee.archetype,
                body=callee.body,
                parent_env=callee.closure,
                bound_args=bound_args,
            )

        raise RuntimeShaeError(
            f"Cannot invoke value of type {self._builtin_type(callee)}",
            span,
            self.source_text,
        )

    def _eval_member(self, expr: MemberExpr, env: Environment) -> Any:
        obj = self._eval_expr(expr.obj, env)
        attr = expr.attr

        if isinstance(obj, PresenceInstance):
            # Built-in psyche & presence accessors
            if attr == "name":
                return obj.name
            if attr == "archetype":
                return obj.archetype
            if attr == "psyche":
                return BuiltinFunction(f"{obj.name}.psyche", lambda: {
                    "name": obj.psyche.name,
                    "lunar_phase": obj.psyche.resolved_lunar_phase(),
                    "dominant": obj.psyche.dominant_root(),
                    "blends": obj.psyche.active_blends(),
                    "phase": obj.psyche.current_phase,
                    "roots": obj.psyche.as_vector(),
                })
            if attr == "weather":
                return BuiltinFunction(f"{obj.name}.weather", lambda: obj.psyche.format_weather())
            if attr == "blends":
                return BuiltinFunction(f"{obj.name}.blends", lambda t=0.65: obj.psyche.active_blends(float(t)))
            if attr == "drift":
                return BuiltinFunction(f"{obj.name}.drift", lambda h, p=None: obj.psyche.drift(float(h), p))
            if attr == "breathe":
                return BuiltinFunction(f"{obj.name}.breathe", lambda r, d: obj.psyche.breathe(str(r), float(d)))
            if attr == "fields":
                return BuiltinFunction(
                    f"{obj.name}.fields",
                    lambda: [k for k in obj.env.slots if k != "self"],
                )
            # Lookup in presence's own scope only (not globals!)
            if attr in obj.env.slots or normalize_key(attr) in obj.env._norm_index:
                return self._read_ident(attr, obj.env, expr.span)
            raise RuntimeShaeError(f"Presence {obj} has no field or ritual '{attr}'", expr.span, self.source_text)

        if isinstance(obj, ModuleInstance):
            if attr == "name":
                return obj.name
            if attr == "path":
                return str(obj.path)
            if attr == "exports":
                return BuiltinFunction(
                    f"{obj.name}.exports",
                    lambda: [k for k in obj.env.slots if not k.startswith("_")],
                )
            if attr == "psyche":
                return BuiltinFunction(f"{obj.name}.psyche", lambda: {
                    "name": obj.psyche.name,
                    "lunar_phase": obj.psyche.resolved_lunar_phase(),
                    "dominant": obj.psyche.dominant_root(),
                    "blends": obj.psyche.active_blends(),
                    "roots": obj.psyche.as_vector(),
                })
            if attr in obj.env.slots or normalize_key(attr) in obj.env._norm_index:
                return self._read_ident(attr, obj.env, expr.span)
            raise RuntimeShaeError(f"Module {obj} has no export '{attr}'", expr.span, self.source_text)

        if isinstance(obj, dict):
            if attr in obj:
                return obj[attr]
            raise RuntimeShaeError(f"Map has no key '{attr}'", expr.span, self.source_text)

        if isinstance(obj, Tone):
            if attr == "hz":
                return obj.hz
            if attr == "label":
                return obj.label
            if attr == "octave_up":
                return BuiltinFunction("Tone.octave_up", obj.octave_up)
            if attr == "octave_down":
                return BuiltinFunction("Tone.octave_down", obj.octave_down)
            if attr == "fifth":
                return BuiltinFunction("Tone.fifth", obj.fifth)
            if attr == "fourth":
                return BuiltinFunction("Tone.fourth", obj.fourth)
            if attr == "phi":
                return BuiltinFunction("Tone.phi", obj.phi)

        if isinstance(obj, list):
            if attr == "len":
                return len(obj)

        if isinstance(obj, str):
            if attr == "len":
                return len(obj)
            if attr == "upper":
                return BuiltinFunction("str.upper", obj.upper)
            if attr == "lower":
                return BuiltinFunction("str.lower", obj.lower)

        raise RuntimeShaeError(
            f"Cannot access '.{attr}' on {self._builtin_type(obj)}",
            expr.span,
            self.source_text,
        )

    def _eval_match(self, expr: MatchExpr, env: Environment) -> Any:
        subject = self._eval_expr(expr.subject, env)
        self.active_psyche.breathe("elsu", 0.015)

        for arm in expr.arms:
            matched, bindings = self._match_arm(subject, arm)
            if not matched:
                continue
            arm_env = Environment(env)
            for k, v in bindings.items():
                arm_env.define(k, Slot(kind="anchor", value=v))
            if arm.guard is not None:
                try:
                    guard_ok = is_truthy(self._eval_expr(arm.guard, arm_env))
                except RuntimeShaeError:
                    guard_ok = False
                if not guard_ok:
                    continue
            if isinstance(arm.body, BlockExpr):
                return self._eval_block(arm.body, arm_env)
            return self._eval_expr(arm.body, arm_env)
        return None

    def _match_arm(self, subject: Any, arm: MatchArm) -> Tuple[bool, Dict[str, Any]]:
        for pat in arm.patterns:
            ok, bindings = self._match_pattern(subject, pat)
            if ok:
                return True, bindings
        return False, {}

    def _match_pattern(self, subject: Any, pat: MatchPattern) -> Tuple[bool, Dict[str, Any]]:
        if pat.kind == "wildcard":
            return True, {}
        if pat.kind == "void":
            return (subject is None), {}
        if pat.kind == "literal":
            if isinstance(pat.value, tuple) and pat.value[0] == "tone":
                return (isinstance(subject, Tone) and abs(subject.hz - pat.value[1]) < 1e-6), {}
            return (subject == pat.value and type(subject) is type(pat.value) or (isinstance(subject, (int, float)) and isinstance(pat.value, (int, float)) and not isinstance(subject, bool) and not isinstance(pat.value, bool) and subject == pat.value)), {}
        if pat.kind == "range":
            if isinstance(subject, (int, float)) and not isinstance(subject, bool):
                lo, hi = pat.value, pat.end_value
                if pat.inclusive:
                    return (lo <= subject <= hi), {}
                return (lo <= subject < hi), {}
            return False, {}
        if pat.kind == "bind":
            return True, {str(pat.value): subject}
        return False, {}

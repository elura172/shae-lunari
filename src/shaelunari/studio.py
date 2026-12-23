"""
Shae'Lunari Veil Studio — Live Browser Playground & Real-Time Selu'Shae Calligrapher.

Zero external dependencies (pure Python stdlib `http.server`).
Provides:
  - Live as-you-type Selu'Shae calligraphic SVG rendering (Silk-Hand / Ash-Hand,
    Vertical Veil / Horizon Thread)
  - Full code execution with Nine-Root emotional weather bars, Dyadic Blends,
    Kael'Braziér compost ledger, OSC packet telemetry, and glyph lexicon breakdown
  - Built-in Web Audio API harmonic sound-form synthesizer matching Silk & Ash timbres
"""

from __future__ import annotations

import json
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .errors import ShaeLunariError
from .evaluator import ShaeLunariRuntime, format_value
from .psyche import LUNAR_GLYPHS, LUNAR_PHASES, compute_lunar_phase
from .roots import PSYCHE_ROOTS, RADICALS
from .script_svg import extract_glyphs_from_source, render_source_svg


def _find_examples_dir() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent.parent.parent, Path.cwd()]:
        cand = parent / "examples"
        if cand.is_dir():
            return cand
    return Path.cwd()


def _load_examples(examples_dir: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    demos_dir = examples_dir.parent / "demos"
    if demos_dir.is_dir():
        for p in sorted(demos_dir.glob("*.sl")):
            if p.stem.endswith("_voices"):
                continue
            items.append({
                "id": f"demo_{p.stem}",
                "label": f"★ Demo · {p.stem.replace('_', ' ').title()}",
                "path": str(p),
                "source": p.read_text(encoding="utf-8"),
            })
    if examples_dir.is_dir():
        for p in sorted(examples_dir.glob("*.sl")):
            items.append({
                "id": p.stem,
                "label": p.stem.replace("_", " ").title(),
                "path": str(p),
                "source": p.read_text(encoding="utf-8"),
            })
    return items


def execute_studio_payload(payload: Dict[str, Any], examples_dir: Path) -> Dict[str, Any]:
    source = str(payload.get("source", ""))
    hand = str(payload.get("hand", "silk"))
    if hand not in ("silk", "ash"):
        hand = "silk"
    layout = str(payload.get("layout", "veil"))
    if layout not in ("veil", "horizon"):
        layout = "veil"
    lunar_phase = payload.get("lunar_phase") or None
    if lunar_phase in ("auto", ""):
        lunar_phase = None
    osc_live = bool(payload.get("osc_live", False))

    demos_dir = examples_dir.parent / "demos"
    search_paths = [p for p in (demos_dir, examples_dir) if p.is_dir()]
    rt = ShaeLunariRuntime(
        lunar_phase=lunar_phase,
        output_handler=lambda _: None,
        base_dir=examples_dir,
        search_paths=search_paths,
        osc_dry_run=not osc_live,
        trace_breaths=True,
    )
    rt.hand = hand

    ok = True
    error_text = ""
    result_text = ""
    try:
        res = rt.run(source, source_name="<studio>")
        if res is not None:
            result_text = format_value(res)
    except ShaeLunariError as err:
        ok = False
        error_text = err.format_diagnostic()
    except Exception as exc:
        ok = False
        error_text = f"[Velun'Rupture] {exc}"

    glyphs, detected_hand = extract_glyphs_from_source(source)
    svg_hand = hand or detected_hand or "silk"
    svg = render_source_svg(
        source,
        hand=svg_hand,
        layout=layout,
        title="SELU'SHAE — LIVE STUDIO INSCRIPTION",
    )

    # Deduplicated playable frequency chord (preserve order, cap at 8 voices)
    seen_hz: List[float] = []
    for hz in rt.recorded_tones:
        r_hz = round(float(hz), 2)
        if r_hz not in seen_hz:
            seen_hz.append(r_hz)
    if not seen_hz:
        # Derive gentle 3-note chord from top 3 active roots
        top_roots = sorted(PSYCHE_ROOTS, key=lambda r: rt.psyche.get(r), reverse=True)[:3]
        seen_hz = [RADICALS[r].frequency_hz for r in top_roots]

    phase_name = rt.psyche.resolved_lunar_phase()
    return {
        "ok": ok,
        "output": rt.emitted,
        "result": result_text,
        "error": error_text,
        "hand": rt.hand,
        "svg": svg,
        "tones": seen_hz[:8],
        "psyche": {
            "name": rt.psyche.name,
            "lunar_phase": phase_name,
            "lunar_glyph": LUNAR_GLYPHS.get(phase_name, "🌙"),
            "dominant": rt.psyche.dominant_root(),
            "phase": rt.psyche.current_phase,
            "breaths": rt.psyche.breath_count,
            "blends": rt.psyche.active_blends(),
            "transitions": rt.psyche.transition_history,
            "roots": rt.psyche.as_vector(),
        },
        "compost": rt.compost_basin,
        "osc_events": [e.to_dict() for e in rt.osc.events],
        "glyphs": [g.to_dict() for g in glyphs[:36]],
    }


def inscribe_studio_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    source = str(payload.get("source", ""))
    hand = str(payload.get("hand", "silk"))
    if hand not in ("silk", "ash"):
        hand = "silk"
    layout = str(payload.get("layout", "veil"))
    if layout not in ("veil", "horizon"):
        layout = "veil"
    title = str(payload.get("title", "SELU'SHAE — LIVE STUDIO INSCRIPTION"))
    try:
        glyphs, _ = extract_glyphs_from_source(source)
        svg = render_source_svg(source, hand=hand, layout=layout, title=title)
        return {
            "ok": True,
            "svg": svg,
            "glyph_count": len(glyphs),
            "glyphs": [g.to_dict() for g in glyphs[:36]],
        }
    except ShaeLunariError as err:
        return {"ok": False, "error": err.format_diagnostic(), "svg": "", "glyphs": []}


STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="en" data-hand="silk">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Shae'Lunari — Veil Studio</title>
<style>
  :root {
    --bg: #070a12;
    --surface: #0e1320;
    --surface-2: #141b2d;
    --border: #232f4a;
    --text: #e8f0f8;
    --muted: #8494b2;
    --accent: #f3a6b8;
    --gold: #ebc87e;
    --radius: 12px;
    --radius-sm: 8px;
    --font-serif: "Iowan Old Style", "Palatino Linotype", "Georgia", serif;
    --font-mono: "SF Mono", "JetBrains Mono", "Menlo", monospace;
    --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", sans-serif;
  }
  html[data-hand="ash"] {
    --bg: #0b0808;
    --surface: #141010;
    --surface-2: #1d1615;
    --border: #3a2a26;
    --text: #e6dcd4;
    --muted: #9b8880;
    --accent: #e17055;
    --gold: #f0be6f;
    --radius: 3px;
    --radius-sm: 2px;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    background: var(--bg); color: var(--text);
    font-family: var(--font-sans);
    transition: background 0.35s ease, color 0.35s ease;
  }
  .shell {
    display: grid;
    grid-template-rows: 56px 1fr;
    height: 100vh;
  }
  header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 20px;
    border-bottom: 1px solid var(--border);
    background: var(--surface);
    gap: 14px;
  }
  .brand {
    display: flex; align-items: baseline; gap: 10px;
    white-space: nowrap;
  }
  .brand h1 {
    margin: 0; font-family: var(--font-serif); font-size: 18px;
    letter-spacing: 0.08em; font-weight: 500;
  }
  .brand span {
    font-size: 11px; color: var(--muted); letter-spacing: 0.14em; text-transform: uppercase;
  }
  .controls {
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
  }
  select, button {
    font-family: var(--font-sans); font-size: 12px;
    background: var(--surface-2); color: var(--text);
    border: 1px solid var(--border); border-radius: var(--radius-sm);
    padding: 6px 11px; cursor: pointer;
    transition: border-color 0.2s, background 0.2s, transform 0.1s;
  }
  select:hover, button:hover { border-color: var(--accent); }
  button:active { transform: scale(0.98); }
  button.primary {
    background: var(--accent); color: #0a0b10; border-color: var(--accent);
    font-weight: 600;
  }
  button.active-toggle {
    border-color: var(--gold); color: var(--gold);
  }
  .seg {
    display: inline-flex; border: 1px solid var(--border);
    border-radius: var(--radius-sm); overflow: hidden;
  }
  .seg button {
    border: none; border-radius: 0; background: transparent;
    padding: 6px 10px; color: var(--muted);
  }
  .seg button.active {
    background: var(--surface-2); color: var(--gold);
  }
  main {
    display: grid;
    grid-template-columns: minmax(380px, 1.05fr) minmax(420px, 1fr);
    min-height: 0;
  }
  .pane-left {
    display: flex; flex-direction: column;
    border-right: 1px solid var(--border);
    min-height: 0;
  }
  .glyph-bar {
    display: flex; align-items: center; gap: 6px; padding: 8px 14px;
    border-bottom: 1px solid var(--border);
    background: var(--surface);
    overflow-x: auto;
  }
  .glyph-bar .lbl {
    font-size: 10px; text-transform: uppercase; letter-spacing: 0.12em;
    color: var(--muted); margin-right: 4px; white-space: nowrap;
  }
  .glyph-chip {
    font-family: var(--font-mono); font-size: 11px;
    padding: 3px 8px; border-radius: var(--radius-sm);
    background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
    white-space: nowrap;
  }
  .editor-wrap {
    position: relative; flex: 1; display: flex; min-height: 0;
  }
  textarea#code {
    width: 100%; height: 100%; resize: none; border: none; outline: none;
    padding: 18px 20px;
    background: var(--bg); color: var(--text);
    font-family: var(--font-mono); font-size: 13.5px; line-height: 1.65;
    tab-size: 4;
  }
  .status-strip {
    display: flex; align-items: center; justify-content: space-between;
    padding: 7px 16px; border-top: 1px solid var(--border);
    background: var(--surface); font-size: 11.5px; color: var(--muted);
  }
  .pane-right {
    display: grid;
    grid-template-rows: 1.15fr 0.85fr;
    min-height: 0;
  }
  .svg-stage {
    display: flex; flex-direction: column;
    border-bottom: 1px solid var(--border);
    min-height: 0;
  }
  .panel-head {
    display: flex; align-items: center; justify-content: space-between;
    padding: 8px 16px; background: var(--surface);
    border-bottom: 1px solid var(--border);
    font-size: 11px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted);
  }
  .svg-viewport {
    flex: 1; overflow: auto; display: flex; align-items: flex-start; justify-content: center;
    padding: 16px; background: var(--bg);
  }
  .svg-viewport svg {
    max-width: 100%; height: auto;
    border-radius: var(--radius);
    box-shadow: 0 14px 40px rgba(0,0,0,0.45);
  }
  .telemetry {
    display: flex; flex-direction: column; min-height: 0; background: var(--surface);
  }
  .tabs {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 12px; border-bottom: 1px solid var(--border);
  }
  .tab-group { display: flex; gap: 4px; }
  .tab-btn {
    border: none; background: transparent; border-radius: 0;
    padding: 10px 12px; font-size: 11.5px; letter-spacing: 0.06em;
    color: var(--muted); border-bottom: 2px solid transparent;
  }
  .tab-btn.active { color: var(--text); border-bottom-color: var(--accent); }
  .tab-body {
    flex: 1; overflow: auto; padding: 14px 18px;
    font-family: var(--font-mono); font-size: 12.5px; line-height: 1.6;
  }
  .out-line { white-space: pre-wrap; margin: 0 0 2px 0; }
  .out-err {
    white-space: pre-wrap; color: #ff8b7b;
    background: rgba(225, 112, 85, 0.1); border-left: 3px solid #e17055;
    padding: 10px 12px; border-radius: var(--radius-sm);
  }
  .out-res {
    margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--border);
    color: var(--gold);
  }
  .weather-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 8px 16px; margin-top: 10px;
  }
  .root-row { display: flex; flex-direction: column; gap: 3px; }
  .root-meta { display: flex; justify-content: space-between; font-size: 11.5px; }
  .root-track {
    height: 6px; border-radius: 99px; background: var(--bg); overflow: hidden;
  }
  .root-fill {
    height: 100%; border-radius: 99px; transition: width 0.35s ease;
  }
  .pill {
    display: inline-block; padding: 2px 9px; margin: 4px 6px 0 0;
    border-radius: 99px; font-size: 11px;
    border: 1px solid var(--gold); color: var(--gold);
  }
  table.lex-tbl {
    width: 100%; border-collapse: collapse; font-size: 11.5px;
  }
  table.lex-tbl th, table.lex-tbl td {
    text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border);
  }
  table.lex-tbl th { color: var(--muted); font-weight: 500; }
  .swatch {
    display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px;
    vertical-align: middle;
  }
  @media (max-width: 920px) {
    main { grid-template-columns: 1fr; grid-template-rows: 1fr 1fr; }
    .pane-left { border-right: none; border-bottom: 1px solid var(--border); }
  }
</style>
</head>
<body>
<div class="shell">
  <header>
    <div class="brand">
      <h1>⟁ Shae'Lunari</h1>
      <span>Veil Studio</span>
    </div>
    <div class="controls">
      <select id="exampleSelect" title="Load Example Scroll"></select>
      <div class="seg" role="group" aria-label="Calligraphic Hand">
        <button id="btnSilk" class="active" onclick="setHand('silk')">Silk-Hand</button>
        <button id="btnAsh" onclick="setHand('ash')">Ash-Hand</button>
      </div>
      <div class="seg" role="group" aria-label="Spatial Layout">
        <button id="btnVeil" class="active" onclick="setLayout('veil')">Vertical Veil</button>
        <button id="btnHorizon" onclick="setLayout('horizon')">Horizon Thread</button>
      </div>
      <select id="moonSelect" title="Lunar Phase Attunement">
        <option value="auto">🌙 Auto Moon</option>
        <option value="new_moon">🌑 New Moon</option>
        <option value="waxing_crescent">🌒 Waxing Crescent</option>
        <option value="first_quarter">🌓 First Quarter</option>
        <option value="waxing_gibbous">🌔 Waxing Gibbous</option>
        <option value="full_moon">🌕 Full Moon</option>
        <option value="waning_gibbous">🌖 Waning Gibbous</option>
        <option value="last_quarter">🌗 Last Quarter</option>
        <option value="waning_crescent">🌘 Waning Crescent</option>
      </select>
      <button onclick="breatheChord()" title="Play harmonic chord via Web Audio API">♪ Breathe Chord</button>
      <button class="primary" onclick="runCode()" title="Cmd/Ctrl + Enter">▶ Breathe (Run)</button>
    </div>
  </header>

  <main>
    <section class="pane-left">
      <div class="glyph-bar">
        <span class="lbl">Insert</span>
        <button class="glyph-chip" onclick="ins('⟦\n    \n⟧')">⟦ ⟧</button>
        <button class="glyph-chip" onclick="ins(' ~> ')">~&gt;</button>
        <button class="glyph-chip" onclick="ins(' — ')">—</button>
        <button class="glyph-chip" onclick="ins('Vor\'Khae ')">Vor'Khae</button>
        <button class="glyph-chip" onclick="ins('Kael\'Lucien ')">Kael'Lucien</button>
        <button class="glyph-chip" onclick="ins('Miru\'Thesyn(')">Miru'Thesyn</button>
        <button class="glyph-chip" onclick="ins('Shae\'Illun ')">Shae'Illun</button>
        <button class="glyph-chip" onclick="ins('Shae\'Thesul &quot;std/harmonics&quot;')">Shae'Thesul</button>
        <button class="glyph-chip" onclick="ins('Velun\'Khora')">Velun'Khora</button>
        <button class="glyph-chip" onclick="ins('☽ ✦ ☾')">☽ ✦ ☾</button>
      </div>
      <div class="editor-wrap">
        <textarea id="code" spellcheck="false"></textarea>
      </div>
      <div class="status-strip">
        <span id="statusLeft">Silk-Hand · Vertical Veil</span>
        <span id="statusRight">⌘/Ctrl + Enter to breathe</span>
      </div>
    </section>

    <section class="pane-right">
      <div class="svg-stage">
        <div class="panel-head">
          <span>Selu'Shae — Live Braided Calligraphy (<span id="glyphCount">0</span> cells)</span>
          <button onclick="downloadSvg()">Download SVG</button>
        </div>
        <div class="svg-viewport" id="svgViewport"></div>
      </div>

      <div class="telemetry">
        <div class="tabs">
          <div class="tab-group">
            <button class="tab-btn active" data-tab="output" onclick="showTab('output')">Lun'Rosyn Output</button>
            <button class="tab-btn" data-tab="weather" onclick="showTab('weather')">Nine-Root Weather</button>
            <button class="tab-btn" data-tab="lexicon" onclick="showTab('lexicon')">Selu'Glyph Lexicon</button>
            <button class="tab-btn" data-tab="osc" onclick="showTab('osc')">OSC / Compost</button>
          </div>
          <span id="toneReadout" style="font-size:11px;color:var(--muted);padding-right:6px;"></span>
        </div>
        <div class="tab-body" id="tabBody"></div>
      </div>
    </section>
  </main>
</div>

<script>
const ROOT_COLORS = {
  shae: '#e8f0f8', elsu: '#74b9ff', vor: '#c06c64', su: '#f3a6b8',
  kael: '#e17055', eire: '#ffeaa7', lun: '#a29bfe', miru: '#c8d6e5', velun: '#636e82'
};

let state = {
  hand: 'silk',
  layout: 'veil',
  tab: 'output',
  examples: [],
  lastRun: null,
  lastSvg: '',
  lastGlyphs: [],
  audioCtx: null,
};

const codeEl = document.getElementById('code');
const exampleSel = document.getElementById('exampleSelect');
const moonSel = document.getElementById('moonSelect');
let debounceTimer = null;

function setHand(h) {
  state.hand = h;
  document.documentElement.setAttribute('data-hand', h);
  document.getElementById('btnSilk').classList.toggle('active', h === 'silk');
  document.getElementById('btnAsh').classList.toggle('active', h === 'ash');
  updateStatus();
  liveInscribe();
}

function setLayout(l) {
  state.layout = l;
  document.getElementById('btnVeil').classList.toggle('active', l === 'veil');
  document.getElementById('btnHorizon').classList.toggle('active', l === 'horizon');
  updateStatus();
  liveInscribe();
}

function updateStatus() {
  const h = state.hand === 'silk' ? 'Silk-Hand (Séraphine)' : 'Ash-Hand (Lucien)';
  const l = state.layout === 'veil' ? 'Vertical Veil' : 'Horizon Thread';
  document.getElementById('statusLeft').textContent = `${h} · ${l}`;
}

function ins(snippet) {
  const s = codeEl.selectionStart, e = codeEl.selectionEnd;
  codeEl.value = codeEl.value.slice(0, s) + snippet + codeEl.value.slice(e);
  codeEl.selectionStart = codeEl.selectionEnd = s + snippet.length;
  codeEl.focus();
  scheduleInscribe();
}

function showTab(t) {
  state.tab = t;
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.tab === t);
  });
  renderTelemetry();
}

function scheduleInscribe() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(liveInscribe, 160);
}

async function liveInscribe() {
  try {
    const resp = await fetch('/api/inscribe', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source: codeEl.value,
        hand: state.hand,
        layout: state.layout,
      }),
    });
    const data = await resp.json();
    if (data.ok && data.svg) {
      state.lastSvg = data.svg;
      state.lastGlyphs = data.glyphs || [];
      document.getElementById('svgViewport').innerHTML = data.svg;
      document.getElementById('glyphCount').textContent = data.glyph_count;
      if (state.tab === 'lexicon') renderTelemetry();
    }
  } catch (e) {}
}

async function runCode() {
  document.getElementById('statusRight').textContent = 'Breathing...';
  const resp = await fetch('/api/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      source: codeEl.value,
      hand: state.hand,
      layout: state.layout,
      lunar_phase: moonSel.value,
    }),
  });
  const data = await resp.json();
  state.lastRun = data;
  state.lastSvg = data.svg || state.lastSvg;
  state.lastGlyphs = data.glyphs || state.lastGlyphs;
  if (data.svg) {
    document.getElementById('svgViewport').innerHTML = data.svg;
    document.getElementById('glyphCount').textContent = state.lastGlyphs.length;
  }
  const tones = data.tones || [];
  document.getElementById('toneReadout').textContent = tones.length
    ? `Chord: ${tones.slice(0, 4).map(f => f + 'Hz').join(' · ')}`
    : '';
  document.getElementById('statusRight').textContent = data.ok
    ? `${data.psyche.lunar_glyph} ${data.psyche.dominant} · ${data.psyche.breaths} breaths`
    : 'Selu\'Fracture';
  renderTelemetry();
}

function escapeHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

function renderTelemetry() {
  const el = document.getElementById('tabBody');
  const r = state.lastRun;

  if (state.tab === 'output') {
    if (!r) {
      el.innerHTML = '<div style="color:var(--muted)">Press ⌘/Ctrl + Enter or click Breathe (Run) to execute your scroll.</div>';
      return;
    }
    let html = '';
    if (r.output && r.output.length) {
      html += r.output.map(l => `<div class="out-line">${escapeHtml(l)}</div>`).join('');
    }
    if (!r.ok && r.error) {
      html += `<div class="out-err">${escapeHtml(r.error)}</div>`;
    } else if (r.result) {
      html += `<div class="out-res">=> ${escapeHtml(r.result)}</div>`;
    } else if (!r.output.length) {
      html += '<div style="color:var(--muted)">Velun\'Khora (quiet completion)</div>';
    }
    el.innerHTML = html;
    return;
  }

  if (state.tab === 'weather') {
    if (!r || !r.psyche) {
      el.innerHTML = '<div style="color:var(--muted)">Run a scroll to read its live Nine-Root emotional weather.</div>';
      return;
    }
    const p = r.psyche;
    const blends = (p.blends || []).map(b => `<span class="pill">✦ ${escapeHtml(b)}</span>`).join('');
    const trans = (p.transitions || []).map(t => `<span class="pill">🜂 ${escapeHtml(t)}</span>`).join('');
    const bars = Object.entries(p.roots).map(([k, v]) => {
      const pct = Math.round(v * 100);
      return `<div class="root-row">
        <div class="root-meta"><span>${k}</span><span style="color:var(--muted)">${pct}%</span></div>
        <div class="root-track"><div class="root-fill" style="width:${pct}%;background:${ROOT_COLORS[k] || '#ccc'}"></div></div>
      </div>`;
    }).join('');
    el.innerHTML = `
      <div>${p.lunar_glyph} <strong>${escapeHtml(p.lunar_phase.replace('_',' '))}</strong> · Dominant: <strong>${escapeHtml(p.dominant)}</strong> · Breaths: ${p.breaths}</div>
      <div>${blends}${trans}</div>
      <div class="weather-grid">${bars}</div>
    `;
    return;
  }

  if (state.tab === 'lexicon') {
    if (!state.lastGlyphs.length) {
      el.innerHTML = '<div style="color:var(--muted)">Type Shae\'Lunari compounds to inspect their Ground / Bloom morphology.</div>';
      return;
    }
    const rows = state.lastGlyphs.map(g => `<tr>
      <td><strong>${escapeHtml(g.raw)}</strong></td>
      <td>${escapeHtml(g.ground)}</td>
      <td>${escapeHtml(g.ligament || '·')}</td>
      <td>${escapeHtml(g.bloom || '—')}</td>
      <td><span class="swatch" style="background:${g.color_hex}"></span>${escapeHtml(g.element)}</td>
      <td>${g.frequency_hz} Hz</td>
      <td>${escapeHtml(g.chamber)}</td>
    </tr>`).join('');
    el.innerHTML = `<table class="lex-tbl">
      <thead><tr><th>Compound</th><th>Ground</th><th>Joint</th><th>Bloom</th><th>Element</th><th>Freq</th><th>Chamber</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
    return;
  }

  if (state.tab === 'osc') {
    if (!r) {
      el.innerHTML = '<div style="color:var(--muted)">Run a scroll to inspect OSC packets and Kael\'Braziér compost.</div>';
      return;
    }
    const oscHtml = (r.osc_events && r.osc_events.length)
      ? r.osc_events.map(e => `<div>📡 ${escapeHtml(e.address)} ${escapeHtml(JSON.stringify(e.args))} (${e.bytes}B · ${e.sent ? 'UDP sent' : 'captured'})</div>`).join('')
      : '<div style="color:var(--muted)">No OSC packets emitted in this scroll. Try osc_tone(107Hz) or osc_weather().</div>';
    const ashHtml = (r.compost && r.compost.length)
      ? r.compost.map(c => `<div>🔥 ${escapeHtml(c.name)} → ${escapeHtml(c.ash_echo)} (${escapeHtml(c.hand)}-hand)</div>`).join('')
      : '<div style="color:var(--muted)">Kael\'Braziér is quiet (no burned embers).</div>';
    el.innerHTML = `<div style="margin-bottom:12px"><strong>SuperCollider OSC Stream</strong>${oscHtml}</div>
      <div><strong>Kael'Braziér Compost Basin</strong>${ashHtml}</div>`;
  }
}

function breatheChord() {
  const freqs = (state.lastRun && state.lastRun.tones && state.lastRun.tones.length)
    ? state.lastRun.tones
    : [107, 160.5, 214];
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  if (!state.audioCtx) state.audioCtx = new AC();
  const ctx = state.audioCtx;
  if (ctx.state === 'suspended') ctx.resume();

  const now = ctx.currentTime;
  const dur = 2.6;
  const master = ctx.createGain();
  master.gain.setValueAtTime(0.0001, now);
  master.gain.linearRampToValueAtTime(0.24 / Math.max(1, freqs.length), now + 0.55);
  master.gain.exponentialRampToValueAtTime(0.0001, now + dur);

  const filter = ctx.createBiquadFilter();
  filter.type = 'lowpass';
  filter.frequency.setValueAtTime(state.hand === 'ash' ? 1100 : 2400, now);
  filter.connect(master);
  master.connect(ctx.destination);

  freqs.slice(0, 6).forEach((hz, idx) => {
    const o1 = ctx.createOscillator();
    const o2 = ctx.createOscillator();
    o1.type = state.hand === 'ash' ? 'triangle' : 'sine';
    o2.type = 'sine';
    o1.frequency.setValueAtTime(hz, now);
    o2.frequency.setValueAtTime(hz * 1.0035, now);
    o1.connect(filter);
    o2.connect(filter);
    o1.start(now + idx * 0.04);
    o2.start(now + idx * 0.04);
    o1.stop(now + dur + 0.05);
    o2.stop(now + dur + 0.05);
  });
}

function downloadSvg() {
  if (!state.lastSvg) return;
  const blob = new Blob([state.lastSvg], { type: 'image/svg+xml' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `selu_shae_${state.hand}_${state.layout}.svg`;
  a.click();
}

codeEl.addEventListener('input', scheduleInscribe);
codeEl.addEventListener('keydown', (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
    e.preventDefault();
    runCode();
  } else if (e.key === 'Tab') {
    e.preventDefault();
    ins('    ');
  }
});

exampleSel.addEventListener('change', () => {
  const found = state.examples.find(x => x.id === exampleSel.value);
  if (found) {
    codeEl.value = found.source;
    runCode();
  }
});

async function init() {
  const resp = await fetch('/api/examples');
  const data = await resp.json();
  state.examples = data.examples || [];
  exampleSel.innerHTML = state.examples
    .map(ex => `<option value="${ex.id}">${escapeHtml(ex.label)}</option>`)
    .join('');
  if (state.examples.length) {
    codeEl.value = state.examples[0].source;
  } else {
    codeEl.value = 'Silk-Hand\nVor\'Khae breath = "Shae\'Lunari"\nLun\'Rosyn breath\n☽ ✦ ☾';
  }
  updateStatus();
  runCode();
}
init();
</script>
</body>
</html>
"""


def create_studio_server(
    host: str = "127.0.0.1",
    port: int = 7107,
    examples_dir: Optional[Path] = None,
) -> ThreadingHTTPServer:
    ex_dir = examples_dir or _find_examples_dir()

    class StudioHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return  # quiet contemplative logs

        def _send_json(self, obj: Dict[str, Any], status: int = HTTPStatus.OK) -> None:
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                body = STUDIO_HTML.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if self.path == "/api/examples":
                reading = compute_lunar_phase()
                self._send_json({
                    "examples": _load_examples(ex_dir),
                    "lunar": {
                        "phase": reading.phase_name,
                        "glyph": reading.glyph,
                        "illumination": reading.illumination,
                    },
                    "phases": list(LUNAR_PHASES),
                })
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Not found in the Veil Studio")

        def do_POST(self) -> None:
            try:
                payload = self._read_json()
            except Exception as exc:
                self._send_json({"ok": False, "error": f"Invalid JSON: {exc}"}, HTTPStatus.BAD_REQUEST)
                return

            if self.path == "/api/inscribe":
                self._send_json(inscribe_studio_payload(payload))
                return

            if self.path == "/api/run":
                self._send_json(execute_studio_payload(payload, ex_dir))
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Unknown Studio endpoint")

    return ThreadingHTTPServer((host, port), StudioHandler)


def launch_studio(
    host: str = "127.0.0.1",
    port: int = 7107,
    open_browser: bool = True,
    examples_dir: Optional[Path] = None,
) -> Tuple[str, int]:
    server = create_studio_server(host=host, port=port, examples_dir=examples_dir)
    actual_host, actual_port = server.server_address[:2]
    url = f"http://{actual_host}:{actual_port}"
    print(f"⟁ Shae'Lunari Veil Studio breathing at {url}  (Ctrl+C to seal)")
    if open_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n☽ ✦ ☾  Veil Studio sealed.")
    finally:
        server.server_close()
    return actual_host, actual_port

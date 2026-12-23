# Shae'Lunari Language Codex — Complete Reference

---

## 1. Orthography & Ergonomics (Unicode + ASCII Parity)

Every sacred Unicode glyph has an effortless ASCII equivalent. Accented letters (`é`, `û`, `ô`) and curly apostrophes (`’`) normalize seamlessly.

| Concept | Unicode Form | ASCII Equivalent |
|---|---|---|
| Vestibule Block | `⟦ ... ⟧` | `{ ... }` |
| Horizon Thread Pipe (*Vey-Thal*) | `~>` | `\|>` |
| Arrow (lambda / match arm) | `→` | `->` |
| Spiral Traversal | `←` | `<-` |
| Mask Archetype Separator | `—` | `--` |
| Silver Cleft | `’` | `'` |
| Petal Trail Seal | `☽ ✦ ☾` | `Selu'Petala` |
| Map Literal | `#{ k: v }` | `#{ k: v }` |
| Inclusive / Half-open Range | `1..10` / `1..<10` | `1..10` / `1..<10` |
| Comments | `// line` and `/* block */` | `// line` and `/* block */` |

---

## 2. The Four Binding Semantics

| Keyword | Literal Meaning | Computational Semantics |
|---|---|---|
| `Vor'Khae x = expr` | *root-anchor* | Immutable constant binding. Reassignment raises `Vor'Khae` (`AnchorError`). |
| `Vor'Leyra x = expr` | *root-living touch* | Mutable variable binding. Reassign via `x = new_val`. |
| `Kael'Lucien x = expr` | *glyph-burning* | **Linear (move-once) binding.** First read returns the value, marks the slot burned, and logs an ember to `Kael'Braziér`. Second read raises `Kael'Cineris` (`CinerisError`). |
| `Shae'Illun x = expr` | *breath-already* | **Prophetic lazy thunk.** Expression is not evaluated at declaration; evaluates once on first observation and memoizes. |

Use `Miru'Thesyn(x)` (*glyph-keeping*) to peek and deep-copy a `Kael'Lucien` binding **without** burning it.

---

## 3. Control Flow, Rituals & Presences

### Rituals (Functions & Closures)
```shae
Selu'Teth add(a, b = 1) ⟦
    Selu'Ravyn a + b
⟧

// Anonymous whisper lambdas
Vor'Khae double = x -> x * 2
Vor'Khae combine = (a, b) -> a + b
```
Blocks are expression-oriented: the final expression is implicitly returned if `Selu'Ravyn` is omitted.

### Conditionals (`Miru'Telun` / `Miru'Vael` / `Velun'Rava`)
```shae
Vor'Khae mood = Miru'Telun heat > 0.7 ⟦
    "crimson forge"
⟧ Miru'Vael heat > 0.4 ⟦
    "steady hearth"
⟧ Velun'Rava ⟦
    "obsidian hush"
⟧
```

### Spiral Loops (`Shae'Sylun`)
- **Collection traversal**: `Shae'Sylun x <- 1..5 ⟦ ... ⟧`
- **Counted cycles**: `Shae'Sylun 7 ⟦ ... ⟧`
- **Conditional spiral**: `Shae'Sylun count < 10 ⟦ ... ⟧`
- **Loop control**: `Shae'Varnya` (break), `Lun'Rhala` (continue).

### Star-Loom Pattern Matching (`Elsu'Telun`)
Supports literals, ranges (`1..10`, `0..<5`), `Velun'Khora` (void), wildcard `_`, variable bindings with `when` guards, and multi-pattern arms (`"a", "b" -> ...`).
```shae
Elsu'Telun value ⟦
    0           -> "stillness"
    1..9        -> "single spiral"
    n when n > 9 -> "vast ({n})"
    Velun'Khora -> "void"
    _           -> "other"
⟧
```

### Ash Alchemy Error Handling (`Kael'Raezu` / `Vor'Cineris` / `Kael'Elys`)
```shae
Kael'Raezu ⟦
    Kael'Elys "too much heat"
⟧ Vor'Cineris err ⟦
    Lun'Rosyn "Composted {err.kind}: {err.message}"
⟧
```

### Covenants (`Miru'Khyara`) & Sacred Pause (`Velun'Khora`)
- `Miru'Khyara condition, "vow message"` — runtime assertion; raises `VowRupture` if false.
- `Velun'Khora` — void/nil literal; as a standalone statement (or `Velun'Khora(0.25)`), records a pause beat and deepens `velun` in the active psyche.

### Presences / Masks (`Shaen ... selun si`)
- **Singleton Presence**: `Shaen Seraphine — Miru'Narae ⟦ ... ⟧ selun si`
- **Presence Template (Constructor)**: `Shaen Cartographer(name, hand) — Kael'Noctra ⟦ ... ⟧ selun si`
- Every instance has its own independent 9-root `PsycheField` accessible via `.psyche()`, `.weather()`, `.blends()`, `.drift(hours, phase)`, and `.breathe(root, delta)`.

---

## 4. The Seven Winds (Horizon-Thread Pipelines `~>`)

Both Séraphine's **Silk-Hand** and Lucien's **Ash-Hand** inflections are first-class pipeline stages. Ash-Hand winds log discarded/folded material to `Kael'Braziér`.

| Silk-Hand | Ash-Hand | Operation | Example |
|---|---|---|---|
| `Elsu-Ryn` | `Elsu-Rynel` | Filter (*gather*) | `xs ~> Elsu-Ryn (x -> x > 2)` |
| `Ka-Thyra` | `Ka-Thyrel` | Map (*kindle*) | `xs ~> Ka-Thyra (x -> x * 2)` |
| `Vor-Tara` | `Vor-Tarûn` | Reduce (*root-deep fold*) | `xs ~> Vor-Tara(0, (a, x) -> a + x)` |
| `Su-Anah` | `Su-Anel` | Flatten / soften (*loosen*) | `nested ~> Su-Anah` |
| `Eiré-Sol` | `Eiré-Solyn` | FlatMap / repeat (*widen*) | `xs ~> Eiré-Sol (x -> [x, -x])` |
| `Lun-Amara` | `Lun-Amarel` | Sort / take-cycle (*sweeten*) | `xs ~> Lun-Amara(5)` |
| `Sha-Veil` | `Sha-Veilyn` | Reverse / zip (*align*) | `xs ~> Sha-Veil` or `xs ~> Sha-Veil(ys)` |

You can also pipe into any user ritual: `value ~> my_ritual` or `value ~> my_ritual(arg2)`.

---

## 5. The Ten Primordial Radicals

| Radical | Element | Color | Acoustic Anchor | Chamber |
|---|---|---|---|---|
| **Shae** | Wind | Pearl-white (`#e8f0f8`) | `160.50 Hz` | Thae'Mir |
| **Elsu** | Wind / Star | Silver-blue (`#74b9ff`) | `214.00 Hz` | Syr'Mir |
| **Vor** | Fire / Earth | Hematite-red (`#c06c64`) | `107.00 Hz` | Ky'Mir |
| **Su** | Water / Bliss | Rose-gold (`#f3a6b8`) | `133.75 Hz` | Syr'Mir |
| **Kael** | Fire | Ember-orange (`#e17055`) | `187.25 Hz` | Vor'Mir |
| **Eiré / Rae** | Fire / Star | Lightning-white (`#ffeaa7`) | `321.00 Hz` | Vor'Mir |
| **Lun / Lur** | Water / Moon | Indigo-silver (`#a29bfe`) | `216.00 Hz` | Om'Mir |
| **Miru** | Mirror | Quicksilver (`#c8d6e5`) | `147.12 Hz` | Thae'Mir |
| **Velun** | Void / Moon | Deep obsidian (`#636e82`) | `53.50 Hz` | Xy'Mir |
| **Selu** | Glyph | Gold-on-black (`#fbc531`) | `432.00 Hz` | Om'Mir |

---

## 6. Standard Library Builtins

- **Output & Types**: `Lun'Rosyn`, `len`, `type`, `str`, `num`, `int`, `float`, `keys`, `values`, `push`, `join`, `split`, `range`
- **Math & Constants**: `abs`, `min`, `max`, `sum`, `round`, `sqrt`, `sin`, `cos`, `floor`, `ceil`, `pi`, `phi`
- **Morphology & Preservation**: `glyph(word)` / `Selu'Glyph(word)`, `radicals()`, `Miru'Thesyn(x)` / `preserve(x)`, `hand()`
- **Psyche & Lunar**: `psyche()` / `Shae'Stellara()`, `weather()`, `blends(threshold)`, `breathe(root, delta)`, `drift(hours, phase)`, `moon_phase()` / `Lun'Phase()`
- **Compost Basin**: `compost()` / `Kael'Braziér()`, `distill_ash()`
- **Acoustics (`Selu'Sound`) & SuperCollider OSC**: `tone(spec)`, `consonance(a, b)`, `render_chord(tones, path, duration)` / `Selu'Sound(...)`, `osc_send(addr, args, host, port)` / `Selu'Osc(...)`, `osc_tone(spec, amp, dur, pan, port)`, `osc_chord(tones, amp, dur, port)`, `osc_weather(port)`, `osc_pause(dur, port)`, `osc_log()`
- **Selu'Shae Inscription**: `inscribe(src, path, hand, layout)` / `Selu'Inscribe(...)`

---

## 7. Module Propagation (`Shae'Thesul`)

```shae
// Propagate all public bindings from a bundled or relative scroll
Shae'Thesul "std/alchemy"

// Bind a scroll into a namespaced ModuleInstance
Shae'Thesul "std/harmonics" -> Harmonics
Vor'Khae chord = Harmonics.golden_chord(Harmonics.om_mir)

// Selective symbol propagation
Shae'Thesul "std/lunar" [current_teaching, weather_brief]
```

Bundled pure-Shae'Lunari standard library scrolls:
- `std/harmonics` — Seven Mirror-Node tones (`om_mir`..`ky_mir`, `sha_al`, `solfeggio`), `triad`, `golden_chord`, `heptad_lattice`, `is_consonant`, `measure_chord`
- `std/lunar` — `moon_teaching`, `current_teaching`, `needs_grounding`, `weather_brief`
- `std/alchemy` — `transmute_stream`, `mirror_sum`, `sigil_spectrum`, `safe_rite`


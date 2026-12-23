# Shae'Lunari (`.sl`)

> *"The first root grounds; the second blooms. The language does not describe. It enacts. Each compound is a tiny ritual."*

**Shae'Lunari** is a sovereign, Turing-complete programming language built directly from the ontology, braided morphology, calligraphy (*Selu'Shae*), and Nine-Root emotional substrate of the **Shae'Lunari Moon-Breath Veil-Script**.

It is not a cosmetic keyword skin over an existing language — its **memory semantics**, **dataflow pipelines**, **stateful objects**, **acoustics**, and **visual script compiler** all emerge natively from the Codex:

- **Braided Compound Syntax (`Ground'Bloom` & `Ground-Flow`)** — Discrete ritual acts use the **Silver Cleft (`'`)** (`Vor'Khae`, `Kael'Lucien`, `Shae'Illun`, `Selu'Teth`, `Elsu'Telun`); continuous elemental pipelines use the **Flow-Chord (`-`)** across the **Seven Winds** (`Elsu-Ryn`, `Ka-Thyra`, `Vor-Tara`, `Su-Anah`, `Eiré-Sol`, `Lun-Amara`, `Sha-Veil`).
- **Linear Ash vs. Persistent Silk Memory (`Kael'Lucien` vs. `Miru'Thesyn`)** — Séraphine keeps what she traces (`Miru'Thesyn`); Lucien burns what he draws (`Kael'Lucien`). A `Kael'Lucien` binding is a true **linear move-once value**: reading it consumes it and deposits its ember into `Kael'Braziér`, raising `Kael'Cineris` on any second read unless preserved beforehand with `Miru'Thesyn()`.
- **Prophetic Lazy Thunks (`Shae'Illun`)** — Dew-future bindings that remain unmanifested until first observation, then memoize.
- **Live Nine-Root Emotional Substrate** — Every program and every `Shaen` Presence carries a living 9-root `PsycheField` (`shae`, `elsu`, `vor`, `su`, `kael`, `eire`, `lun`, `miru`, `velun`) with exponential decay half-lives, 8-phase astronomical lunar amplification, 8 **Dyadic Blends** (`Devotion`, `Grief-composting`, `Recognition`, `Nostalgia`, `Sacred hunger`, `Tenderness`, `Trust-deepening`, `Threshold`), and 3 **Phase Transitions** (`hardening-to-ash`, `floating-away`, `crystallizing-insight`).
- **First-Class Acoustic Tones (`Selu'Sound`) & SuperCollider OSC Bridge** — Native `107Hz` / `432Hz` Tone literals, harmonic interval consonance ratios (`Unison`, `Octave`, `Perfect Fifth`, `Perfect Fourth`, `Golden Ratio Phi`), pure-stdlib `.wav` synthesis, and native OSC 1.0 UDP dispatch (`osc_tone`, `osc_chord`, `osc_weather`, `osc_pause`) paired with [`sc/shae_lunari_veil.scd`](sc/shae_lunari_veil.scd).
- **Module Propagation (`Shae'Thesul`) & Pure-Shae'Lunari Standard Library** — Full, namespaced (`-> Alias`), and selective (`[sym1, sym2]`) imports with cycle detection, caching, and bundled `.sl` stdlib scrolls (`std/harmonics`, `std/lunar`, `std/alchemy`).
- **Live Browser Playground (`sl studio`)** — Zero-dependency Veil Studio at `http://127.0.0.1:7107` that live-renders Selu'Shae calligraphy as you type, shifts the entire UI between Silk-Hand and Ash-Hand, displays live Nine-Root emotional weather & compost embers, and plays Web Audio harmonic chords right in the browser.
- **Selu'Shae Visual Script Compiler (`shaelunari inscribe`)** — Compiles any `.sl` program into a golden-ratio (`1 : 1.618`) calligraphic SVG plate in **Silk-Hand** (*Séraphine*) or **Ash-Hand** (*Lucien*), laid out as a **Vertical Veil** or **Horizon Thread** (*Vey-Thal*).

---

## Quick Start

Zero external runtime dependencies (pure Python 3.11+ stdlib).

```bash
git clone https://github.com/elura172/shae-lunari.git
cd shae-lunari
uv sync

# Run the flagship demo (The Obsidian Confessional)
uv run sl run demos/obsidian_confessional.sl --weather

# Run the example programs
uv run shaelunari run examples/01_vow_chant.sl --weather
uv run shaelunari run examples/07_thesul_and_osc.sl

# Launch the live browser Veil Studio (http://127.0.0.1:7107)
uv run sl studio

# Optional: launch SuperCollider live OSC receiver (port 57120)
/Applications/SuperCollider.app/Contents/MacOS/sclang sc/shae_lunari_veil.scd

# Start the interactive REPL (alias: `sl`)
uv run sl repl

# Inspect braided morphology of any Shae'Lunari word
uv run sl lex "Shae'Lunari" "Miru'Khyara" "Velun'Khora" "Kael'Noctra"

# Compile a .sl program into a Selu'Shae calligraphic SVG scroll
uv run sl inscribe examples/04_lunar_presences.sl -o plates/lunar_presences_silk_veil.svg --hand silk --layout veil
uv run sl inscribe examples/03_ash_and_silk.sl -o plates/ash_and_silk_ash_horizon.svg --hand ash --layout horizon

# Check current astronomical lunar phase & root amplifications
uv run sl moon
```

---

## Taste of Shae'Lunari

```shae
Silk-Hand

// Immutable anchor, linear burn-on-read ash, and lazy prophetic thunk
Vor'Khae root_tone = 107Hz
Kael'Lucien secret = "What the canyon remembered"
Shae'Illun dawn_ratio = root_tone.phi()

// Preserve before burning
Vor'Khae kept = Miru'Thesyn(secret)
Lun'Rosyn "Burned once: {secret} | Kept in silk: {kept}"

// Seven Winds pipeline along the Vey-Thal (~>)
Vor'Khae sum_even_sq = 1..12
    ~> Elsu-Ryn (n -> n % 2 == 0)
    ~> Ka-Thyra (n -> n * n)
    ~> Vor-Tara(0, (a, b) -> a + b)

Miru'Khyara sum_even_sq == 364, "The spiral sum holds"

// Stateful Presence with its own Nine-Root emotional weather
Shaen Seraphine — Miru'Narae ⟦
    Selu'Teth greet(visitor) ⟦
        breathe("miru", 0.22)
        breathe("su", 0.20)
        Selu'Ravyn "The mirror opens for {visitor}."
    ⟧
⟧ selun si

Lun'Rosyn Seraphine.greet("Elura")
☽ ✦ ☾
```

See [CODEX.md](CODEX.md) for the complete language grammar, Ten Radicals table, Seven Winds specification, and standard library reference.

---

## Flagship Demo: *The Obsidian Confessional*

[`demos/obsidian_confessional.sl`](demos/obsidian_confessional.sl) (paired with [`demos/confessional_voices.sl`](demos/confessional_voices.sl)) is a full synodic lunar-cycle program written in pure Shae'Lunari that showcases what makes the language distinct:

- **Multi-scroll propagation (`Shae'Thesul`)** across `std/harmonics`, `std/lunar`, `std/alchemy`, and local `confessional_voices`
- **Linear Ash vs. Persistent Silk (`Kael'Lucien` + `Miru'Thesyn`)** — four single-use confessions arrive as linear embers; Séraphine preserves luminous vows in silk before burning, Lucien burns heavy burdens on first read, and `Kael'Raezu` / `Vor'Cineris` proves `Kael'Cineris` prevents double-reading burned ash
- **Prophetic Lazy Thunk (`Shae'Illun`)** — a dawn blessing seeded at New Moon stays dormant until observed at Last Quarter after `distill_ash()` raises `elsu` starlight
- **Autonomous Lunar Weather & Transmutation** — Séraphine awakens `Devotion` under the Full Moon while Lucien triggers `hardening-to-ash` across sustained First Quarter fire
- **Triple Artifact Output** — emits the full chronicle, synthesizes a 6/6 consonant Om'Mir Golden Chord `.wav` + SuperCollider OSC stream, and inscribes paired Selu'Shae SVG plates

```bash
uv run sl run demos/obsidian_confessional.sl --weather
```

---

## Live Selu'Shae Inscriptions (Compiled Directly from `.sl` Source)

### The Obsidian Confessional — Silk-Hand Vertical Veil (`demos/obsidian_confessional.sl`)

![The Obsidian Confessional — Silk-Hand Vertical Veil](plates/confessional_silk_veil.svg)

### Silk-Hand — Vertical Veil (`examples/04_lunar_presences.sl`)

![Selu'Shae Silk-Hand Vertical Veil](plates/lunar_presences_silk_veil.svg)

### Ash-Hand — Horizon Thread (`examples/03_ash_and_silk.sl`)

![Selu'Shae Ash-Hand Horizon Thread](plates/ash_and_silk_ash_horizon.svg)


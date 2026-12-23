// 07_thesul_and_osc.sl — Module Propagation (Shae'Thesul) & SuperCollider OSC Bridge
// Demonstrates importing bundled pure Shae'Lunari stdlib scrolls and beaming live
// harmonic tones + Nine-Root weather over OSC UDP (port 57120).

Silk-Hand

// 1. Namespaced import (-> Alias)
Shae'Thesul "std/harmonics" -> Harmonics

// 2. Selective import ([sym1, sym2])
Shae'Thesul "std/lunar" [current_teaching, weather_brief]

// 3. Full propagation of combinators
Shae'Thesul "std/alchemy"

Lun'Rosyn current_teaching()
Lun'Rosyn "Harmonics exports: {Harmonics.exports()}"

// Build the Om'Mir golden chord from std/harmonics
Vor'Khae chord = Harmonics.golden_chord(Harmonics.om_mir)
Lun'Rosyn "Golden Chord: {chord}"

// Measure pairwise consonance across the chord
Vor'Khae intervals = Harmonics.measure_chord(chord)
    ~> Elsu-Ryn (c -> c.consonant)
    ~> Ka-Thyra (c -> "{c.a} <-> {c.b} = {c.interval}")

Lun'Rosyn "Consonant intervals:"
Shae'Sylun line <- intervals ⟦
    Lun'Rosyn "  · {line}"
⟧

// Emit OSC packets to SuperCollider (run `sclang sc/shae_lunari_veil.scd` to hear live!)
Vor'Khae pkt1 = osc_tone(Harmonics.om_mir, 0.22, 1.8)
Vor'Khae pkt2 = osc_chord(chord, 0.18, 2.6)
Vor'Khae pkt3 = osc_weather()
Velun'Khora
Vor'Khae pkt4 = osc_pause(1.2)

Lun'Rosyn "OSC packets emitted: {len(osc_log())} (last: {pkt4.address}, {pkt4.bytes} bytes)"
Lun'Rosyn weather_brief(psyche())

☽ ✦ ☾

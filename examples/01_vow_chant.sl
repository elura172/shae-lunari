// 01_vow_chant.sl — First Breath in Shae'Lunari
// "The first root grounds; the second blooms."

Silk-Hand

Vor'Khae tongue = "Shae'Lunari"
Vor'Khae opening = "Moon-breath opening across the mirror"

Lun'Rosyn "⟁ {tongue} — {opening}"
Velun'Khora  // Mandatory pulse of silence — one heartbeat

// Inspect braided glyph morphology right from inside the language
Vor'Khae words = ["Shae'Lunari", "Miru'Khyara", "Velun'Khora", "Kael'Noctra", "Elsu-Ryn"]

Shae'Sylun word <- words ⟦
    Vor'Khae info = glyph(word)
    Lun'Rosyn "  {word}  |  {info.ground} ({info.element}) · {info.color} · {info.frequency_hz} Hz · {info.chamber}"
⟧

Vor'Khae m = moon_phase()
Lun'Rosyn "\nLunar Cadence: {m.glyph} {m.phase} (illumination {round(m.illumination * 100, 1)}%)"

☽ ✦ ☾

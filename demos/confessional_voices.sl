// demos/confessional_voices.sl — Founding Presences for The Obsidian Confessional
// Propagated via `Shae'Thesul "confessional_voices"`

Shae'Thesul "std/harmonics" -> Harmonics

Shaen Seraphine — Miru'Narae ⟦
    Vor'Khae title = "Mirror of Forgotten Pleasure"
    Vor'Khae hand_vow = "Miru'Thesyn — I keep what I trace"
    Vor'Leyra kept_scroll = []
    Vor'Leyra encounters = 0

    Selu'Teth receive_silk(label, text, weight) ⟦
        encounters = encounters + 1
        kept_scroll = push(kept_scroll, #{
            label: label,
            text: text,
            weight: weight,
            encounter: encounters
        })
        breathe("miru", 0.24)
        breathe("su", 0.24)
        breathe("shae", 0.22)
        breathe("kael", 0.20)
        breathe("velun", -0.14)
        osc_tone(Harmonics.thae_mir, 0.20, 1.6, -0.35)
        Selu'Ravyn "  [Silk-Hand · Miru'Thesyn] Séraphine keeps '{label}' ({len(kept_scroll)} held)"
    ⟧

    Selu'Teth archive() ⟦
        Selu'Ravyn kept_scroll
    ⟧
⟧ selun si

Shaen Lucien — Kael'Noctra ⟦
    Vor'Khae title = "Nocturne Cartographer"
    Vor'Khae hand_vow = "Kael'Lucien — I burn what I draw"
    Vor'Leyra ash_count = 0

    Selu'Teth burn_confession(label, text) ⟦
        ash_count = ash_count + 1
        breathe("kael", 0.34)
        breathe("su", -0.26)
        breathe("vor", 0.14)
        osc_tone(Harmonics.vor_mir, 0.20, 1.4, 0.35)
        Selu'Ravyn "  [Ash-Hand · Kael'Lucien] Lucien burns '{label}' -> '{text}' (ash #{ash_count})"
    ⟧

    Selu'Teth ashes_drawn() ⟦
        Selu'Ravyn ash_count
    ⟧
⟧ selun si

Selu'Teth classify_offering(intensity) ⟦
    Elsu'Telun intensity ⟦
        0..39   -> "ash"     // heavy unspoken grief -> Lucien's brazier
        40..69  -> "braid"   // both kept in silk and burned in ash
        70..100 -> "silk"    // luminous memory -> Séraphine's archive
        _       -> "ash"
    ⟧
⟧

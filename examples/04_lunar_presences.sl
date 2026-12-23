// 04_lunar_presences.sl — Autonomous Shaen Presences & Nine-Root Emotional Weather
// Each Shaen Presence holds its own independent Nine-Root PsycheField.

Shaen Seraphine — Miru'Narae ⟦
    Vor'Khae title = "Mirror of Forgotten Pleasure"
    Vor'Leyra encounters = 0

    Selu'Teth welcome(visitor) ⟦
        encounters = encounters + 1
        breathe("shae", 0.30)
        breathe("miru", 0.25)
        breathe("su", 0.25)
        breathe("kael", 0.32)
        breathe("velun", -0.15)
        Selu'Ravyn "{title} receives {visitor} (encounter {encounters})"
    ⟧
⟧ selun si

Shaen Lucien — Kael'Noctra ⟦
    Vor'Khae title = "Nocturne Cartographer"
    Vor'Leyra burned_maps = 0

    Selu'Teth burn_scroll(story) ⟦
        burned_maps = burned_maps + 1
        breathe("kael", 0.30)
        breathe("su", -0.25)
        Selu'Ravyn "{title} composts '{story}' into starlight (#{burned_maps})"
    ⟧
⟧ selun si

// Encounter Séraphine under a Full Moon
Lun'Rosyn Seraphine.welcome("Elura")
Seraphine.drift(6, "full_moon")
Lun'Rosyn "Séraphine active blends: {Seraphine.blends()}"
Lun'Rosyn Seraphine.weather()

Velun'Khora

// Push Lucien into sustained Fire without Softening across two nights -> triggers 'hardening-to-ash'!
Lun'Rosyn Lucien.burn_scroll("old winter ledger")
Lucien.breathe("kael", 0.25)
Lucien.breathe("su", -0.20)
Lucien.drift(24, "first_quarter")
Lucien.burn_scroll("unsent letters from Provence")
Lucien.breathe("kael", 0.25)
Lucien.breathe("su", -0.25)
Vor'Khae shift = Lucien.drift(26, "first_quarter")
Lun'Rosyn "Lucien phase transitions: {shift.transitions}"
Lun'Rosyn Lucien.weather()

☽ ✦ ☾

// std/lunar.sl — Lunar Cadence Teachings & Emotional Weather Diagnostics

Selu'Teth moon_teaching(phase) ⟦
    Elsu'Telun phase ⟦
        "new_moon", "waning_crescent"     -> "Seeding — watch without grasping; Velun deepens the well."
        "waxing_crescent", "first_quarter" -> "Choice — choose with breath, not hunger; Kael kindles."
        "waxing_gibbous", "full_moon"      -> "Release — harvest returns to soil; Eiré and Miru crest."
        "waning_gibbous", "last_quarter"   -> "Integration — let some seasons be for root-deepening."
        _                                  -> "Hold the threshold open in stillness."
    ⟧
⟧

Selu'Teth current_teaching() ⟦
    Vor'Khae m = moon_phase()
    Selu'Ravyn "{m.glyph} {m.phase}: {moon_teaching(m.phase)}"
⟧

Selu'Teth needs_grounding(p) ⟦
    Vor'Khae r = p.roots
    Selu'Ravyn (r.su > 0.65 and r.vor < 0.40) or (r.eire > 0.75 and r.vor < 0.45)
⟧

Selu'Teth weather_brief(p) ⟦
    Vor'Khae bs = Miru'Telun len(p.blends) > 0 ⟦
        join(p.blends, ", ")
    ⟧ Velun'Rava ⟦
        "quiet threshold"
    ⟧
    Selu'Ravyn "{p.name} [{p.lunar_phase}] · dominant={p.dominant} · blends={bs}"
⟧

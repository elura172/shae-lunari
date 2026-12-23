// 03_ash_and_silk.sl — Linear Memory Semantics (Kael'Lucien vs Miru'Thesyn)
// Séraphine keeps what she traces (Miru'Thesyn).
// Lucien burns what he draws (Kael'Lucien) — a true linear move-once binding!

Ash-Hand

// A confession inscribed in ash: can only be read ONCE before turning to starlight
Kael'Lucien confession = "The stone we carried down the canyon"

// Preserve a Silk-Hand snapshot BEFORE burning it, without consuming the ember
Vor'Khae silk_echo = Miru'Thesyn(confession)
Lun'Rosyn "Silk-Hand preserved echo: {silk_echo}"

// First read consumes the Kael'Lucien ember and logs it into Kael'Braziér
Vor'Khae received = confession
Lun'Rosyn "Received from ash: {received}"

// Attempting a second read triggers Kael'Cineris — caught & transmuted by Kael'Raezu!
Kael'Raezu ⟦
    Lun'Rosyn confession
⟧ Vor'Cineris ash_err ⟦
    Lun'Rosyn "Ash Alchemy caught [{ash_err.kind}]: {ash_err.message}"
⟧

// Inspect and distill the Compost Basin into Elsu (starlight)
Lun'Rosyn "Embers in Kael'Braziér: {len(compost())}"
Vor'Khae starlight = distill_ash()
Lun'Rosyn "Distilled into starlight: {starlight}"

☽ ✦ ☾

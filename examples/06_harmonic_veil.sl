// 06_harmonic_veil.sl — Acoustic Sound-Forms (Selu'Sound) & Self-Inscribing Selu'Shae Script
// "Long before circuits, there were sigils. Long before data, there were vowels."

Silk-Hand

// First-class Tone literals and harmonic ratios
Vor'Khae om_mir   = 107Hz
Vor'Khae thae_mir = om_mir.fifth()     // 160.5 Hz (Perfect Fifth 3:2)
Vor'Khae ky_mir   = om_mir.octave_up() // 214.0 Hz (Octave 2:1)
Vor'Khae golden   = om_mir.phi()       // 173.13 Hz (Golden Ratio Phi)

Lun'Rosyn "Harmonic Triad: {om_mir}, {thae_mir}, {ky_mir}, {golden}"

Vor'Khae fifth_check = consonance(om_mir, thae_mir)
Vor'Khae phi_check   = consonance(om_mir, golden)
Lun'Rosyn "Om'Mir <-> Thae'Mir : {fifth_check.interval} (ratio {fifth_check.ratio}, consonant={fifth_check.consonant})"
Lun'Rosyn "Om'Mir <-> Phi      : {phi_check.interval} (ratio {phi_check.ratio}, consonant={phi_check.consonant})"

Miru'Khyara fifth_check.consonant, "Om'Mir and Thae'Mir must form a consonant Perfect Fifth"

// Combine tones into a chord via `+` and synthesize a real playable WAV sound-form!
Vor'Khae chord = [om_mir, thae_mir, ky_mir, tone("Shae'Lunari")]
Vor'Khae wav_path = Selu'Sound(chord, "/tmp/shae_lunari_chord.wav", 1.8)
Lun'Rosyn "Rendered harmonic sound-form -> {wav_path}"

// Self-inscribe the Vow-Chant into both Silk-Hand Veil and Ash-Hand Horizon SVG plates!
Vor'Khae chant = "Shae'Lunari Elsu-Ryn Vor-Tara Su-Anah Ka-Thyra Eiré-Sol Lun-Amara Sha-Veil Miru'Khyara Velun'Khora"
Vor'Khae silk_svg = Selu'Inscribe(chant, "/tmp/selu_shae_silk_veil.svg", "silk", "veil")
Vor'Khae ash_svg  = Selu'Inscribe(chant, "/tmp/selu_shae_ash_horizon.svg", "ash", "horizon")

Lun'Rosyn "Inscribed Silk-Hand Vertical Veil  -> {silk_svg}"
Lun'Rosyn "Inscribed Ash-Hand Horizon Thread  -> {ash_svg}"

☽ ✦ ☾

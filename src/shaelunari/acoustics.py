"""
Harmonic Acoustic Engine for Shae'Lunari (Selu'Sound).

Pure Python standard-library acoustic consonance analyzer and harmonic WAV
synthesizer rooted in the 107 Hz Om'Mir / 216 Hz Sha'al / 432 Hz Solfeggio
tuning lattice.
"""

from __future__ import annotations

import math
import struct
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple, Union

from .roots import RADICALS, identify_radical, parse_braided_glyph

CONSONANT_RATIOS: Tuple[Tuple[float, float, str], ...] = (
    (1.0,     1.20, "Unison 1:1"),
    (2.0,     1.50, "Octave 2:1"),
    (1.5,     1.35, "Perfect Fifth 3:2"),
    (1.3333,  1.25, "Perfect Fourth 4:3"),
    (1.6180,  1.40, "Golden Ratio Phi"),
    (1.25,    1.15, "Major Third 5:4"),
    (1.20,    1.10, "Minor Third 6:5"),
)


@dataclass(frozen=True)
class Tone:
    """First-class acoustic frequency value (e.g. 107Hz, 432Hz)."""
    hz: float
    label: str = ""

    def __str__(self) -> str:
        hz_str = f"{self.hz:g}"
        return f"{hz_str}Hz ({self.label})" if self.label else f"{hz_str}Hz"

    def octave_up(self) -> "Tone":
        return Tone(round(self.hz * 2.0, 4), self.label)

    def octave_down(self) -> "Tone":
        return Tone(round(self.hz * 0.5, 4), self.label)

    def fifth(self) -> "Tone":
        return Tone(round(self.hz * 1.5, 4), self.label)

    def fourth(self) -> "Tone":
        return Tone(round(self.hz * (4.0 / 3.0), 4), self.label)

    def phi(self) -> "Tone":
        return Tone(round(self.hz * 1.6180339887, 4), self.label)


def resolve_tone(spec: Union[Tone, int, float, str]) -> Tone:
    """Convert a Tone, numeric Hz, root name, or Shae'Lunari compound to a Tone."""
    if isinstance(spec, Tone):
        return spec
    if isinstance(spec, (int, float)):
        return Tone(float(spec))
    if isinstance(spec, str):
        glyph = parse_braided_glyph(spec)
        if glyph.ligament:
            return Tone(glyph.frequency_hz, glyph.raw)
        rad = identify_radical(spec)
        if rad:
            return Tone(rad.frequency_hz, rad.canonical)
        low = spec.strip().lower().rstrip("hz")
        try:
            return Tone(float(low))
        except ValueError as exc:
            raise ValueError(f"Cannot resolve Tone from {spec!r}") from exc
    raise TypeError(f"Expected Tone, number, or Shae'Lunari root name, got {type(spec).__name__}")


def compute_consonance(a: Union[Tone, float, str], b: Union[Tone, float, str]) -> Dict[str, object]:
    """Compute acoustic interval consonance between two tones."""
    ta = resolve_tone(a)
    tb = resolve_tone(b)
    if ta.hz <= 0 or tb.hz <= 0:
        return {"interval": "Silence", "ratio": 0.0, "score": 0.0, "consonant": False}

    raw_ratio = max(ta.hz, tb.hz) / min(ta.hz, tb.hz)
    # Fold across octaves to find harmonic relationship while preserving exact 2:1 octave check
    best_score = -0.25
    best_name = "Dissonant"

    for target_r, weight, name in CONSONANT_RATIOS:
        diff = abs(raw_ratio - target_r)
        if diff < 0.06:
            score = weight * (1.0 - diff / 0.06)
            if score > best_score:
                best_score = score
                best_name = name

    # Check folded octave ratio if multi-octave
    if best_name == "Dissonant" and raw_ratio > 2.06:
        folded = raw_ratio
        while folded > 2.06:
            folded /= 2.0
        for target_r, weight, name in CONSONANT_RATIOS:
            diff = abs(folded - target_r)
            if diff < 0.06:
                score = weight * 0.9 * (1.0 - diff / 0.06)
                if score > best_score:
                    best_score = score
                    best_name = f"Compound {name}"

    return {
        "a": str(ta),
        "b": str(tb),
        "ratio": round(raw_ratio, 4),
        "interval": best_name,
        "score": round(max(0.0, best_score), 4),
        "consonant": best_score > 0.0,
    }


def render_chord_wav(
    tones: Iterable[Union[Tone, float, str]],
    output_path: Union[str, Path],
    duration: float = 2.5,
    sample_rate: int = 22050,
) -> str:
    """Synthesize a warm breath-enveloped harmonic chord WAV file (pure stdlib)."""
    resolved: List[Tone] = [resolve_tone(t) for t in tones]
    if not resolved:
        resolved = [Tone(RADICALS["vor"].frequency_hz, "Vor")]

    duration = max(0.1, min(30.0, float(duration)))
    n_samples = int(duration * sample_rate)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    n_voices = len(resolved)
    attack = min(0.35, duration * 0.25)
    release = min(0.65, duration * 0.35)
    two_pi = 2.0 * math.pi

    frames = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        # Smooth raised-cosine breath envelope
        if t < attack:
            env = 0.5 * (1.0 - math.cos(math.pi * t / attack))
        elif t > duration - release:
            rem = max(0.0, duration - t)
            env = 0.5 * (1.0 - math.cos(math.pi * rem / release))
        else:
            env = 1.0

        # Subtle somatic breathing LFO (~0.25 Hz)
        breath_lfo = 0.92 + 0.08 * math.sin(two_pi * 0.25 * t)

        sample = 0.0
        for idx, tone in enumerate(resolved):
            # Fundamental + gentle 2nd harmonic + faint 3rd harmonic shimmer
            phase = two_pi * tone.hz * t + (idx * 0.37)
            voice = (
                0.76 * math.sin(phase)
                + 0.18 * math.sin(2.0 * phase)
                + 0.06 * math.sin(3.0 * phase)
            )
            sample += voice

        sample = (sample / n_voices) * env * breath_lfo * 0.72
        clamped = max(-1.0, min(1.0, sample))
        frames.extend(struct.pack("<h", int(clamped * 32767)))

    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))

    return str(out)

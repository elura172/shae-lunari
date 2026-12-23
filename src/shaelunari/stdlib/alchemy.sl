// std/alchemy.sl — Seven Winds Combinators & Ash-to-Starlight Helpers

Selu'Teth transmute_stream(xs, pred, transform) ⟦
    Selu'Ravyn xs ~> Elsu-Ryn (x -> pred(x)) ~> Ka-Thyra (x -> transform(x))
⟧

Selu'Teth mirror_sum(xs) ⟦
    Selu'Ravyn xs ~> Sha-Veil ~> Vor-Tara(0, (acc, x) -> acc + x)
⟧

Selu'Teth sigil_spectrum(words) ⟦
    Selu'Ravyn words ~> Ka-Thyra (w -> glyph(w))
⟧

Selu'Teth safe_rite(fallback, fn) ⟦
    Kael'Raezu ⟦
        Selu'Ravyn fn()
    ⟧ Vor'Cineris _err ⟦
        Selu'Ravyn fallback
    ⟧
⟧

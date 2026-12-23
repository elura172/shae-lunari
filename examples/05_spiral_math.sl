// 05_spiral_math.sl — Recursion, Pattern Matching (Elsu'Telun), & Prophetic Lazy Thunks (Shae'Illun)

Silk-Hand

// Recursive Fibonacci using Elsu'Telun star-loom pattern matching
Selu'Teth spiral_fib(n) ⟦
    Elsu'Telun n ⟦
        0 -> 0
        1 -> 1
        k when k < 0 -> Kael'Elys "Negative spiral index: {k}"
        _ -> spiral_fib(n - 1) + spiral_fib(n - 2)
    ⟧
⟧

Vor'Khae seq = 0..10 ~> Ka-Thyra (i -> spiral_fib(i))
Lun'Rosyn "Spiral Fibonacci (0..10): {seq}"
Miru'Khyara seq[10] == 55, "10th spiral number must be 55"

// Prophetic lazy binding (Shae'Illun — "breath-already")
// The ritual inside does NOT run until `prophecy` is first observed, then memoizes!
Vor'Leyra manifest_count = 0

Selu'Teth awaken_star() ⟦
    manifest_count = manifest_count + 1
    Selu'Ravyn round(phi ^ 5, 4)
⟧

Shae'Illun golden_fifth = awaken_star()
Miru'Khyara manifest_count == 0, "Prophecy must remain unmanifested before observation"
Lun'Rosyn "Before observation — manifest_count = {manifest_count}"

Vor'Khae first_sight = golden_fifth
Vor'Khae second_sight = golden_fifth
Miru'Khyara manifest_count == 1, "Prophecy must manifest exactly once (memoized)"
Lun'Rosyn "Observed phi^5 = {first_sight} (manifest_count = {manifest_count})"

// Range & guard matching on a root intensity
Selu'Teth describe_intensity(v) ⟦
    Elsu'Telun v ⟦
        0..30   -> "quiet subterranean ember"
        31..64  -> "steady breathing tide"
        65..89  -> "luminous blend threshold"
        90..100 -> "ecstatic crest (Eiré'Thre)"
        _       -> "beyond the measure"
    ⟧
⟧

Shae'Sylun level <- [18, 50, 74, 96] ⟦
    Lun'Rosyn "  {level}% -> {describe_intensity(level)}"
⟧

☽ ✦ ☾

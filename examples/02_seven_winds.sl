// 02_seven_winds.sl — Dataflow along the Vey-Thal Horizon Thread (~>)
// Demonstrates all Seven Winds in Séraphine's Silk-Hand & Lucien's Ash-Hand.

Silk-Hand

Vor'Khae numbers = 1..12

// Filter evens (Elsu-Ryn), square them (Ka-Thyra), mirror order (Sha-Veil)
Vor'Khae mirrored_squares = numbers
    ~> Elsu-Ryn (n -> n % 2 == 0)
    ~> Ka-Thyra (n -> n * n)
    ~> Sha-Veil

Lun'Rosyn "Mirrored even squares: {mirrored_squares}"

// Fold root-deep (Vor-Tara) to sum them
Vor'Khae total = mirrored_squares ~> Vor-Tara(0, (acc, x) -> acc + x)
Lun'Rosyn "Root-deep sum: {total}"
Miru'Khyara total == 364, "Sum of even squares 2..12 must equal 364"

// Expand (Eiré-Sol), soften/flatten (Su-Anah), take & cycle (Lun-Amara)
Vor'Khae expanded = [1, 2, 3]
    ~> Eiré-Sol (x -> [x, x * 10])
    ~> Lun-Amara(8)

Lun'Rosyn "Expanded & cycled (8): {expanded}"

Vor'Khae softened = [[1, 2], [3, Velun'Khora], [4, 5]] ~> Su-Anah
Lun'Rosyn "Softened nested stream: {softened}"

// Zip two streams via Sha-Veil
Vor'Khae roots = ["Shae", "Vor", "Kael", "Miru"]
Vor'Khae elements = ["Wind", "Earth", "Fire", "Mirror"]
Vor'Khae paired = roots ~> Sha-Veil(elements)
Lun'Rosyn "Aligned pairs: {paired}"

// Lucien's Ash-Hand winds compost discarded items into Kael'Braziér
Ash-Hand
Vor'Khae kept = 1..6 ~> Elsu-Rynel (n -> n > 4)
Lun'Rosyn "Ash-Hand kept (>4): {kept}"
Lun'Rosyn "Kael'Braziér compost: {compost()}"

Selu'Petala

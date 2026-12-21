import Foundation

enum ItemSlot: String, CaseIterable, Identifiable {
    case body, color, eyes, mouth, hat, glasses, extra, background

    var id: String { rawValue }

    var title: String {
        switch self {
        case .body: return "Body"
        case .color: return "Color"
        case .eyes: return "Eyes"
        case .mouth: return "Mouth"
        case .hat: return "Hats"
        case .glasses: return "Glasses"
        case .extra: return "Gear"
        case .background: return "Scene"
        }
    }

    var icon: String {
        switch self {
        case .body: return "circle.square"
        case .color: return "paintpalette.fill"
        case .eyes: return "eye.fill"
        case .mouth: return "mouth.fill"
        case .hat: return "graduationcap.fill"
        case .glasses: return "eyeglasses"
        case .extra: return "laptopcomputer"
        case .background: return "photo.fill"
        }
    }
}

struct ShopItem: Identifiable {
    let slot: ItemSlot
    let value: String
    let name: String
    let price: Int
    /// Level index needed (0 = Level 1).
    let minLevel: Int

    var id: String { slot.rawValue + "." + value }
    var isFree: Bool { price == 0 && minLevel == 0 }
}

enum Catalog {
    private static func item(_ slot: ItemSlot, _ value: String, _ name: String, _ price: Int, _ level: Int = 0) -> ShopItem {
        ShopItem(slot: slot, value: value, name: name, price: price, minLevel: level)
    }

    static let items: [ShopItem] = [
        item(.body, "orb", "Orb", 0), item(.body, "bean", "Bean", 0),
        item(.body, "cube", "Cube", 60, 1), item(.body, "bot", "Robot", 150, 3),

        item(.color, "indigo", "Indigo", 0), item(.color, "teal", "Teal", 0),
        item(.color, "orange", "Orange", 20), item(.color, "pink", "Pink", 20),
        item(.color, "green", "Green", 20), item(.color, "red", "Red", 30),
        item(.color, "sky", "Sky", 30), item(.color, "mint", "Mint", 40),
        item(.color, "midnight", "Midnight", 60, 2), item(.color, "gold", "Gold", 150, 5),

        item(.eyes, "dots", "Dots", 0), item(.eyes, "big", "Big eyes", 30),
        item(.eyes, "happy", "Happy", 30), item(.eyes, "sleepy", "Chill", 30),
        item(.eyes, "stars", "Starry", 120, 4),

        item(.mouth, "smile", "Smile", 0), item(.mouth, "grin", "Grin", 25),
        item(.mouth, "open", "Ooh", 25), item(.mouth, "cat", "Cat", 60, 2),

        item(.hat, "none", "No hat", 0), item(.hat, "party", "Party hat", 40),
        item(.hat, "cap", "Cap", 50), item(.hat, "beanie", "Beanie", 60),
        item(.hat, "headphones", "Headphones", 100, 2), item(.hat, "hood", "Hacker hood", 180, 4),
        item(.hat, "wizard", "Wizard hat", 220, 5), item(.hat, "crown", "Crown", 300, 7),

        item(.glasses, "none", "None", 0), item(.glasses, "round", "Round specs", 50),
        item(.glasses, "shades", "Shades", 90, 1), item(.glasses, "visor", "Cyber visor", 160, 3),

        item(.extra, "none", "None", 0), item(.extra, "coffee", "Coffee", 40),
        item(.extra, "laptop", "Laptop", 120, 2), item(.extra, "flag", "CTF flag", 100, 3),
        item(.extra, "shield", "Shield", 160, 4),

        item(.background, "plain", "Plain", 0), item(.background, "sky", "Sky", 40),
        item(.background, "sunset", "Sunset", 80, 1), item(.background, "matrix", "Matrix", 140, 3),
        item(.background, "space", "Space", 220, 6)
    ]

    static func items(for slot: ItemSlot) -> [ShopItem] { items.filter { $0.slot == slot } }

    static func find(_ slot: ItemSlot, _ value: String) -> ShopItem? {
        items.first(where: { $0.slot == slot && $0.value == value })
    }
}

enum Coins {
    /// Coins for reaching a level (index 1 = Level 2).
    static func levelReward(_ index: Int) -> Int { 40 + 20 * index }
    static let lessonReward = 10
    static let stretchReward = 15
    static let reviewReward = 5
}

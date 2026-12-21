import SwiftUI

/// The learner's buddy, drawn in a 100 x 100 coordinate space with simple shapes.
/// (Geometry matches the design prototype in tools/buddy/avatar_proto.py.)

struct AvatarConfig: Codable, Equatable {
    var body = "orb"
    var color = "indigo"
    var eyes = "dots"
    var mouth = "smile"
    var hat = "none"
    var glasses = "none"
    var extra = "none"
    var background = "plain"

    init() {}

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        let d = AvatarConfig()
        body = try c.decodeIfPresent(String.self, forKey: .body) ?? d.body
        color = try c.decodeIfPresent(String.self, forKey: .color) ?? d.color
        eyes = try c.decodeIfPresent(String.self, forKey: .eyes) ?? d.eyes
        mouth = try c.decodeIfPresent(String.self, forKey: .mouth) ?? d.mouth
        hat = try c.decodeIfPresent(String.self, forKey: .hat) ?? d.hat
        glasses = try c.decodeIfPresent(String.self, forKey: .glasses) ?? d.glasses
        extra = try c.decodeIfPresent(String.self, forKey: .extra) ?? d.extra
        background = try c.decodeIfPresent(String.self, forKey: .background) ?? d.background
    }

    func value(for slot: ItemSlot) -> String {
        switch slot {
        case .body: return body
        case .color: return color
        case .eyes: return eyes
        case .mouth: return mouth
        case .hat: return hat
        case .glasses: return glasses
        case .extra: return extra
        case .background: return background
        }
    }

    mutating func set(_ slot: ItemSlot, _ value: String) {
        switch slot {
        case .body: body = value
        case .color: color = value
        case .eyes: eyes = value
        case .mouth: mouth = value
        case .hat: hat = value
        case .glasses: glasses = value
        case .extra: extra = value
        case .background: background = value
        }
    }
}

enum AvatarMood {
    case happy, surprised, thinking, excited
}

extension Color {
    init(hex: String, opacity: Double = 1) {
        var s = hex
        if s.hasPrefix("#") { s.removeFirst() }
        let v = UInt64(s, radix: 16) ?? 0
        self.init(.sRGB,
                  red: Double((v >> 16) & 0xFF) / 255,
                  green: Double((v >> 8) & 0xFF) / 255,
                  blue: Double(v & 0xFF) / 255,
                  opacity: opacity)
    }

    /// A darker shade of a hex color.
    static func shade(_ hex: String, _ factor: Double) -> Color {
        var s = hex
        if s.hasPrefix("#") { s.removeFirst() }
        let v = UInt64(s, radix: 16) ?? 0
        return Color(.sRGB,
                     red: Double((v >> 16) & 0xFF) / 255 * factor,
                     green: Double((v >> 8) & 0xFF) / 255 * factor,
                     blue: Double(v & 0xFF) / 255 * factor,
                     opacity: 1)
    }
}

enum PathCmd {
    case m(CGFloat, CGFloat)
    case l(CGFloat, CGFloat)
    case q(CGFloat, CGFloat, CGFloat, CGFloat)   // control x, y, then end x, y
}

extension GraphicsContext {
    func ellipse(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ c: Color) {
        fill(Path(ellipseIn: CGRect(x: x, y: y, width: w, height: h)), with: .color(c))
    }

    func rrect(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ r: CGFloat, _ c: Color) {
        let radius = min(r, w / 2, h / 2)
        fill(Path(roundedRect: CGRect(x: x, y: y, width: w, height: h), cornerRadius: radius, style: .circular), with: .color(c))
    }

    func poly(_ pts: [CGPoint], _ c: Color) {
        var p = Path()
        guard let first = pts.first else { return }
        p.move(to: first)
        for pt in pts.dropFirst() { p.addLine(to: pt) }
        p.closeSubpath()
        fill(p, with: .color(c))
    }

    func line(_ x0: CGFloat, _ y0: CGFloat, _ x1: CGFloat, _ y1: CGFloat, _ c: Color, _ w: CGFloat) {
        var p = Path()
        p.move(to: CGPoint(x: x0, y: y0))
        p.addLine(to: CGPoint(x: x1, y: y1))
        stroke(p, with: .color(c), style: StrokeStyle(lineWidth: w, lineCap: .round, lineJoin: .round))
    }

    func shape(_ cmds: [PathCmd], fill fillColor: Color? = nil, stroke strokeColor: Color? = nil, width: CGFloat = 1, close: Bool = false) {
        var p = Path()
        for cmd in cmds {
            switch cmd {
            case let .m(x, y): p.move(to: CGPoint(x: x, y: y))
            case let .l(x, y): p.addLine(to: CGPoint(x: x, y: y))
            case let .q(cx, cy, x, y): p.addQuadCurve(to: CGPoint(x: x, y: y), control: CGPoint(x: cx, y: cy))
            }
        }
        if close { p.closeSubpath() }
        if let fillColor { fill(p, with: .color(fillColor)) }
        if let strokeColor {
            stroke(p, with: .color(strokeColor), style: StrokeStyle(lineWidth: width, lineCap: .round, lineJoin: .round))
        }
    }

    func vgradient(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ c1: Color, _ c2: Color) {
        fill(Path(CGRect(x: x, y: y, width: w, height: h)),
             with: .linearGradient(Gradient(colors: [c1, c2]),
                                   startPoint: CGPoint(x: x, y: y),
                                   endPoint: CGPoint(x: x, y: y + h)))
    }
}

enum AvatarRenderer {
    static let ink = Color(hex: "#2B2540")

    static let colors: [String: String] = [
        "indigo": "#6C63FF", "teal": "#2EC4B6", "orange": "#FF9F1C", "pink": "#FF6FB5",
        "green": "#4CC96F", "red": "#F25F5C", "midnight": "#3A3F6B", "mint": "#9DE3C4",
        "gold": "#F2C14E", "sky": "#4DA8FF"
    ]

    static func bounds(_ body: String) -> (CGFloat, CGFloat, CGFloat, CGFloat) {
        switch body {
        case "bean": return (28, 22, 44, 64)
        case "cube": return (22, 32, 56, 52)
        case "bot": return (24, 34, 52, 48)
        default: return (22, 30, 56, 56)
        }
    }

    static func star(cx: CGFloat, cy: CGFloat, outer: CGFloat, inner: CGFloat) -> [CGPoint] {
        (0..<10).map { k in
            let a = -Double.pi / 2 + Double(k) * Double.pi / 5
            let r = k % 2 == 0 ? outer : inner
            return CGPoint(x: cx + r * CGFloat(cos(a)), y: cy + r * CGFloat(sin(a)))
        }
    }

    // swiftlint:disable:next function_body_length cyclomatic_complexity
    static func draw(_ g: inout GraphicsContext, _ cfg: AvatarConfig, mood: AvatarMood, talk: CGFloat, blink: Bool, showBackground: Bool) {
        let colHex = colors[cfg.color] ?? "#6C63FF"
        let col = Color(hex: colHex)

        // Background, clipped to a rounded square
        if showBackground {
            var bg = g
            bg.clip(to: Path(roundedRect: CGRect(x: 0, y: 0, width: 100, height: 100), cornerRadius: 22, style: .circular))
            switch cfg.background {
            case "sky":
                bg.vgradient(0, 0, 100, 100, Color(hex: "#BFE3FF"), Color(hex: "#EAF6FF"))
            case "sunset":
                bg.vgradient(0, 0, 100, 100, Color(hex: "#FFB46B"), Color(hex: "#B86BFF"))
            case "space":
                bg.vgradient(0, 0, 100, 100, Color(hex: "#141033"), Color(hex: "#2C1F5C"))
                let stars: [(CGFloat, CGFloat, CGFloat)] = [(12, 14, 1.6), (80, 10, 1.2), (88, 40, 1.8), (8, 60, 1.2), (25, 35, 1), (70, 26, 1), (92, 75, 1.3), (15, 88, 1.5)]
                for (sx, sy, s) in stars { bg.ellipse(sx - s / 2, sy - s / 2, s, s, Color.white.opacity(0.9)) }
                bg.ellipse(74, 64, 16, 16, Color(hex: "#FF9F1C", opacity: 0.85))
                bg.ellipse(70, 70, 24, 4, Color(hex: "#FFD9A0", opacity: 0.6))
            case "matrix":
                bg.vgradient(0, 0, 100, 100, Color(hex: "#071A0E"), Color(hex: "#0F2F1A"))
                var i = 0
                for x in stride(from: 6, to: 100, by: 11) {
                    for j in 0..<6 {
                        let y = (i * 17 + j * 16) % 100
                        bg.rrect(CGFloat(x), CGFloat(y), 3, 6, 1, Color(hex: "#39FF88", opacity: 0.15 + 0.12 * Double(j % 3)))
                    }
                    i += 1
                }
            default:
                bg.rrect(0, 0, 100, 100, 22, Color(hex: "#F1EEFF"))
            }
        }

        let (x, y, w, h) = bounds(cfg.body)
        let cx = x + w / 2

        if cfg.hat == "hood" {
            g.rrect(x - 7, y - 8, w + 14, h * 0.8, 26, Color(hex: "#2F2F3A"))
        }

        // Shadow, feet, arms
        g.ellipse(cx - 22, y + h + 5, 44, 6, Color.black.opacity(0.15))
        g.ellipse(cx - 16, y + h - 4, 13, 8, Color.shade(colHex, 0.7))
        g.ellipse(cx + 3, y + h - 4, 13, 8, Color.shade(colHex, 0.7))
        g.ellipse(x - 6, y + h * 0.45, 11, 17, Color.shade(colHex, 0.85))
        g.ellipse(x + w - 5, y + h * 0.45, 11, 17, Color.shade(colHex, 0.85))

        // Body
        switch cfg.body {
        case "orb": g.ellipse(x, y, w, h, col)
        case "bean": g.rrect(x, y, w, h, 22, col)
        case "cube": g.rrect(x, y, w, h, 12, col)
        default: g.rrect(x, y, w, h, 8, col)
        }
        let isBot = cfg.body == "bot"
        if isBot {
            g.line(cx, y, cx, y - 9, ink, 1.8)
            g.ellipse(cx - 3.2, y - 14, 6.4, 6.4, Color(hex: "#F25F5C"))
            g.rrect(x - 3, y + 12, 4, 12, 2, Color.shade(colHex, 0.6))
            g.rrect(x + w - 1, y + 12, 4, 12, 2, Color.shade(colHex, 0.6))
            g.rrect(cx - 10, y + h - 14, 20, 7, 3, Color.shade(colHex, 0.8))
        }
        g.ellipse(x + w * 0.16, y + h * 0.1, w * 0.26, h * 0.16, Color.white.opacity(0.28))

        // Face
        let fy = y + h * 0.42
        if isBot { g.rrect(x + 6, fy - 9, w - 12, 24, 8, Color(hex: "#1E2235")) }
        let ex: CGFloat = 9.5
        let eyeCol = isBot ? Color.white : ink
        var eyes = cfg.eyes
        if mood == .surprised && eyes != "stars" { eyes = "big" }
        if mood == .excited && eyes == "dots" { eyes = "happy" }

        for s in [CGFloat(-1), CGFloat(1)] {
            let ecx = cx + s * ex
            if blink && eyes != "stars" {
                g.line(ecx - 3, fy, ecx + 3, fy, eyeCol, 2)
                continue
            }
            switch eyes {
            case "big":
                g.ellipse(ecx - 5.5, fy - 6, 11, 12, .white)
                g.ellipse(ecx - 2.8 + s * 0.6, fy - 2.6, 5.6, 6, ink)
                g.ellipse(ecx - 1.6, fy - 2.2, 2, 2, .white)
            case "happy":
                g.shape([.m(ecx - 4, fy + 1.5), .q(ecx, fy - 5, ecx + 4, fy + 1.5)], stroke: eyeCol, width: 2.3)
            case "sleepy":
                g.shape([.m(ecx - 4, fy - 0.5), .q(ecx, fy + 3.5, ecx + 4, fy - 0.5)], stroke: eyeCol, width: 2.3)
            case "stars":
                g.poly(star(cx: ecx, cy: fy, outer: 5.2, inner: 2.3), Color(hex: "#FFD23F"))
            default:
                g.ellipse(ecx - 3, fy - 3.5, 6, 7, eyeCol)
                if !isBot { g.ellipse(ecx - 1.6, fy - 2.6, 2, 2, Color.white.opacity(0.9)) }
            }
        }

        if !isBot {
            g.ellipse(cx - ex - 8, fy + 4, 7, 4, Color(hex: "#FF6F91", opacity: 0.35))
            g.ellipse(cx + ex + 1, fy + 4, 7, 4, Color(hex: "#FF6F91", opacity: 0.35))
        }

        // Mouth
        let my = fy + 10
        let mcol = isBot ? Color.white : ink
        var mouth = cfg.mouth
        if mood == .excited && mouth == "smile" { mouth = "grin" }
        if talk > 0.05 {
            g.ellipse(cx - 3.5, my - 1.5, 7, 2 + 5 * talk, mcol)
        } else if mood == .surprised {
            g.ellipse(cx - 2.5, my - 2, 5, 6, mcol)
        } else if mood == .thinking {
            g.line(cx - 3, my + 0.5, cx + 4, my - 0.8, mcol, 2)
        } else {
            switch mouth {
            case "grin":
                g.shape([.m(cx - 6, my - 2), .q(cx, my - 1, cx + 6, my - 2), .q(cx + 5.5, my + 6, cx, my + 6), .q(cx - 5.5, my + 6, cx - 6, my - 2)], fill: mcol, close: true)
                g.ellipse(cx - 2.5, my + 2.2, 5, 3, Color(hex: "#FF6F91"))
            case "open":
                g.ellipse(cx - 3, my - 2, 6, 6.5, mcol)
            case "cat":
                g.shape([.m(cx - 5, my - 1), .q(cx - 2.5, my + 3, cx, my - 0.5), .q(cx + 2.5, my + 3, cx + 5, my - 1)], stroke: mcol, width: 2)
            default:
                g.shape([.m(cx - 5, my - 1), .q(cx, my + 4.5, cx + 5, my - 1)], stroke: mcol, width: 2.2)
            }
        }

        // Glasses
        switch cfg.glasses {
        case "round":
            for s in [CGFloat(-1), CGFloat(1)] {
                let gx = cx + s * ex
                g.shape([.m(gx - 6.5, fy), .q(gx - 6.5, fy - 6.5, gx, fy - 6.5), .q(gx + 6.5, fy - 6.5, gx + 6.5, fy),
                         .q(gx + 6.5, fy + 6.5, gx, fy + 6.5), .q(gx - 6.5, fy + 6.5, gx - 6.5, fy)], stroke: ink, width: 1.6)
            }
            g.line(cx - 3, fy - 1, cx + 3, fy - 1, ink, 1.6)
        case "shades":
            for s in [CGFloat(-1), CGFloat(1)] { g.rrect(cx + s * ex - 7, fy - 5, 14, 9, 3.5, Color(hex: "#111111")) }
            g.line(cx - 3, fy - 2.5, cx + 3, fy - 2.5, Color(hex: "#111111"), 1.8)
            for s in [CGFloat(-1), CGFloat(1)] { g.line(cx + s * ex - 4, fy - 3, cx + s * ex - 1, fy - 3, Color.white.opacity(0.6), 1.2) }
        case "visor":
            g.rrect(cx - ex - 8, fy - 5.5, 2 * ex + 16, 10, 5, Color(hex: "#2EF2FF", opacity: 0.55))
            g.line(cx - ex - 5, fy - 2.5, cx + ex + 3, fy - 2.5, Color.white.opacity(0.8), 1.3)
        default:
            break
        }

        // Hats
        let top: CGFloat = cfg.body == "orb" ? y + 2 : y
        switch cfg.hat {
        case "cap":
            let red = "#F25F5C"
            g.shape([.m(cx - 17, top + 7), .q(cx - 16, top - 9, cx, top - 9), .q(cx + 16, top - 9, cx + 17, top + 7), .q(cx, top + 3, cx - 17, top + 7)], fill: Color(hex: red), close: true)
            g.shape([.m(cx + 5, top + 5), .q(cx + 24, top + 1, cx + 29, top + 7), .q(cx + 18, top + 9, cx + 5, top + 7)], fill: Color.shade(red, 0.8), close: true)
            g.ellipse(cx - 2, top - 11, 4, 4, Color.shade(red, 0.8))
        case "beanie":
            let t = "#2EC4B6"
            g.shape([.m(cx - 18, top + 6), .q(cx - 17, top - 14, cx, top - 14), .q(cx + 17, top - 14, cx + 18, top + 6)], fill: Color(hex: t), close: true)
            g.rrect(cx - 19, top + 1, 38, 8, 4, Color.shade(t, 0.8))
            g.ellipse(cx - 4.5, top - 20, 9, 9, .white)
        case "party":
            g.poly([CGPoint(x: cx - 11, y: top + 4), CGPoint(x: cx + 11, y: top + 4), CGPoint(x: cx + 2, y: top - 22)], Color(hex: "#FF6FB5"))
            g.poly([CGPoint(x: cx - 6.5, y: top - 5), CGPoint(x: cx + 7.5, y: top - 5), CGPoint(x: cx + 5, y: top - 10), CGPoint(x: cx - 3.5, y: top - 10)], Color(hex: "#FFD23F"))
            g.ellipse(cx - 2, top - 26, 8, 8, Color(hex: "#FFD23F"))
        case "crown":
            g.poly([CGPoint(x: cx - 15, y: top + 5), CGPoint(x: cx - 17, y: top - 11), CGPoint(x: cx - 8, y: top - 3), CGPoint(x: cx, y: top - 15),
                    CGPoint(x: cx + 8, y: top - 3), CGPoint(x: cx + 17, y: top - 11), CGPoint(x: cx + 15, y: top + 5)], Color(hex: "#F2C14E"))
            for (jx, jc) in [(CGFloat(-9), "#F25F5C"), (CGFloat(0), "#4DA8FF"), (CGFloat(9), "#4CC96F")] {
                g.ellipse(cx + jx - 2, top - 1, 4, 4, Color(hex: jc))
            }
        case "wizard":
            g.ellipse(cx - 24, top - 1, 48, 10, Color(hex: "#5B3FD1"))
            g.shape([.m(cx - 14, top + 3), .q(cx - 6, top - 20, cx + 10, top - 32), .q(cx + 6, top - 14, cx + 14, top + 3)], fill: Color(hex: "#6C4CF0"), close: true)
            g.poly(star(cx: cx - 4, cy: top - 8, outer: 2.8, inner: 1.2), Color(hex: "#FFD23F"))
            g.poly(star(cx: cx + 4, cy: top - 18, outer: 2.8, inner: 1.2), Color(hex: "#FFD23F"))
        case "headphones":
            let band = Color(hex: "#333344")
            g.shape([.m(x + 3, fy - 2), .q(cx, top - 24, x + w - 3, fy - 2)], stroke: band, width: 3.5)
            g.rrect(x - 4, fy - 8, 9, 16, 4, band)
            g.rrect(x + w - 5, fy - 8, 9, 16, 4, band)
            g.rrect(x - 2, fy - 5, 4, 10, 2, Color(hex: "#FF6FB5"))
            g.rrect(x + w - 2, fy - 5, 4, 10, 2, Color(hex: "#FF6FB5"))
        case "hood":
            g.line(cx - 6, y + h * 0.72, cx - 7, y + h * 0.9, Color(hex: "#DDDDDD"), 1.2)
            g.line(cx + 6, y + h * 0.72, cx + 7, y + h * 0.9, Color(hex: "#DDDDDD"), 1.2)
        default:
            break
        }

        // Held extras
        let hx = x + w + 1
        let hy = y + h * 0.55
        switch cfg.extra {
        case "laptop":
            g.rrect(cx - 16, y + h - 3, 32, 4, 1.5, Color(hex: "#9AA0B5"))
            g.poly([CGPoint(x: cx - 13, y: y + h - 3), CGPoint(x: cx + 13, y: y + h - 3), CGPoint(x: cx + 11, y: y + h - 19), CGPoint(x: cx - 11, y: y + h - 19)], Color(hex: "#2B2F3F"))
            for i in 0..<3 {
                let ly = y + h - 15 + CGFloat(i) * 3.5
                g.line(cx - 7, ly, cx - 7 + (i == 1 ? 13 : 8), ly, Color(hex: "#39FF88"), 1.2)
            }
        case "shield":
            g.shape([.m(hx, hy - 9), .q(hx + 7, hy - 7, hx + 13, hy - 9), .q(hx + 14, hy + 5, hx + 6.5, hy + 11), .q(hx - 1, hy + 5, hx, hy - 9)],
                    fill: Color(hex: "#4DA8FF"), stroke: .white, width: 1.4, close: true)
            g.shape([.m(hx + 3.5, hy + 0.5), .l(hx + 6, hy + 3.5), .l(hx + 10, hy - 3)], stroke: .white, width: 1.8)
        case "coffee":
            g.rrect(hx, hy - 4, 10, 12, 2, .white)
            g.rrect(hx, hy - 1, 10, 4, 0, Color(hex: "#8B5E3C"))
            g.shape([.m(hx + 10, hy - 1), .q(hx + 15, hy + 1, hx + 10, hy + 5)], stroke: .white, width: 1.6)
            for sx in [CGFloat(3), CGFloat(7)] {
                g.shape([.m(hx + sx, hy - 6), .q(hx + sx - 2, hy - 9, hx + sx, hy - 12)], stroke: Color(hex: "#AAAAAA", opacity: 0.8), width: 1.1)
            }
        case "flag":
            g.line(hx + 3, hy + 8, hx + 3, hy - 22, Color(hex: "#555555"), 1.6)
            g.poly([CGPoint(x: hx + 3, y: hy - 22), CGPoint(x: hx + 17, y: hy - 17), CGPoint(x: hx + 3, y: hy - 12)], Color(hex: "#F25F5C"))
        default:
            break
        }
    }
}

/// The buddy, with blinking and (optionally) a talking mouth.
struct AvatarView: View {
    var config: AvatarConfig
    var mood: AvatarMood = .happy
    var talking: Bool = false
    var showBackground: Bool = true
    var bounce: Bool = false

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 20.0)) { timeline in
            let t = timeline.date.timeIntervalSinceReferenceDate
            let blink = t.truncatingRemainder(dividingBy: 4.2) < 0.13
            let talk: CGFloat = talking ? CGFloat(0.35 + 0.65 * abs(sin(t * 9))) : 0
            let hop: CGFloat = bounce ? CGFloat(-abs(sin(t * 4)) * 3) : 0
            Canvas { ctx, size in
                var g = ctx
                g.scaleBy(x: size.width / 100, y: size.height / 100)
                if hop != 0 && !showBackground { g.translateBy(x: 0, y: hop) }
                AvatarRenderer.draw(&g, config, mood: mood, talk: talk, blink: blink, showBackground: showBackground)
            }
        }
        .aspectRatio(1, contentMode: .fit)
        .accessibilityLabel("Your buddy")
    }
}

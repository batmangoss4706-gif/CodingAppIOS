import SwiftUI
import UIKit
import CoreText

/// The look: a 1979 mission console. Petrol plastic casing, chunky keys, inset screens,
/// and a four-colour racing stripe that marks progress.
enum Theme {
    // Casing
    static let caseTop = Color(hex: "#1A4651")
    static let caseBottom = Color(hex: "#12333C")
    static let panelHi = Color(hex: "#2D6875")
    static let panel = Color(hex: "#1F505C")
    static let panelEdge = Color(hex: "#0A2229")
    // Screens
    static let screen = Color(hex: "#071A1C")
    static let screenGlow = Color(hex: "#0E3032")
    static let mint = Color(hex: "#CFF5DC")
    // Keys and stripes
    static let bone = Color(hex: "#F0E4CB")
    static let coral = Color(hex: "#FF7A70")
    static let tangerine = Color(hex: "#FF8A42")
    static let mustard = Color(hex: "#F9BE3E")
    static let aqua = Color(hex: "#3FC9B4")
    // Text
    static let ink = Color(hex: "#1C1712")
    static let text = Color(hex: "#F6EEDD")
    static let dim = Color(hex: "#A9CBC8")

    static let stripes: [Color] = [Color(hex: "#F0524B"), Color(hex: "#FF7F32"), mustard, aqua]

    static var casing: LinearGradient {
        LinearGradient(colors: [caseTop, caseBottom], startPoint: .top, endPoint: .bottom)
    }

    static let displayName = "Michroma-Regular"

    /// Wide display face for titles and readouts. Scales with the user's text size.
    static func display(_ size: CGFloat, relativeTo style: Font.TextStyle = .title2) -> Font {
        .custom(displayName, size: size, relativeTo: style)
    }

    /// Registers the bundled font and styles the navigation bars. Call once at launch.
    static func install() {
        if let url = Bundle.main.url(forResource: displayName, withExtension: "ttf") {
            CTFontManagerRegisterFontsForURL(url as CFURL, .process, nil)
        }
        let bar = UINavigationBarAppearance()
        bar.configureWithOpaqueBackground()
        bar.backgroundColor = UIColor(caseTop)
        bar.shadowColor = .clear
        let textColor = UIColor(text)
        bar.titleTextAttributes = [
            .foregroundColor: textColor,
            .font: UIFont(name: displayName, size: 14) ?? UIFont.boldSystemFont(ofSize: 16)
        ]
        bar.largeTitleTextAttributes = [
            .foregroundColor: textColor,
            .font: UIFont(name: displayName, size: 25) ?? UIFont.boldSystemFont(ofSize: 32)
        ]
        UINavigationBar.appearance().standardAppearance = bar
        UINavigationBar.appearance().compactAppearance = bar
        UINavigationBar.appearance().scrollEdgeAppearance = bar
    }
}

// MARK: - Surfaces

private struct PanelSurface: ViewModifier {
    var tint: Color?
    var radius: CGFloat

    func body(content: Content) -> some View {
        let shape = RoundedRectangle(cornerRadius: radius, style: .continuous)
        content.background {
            ZStack {
                shape.fill(Theme.panelEdge)
                    .offset(y: 5)
                    .shadow(color: .black.opacity(0.35), radius: 6, y: 5)
                shape.fill(LinearGradient(stops: [
                    .init(color: Theme.panelHi, location: 0),
                    .init(color: Theme.panel, location: 0.28),
                    .init(color: Theme.panel, location: 1)
                ], startPoint: .top, endPoint: .bottom))
                if let tint { shape.fill(tint.opacity(0.13)) }
                shape.strokeBorder(LinearGradient(colors: [.white.opacity(0.28), .white.opacity(0.04), .black.opacity(0.2)],
                                                  startPoint: .top, endPoint: .bottom), lineWidth: 1.5)
            }
        }
        .padding(.bottom, 5)
    }
}

private struct ScreenSurface: ViewModifier {
    var radius: CGFloat

    func body(content: Content) -> some View {
        let shape = RoundedRectangle(cornerRadius: radius, style: .continuous)
        content.background {
            ZStack {
                shape.fill(
                    RadialGradient(colors: [Theme.screenGlow, Theme.screen], center: .top, startRadius: 4, endRadius: 320)
                        .shadow(.inner(color: .black.opacity(0.85), radius: 5, y: 3))
                )
                // Scanlines sit behind the text so code stays crisp.
                Canvas { ctx, size in
                    var y: CGFloat = 0
                    while y < size.height {
                        ctx.fill(Path(CGRect(x: 0, y: y, width: size.width, height: 1)), with: .color(.black.opacity(0.22)))
                        y += 3
                    }
                }
                .clipShape(shape)
                shape.strokeBorder(LinearGradient(colors: [.black.opacity(0.7), .white.opacity(0.16)],
                                                  startPoint: .top, endPoint: .bottom), lineWidth: 1.5)
            }
        }
    }
}

private struct PlasticSurface: ViewModifier {
    var tint: Color
    var radius: CGFloat

    func body(content: Content) -> some View {
        let shape = RoundedRectangle(cornerRadius: radius, style: .continuous)
        content.background {
            ZStack {
                shape.fill(tint).overlay(shape.fill(Color.black.opacity(0.42))).offset(y: 5)
                shape.fill(tint.gradient)
                shape.strokeBorder(LinearGradient(colors: [.white.opacity(0.55), .clear], startPoint: .top, endPoint: .center), lineWidth: 1.5)
            }
        }
        .padding(.bottom, 5)
    }
}

extension View {
    /// A raised piece of casing.
    func panel(tint: Color? = nil, radius: CGFloat = 14) -> some View {
        modifier(PanelSurface(tint: tint, radius: radius))
    }

    /// An inset glowing screen.
    func crt(radius: CGFloat = 11) -> some View {
        modifier(ScreenSurface(radius: radius))
    }

    /// Solid coloured plastic with a visible side.
    func plastic(_ tint: Color, radius: CGFloat = 14) -> some View {
        modifier(PlasticSurface(tint: tint, radius: radius))
    }

    func consoleBackground() -> some View {
        background(Theme.casing.ignoresSafeArea())
    }
}

// MARK: - Keys

enum KeyTone {
    case bone, tangerine, mustard, aqua, coral, casing

    var face: Color {
        switch self {
        case .bone: return Theme.bone
        case .tangerine: return Color(hex: "#FF7F32")
        case .mustard: return Theme.mustard
        case .aqua: return Theme.aqua
        case .coral: return Color(hex: "#F0645C")
        case .casing: return Theme.panelHi
        }
    }

    var side: Color {
        switch self {
        case .bone: return Color(hex: "#A8987A")
        case .tangerine: return Color(hex: "#A8420F")
        case .mustard: return Color(hex: "#A8730F")
        case .aqua: return Color(hex: "#14776A")
        case .coral: return Color(hex: "#8E211F")
        case .casing: return Theme.panelEdge
        }
    }

    var legend: Color { self == .casing ? Theme.text : Theme.ink }
}

/// The physical key: a face that travels down onto its darker side.
struct KeyCap<Content: View>: View {
    let tone: KeyTone
    var pressed = false
    var radius: CGFloat = 12
    var depth: CGFloat = 6
    @ViewBuilder var content: Content

    var body: some View {
        let shape = RoundedRectangle(cornerRadius: radius, style: .continuous)
        content
            .foregroundStyle(tone.legend)
            .background {
                ZStack {
                    shape.fill(tone.face)
                    shape.fill(LinearGradient(colors: [.white.opacity(0.2), .clear], startPoint: .top, endPoint: .center))
                    shape.strokeBorder(LinearGradient(colors: [.white.opacity(tone == .casing ? 0.3 : 0.65), .clear],
                                                      startPoint: .top, endPoint: .center), lineWidth: 1.5)
                }
            }
            .offset(y: pressed ? depth - 1.5 : 0)
            .background {
                shape.fill(tone.side)
                    .offset(y: depth)
                    .shadow(color: .black.opacity(0.4), radius: pressed ? 2 : 5, y: pressed ? 1 : 4)
            }
            .padding(.bottom, depth)
            .animation(.spring(response: 0.16, dampingFraction: 0.7), value: pressed)
    }
}

enum Haptics {
    static func key() { UIImpactFeedbackGenerator(style: .rigid).impactOccurred(intensity: 0.6) }
}

struct KeyStyle: ButtonStyle {
    var tone: KeyTone = .bone
    var fill = false
    var alignment: Alignment = .center
    var compact = false

    func makeBody(configuration: Configuration) -> some View {
        KeyStyleBody(configuration: configuration, style: self)
    }
}

private struct KeyStyleBody: View {
    let configuration: ButtonStyleConfiguration
    let style: KeyStyle
    @Environment(\.isEnabled) private var isEnabled

    var body: some View {
        KeyCap(tone: style.tone, pressed: configuration.isPressed, depth: style.compact ? 4 : 6) {
            configuration.label
                .font(.system(style.compact ? .subheadline : .body, weight: .bold))
                .multilineTextAlignment(style.alignment == .leading ? .leading : .center)
                .padding(.horizontal, style.compact ? 12 : 16)
                .padding(.vertical, style.compact ? 8 : 12)
                .frame(maxWidth: style.fill ? .infinity : nil, alignment: style.alignment)
        }
        .contentShape(Rectangle())
        .opacity(isEnabled ? 1 : 0.55)
        .onChange(of: configuration.isPressed) { _, down in
            if down { Haptics.key() }
        }
    }
}

// MARK: - Instruments

struct LED: View {
    let color: Color
    var body: some View {
        Circle()
            .fill(color)
            .overlay(Circle().fill(Color.white.opacity(0.45)).frame(width: 4, height: 4).offset(x: -1.5, y: -2))
            .frame(width: 11, height: 11)
            .shadow(color: color.opacity(0.9), radius: 4)
    }
}

/// A row of lit segments, like a tape-deck level meter.
struct ProgressBar: View {
    let value: Double
    var color: Color = Theme.mustard
    var height: CGFloat = 12

    var body: some View {
        Canvas { ctx, size in
            let inset: CGFloat = 2.5
            let gap: CGFloat = 2.5
            let width = size.width - inset * 2
            let count = max(6, Int(width / 11))
            let segment = (width - gap * CGFloat(count - 1)) / CGFloat(count)
            let v = min(1, max(0, value))
            let lit = v <= 0 ? 0 : max(1, Int((v * Double(count)).rounded()))
            for i in 0..<count {
                let rect = CGRect(x: inset + CGFloat(i) * (segment + gap), y: inset, width: segment, height: size.height - inset * 2)
                let path = Path(roundedRect: rect, cornerRadius: 1.5)
                ctx.fill(path, with: .color(i < lit ? color : Color(hex: "#16383C")))
                if i < lit {
                    let shine = CGRect(x: rect.minX, y: rect.minY, width: rect.width, height: rect.height * 0.35)
                    ctx.fill(Path(shine), with: .color(.white.opacity(0.28)))
                }
            }
        }
        .frame(height: height)
        .background(Color(hex: "#081D20"), in: RoundedRectangle(cornerRadius: 4))
        .accessibilityElement()
        .accessibilityLabel("Progress")
        .accessibilityValue("\(Int(value * 100)) percent")
    }
}

/// The four-band stripe that weaves between lesson keys. Lit once the lesson above it is done.
struct StripeTrack: View {
    let lit: [Bool]
    let rowHeight: CGFloat
    static let keyCenterY: CGFloat = 40

    static func keyX(_ i: Int) -> CGFloat { i % 2 == 0 ? 36 : 84 }

    var body: some View {
        Canvas { ctx, _ in
            guard lit.count > 1 else { return }
            for i in 0..<(lit.count - 1) {
                let x0 = Self.keyX(i), x1 = Self.keyX(i + 1)
                let y0 = CGFloat(i) * rowHeight + Self.keyCenterY
                let y1 = y0 + rowHeight
                let mid = (y0 + y1) / 2
                for (k, color) in Theme.stripes.enumerated() {
                    let o = (CGFloat(k) - 1.5) * 7
                    var p = Path()
                    p.move(to: CGPoint(x: x0 + o, y: y0))
                    p.addCurve(to: CGPoint(x: x1 + o, y: y1),
                               control1: CGPoint(x: x0 + o, y: mid),
                               control2: CGPoint(x: x1 + o, y: mid))
                    let off = k % 2 == 0 ? Color(hex: "#215059") : Color(hex: "#1D4750")
                    ctx.stroke(p, with: .color(lit[i] ? color : off), lineWidth: 7.4)
                }
            }
        }
        .accessibilityHidden(true)
    }
}

/// A 1970s sunrise made of the stripe colours.
struct StripeSunrise: View {
    var body: some View {
        Canvas { ctx, size in
            let center = CGPoint(x: size.width / 2, y: size.height)
            let outer = min(size.width / 2, size.height) * 0.94
            let band = outer * 0.13
            for (k, color) in Theme.stripes.enumerated() {
                let r = outer - CGFloat(k) * band - band / 2
                var p = Path()
                p.addArc(center: center, radius: r, startAngle: .degrees(180), endAngle: .degrees(360), clockwise: false)
                ctx.stroke(p, with: .color(color), lineWidth: band + 0.5)
            }
        }
        .accessibilityHidden(true)
    }
}

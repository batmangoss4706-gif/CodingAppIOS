import SwiftUI

/// Lays children out left to right, wrapping onto new rows.
struct FlowLayout: Layout {
    var spacing: CGFloat = 12

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let maxWidth = proposal.width ?? 340
        var x: CGFloat = 0, y: CGFloat = 0, rowHeight: CGFloat = 0, widest: CGFloat = 0
        for v in subviews {
            let size = v.sizeThatFits(.unspecified)
            if x > 0 && x + size.width > maxWidth {
                x = 0
                y += rowHeight + spacing
                rowHeight = 0
            }
            x += size.width + spacing
            widest = max(widest, x - spacing)
            rowHeight = max(rowHeight, size.height)
        }
        return CGSize(width: min(maxWidth, widest), height: y + rowHeight)
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        // Work out rows first so each row can be centered.
        var rows: [[(Subviews.Element, CGSize)]] = [[]]
        var rowWidth: CGFloat = 0
        for v in subviews {
            let size = v.sizeThatFits(.unspecified)
            if rowWidth > 0 && rowWidth + size.width > bounds.width {
                rows.append([])
                rowWidth = 0
            }
            rows[rows.count - 1].append((v, size))
            rowWidth += size.width + spacing
        }
        var y = bounds.minY
        for row in rows where !row.isEmpty {
            let width = row.map { $0.1.width }.reduce(0, +) + spacing * CGFloat(row.count - 1)
            let height = row.map { $0.1.height }.max() ?? 0
            var x = bounds.minX + max(0, (bounds.width - width) / 2)
            for (v, size) in row {
                v.place(at: CGPoint(x: x, y: y + (height - size.height) / 2), proposal: ProposedViewSize(size))
                x += size.width + spacing
            }
            y += height + spacing
        }
    }
}

/// Two eyes and a mouth, for code-piece characters.
struct ActorFace: View {
    var mood: String
    var ink: Color = Color(hex: "#2B2540")

    var body: some View {
        Canvas { ctx, size in
            var g = ctx
            g.scaleBy(x: size.width / 40, y: size.height / 20)
            switch mood {
            case "surprised":
                g.ellipse(9, 3, 7, 8, .white); g.ellipse(11, 5, 3.5, 4, ink)
                g.ellipse(24, 3, 7, 8, .white); g.ellipse(26, 5, 3.5, 4, ink)
                g.ellipse(17.5, 13, 5, 6, ink)
            case "sad":
                g.ellipse(11, 5, 4, 5, ink); g.ellipse(25, 5, 4, 5, ink)
                g.shape([.m(15, 17), .q(20, 12, 25, 17)], stroke: ink, width: 1.8)
            case "sleepy":
                g.shape([.m(10, 7), .q(13, 10, 16, 7)], stroke: ink, width: 1.8)
                g.shape([.m(24, 7), .q(27, 10, 30, 7)], stroke: ink, width: 1.8)
                g.line(17, 15, 23, 15, ink, 1.8)
            case "excited":
                g.shape([.m(10, 9), .q(13, 3, 16, 9)], stroke: ink, width: 2)
                g.shape([.m(24, 9), .q(27, 3, 30, 9)], stroke: ink, width: 2)
                g.shape([.m(15, 12), .q(20, 13, 25, 12), .q(24, 19, 20, 19), .q(16, 19, 15, 12)], fill: ink, close: true)
            default:
                g.ellipse(11, 4, 4, 5, ink); g.ellipse(25, 4, 4, 5, ink)
                g.ellipse(12, 5, 1.4, 1.4, .white); g.ellipse(26, 5, 1.4, 1.4, .white)
                g.shape([.m(15, 13), .q(20, 18, 25, 13)], stroke: ink, width: 1.8)
            }
        }
        .frame(width: 40, height: 20)
    }
}

struct ActorView: View {
    let actor: ActorState

    private var tint: Color {
        if actor.kind == "var" || actor.kind == "value" {
            if actor.value == "True" { return ActorPalette.color("green") }
            if actor.value == "False" { return ActorPalette.color("red") }
        }
        return ActorPalette.color(actor.color)
    }

    var body: some View {
        Group {
            switch actor.kind {
            case "list": listBody
            case "dict": dictBody
            case "func": funcBody
            case "value": valueBody
            default: varBody
            }
        }
        .scaleEffect(actor.focused ? 1.1 : 1)
        .offset(y: actor.focused ? -6 : 0)
        .shadow(color: actor.focused ? tint.opacity(0.7) : .clear, radius: actor.focused ? 12 : 0)
        .animation(.spring(response: 0.45, dampingFraction: 0.55), value: actor.focused)
    }

    private func plate(_ text: String) -> some View {
        Text(text.isEmpty ? " " : text)
            .font(.system(size: 15, weight: .bold, design: .monospaced))
            .lineLimit(1)
            .minimumScaleFactor(0.5)
            .foregroundStyle(Color(hex: "#2B2540"))
            .padding(.horizontal, 8).padding(.vertical, 5)
            .frame(minWidth: 44)
            .background(Color.white, in: RoundedRectangle(cornerRadius: 8))
            .id(text)
            .transition(.scale(scale: 0.3).combined(with: .opacity))
    }

    private func nameTag(_ text: String) -> some View {
        Text(text)
            .font(.system(size: 13, weight: .semibold, design: .monospaced))
            .padding(.horizontal, 8).padding(.vertical, 3)
            .background(Color(.systemBackground).opacity(0.9), in: Capsule())
            .overlay(Capsule().stroke(tint.opacity(0.6), lineWidth: 1.5))
    }

    // A variable: a box buddy holding its value, with its name on a tag.
    private var varBody: some View {
        VStack(spacing: 6) {
            VStack(spacing: 6) {
                ActorFace(mood: actor.mood)
                plate(actor.value)
            }
            .padding(10)
            .frame(minWidth: 92)
            .background(tint.gradient, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
            nameTag(actor.label)
        }
    }

    // A plain value floating around (no name yet).
    private var valueBody: some View {
        VStack(spacing: 4) {
            HStack(spacing: 6) {
                ActorFace(mood: actor.mood).scaleEffect(0.8).frame(width: 32, height: 16)
                plate(actor.value)
            }
            .padding(.horizontal, 10).padding(.vertical, 8)
            .background(tint.gradient, in: Capsule())
            if !actor.label.isEmpty {
                Text(actor.label).font(.caption2.weight(.semibold)).foregroundStyle(.secondary)
            }
        }
    }

    // A list: a little train of numbered slots.
    private var listBody: some View {
        VStack(spacing: 6) {
            HStack(spacing: 4) {
                ActorFace(mood: actor.mood).scaleEffect(0.8).frame(width: 32, height: 16)
                Text(actor.label).font(.system(size: 13, weight: .bold, design: .monospaced)).foregroundStyle(.white)
            }
            HStack(spacing: 4) {
                if actor.items.isEmpty {
                    Text("empty").font(.caption.italic()).foregroundStyle(.white.opacity(0.85)).padding(8)
                }
                ForEach(Array(actor.items.enumerated()), id: \.offset) { i, item in
                    VStack(spacing: 2) {
                        Text(item)
                            .font(.system(size: 13, weight: .bold, design: .monospaced))
                            .lineLimit(1).minimumScaleFactor(0.5)
                            .foregroundStyle(Color(hex: "#2B2540"))
                            .padding(.horizontal, 6).padding(.vertical, 5)
                            .frame(minWidth: 34)
                            .background(Color.white, in: RoundedRectangle(cornerRadius: 6))
                            .id("\(i)-\(item)")
                            .transition(.scale.combined(with: .opacity))
                        Text("\(i)").font(.system(size: 10, weight: .semibold, design: .monospaced)).foregroundStyle(.white.opacity(0.85))
                    }
                }
            }
        }
        .padding(10)
        .background(tint.gradient, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    // A dictionary: key cards pointing at value cards.
    private var dictBody: some View {
        VStack(alignment: .leading, spacing: 5) {
            HStack(spacing: 4) {
                ActorFace(mood: actor.mood).scaleEffect(0.8).frame(width: 32, height: 16)
                Text(actor.label).font(.system(size: 13, weight: .bold, design: .monospaced)).foregroundStyle(.white)
            }
            if actor.pairs.isEmpty {
                Text("empty {}").font(.caption.italic()).foregroundStyle(.white.opacity(0.85))
            }
            ForEach(Array(actor.pairs.enumerated()), id: \.offset) { _, pair in
                HStack(spacing: 4) {
                    Text(pair.first ?? "")
                        .font(.system(size: 12, weight: .bold, design: .monospaced))
                        .padding(.horizontal, 6).padding(.vertical, 3)
                        .background(Color.white.opacity(0.85), in: RoundedRectangle(cornerRadius: 5))
                    Image(systemName: "arrow.right").font(.caption2.bold()).foregroundStyle(.white)
                    Text(pair.count > 1 ? pair[1] : "")
                        .font(.system(size: 12, weight: .bold, design: .monospaced))
                        .padding(.horizontal, 6).padding(.vertical, 3)
                        .background(Color.white, in: RoundedRectangle(cornerRadius: 5))
                        .id(pair.joined(separator: "|"))
                        .transition(.scale.combined(with: .opacity))
                }
                .foregroundStyle(Color(hex: "#2B2540"))
            }
        }
        .padding(10)
        .background(tint.gradient, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    // A function: a little machine that takes things in and hands things back.
    private var funcBody: some View {
        VStack(spacing: 6) {
            HStack(spacing: 6) {
                Image(systemName: "gearshape.2.fill").foregroundStyle(.white.opacity(0.9))
                ActorFace(mood: actor.mood).scaleEffect(0.8).frame(width: 32, height: 16)
            }
            Text(actor.label)
                .font(.system(size: 13, weight: .bold, design: .monospaced))
                .foregroundStyle(.white)
            if !actor.value.isEmpty { plate(actor.value) }
        }
        .padding(10)
        .frame(minWidth: 110)
        .background(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .fill(tint.gradient)
                .overlay(RoundedRectangle(cornerRadius: 14).stroke(Color.white.opacity(0.5), style: StrokeStyle(lineWidth: 2, dash: [5, 4])).padding(3))
        )
    }
}

struct ExplainerPlayerView: View {
    @EnvironmentObject var store: AppStore
    @Environment(\.dismiss) private var dismiss
    let lesson: Lesson
    @StateObject private var model: ExplainerModel

    init(lesson: Lesson, explainer: Explainer) {
        self.lesson = lesson
        _model = StateObject(wrappedValue: ExplainerModel(explainer: explainer))
    }

    var body: some View {
        let state = model.state
        VStack(spacing: 0) {
            header
            ScrollView {
                VStack(spacing: 14) {
                    codePanel(state)
                    stage(state)
                    if !state.output.isEmpty { ConsoleView(output: state.output.joined(separator: "\n")) }
                }
                .padding()
            }
            narrator(state)
            controls
        }
        .background(Color(.systemGroupedBackground))
        .onAppear {
            model.start()
            store.markExplainerWatched(lesson.id)
        }
        .onDisappear { model.stop() }
    }

    private var header: some View {
        HStack {
            VStack(alignment: .leading, spacing: 2) {
                Text("Explainer").font(.caption.weight(.bold)).foregroundStyle(.indigo)
                Text(model.explainer.title).font(.headline)
            }
            Spacer()
            Button {
                model.voiceOn.toggle()
            } label: {
                Image(systemName: model.voiceOn ? "speaker.wave.2.fill" : "speaker.slash.fill")
                    .font(.title3)
            }
            .accessibilityLabel(model.voiceOn ? "Turn voice off" : "Turn voice on")
            Button {
                dismiss()
            } label: {
                Image(systemName: "xmark.circle.fill").font(.title2).foregroundStyle(.secondary)
            }
            .padding(.leading, 8)
        }
        .padding()
    }

    private func codePanel(_ state: StageState) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            ForEach(Array(model.explainer.code.enumerated()), id: \.offset) { i, line in
                HStack(spacing: 6) {
                    Image(systemName: "arrowtriangle.right.fill")
                        .font(.system(size: 9))
                        .foregroundStyle(.orange)
                        .opacity(state.line == i ? 1 : 0)
                    Text("\(i + 1)")
                        .font(.system(size: 11, design: .monospaced))
                        .foregroundStyle(.secondary)
                        .frame(width: 16, alignment: .trailing)
                    Text(line.isEmpty ? " " : line)
                        .font(.system(size: 13, design: .monospaced))
                        .lineLimit(1)
                        .minimumScaleFactor(0.6)
                    Spacer(minLength: 0)
                }
                .padding(.vertical, 3)
                .padding(.horizontal, 6)
                .background(state.line == i ? Color.yellow.opacity(0.28) : Color.clear, in: RoundedRectangle(cornerRadius: 6))
            }
        }
        .padding(8)
        .background(Color(.secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 12))
        .animation(.easeInOut(duration: 0.25), value: state.line)
    }

    private func stage(_ state: StageState) -> some View {
        FlowLayout(spacing: 14) {
            ForEach(state.actors) { actor in
                ActorView(actor: actor)
                    .transition(.asymmetric(insertion: .scale(scale: 0.2).combined(with: .opacity),
                                            removal: .scale(scale: 0.2).combined(with: .opacity)))
            }
        }
        .frame(maxWidth: .infinity, minHeight: 170)
        .padding(.vertical, 18)
        .padding(.horizontal, 8)
        .background(
            RoundedRectangle(cornerRadius: 16)
                .fill(LinearGradient(colors: [Color.indigo.opacity(0.08), Color.teal.opacity(0.08)], startPoint: .top, endPoint: .bottom))
        )
        .overlay(alignment: .topLeading) {
            Text("Inside the computer's memory")
                .font(.caption2.weight(.semibold))
                .foregroundStyle(.secondary)
                .padding(8)
        }
    }

    private func narrator(_ state: StageState) -> some View {
        HStack(alignment: .bottom, spacing: 8) {
            AvatarView(config: store.progress.avatar, mood: state.buddyMood, talking: model.talking, showBackground: false)
                .frame(width: 74, height: 74)
            Text(MarkdownText.attributed(state.say))
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
                .padding(12)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color(.secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 14))
                .id(model.index)
                .transition(.opacity)
        }
        .padding(.horizontal)
        .padding(.top, 6)
        .animation(.easeInOut(duration: 0.2), value: model.index)
    }

    private var controls: some View {
        VStack(spacing: 10) {
            HStack(spacing: 4) {
                ForEach(0..<model.stepCount, id: \.self) { i in
                    Capsule()
                        .fill(i <= model.index ? Color.indigo : Color(.systemGray4))
                        .frame(height: 5)
                        .onTapGesture { model.go(to: i, speak: true) }
                }
            }
            HStack(spacing: 34) {
                Button { model.restart() } label: { Image(systemName: "arrow.counterclockwise") }
                Button { model.previous() } label: { Image(systemName: "backward.fill") }
                    .disabled(model.index == 0)
                Button { model.togglePlay() } label: {
                    Image(systemName: model.playing ? "pause.circle.fill" : (model.finished ? "arrow.clockwise.circle.fill" : "play.circle.fill"))
                        .font(.system(size: 46))
                }
                Button { model.next() } label: { Image(systemName: "forward.fill") }
                    .disabled(model.index >= model.stepCount - 1)
                Button { dismiss() } label: { Text("Done").font(.subheadline.bold()) }
            }
            .font(.title3)
        }
        .padding()
        .background(.bar)
    }
}

/// The "Stuck?" card shown on lesson and challenge screens.
struct StuckCard: View {
    @EnvironmentObject var store: AppStore
    let lesson: Lesson
    var emphasized: Bool
    @State private var showing = false

    var body: some View {
        if let explainer = lesson.explainer {
            Button {
                showing = true
            } label: {
                HStack(spacing: 12) {
                    ZStack(alignment: .bottomTrailing) {
                        StaticAvatarView(config: store.progress.avatar, showBackground: false)
                            .frame(width: 48, height: 48)
                        Image(systemName: "play.circle.fill")
                            .font(.title3)
                            .foregroundStyle(.white, Color.indigo)
                    }
                    VStack(alignment: .leading, spacing: 2) {
                        Text(emphasized ? "Stuck? Watch a quick video" : "Watch the explainer video")
                            .font(.subheadline.weight(.bold))
                        Text("\(store.progress.buddyName) acts out \(explainer.title.lowercased()) step by step.")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                            .multilineTextAlignment(.leading)
                    }
                    Spacer()
                    Image(systemName: "chevron.right").font(.caption).foregroundStyle(.tertiary)
                }
                .padding(12)
                .background(emphasized ? Color.indigo.opacity(0.14) : Color(.secondarySystemBackground),
                            in: RoundedRectangle(cornerRadius: 14))
                .overlay(RoundedRectangle(cornerRadius: 14).stroke(emphasized ? Color.indigo.opacity(0.5) : Color.clear, lineWidth: 1.5))
            }
            .buttonStyle(.plain)
            .fullScreenCover(isPresented: $showing) {
                ExplainerPlayerView(lesson: lesson, explainer: explainer)
                    .environmentObject(store)
            }
        }
    }
}

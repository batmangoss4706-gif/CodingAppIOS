import SwiftUI

struct LessonView: View {
    @EnvironmentObject var store: AppStore
    let lesson: Lesson

    var body: some View {
        let rec = store.record(lesson.id)
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                VStack(alignment: .leading, spacing: 8) {
                    if let unit = store.unit(for: lesson) {
                        Text(unit.title)
                            .font(.subheadline.weight(.bold)).foregroundStyle(Theme.aqua)
                    }
                    Text(lesson.title).font(Theme.display(23))
                    Text(lesson.summary).foregroundStyle(Theme.dim)
                    HStack {
                        Chip(text: "\(lesson.minutes) min", color: Theme.dim)
                        ForEach(lesson.skills, id: \.self) { Chip(text: $0) }
                    }
                }

                ForEach(Array(lesson.sections.enumerated()), id: \.offset) { _, section in
                    SectionView(section: section)
                }

                StuckCard(lesson: lesson, emphasized: false)

                CareerCard(lesson: lesson)

                VStack(spacing: 10) {
                    NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: .main)) {
                        HStack {
                            Image(systemName: rec.completed ? "checkmark.seal.fill" : "puzzlepiece.fill")
                            Text(rec.completed ? "Redo the challenge" : "Start the challenge")
                            Spacer()
                            Text("\(lesson.xp) XP").font(.subheadline)
                        }
                    }
                    .buttonStyle(KeyStyle(tone: .tangerine, fill: true))
                    if lesson.stretch != nil {
                        if rec.completed {
                            NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: .stretch)) {
                                HStack {
                                    Image(systemName: rec.stretchCompleted ? "star.fill" : "star")
                                    Text(rec.stretchCompleted ? "Stretch challenge done" : "Try the stretch challenge")
                                    Spacer()
                                    Text("+20 XP").font(.subheadline)
                                }
                            }
                            .buttonStyle(KeyStyle(tone: .mustard, fill: true))
                        } else {
                            Label("Finish the challenge to unlock a harder stretch challenge.", systemImage: "lock")
                                .font(.footnote).foregroundStyle(Theme.dim)
                        }
                    }
                }
            }
            .padding()
        }
        .consoleBackground()
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct SectionView: View {
    let section: LessonSection

    var body: some View {
        switch section.kind {
        case "code":
            CodeExampleView(code: section.code ?? "", caption: section.caption)
        case "quiz":
            QuizView(section: section)
        default:
            MarkdownText(text: section.text ?? "")
        }
    }
}

struct CodeExampleView: View {
    @EnvironmentObject var store: AppStore
    let code: String
    let caption: String?
    @State private var inputs = "Ana"
    @State private var result: RunResult?
    @State private var running = false

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            CodeBlock(code: code)
            if let caption {
                Text(caption).font(.caption).foregroundStyle(Theme.dim)
            }
            if code.usesInput {
                InputsField(text: $inputs)
            }
            HStack(spacing: 12) {
                Button {
                    Task { await run() }
                } label: {
                    Label(running ? "Running…" : "Run", systemImage: "play.fill")
                }
                .buttonStyle(KeyStyle())
                .disabled(running)

                Button {
                    store.progress.playgroundCode = code
                    store.pendingPlayground = true
                    store.selectedTab = .practice
                } label: {
                    Text("Edit in Playground")
                }
                .buttonStyle(KeyStyle(tone: .casing, fill: true))
            }
            if let result {
                ConsoleView(output: result.output)
                if let err = result.error {
                    FriendlyErrorView(error: ErrorExplainer.explain(type: result.errorType, message: err, line: result.line))
                }
            }
        }
    }

    @MainActor
    private func run() async {
        running = true
        result = await PythonEngine.shared.run(code: code, inputs: InputsField.lines(inputs))
        running = false
        store.progress.codeRuns += 1
    }
}

struct QuizView: View {
    let section: LessonSection
    @State private var picked: Int?

    var body: some View {
        Card {
            Label("Quick check", systemImage: "questionmark.circle.fill")
                .font(.caption.weight(.bold)).foregroundStyle(Theme.aqua)
            Text(section.question ?? "")
                .font(.system(.body, design: (section.question ?? "").contains("\n") ? .monospaced : .default))
                .fixedSize(horizontal: false, vertical: true)
            ForEach(Array((section.options ?? []).enumerated()), id: \.offset) { i, option in
                Button {
                    if picked == nil { withAnimation { picked = i } }
                } label: {
                    HStack {
                        Text(option)
                            .font(.system(.body, design: .monospaced, weight: .semibold))
                        Spacer()
                        if let picked, picked == i || i == section.answer {
                            Image(systemName: i == section.answer ? "checkmark" : "xmark")
                        }
                    }
                }
                .buttonStyle(KeyStyle(tone: tone(for: i), fill: true, alignment: .leading))
            }
            if let picked {
                Text(picked == section.answer ? "Correct!" : "Not quite.")
                    .font(.headline)
                    .foregroundStyle(picked == section.answer ? Theme.aqua : Theme.tangerine)
                Text(section.explanation ?? "").font(.subheadline)
                Button("Try again") { withAnimation { self.picked = nil } }
                    .buttonStyle(KeyStyle(tone: .casing, compact: true))
            }
        }
    }

    private func tone(for i: Int) -> KeyTone {
        guard let picked else { return .bone }
        if i == section.answer { return .aqua }
        return i == picked ? .coral : .casing
    }
}

struct CareerCard: View {
    @EnvironmentObject var store: AppStore
    let lesson: Lesson
    @State private var showOthers = false

    var body: some View {
        Card(tint: Theme.aqua) {
            Label("How this applies to \(store.careerDisplayName)", systemImage: store.career.icon)
                .font(.subheadline.weight(.bold))
                .foregroundStyle(Theme.aqua)
            Text(store.careerText(for: lesson))
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
            DisclosureGroup(isExpanded: $showOthers) {
                VStack(alignment: .leading, spacing: 10) {
                    ForEach(Career.all.filter { $0.id != store.career.id && $0.id != "general" }) { c in
                        VStack(alignment: .leading, spacing: 2) {
                            Label(c.name, systemImage: c.icon).font(.caption.weight(.bold))
                            Text(lesson.career[c.id] ?? "").font(.caption)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                    }
                }
                .padding(.top, 6)
            } label: {
                Text("Other career paths").font(.caption).foregroundStyle(Theme.dim)
            }
        }
    }
}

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
                        Text(unit.title.uppercased())
                            .font(.caption.weight(.bold)).foregroundStyle(.indigo)
                    }
                    Text(lesson.title).font(.largeTitle.bold())
                    Text(lesson.summary).foregroundStyle(.secondary)
                    HStack {
                        Chip(text: "\(lesson.minutes) min", color: .secondary)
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
                            Text("\(lesson.xp) XP").font(.subheadline).opacity(0.8)
                        }
                        .font(.headline)
                        .padding()
                        .foregroundStyle(.white)
                        .background(Color.indigo, in: RoundedRectangle(cornerRadius: 14))
                    }
                    if lesson.stretch != nil {
                        if rec.completed {
                            NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: .stretch)) {
                                HStack {
                                    Image(systemName: rec.stretchCompleted ? "star.fill" : "star")
                                    Text(rec.stretchCompleted ? "Stretch challenge done" : "Try the stretch challenge")
                                    Spacer()
                                    Text("+20 XP").font(.subheadline).opacity(0.8)
                                }
                                .font(.headline)
                                .padding()
                                .foregroundStyle(.orange)
                                .background(Color.orange.opacity(0.15), in: RoundedRectangle(cornerRadius: 14))
                            }
                        } else {
                            Label("Finish the challenge to unlock a harder stretch challenge.", systemImage: "lock")
                                .font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                }
            }
            .padding()
        }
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
                Text(caption).font(.caption).foregroundStyle(.secondary)
            }
            if code.usesInput {
                InputsField(text: $inputs)
            }
            HStack {
                Button {
                    Task { await run() }
                } label: {
                    Label(running ? "Running…" : "Run", systemImage: "play.fill")
                }
                .buttonStyle(.bordered)
                .disabled(running)

                Spacer()

                Button {
                    store.progress.playgroundCode = code
                    store.pendingPlayground = true
                    store.selectedTab = .practice
                } label: {
                    Label("Edit in Playground", systemImage: "square.and.pencil")
                }
                .font(.subheadline)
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
        Card(tint: Color.indigo.opacity(0.08)) {
            Label("Quick check", systemImage: "questionmark.circle.fill")
                .font(.caption.weight(.bold)).foregroundStyle(.indigo)
            Text(section.question ?? "")
                .font(.system(.body, design: (section.question ?? "").contains("\n") ? .monospaced : .default))
                .fixedSize(horizontal: false, vertical: true)
            ForEach(Array((section.options ?? []).enumerated()), id: \.offset) { i, option in
                Button {
                    if picked == nil { withAnimation { picked = i } }
                } label: {
                    HStack {
                        Text(option)
                            .font(.system(.body, design: .monospaced))
                            .multilineTextAlignment(.leading)
                        Spacer()
                        if let picked, picked == i || i == section.answer {
                            Image(systemName: i == section.answer ? "checkmark.circle.fill" : "xmark.circle.fill")
                                .foregroundStyle(i == section.answer ? .green : .red)
                        }
                    }
                    .padding(12)
                    .background(background(for: i), in: RoundedRectangle(cornerRadius: 10))
                }
                .buttonStyle(.plain)
            }
            if let picked {
                Text(picked == section.answer ? "Correct!" : "Not quite.")
                    .font(.headline)
                    .foregroundStyle(picked == section.answer ? .green : .orange)
                Text(section.explanation ?? "").font(.subheadline)
                Button("Try again") { withAnimation { self.picked = nil } }
                    .font(.subheadline)
            }
        }
    }

    private func background(for i: Int) -> Color {
        guard let picked else { return Color(.secondarySystemBackground) }
        if i == section.answer { return Color.green.opacity(0.15) }
        if i == picked { return Color.red.opacity(0.15) }
        return Color(.secondarySystemBackground)
    }
}

struct CareerCard: View {
    @EnvironmentObject var store: AppStore
    let lesson: Lesson
    @State private var showOthers = false

    var body: some View {
        Card(tint: Color.teal.opacity(0.12)) {
            Label("How this applies to \(store.careerDisplayName)", systemImage: store.career.icon)
                .font(.subheadline.weight(.bold))
                .foregroundStyle(.teal)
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
                Text("Other career paths").font(.caption).foregroundStyle(.secondary)
            }
        }
    }
}

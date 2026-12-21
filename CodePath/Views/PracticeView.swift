import SwiftUI

struct PracticeView: View {
    @EnvironmentObject var store: AppStore
    @StateObject private var router = Router()

    var body: some View {
        NavigationStack(path: $router.path) {
            List {
                Section {
                    NavigationLink(value: PlaygroundRoute()) {
                        row("terminal.fill", .indigo, "Playground", "Write and run any Python you like.")
                    }
                }

                Section {
                    if store.weakLessons.isEmpty {
                        Text(store.completedCount == 0
                             ? "Finish a few lessons and your weaker topics will show up here for review."
                             : "No weak spots right now. Nice!")
                            .font(.subheadline).foregroundStyle(.secondary)
                    } else {
                        ForEach(store.weakLessons.prefix(8)) { lesson in
                            NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: .review)) {
                                HStack {
                                    VStack(alignment: .leading, spacing: 4) {
                                        Text(lesson.title).font(.body.weight(.medium))
                                        Text(reason(for: lesson)).font(.caption).foregroundStyle(.secondary)
                                    }
                                    Spacer()
                                    MasteryRing(value: store.mastery(of: lesson))
                                }
                            }
                        }
                    }
                } header: {
                    Text("Strengthen weak spots")
                } footer: {
                    Text("Redo a challenge from a blank start. Passing a review boosts that skill's mastery.")
                }

                Section("Stretch challenges") {
                    if store.openStretches.isEmpty {
                        Text("Harder bonus challenges appear here as you finish lessons that have them.")
                            .font(.subheadline).foregroundStyle(.secondary)
                    } else {
                        ForEach(store.openStretches) { lesson in
                            NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: .stretch)) {
                                row("star.fill", .orange, lesson.title, "+20 XP, harder than the lesson challenge")
                            }
                        }
                    }
                }

                Section("Redo any challenge") {
                    ForEach(store.allLessons.filter { store.isCompleted($0) }) { lesson in
                        NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: .review)) {
                            Text(lesson.title)
                        }
                    }
                    if store.completedCount == 0 {
                        Text("Completed lessons will be listed here.").font(.subheadline).foregroundStyle(.secondary)
                    }
                }
            }
            .navigationTitle("Practice")
            .navigationDestination(for: ChallengeRoute.self) { route in
                if let lesson = store.lesson(id: route.lessonID) {
                    ChallengeView(lesson: lesson, mode: route.mode)
                }
            }
            .navigationDestination(for: Lesson.self) { lesson in
                LessonView(lesson: lesson)
            }
            .navigationDestination(for: PlaygroundRoute.self) { _ in
                PlaygroundView()
            }
            .onAppear(perform: openPlaygroundIfRequested)
            .onChange(of: store.pendingPlayground) { _, _ in openPlaygroundIfRequested() }
        }
        .environmentObject(router)
    }

    private func openPlaygroundIfRequested() {
        guard store.pendingPlayground else { return }
        store.pendingPlayground = false
        router.path = NavigationPath()
        DispatchQueue.main.async { router.path.append(PlaygroundRoute()) }
    }

    private func reason(for lesson: Lesson) -> String {
        let r = store.record(lesson.id)
        if r.solutionViewed { return "You viewed the solution" }
        if r.hintsUsed >= 2 { return "Used \(r.hintsUsed) hints" }
        if !r.firstTryPass { return "Took \(r.attempts) tries" }
        return "Worth a refresh"
    }

    private func row(_ icon: String, _ color: Color, _ title: String, _ detail: String) -> some View {
        HStack(spacing: 12) {
            Image(systemName: icon)
                .foregroundStyle(color)
                .frame(width: 28)
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.body.weight(.medium))
                Text(detail).font(.caption).foregroundStyle(.secondary)
            }
        }
    }
}

struct PlaygroundRoute: Hashable {}

struct MasteryRing: View {
    let value: Double
    var size: CGFloat = 30

    var body: some View {
        ZStack {
            Circle().stroke(Color(.systemGray5), lineWidth: 4)
            Circle()
                .trim(from: 0, to: value)
                .stroke(color, style: StrokeStyle(lineWidth: 4, lineCap: .round))
                .rotationEffect(.degrees(-90))
            Text("\(Int(value * 100))")
                .font(.system(size: size * 0.32, weight: .semibold))
        }
        .frame(width: size, height: size)
    }

    private var color: Color {
        value >= 0.8 ? .green : (value >= 0.5 ? .orange : .red)
    }
}

struct PlaygroundView: View {
    @EnvironmentObject var store: AppStore
    @State private var code = ""
    @State private var inputs = ""
    @State private var result: RunResult?
    @State private var running = false
    @State private var loaded = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                CodeEditor(text: $code, minHeight: 260)
                if code.usesInput {
                    InputsField(text: $inputs)
                }
                HStack {
                    Button {
                        Task { await run() }
                    } label: {
                        Label(running ? "Running…" : "Run", systemImage: "play.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(running)
                }
                if let result {
                    ConsoleView(output: result.output)
                    if let err = result.error {
                        FriendlyErrorView(error: ErrorExplainer.explain(type: result.errorType, message: err, line: result.line))
                    }
                }
                Text("Available modules include random, math, string, re, time and collections. Programs stop after 5 seconds.")
                    .font(.caption).foregroundStyle(.secondary)
            }
            .padding()
        }
        .navigationTitle("Playground")
        .navigationBarTitleDisplayMode(.inline)
        .scrollDismissesKeyboard(.interactively)
        .toolbar {
            Menu {
                Button("Clear code", role: .destructive) { code = "" }
                Button("Hello example") { code = "name = input(\"Your name: \")\nprint(f\"Hello, {name}!\")\n" }
                Button("Port loop example") { code = "for port in [22, 80, 443, 3389]:\n    if port in (22, 3389):\n        print(port, \"remote access\")\n    else:\n        print(port, \"web\")\n" }
            } label: {
                Image(systemName: "ellipsis.circle")
            }
        }
        .onAppear {
            if !loaded {
                code = store.progress.playgroundCode
                inputs = store.progress.playgroundInputs
                loaded = true
            }
        }
        .onChange(of: code) { _, _ in if loaded { save() } }
        .onChange(of: inputs) { _, _ in if loaded { save() } }
    }

    private func save() {
        store.progress.playgroundCode = code
        store.progress.playgroundInputs = inputs
    }

    @MainActor
    private func run() async {
        running = true
        save()
        result = await PythonEngine.shared.run(code: code, inputs: InputsField.lines(inputs))
        running = false
        store.progress.codeRuns += 1
        store.markActive()
    }
}

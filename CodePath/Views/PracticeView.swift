import SwiftUI

struct PracticeView: View {
    @EnvironmentObject var store: AppStore
    @StateObject private var router = Router()

    var body: some View {
        NavigationStack(path: $router.path) {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    NavigationLink(value: PlaygroundRoute()) {
                        HStack(spacing: 14) {
                            Image(systemName: "terminal.fill").font(.title2)
                            VStack(alignment: .leading, spacing: 2) {
                                Text("Playground").font(Theme.display(16))
                                Text("Write and run any Python you like.").font(.subheadline)
                            }
                            Spacer()
                            Image(systemName: "chevron.right")
                        }
                    }
                    .buttonStyle(KeyStyle(tone: .tangerine, fill: true, alignment: .leading))

                    heading("Strengthen weak spots", "Redo a challenge from a blank start. Passing a review boosts that skill's mastery.")
                    if store.weakLessons.isEmpty {
                        empty(store.completedCount == 0
                              ? "Finish a few lessons and your weaker topics will show up here for review."
                              : "No weak spots right now. Nice!")
                    } else {
                        ForEach(store.weakLessons.prefix(8)) { lesson in
                            link(lesson, .review, detail: reason(for: lesson)) {
                                MasteryRing(value: store.mastery(of: lesson), size: 36)
                            }
                        }
                    }

                    heading("Stretch challenges", "Harder than the lesson challenge, worth 20 XP or more each.")
                    if store.openStretches.isEmpty {
                        empty("Harder bonus challenges appear here as you finish lessons that have them.")
                    } else {
                        ForEach(store.openStretches) { lesson in
                            link(lesson, .stretch, detail: nil) {
                                Image(systemName: "star.fill").foregroundStyle(Theme.mustard)
                            }
                        }
                    }

                    heading("Redo any challenge", nil)
                    if store.completedCount == 0 {
                        empty("Completed lessons will be listed here.")
                    } else {
                        ForEach(store.allLessons.filter { store.isCompleted($0) }) { lesson in
                            link(lesson, .review, detail: nil) {
                                Image(systemName: "arrow.counterclockwise").foregroundStyle(Theme.dim)
                            }
                        }
                    }
                }
                .padding()
            }
            .consoleBackground()
            .onChange(of: store.reselectCount) { _, _ in
                if store.selectedTab == .practice { router.popToRoot() }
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

    private func heading(_ title: String, _ detail: String?) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(Theme.display(15))
            if let detail { Text(detail).font(.subheadline).foregroundStyle(Theme.dim) }
        }
        .padding(.top, 14)
    }

    private func empty(_ text: String) -> some View {
        Text(text)
            .font(.subheadline)
            .foregroundStyle(Theme.dim)
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .crt()
    }

    private func link<Trailing: View>(_ lesson: Lesson, _ mode: ChallengeMode, detail: String?,
                                      @ViewBuilder trailing: () -> Trailing) -> some View {
        NavigationLink(value: ChallengeRoute(lessonID: lesson.id, mode: mode)) {
            HStack {
                VStack(alignment: .leading, spacing: 3) {
                    Text(lesson.title)
                    if let detail {
                        Text(detail).font(.caption.weight(.regular)).foregroundStyle(Theme.dim)
                    }
                }
                Spacer()
                trailing()
            }
        }
        .buttonStyle(KeyStyle(tone: .casing, fill: true, alignment: .leading))
    }
}

struct PlaygroundRoute: Hashable {}

struct MasteryRing: View {
    let value: Double
    var size: CGFloat = 30

    var body: some View {
        ZStack {
            Circle().stroke(Color(hex: "#16383C"), lineWidth: 4)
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
        value >= 0.8 ? Theme.aqua : (value >= 0.5 ? Theme.tangerine : Theme.coral)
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
                    .crt()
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
                    .buttonStyle(KeyStyle(tone: .tangerine))
                    .disabled(running)
                }
                if let result {
                    ConsoleView(output: result.output)
                    if let err = result.error {
                        FriendlyErrorView(error: ErrorExplainer.explain(type: result.errorType, message: err, line: result.line))
                    }
                }
                Text("Available modules include random, math, string, re, time and collections. Programs stop after 5 seconds.")
                    .font(.caption).foregroundStyle(Theme.dim)
            }
            .padding()
        }
        .consoleBackground()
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

import SwiftUI

struct ChallengeView: View {
    @EnvironmentObject var store: AppStore
    @EnvironmentObject var router: Router
    let lesson: Lesson
    let mode: ChallengeMode

    @State private var code = ""
    @State private var inputs = ""
    @State private var loaded = false
    @State private var running = false
    @State private var checking = false
    @State private var runResult: RunResult?
    @State private var grade: GradeResult?
    @State private var sessionFails = 0
    @State private var reviewHints = 0
    @State private var reviewSolution = false
    @State private var confirmSolution = false
    @State private var confirmReset = false
    @State private var award: XPAward?

    private var challenge: Challenge {
        mode == .stretch ? (lesson.stretch ?? lesson.challenge) : lesson.challenge
    }

    private var rec: LessonRecord { store.record(lesson.id) }

    private var hintsShown: Int {
        let n: Int
        switch mode {
        case .main: n = rec.hintsUsed
        case .stretch: n = rec.stretchHintsUsed
        case .review: n = reviewHints
        }
        return min(n, challenge.hints.count)
    }

    private var solutionShown: Bool {
        switch mode {
        case .main: return rec.solutionViewed
        case .stretch: return rec.stretchSolutionViewed
        case .review: return reviewSolution
        }
    }

    private var failedAttempts: Int {
        mode == .main && !rec.completed ? rec.attempts : sessionFails
    }

    private var canShowSolution: Bool {
        failedAttempts >= 3 || hintsShown >= challenge.hints.count
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                header

                Card {
                    MarkdownText(text: challenge.prompt)
                }

                HStack {
                    Text("Your code").font(.headline)
                    Spacer()
                    Button {
                        confirmReset = true
                    } label: {
                        Label("Reset", systemImage: "arrow.counterclockwise")
                    }
                    .buttonStyle(KeyStyle(tone: .casing, compact: true))
                }

                CodeEditor(text: $code, minHeight: 200)
                    .crt()

                if code.usesInput {
                    InputsField(text: $inputs)
                }

                HStack(spacing: 12) {
                    Button {
                        Task { await run() }
                    } label: {
                        Label(running ? "Running…" : "Run", systemImage: "play.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(KeyStyle())

                    Button {
                        Task { await check() }
                    } label: {
                        Label(checking ? "Checking…" : "Check", systemImage: "checkmark.circle.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(KeyStyle(tone: .tangerine))
                }
                .disabled(running || checking)

                if let runResult {
                    ConsoleView(output: runResult.output)
                    if let err = runResult.error {
                        FriendlyErrorView(error: ErrorExplainer.explain(type: runResult.errorType, message: err, line: runResult.line))
                    }
                }

                if let grade {
                    gradeView(grade)
                }

                StuckCard(lesson: lesson, emphasized: failedAttempts > 0 || hintsShown > 0)

                hintsSection
                solutionSection
            }
            .padding()
        }
        .consoleBackground()
        .navigationTitle(modeTitle)
        .navigationBarTitleDisplayMode(.inline)
        .scrollDismissesKeyboard(.interactively)
        .onAppear(perform: load)
        .onDisappear(perform: saveCode)
        .onChange(of: store.selectedTab) { _, _ in saveCode() }
        .confirmationDialog("Reset your code to the starting point?", isPresented: $confirmReset, titleVisibility: .visible) {
            Button("Reset code", role: .destructive) {
                code = challenge.starterCode
                grade = nil
                runResult = nil
            }
        }
        .confirmationDialog("Show the solution?", isPresented: $confirmSolution, titleVisibility: .visible) {
            Button("Show solution") { revealSolution() }
            Button("I'll try once more", role: .cancel) {}
        } message: {
            Text("Struggling is how learning sticks. After looking, try retyping it yourself rather than copying.")
        }
        .sheet(isPresented: Binding(get: { award != nil }, set: { if !$0 { award = nil } })) {
            if let award {
                SuccessSheet(award: award, lesson: lesson, mode: mode) { action in
                    handle(action)
                }
                .presentationDetents([.medium, .large])
                .presentationBackground(Theme.casing)
                .preferredColorScheme(.dark)
                .environmentObject(store)
            }
        }
    }

    private var modeTitle: String {
        switch mode {
        case .main: return "Challenge"
        case .stretch: return "Stretch Challenge"
        case .review: return "Review"
        }
    }

    private var header: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(lesson.title).font(Theme.display(18))
            HStack(spacing: 8) {
                switch mode {
                case .main:
                    if rec.completed { Chip(text: "Completed", color: Theme.aqua) } else { Chip(text: "\(lesson.xp) XP") }
                case .stretch:
                    Chip(text: "Stretch: harder", color: Theme.tangerine)
                case .review:
                    Chip(text: "Review from scratch", color: Theme.aqua)
                }
                if failedAttempts > 0 {
                    Chip(text: "\(failedAttempts) tr\(failedAttempts == 1 ? "y" : "ies")", color: Theme.dim)
                }
            }
        }
    }

    // MARK: - Results

    @ViewBuilder
    private func gradeView(_ g: GradeResult) -> some View {
        let passedCount = g.results.filter { $0.passed }.count
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Image(systemName: g.passed ? "checkmark.seal.fill" : "xmark.octagon.fill")
                    .foregroundStyle(g.passed ? Theme.aqua : Theme.coral)
                Text(g.passed ? "All tests passed!" : "\(passedCount) of \(g.results.count) tests passed")
                    .font(.headline)
            }

            ForEach(Array(g.ruleFailures.enumerated()), id: \.offset) { _, msg in
                Label(msg, systemImage: "exclamationmark.circle.fill")
                    .font(.subheadline)
                    .foregroundStyle(Theme.tangerine)
            }

            ForEach(Array(g.results.enumerated()), id: \.offset) { _, t in
                testRow(t)
            }

            if let e = g.firstError {
                FriendlyErrorView(error: ErrorExplainer.explain(type: e.errorType, message: e.error, line: e.line))
            }

            if !g.passed && g.results.contains(where: { $0.hidden && !$0.passed }) && g.results.filter({ !$0.hidden }).allSatisfy({ $0.passed }) {
                Label("A hidden test tried different values. Make sure your code works in general, not just for the example.",
                      systemImage: "eye.slash")
                    .font(.footnote).foregroundStyle(Theme.dim)
            }
        }
        .padding(14)
        .panel()
    }

    @ViewBuilder
    private func testRow(_ t: TestResult) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                LED(color: t.passed ? Theme.aqua : Theme.coral)
                    .accessibilityElement()
                    .accessibilityLabel(t.passed ? "Passed" : "Failed")
                Text(t.name).font(.subheadline.weight(.medium))
                if !t.passed { Text("Failed").font(.caption.weight(.bold)).foregroundStyle(Theme.coral) }
                if t.hidden { Image(systemName: "eye.slash").font(.caption).foregroundStyle(Theme.dim) }
            }
            if !t.passed && !t.hidden {
                if !t.inputs.isEmpty {
                    Text("Input: " + t.inputs.joined(separator: ", "))
                        .font(.caption).foregroundStyle(Theme.dim)
                }
                if let msg = t.error, t.errorType == "AssertionError" {
                    Text(msg).font(.caption)
                }
                if let expected = t.expected, t.error == nil {
                    HStack(alignment: .top, spacing: 8) {
                        outputBox("Expected", expected)
                        outputBox("Your output", t.got)
                    }
                }
            }
        }
    }

    private func outputBox(_ title: String, _ text: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(title).font(.caption2.weight(.bold)).foregroundStyle(Theme.dim)
            Text(text.isEmpty ? "(nothing)" : text)
                .font(.system(.caption, design: .monospaced))
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(8)
                .crt()
        }
    }

    // MARK: - Hints & solution

    private var hintsSection: some View {
        Card(tint: Theme.mustard) {
            Label("Hints", systemImage: "lightbulb.fill")
                .font(.subheadline.weight(.bold))
                .foregroundStyle(Theme.tangerine)
            if hintsShown == 0 {
                Text("Give it a real try first. Each hint is a small nudge, not the answer. Solving without hints earns bonus XP.")
                    .font(.subheadline).foregroundStyle(Theme.dim)
            }
            ForEach(0..<hintsShown, id: \.self) { i in
                HStack(alignment: .top, spacing: 8) {
                    Text("\(i + 1).").font(.subheadline.bold())
                    Text(challenge.hints[i])
                        .font(.subheadline)
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            if hintsShown < challenge.hints.count {
                Button {
                    revealHint()
                } label: {
                    Label("Show hint \(hintsShown + 1) of \(challenge.hints.count)", systemImage: "lightbulb")
                }
                .buttonStyle(KeyStyle(tone: .mustard, compact: true))
            }
        }
    }

    @ViewBuilder
    private var solutionSection: some View {
        if solutionShown {
            VStack(alignment: .leading, spacing: 8) {
                Label("Solution", systemImage: "key.fill").font(.headline)
                CodeBlock(code: challenge.solution)
                Text("Read it line by line and make sure you understand why it works. Then try retyping it from memory.")
                    .font(.footnote).foregroundStyle(Theme.dim)
                Button("Copy into my editor") { code = challenge.solution }
                    .buttonStyle(KeyStyle(tone: .casing, compact: true))
            }
        } else if canShowSolution {
            Button {
                confirmSolution = true
            } label: {
                Label("Show the solution", systemImage: "key")
            }
            .buttonStyle(KeyStyle(tone: .casing, compact: true))
        } else {
            Label("The solution unlocks after 3 tries or after all hints.", systemImage: "lock")
                .font(.footnote).foregroundStyle(Theme.dim)
        }
    }

    // MARK: - Actions

    private func load() {
        guard !loaded else { return }
        loaded = true
        switch mode {
        case .main: code = rec.savedCode ?? challenge.starterCode
        case .stretch: code = rec.stretchCode ?? challenge.starterCode
        case .review: code = challenge.starterCode
        }
        inputs = challenge.sampleInputs.joined(separator: "\n")
    }

    private func saveCode() {
        let current = code
        switch mode {
        case .main:
            if rec.savedCode != current { store.update(lesson.id) { $0.savedCode = current } }
        case .stretch:
            if rec.stretchCode != current { store.update(lesson.id) { $0.stretchCode = current } }
        case .review:
            break
        }
    }

    @MainActor
    private func run() async {
        running = true
        saveCode()
        grade = nil
        runResult = await PythonEngine.shared.run(code: code, inputs: InputsField.lines(inputs))
        running = false
        store.progress.codeRuns += 1
        store.markActive()
    }

    @MainActor
    private func check() async {
        checking = true
        saveCode()
        runResult = nil
        let wasCompleted = rec.completed
        if mode == .main && !wasCompleted {
            store.update(lesson.id) { $0.attempts += 1 }
        }
        let g = await PythonEngine.shared.grade(code: code, challenge: challenge)
        grade = g
        checking = false
        store.markActive()
        if g.passed {
            award = store.completeChallenge(lesson, mode: mode)
        } else {
            store.progress.checksFailed += 1
            if !(mode == .main && !wasCompleted) { sessionFails += 1 }
        }
    }

    private func revealHint() {
        switch mode {
        case .main: store.update(lesson.id) { $0.hintsUsed = min($0.hintsUsed + 1, challenge.hints.count) }
        case .stretch: store.update(lesson.id) { $0.stretchHintsUsed = min($0.stretchHintsUsed + 1, challenge.hints.count) }
        case .review: reviewHints += 1
        }
    }

    private func revealSolution() {
        switch mode {
        case .main:
            // Only counts against XP if the lesson isn't finished yet.
            if !rec.completed { store.update(lesson.id) { $0.solutionViewed = true } } else { reviewSolution = true }
        case .stretch:
            if !rec.stretchCompleted { store.update(lesson.id) { $0.stretchSolutionViewed = true } } else { reviewSolution = true }
        case .review:
            reviewSolution = true
        }
    }

    private func handle(_ action: SuccessSheet.Action) {
        award = nil
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) {
            switch action {
            case .stay:
                break
            case .stretch:
                router.path.append(ChallengeRoute(lessonID: lesson.id, mode: .stretch))
            case .next(let next):
                router.open(next)
            case .home:
                router.popToRoot()
            }
        }
    }
}

struct SuccessSheet: View {
    enum Action {
        case stay, stretch, next(Lesson), home
    }

    @EnvironmentObject var store: AppStore
    let award: XPAward
    let lesson: Lesson
    let mode: ChallengeMode
    let onAction: (Action) -> Void

    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                ZStack(alignment: .bottom) {
                    StripeSunrise()
                    AvatarView(config: store.progress.avatar, mood: .excited, showBackground: false, bounce: true)
                        .frame(width: 116, height: 116)
                }
                .frame(maxWidth: .infinity)
                .frame(height: 170)
                .padding(8)
                .crt(radius: 18)
                Text(award.leveledUp ? "Level up: \(award.newLevel)!" : "Nice work!")
                    .font(Theme.display(20))
                VStack(alignment: .leading, spacing: 6) {
                    ForEach(award.lines, id: \.self) { line in
                        Label(line, systemImage: "plus.circle.fill").font(.subheadline)
                    }
                }
                HStack(spacing: 18) {
                    if award.total > 0 {
                        Text("+\(award.total) XP").font(Theme.display(18)).foregroundStyle(Theme.aqua)
                    }
                    if award.coins > 0 {
                        Label("+\(award.coins)", systemImage: "dollarsign.circle.fill")
                            .font(Theme.display(18)).foregroundStyle(Theme.tangerine)
                    }
                }
                if award.leveledUp {
                    Text("New items may have unlocked for \(store.progress.buddyName) in the Buddy tab!")
                        .font(.footnote).foregroundStyle(Theme.dim).multilineTextAlignment(.center)
                }

                VStack(spacing: 10) {
                    if mode == .main, lesson.stretch != nil, !store.record(lesson.id).stretchCompleted {
                        Button {
                            onAction(.stretch)
                        } label: {
                            Label("Try the stretch challenge", systemImage: "star.fill")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(KeyStyle(tone: .mustard))
                    }
                    if mode != .review, let next = store.lessonAfter(lesson) {
                        Button {
                            onAction(.next(next))
                        } label: {
                            Text("Next: \(next.title)").frame(maxWidth: .infinity)
                        }
                        .buttonStyle(KeyStyle(tone: .tangerine))
                    }
                    Button { onAction(.home) } label: {
                        Text("Back to lessons").frame(maxWidth: .infinity)
                    }
                    .buttonStyle(KeyStyle(tone: .casing))
                    Button("Stay here") { onAction(.stay) }
                        .font(.subheadline)
                        .foregroundStyle(Theme.dim)
                }
                .padding(.top, 8)
            }
            .padding()
        }
    }
}

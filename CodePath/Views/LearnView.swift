import SwiftUI

struct LearnView: View {
    @EnvironmentObject var store: AppStore
    @StateObject private var router = Router()
    @State private var lockedLesson: Lesson?
    @ScaledMetric(relativeTo: .body) private var rowHeight: CGFloat = 92

    var body: some View {
        NavigationStack(path: $router.path) {
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    header
                    if let next = store.nextLesson {
                        continueCard(next)
                    } else if !store.allLessons.isEmpty {
                        Card(tint: Theme.aqua) {
                            Label("Course complete!", systemImage: "trophy.fill")
                                .font(.headline).foregroundStyle(Theme.aqua)
                            Text("Keep growing in Practice: stretch challenges, reviews and the playground.")
                                .font(.subheadline)
                        }
                    }
                    ForEach(store.course.units) { unit in
                        unitSection(unit)
                    }
                }
                .padding()
            }
            .consoleBackground()
            .onChange(of: store.reselectCount) { _, _ in
                if store.selectedTab == .learn { router.popToRoot() }
            }
            .navigationTitle(store.course.language)
            .navigationDestination(for: Lesson.self) { lesson in
                LessonView(lesson: lesson)
            }
            .navigationDestination(for: ChallengeRoute.self) { route in
                if let lesson = store.lesson(id: route.lessonID) {
                    ChallengeView(lesson: lesson, mode: route.mode)
                }
            }
            .alert("Skip ahead?", isPresented: Binding(
                get: { lockedLesson != nil },
                set: { if !$0 { lockedLesson = nil } })
            ) {
                Button("Open it anyway") {
                    if let l = lockedLesson { router.path.append(l) }
                    lockedLesson = nil
                }
                Button("Cancel", role: .cancel) { lockedLesson = nil }
            } message: {
                Text("This lesson builds on earlier ones. You can open it, but it may use things you haven't learned yet.")
            }
        }
        .environmentObject(router)
    }

    private var header: some View {
        let level = store.level
        return HStack(spacing: 12) {
            Button {
                store.selectedTab = .buddy
            } label: {
                StaticAvatarView(config: store.progress.avatar, showBackground: store.progress.avatar.background != "plain")
                    .frame(width: 62, height: 62)
                    .padding(4)
                    .crt()
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Open \(store.progress.buddyName)")
            VStack(alignment: .leading, spacing: 6) {
                Text(level.name).font(Theme.display(13)).lineLimit(1).minimumScaleFactor(0.7)
                ProgressBar(value: level.fraction)
                Text(level.nextThreshold.map { "\(store.progress.xp) of \($0) XP" } ?? "\(store.progress.xp) XP, top level")
                    .font(.caption).foregroundStyle(Theme.dim)
            }
            HStack(spacing: 12) {
                readout(store.progress.coins, "coins")
                readout(store.streak, store.streak == 1 ? "day" : "days")
            }
            .padding(.horizontal, 10).padding(.vertical, 9)
            .crt()
        }
        .padding(12)
        .panel()
    }

    private func readout(_ value: Int, _ label: String) -> some View {
        VStack(spacing: 1) {
            Text("\(value)")
                .font(.system(.body, design: .monospaced, weight: .bold))
                .foregroundStyle(value > 0 ? Theme.mustard : Theme.dim)
            Text(label).font(.caption2).foregroundStyle(Theme.dim)
        }
        .accessibilityElement(children: .combine)
    }

    private func continueCard(_ lesson: Lesson) -> some View {
        Button {
            router.path.append(lesson)
        } label: {
            HStack(spacing: 14) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(store.completedCount == 0 ? "Start here" : "Continue").font(.subheadline.weight(.bold))
                    Text(lesson.title).font(Theme.display(16)).multilineTextAlignment(.leading)
                }
                Spacer()
                Image(systemName: "play.fill").font(.title)
            }
        }
        .buttonStyle(KeyStyle(tone: .tangerine, fill: true, alignment: .leading))
    }

    private func unitSection(_ unit: CourseUnit) -> some View {
        let done = unit.lessons.filter { store.isCompleted($0) }.count
        return VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 10) {
                Image(systemName: unit.icon).foregroundStyle(Theme.mustard)
                Text(unit.title).font(Theme.display(15))
                Spacer()
                Text("\(done)/\(unit.lessons.count)")
                    .font(.system(.subheadline, design: .monospaced, weight: .bold))
                    .foregroundStyle(done == unit.lessons.count ? Theme.aqua : Theme.mustard)
                    .padding(.horizontal, 9).padding(.vertical, 5)
                    .crt(radius: 7)
                    .accessibilityLabel("\(done) of \(unit.lessons.count) done")
            }
            Text(unit.summary).font(.subheadline).foregroundStyle(Theme.dim)
            ZStack(alignment: .topLeading) {
                StripeTrack(lit: unit.lessons.map { store.isCompleted($0) }, rowHeight: rowHeight)
                VStack(spacing: 0) {
                    ForEach(Array(unit.lessons.enumerated()), id: \.element.id) { i, lesson in
                        lessonRow(lesson, position: i)
                    }
                }
            }
        }
        .padding(.top, 8)
    }

    private func lessonRow(_ lesson: Lesson, position: Int) -> some View {
        let completed = store.isCompleted(lesson)
        let unlocked = store.isUnlocked(lesson)
        let isNext = store.nextLesson?.id == lesson.id
        let rec = store.record(lesson.id)
        let tone: KeyTone = completed ? .mustard : (isNext ? .tangerine : (unlocked ? .bone : .casing))
        let icon = completed ? "checkmark" : (unlocked || isNext ? "play.fill" : "lock.fill")
        return Button {
            if unlocked || isNext { router.path.append(lesson) } else { lockedLesson = lesson }
        } label: {
            VStack(alignment: .leading, spacing: 3) {
                Text(lesson.title)
                    .font(.body.weight(.bold))
                    .foregroundStyle(unlocked || isNext ? Theme.text : Theme.dim)
                    .multilineTextAlignment(.leading)
                    .lineLimit(2)
                    .minimumScaleFactor(0.8)
                HStack(spacing: 6) {
                    Text(completed ? "Done" : (isNext ? "Up next, \(lesson.minutes) min" : "\(lesson.minutes) min"))
                        .foregroundStyle(isNext ? Theme.tangerine : Theme.dim)
                    if lesson.stretch != nil {
                        Image(systemName: rec.stretchCompleted ? "star.fill" : "star")
                            .foregroundStyle(rec.stretchCompleted ? Theme.mustard : Theme.dim)
                            .accessibilityLabel(rec.stretchCompleted ? "Stretch challenge done" : "Has a stretch challenge")
                    }
                }
                .font(.footnote)
            }
        }
        .buttonStyle(LessonKeyStyle(tone: tone, icon: icon, x: StripeTrack.keyX(position), rowHeight: rowHeight))
        .accessibilityHint(unlocked || isNext ? "" : "Locked")
    }
}

/// A lesson on the track: the keycap travels when any part of the row is pressed.
private struct LessonKeyStyle: ButtonStyle {
    let tone: KeyTone
    let icon: String
    let x: CGFloat
    let rowHeight: CGFloat

    func makeBody(configuration: Configuration) -> some View {
        ZStack(alignment: .topLeading) {
            KeyCap(tone: tone, pressed: configuration.isPressed, radius: 15, depth: 7) {
                Image(systemName: icon)
                    .font(.system(size: 20, weight: .black))
                    .frame(width: 60, height: 52)
            }
            .offset(x: x - 30, y: StripeTrack.keyCenterY - 28)
            .accessibilityHidden(true)
            configuration.label
                .frame(maxWidth: .infinity, minHeight: 60, alignment: .leading)
                .padding(.leading, 134)
                .padding(.top, StripeTrack.keyCenterY - 30)
        }
        .frame(maxWidth: .infinity, minHeight: rowHeight, maxHeight: rowHeight, alignment: .topLeading)
        .contentShape(Rectangle())
        .onChange(of: configuration.isPressed) { _, down in
            if down { Haptics.key() }
        }
    }
}

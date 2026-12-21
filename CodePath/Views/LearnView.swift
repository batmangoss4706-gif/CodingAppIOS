import SwiftUI

struct LearnView: View {
    @EnvironmentObject var store: AppStore
    @StateObject private var router = Router()
    @State private var lockedLesson: Lesson?

    var body: some View {
        NavigationStack(path: $router.path) {
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    header
                    if let next = store.nextLesson {
                        continueCard(next)
                    } else if !store.allLessons.isEmpty {
                        Card(tint: Color.green.opacity(0.12)) {
                            Label("Course complete!", systemImage: "trophy.fill")
                                .font(.headline).foregroundStyle(.green)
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
                StaticAvatarView(config: store.progress.avatar)
                    .frame(width: 58, height: 58)
            }
            .buttonStyle(.plain)
            VStack(alignment: .leading, spacing: 6) {
                Text(level.name).font(.headline)
                ProgressBar(value: level.fraction)
                Text(level.nextThreshold.map { "\(store.progress.xp) / \($0) XP" } ?? "\(store.progress.xp) XP · max level")
                    .font(.caption).foregroundStyle(.secondary)
            }
            Spacer(minLength: 16)
            VStack(spacing: 2) {
                Label("\(store.progress.coins)", systemImage: "dollarsign.circle.fill")
                    .font(.caption.weight(.bold))
                    .foregroundStyle(.orange)
                Image(systemName: "flame.fill")
                    .font(.title2)
                    .foregroundStyle(store.streak > 0 ? Color.orange : Color.secondary)
                Text("\(store.streak) day\(store.streak == 1 ? "" : "s")").font(.caption.weight(.semibold))
            }
        }
        .padding(14)
        .background(Color(.secondarySystemBackground), in: RoundedRectangle(cornerRadius: 14))
    }

    private func continueCard(_ lesson: Lesson) -> some View {
        Button {
            router.path.append(lesson)
        } label: {
            HStack(spacing: 14) {
                Image(systemName: "play.circle.fill")
                    .font(.system(size: 40))
                VStack(alignment: .leading, spacing: 3) {
                    Text(store.completedCount == 0 ? "Start here" : "Continue")
                        .font(.caption.weight(.bold)).opacity(0.85)
                    Text(lesson.title).font(.headline)
                    Text("\(lesson.minutes) min · \(lesson.xp) XP").font(.caption).opacity(0.85)
                }
                Spacer()
                Image(systemName: "chevron.right")
            }
            .foregroundStyle(.white)
            .padding(16)
            .background(LinearGradient(colors: [.indigo, .purple], startPoint: .topLeading, endPoint: .bottomTrailing),
                        in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        }
        .buttonStyle(.plain)
    }

    private func unitSection(_ unit: CourseUnit) -> some View {
        let done = unit.lessons.filter { store.isCompleted($0) }.count
        return VStack(alignment: .leading, spacing: 10) {
            HStack {
                Image(systemName: unit.icon).foregroundStyle(.indigo)
                Text(unit.title).font(.title3.bold())
                Spacer()
                Text("\(done)/\(unit.lessons.count)").font(.subheadline).foregroundStyle(.secondary)
            }
            Text(unit.summary).font(.subheadline).foregroundStyle(.secondary)
            VStack(spacing: 0) {
                ForEach(unit.lessons) { lesson in
                    lessonRow(lesson)
                    if lesson.id != unit.lessons.last?.id { Divider().padding(.leading, 52) }
                }
            }
            .background(Color(.secondarySystemBackground), in: RoundedRectangle(cornerRadius: 14))
        }
    }

    private func lessonRow(_ lesson: Lesson) -> some View {
        let completed = store.isCompleted(lesson)
        let unlocked = store.isUnlocked(lesson)
        let rec = store.record(lesson.id)
        return Button {
            if unlocked { router.path.append(lesson) } else { lockedLesson = lesson }
        } label: {
            HStack(spacing: 12) {
                Image(systemName: completed ? "checkmark.circle.fill" : (unlocked ? "circle.dashed" : "lock.fill"))
                    .font(.title3)
                    .foregroundStyle(completed ? Color.green : (unlocked ? Color.indigo : Color.secondary))
                    .frame(width: 28)
                VStack(alignment: .leading, spacing: 2) {
                    Text(lesson.title)
                        .font(.body.weight(.medium))
                        .foregroundStyle(unlocked ? .primary : .secondary)
                    HStack(spacing: 6) {
                        Text("\(lesson.minutes) min")
                        if lesson.stretch != nil {
                            Text("·")
                            Image(systemName: rec.stretchCompleted ? "star.fill" : "star")
                                .foregroundStyle(rec.stretchCompleted ? Color.yellow : Color.secondary)
                            Text("stretch")
                        }
                    }
                    .font(.caption).foregroundStyle(.secondary)
                }
                Spacer()
                Image(systemName: "chevron.right").font(.caption).foregroundStyle(.tertiary)
            }
            .padding(.horizontal, 12).padding(.vertical, 10)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

import SwiftUI

struct ProgressDashboard: View {
    @EnvironmentObject var store: AppStore

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    levelCard
                    statsGrid
                    weekCard
                    skillsCard
                    unitsCard
                }
                .padding()
            }
            .navigationTitle("Progress")
        }
    }

    private var levelCard: some View {
        let level = store.level
        return Card {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text("Level \(level.index + 1)").font(.caption.weight(.bold)).foregroundStyle(.indigo)
                    Text(level.name).font(.title.bold())
                }
                Spacer()
                Text("\(store.progress.xp) XP").font(.title3.bold())
            }
            ProgressBar(value: level.fraction, height: 10)
            if let next = level.nextThreshold {
                let nextName = AppStore.levels[min(level.index + 1, AppStore.levels.count - 1)].1
                Text("\(next - store.progress.xp) XP to \(nextName)")
                    .font(.caption).foregroundStyle(.secondary)
            } else {
                Text("Top level reached. Time to start another language?")
                    .font(.caption).foregroundStyle(.secondary)
            }
        }
    }

    private var statsGrid: some View {
        let records = store.progress.records.values
        let firstTries = records.filter { $0.firstTryPass }.count
        let stretches = records.filter { $0.stretchCompleted }.count
        let columns = [GridItem(.flexible()), GridItem(.flexible())]
        return LazyVGrid(columns: columns, spacing: 12) {
            stat("checkmark.circle.fill", .green, "\(store.completedCount)/\(store.allLessons.count)", "Lessons done")
            stat("flame.fill", .orange, "\(store.streak)", "Day streak")
            stat("bolt.fill", .yellow, "\(firstTries)", "First-try solves")
            stat("star.fill", .orange, "\(stretches)", "Stretch wins")
            stat("play.fill", .indigo, "\(store.progress.codeRuns)", "Code runs")
            stat("dollarsign.circle.fill", .orange, "\(store.progress.coins)", "Coins")
            stat("play.rectangle.fill", .pink, "\(store.progress.explainersWatched.count)", "Videos watched")
            stat("arrow.triangle.2.circlepath", .teal, "\(store.progress.checksFailed)", "Failed checks (that's learning)")
        }
    }

    private func stat(_ icon: String, _ color: Color, _ value: String, _ label: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Image(systemName: icon).foregroundStyle(color)
            Text(value).font(.title2.bold())
            Text(label).font(.caption).foregroundStyle(.secondary)
                .lineLimit(2)
        }
        .padding(12)
        .frame(maxWidth: .infinity, minHeight: 96, alignment: .topLeading)
        .background(Color(.secondarySystemBackground), in: RoundedRectangle(cornerRadius: 14))
    }

    private var weekCard: some View {
        Card {
            Text("Last 7 days").font(.headline)
            HStack {
                ForEach((0..<7).reversed(), id: \.self) { daysAgo in
                    VStack(spacing: 6) {
                        Circle()
                            .fill(store.wasActive(daysAgo: daysAgo) ? Color.orange : Color(.systemGray5))
                            .frame(width: 28, height: 28)
                            .overlay {
                                if store.wasActive(daysAgo: daysAgo) {
                                    Image(systemName: "flame.fill").font(.caption).foregroundStyle(.white)
                                }
                            }
                        Text(dayLabel(daysAgo)).font(.caption2).foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity)
                }
            }
        }
    }

    private func dayLabel(_ daysAgo: Int) -> String {
        guard let d = Calendar.current.date(byAdding: .day, value: -daysAgo, to: Date()) else { return "" }
        let f = DateFormatter()
        f.dateFormat = "EEEEE"
        return f.string(from: d)
    }

    private var skillsCard: some View {
        Card {
            Text("Skill mastery").font(.headline)
            Text("Goes up when you solve on the first try, without hints, and with stretch challenges and reviews.")
                .font(.caption).foregroundStyle(.secondary)
            ForEach(store.skills, id: \.self) { skill in
                let m = store.skillMastery(skill)
                VStack(alignment: .leading, spacing: 4) {
                    HStack {
                        Text(skill).font(.subheadline)
                        Spacer()
                        Text("\(Int(m * 100))%").font(.caption).foregroundStyle(.secondary)
                    }
                    ProgressBar(value: m, color: m >= 0.8 ? .green : (m >= 0.5 ? .orange : .indigo), height: 6)
                }
            }
        }
    }

    private var unitsCard: some View {
        Card {
            Text("Units").font(.headline)
            ForEach(store.course.units) { unit in
                let done = unit.lessons.filter { store.isCompleted($0) }.count
                VStack(alignment: .leading, spacing: 4) {
                    HStack {
                        Label(unit.title, systemImage: unit.icon).font(.subheadline)
                        Spacer()
                        Text("\(done)/\(unit.lessons.count)").font(.caption).foregroundStyle(.secondary)
                    }
                    ProgressBar(value: Double(done) / Double(max(1, unit.lessons.count)), color: .green, height: 6)
                }
            }
        }
    }
}

struct ProfileView: View {
    @EnvironmentObject var store: AppStore
    @State private var confirmReset = false

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    ForEach(Career.all) { career in
                        Button {
                            store.progress.careerID = career.id
                        } label: {
                            HStack {
                                Label(career.name, systemImage: career.icon)
                                    .foregroundStyle(.primary)
                                Spacer()
                                if store.progress.careerID == career.id {
                                    Image(systemName: "checkmark").foregroundStyle(.indigo)
                                }
                            }
                        }
                    }
                    if store.progress.careerID == "general" {
                        TextField("Your field (e.g. game design)", text: $store.progress.customCareer)
                    }
                } header: {
                    Text("Career path")
                } footer: {
                    Text("Every lesson explains how its skill is used in this career.")
                }

                Section("Courses") {
                    HStack {
                        Label("Python", systemImage: "chevron.left.forwardslash.chevron.right")
                        Spacer()
                        Text("\(store.completedCount)/\(store.allLessons.count)").foregroundStyle(.secondary)
                    }
                    Label("More languages coming (the lesson format supports any language)", systemImage: "plus.circle")
                        .font(.footnote).foregroundStyle(.secondary)
                }

                Section("About") {
                    Text("Python runs on your phone, offline, using the open-source Skulpt interpreter (MIT license). It covers the core language plus random, math, string, re, time and collections.")
                        .font(.footnote)
                }

                Section {
                    Button("Reset all progress", role: .destructive) { confirmReset = true }
                }
            }
            .navigationTitle("Profile")
            .confirmationDialog("Erase all XP, lessons and streaks?", isPresented: $confirmReset, titleVisibility: .visible) {
                Button("Reset everything", role: .destructive) { store.resetAll() }
            }
        }
    }
}

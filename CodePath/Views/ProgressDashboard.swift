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
            .consoleBackground()
            .navigationTitle("Progress")
        }
    }

    private var levelCard: some View {
        let level = store.level
        return Card {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text("Level \(level.index + 1)").font(.caption.weight(.bold)).foregroundStyle(Theme.aqua)
                    Text(level.name).font(Theme.display(20))
                }
                Spacer()
                Text("\(store.progress.xp) XP").font(Theme.display(14))
                    .foregroundStyle(Theme.mustard)
                    .padding(.horizontal, 12).padding(.vertical, 8)
                    .crt()
            }
            ProgressBar(value: level.fraction, height: 15)
            if let next = level.nextThreshold {
                let nextName = AppStore.levels[min(level.index + 1, AppStore.levels.count - 1)].1
                Text("\(next - store.progress.xp) XP to \(nextName)")
                    .font(.caption).foregroundStyle(Theme.dim)
            } else {
                Text("Top level reached. Time to start another language?")
                    .font(.caption).foregroundStyle(Theme.dim)
            }
        }
    }

    private var statsGrid: some View {
        let records = store.progress.records.values
        let firstTries = records.filter { $0.firstTryPass }.count
        let stretches = records.filter { $0.stretchCompleted }.count
        let columns = [GridItem(.flexible()), GridItem(.flexible())]
        return LazyVGrid(columns: columns, spacing: 12) {
            stat("checkmark.circle.fill", Theme.aqua, "\(store.completedCount)/\(store.allLessons.count)", "Lessons done")
            stat("flame.fill", Theme.tangerine, "\(store.streak)", "Day streak")
            stat("bolt.fill", Theme.mustard, "\(firstTries)", "First-try solves")
            stat("star.fill", Theme.tangerine, "\(stretches)", "Stretch wins")
            stat("play.fill", Theme.aqua, "\(store.progress.codeRuns)", "Code runs")
            stat("dollarsign.circle.fill", Theme.tangerine, "\(store.progress.coins)", "Coins")
            stat("play.rectangle.fill", Theme.coral, "\(store.progress.explainersWatched.count)", "Videos watched")
            stat("arrow.triangle.2.circlepath", Theme.aqua, "\(store.progress.checksFailed)", "Failed checks (that's learning)")
        }
    }

    private func stat(_ icon: String, _ color: Color, _ value: String, _ label: String) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Image(systemName: icon).font(.subheadline)
                Spacer(minLength: 4)
                Text(value).font(Theme.display(18)).lineLimit(1).minimumScaleFactor(0.5)
            }
            .foregroundStyle(color)
            .padding(.horizontal, 10).padding(.vertical, 9)
            .crt()
            Text(label).font(.caption).foregroundStyle(Theme.dim).lineLimit(2)
        }
        .padding(10)
        .frame(maxWidth: .infinity, minHeight: 96, alignment: .topLeading)
        .panel()
    }

    private var weekCard: some View {
        Card {
            Text("Last 7 days").font(Theme.display(14))
            HStack {
                ForEach((0..<7).reversed(), id: \.self) { daysAgo in
                    VStack(spacing: 6) {
                        Circle()
                            .fill(store.wasActive(daysAgo: daysAgo) ? Theme.tangerine : Color(hex: "#16383C"))
                            .frame(width: 28, height: 28)
                            .overlay {
                                if store.wasActive(daysAgo: daysAgo) {
                                    Image(systemName: "flame.fill").font(.caption).foregroundStyle(.white)
                                }
                            }
                        Text(dayLabel(daysAgo)).font(.caption2).foregroundStyle(Theme.dim)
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
            Text("Skill mastery").font(Theme.display(14))
            Text("Goes up when you solve on the first try, without hints, and with stretch challenges and reviews.")
                .font(.caption).foregroundStyle(Theme.dim)
            ForEach(store.skills, id: \.self) { skill in
                let m = store.skillMastery(skill)
                VStack(alignment: .leading, spacing: 4) {
                    HStack {
                        Text(skill).font(.subheadline)
                        Spacer()
                        Text("\(Int(m * 100))%").font(.caption).foregroundStyle(Theme.dim)
                    }
                    ProgressBar(value: m, color: m >= 0.8 ? Theme.aqua : (m >= 0.5 ? Theme.tangerine : Theme.aqua), height: 11)
                }
            }
        }
    }

    private var unitsCard: some View {
        Card {
            Text("Units").font(Theme.display(14))
            ForEach(store.course.units) { unit in
                let done = unit.lessons.filter { store.isCompleted($0) }.count
                VStack(alignment: .leading, spacing: 4) {
                    HStack {
                        Label(unit.title, systemImage: unit.icon).font(.subheadline)
                        Spacer()
                        Text("\(done)/\(unit.lessons.count)").font(.caption).foregroundStyle(Theme.dim)
                    }
                    ProgressBar(value: Double(done) / Double(max(1, unit.lessons.count)), color: Theme.aqua, height: 11)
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
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Text("Career path").font(Theme.display(15))
                    Text("Every lesson explains how its skill is used in this career.")
                        .font(.subheadline).foregroundStyle(Theme.dim)
                    ForEach(Career.all) { career in
                        let selected = store.progress.careerID == career.id
                        Button {
                            store.progress.careerID = career.id
                        } label: {
                            HStack {
                                Label(career.name, systemImage: career.icon)
                                Spacer()
                                if selected { Image(systemName: "checkmark") }
                            }
                        }
                        .buttonStyle(KeyStyle(tone: selected ? .mustard : .casing, fill: true, alignment: .leading))
                        .accessibilityAddTraits(selected ? .isSelected : [])
                    }
                    if store.progress.careerID == "general" {
                        TextField("Your field (e.g. game design)", text: $store.progress.customCareer)
                            .padding(12)
                            .crt()
                    }

                    Card {
                        HStack {
                            Text("Python").font(Theme.display(15))
                            Spacer()
                            Text("\(store.completedCount) of \(store.allLessons.count)").foregroundStyle(Theme.dim)
                        }
                        ProgressBar(value: Double(store.completedCount) / Double(max(1, store.allLessons.count)))
                        Text("More languages can be added later.").font(.footnote).foregroundStyle(Theme.dim)
                    }
                    .padding(.top, 10)

                    Card {
                        Text("About").font(Theme.display(15))
                        Text("Python runs on your phone, offline, using the open-source Skulpt interpreter (MIT license). It covers the core language plus random, math, string, re, time and collections. Titles use the Michroma typeface (SIL Open Font License).")
                            .font(.footnote)
                    }

                    Button("Reset all progress") { confirmReset = true }
                        .buttonStyle(KeyStyle(tone: .coral, fill: true))
                }
                .padding()
            }
            .consoleBackground()
            .navigationTitle("Profile")
            .confirmationDialog("Erase all XP, lessons and streaks?", isPresented: $confirmReset, titleVisibility: .visible) {
                Button("Reset everything", role: .destructive) { store.resetAll() }
            }
        }
    }
}

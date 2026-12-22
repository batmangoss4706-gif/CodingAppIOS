import SwiftUI

enum AppTab: String, CaseIterable, Hashable {
    case learn, practice, buddy, progress, profile
}

struct XPAward {
    var total: Int
    var lines: [String]
    var leveledUp: Bool
    var newLevel: String
    var coins: Int = 0
}

struct LevelInfo {
    let index: Int
    let name: String
    let currentFloor: Int
    let nextThreshold: Int?
    let fraction: Double
}

final class AppStore: ObservableObject {
    let course: Course
    @Published var progress: UserProgress {
        didSet { ProgressStorage.save(progress) }
    }
    @Published var selectedTab: AppTab = .learn
    /// Bumped when the current tab is tapped again, so it can return to its first screen.
    @Published var reselectCount = 0
    /// Set when another screen sends code to the Playground.
    @Published var pendingPlayground = false

    static let levels: [(Int, String)] = [
        (0, "Newcomer"), (80, "Explorer"), (200, "Apprentice"), (400, "Builder"),
        (650, "Practitioner"), (950, "Engineer"), (1300, "Specialist"),
        (1700, "Expert"), (2200, "Architect"), (2800, "Master")
    ]

    init() {
        course = ContentLoader.loadCourse(named: "python")
        progress = ProgressStorage.load()
        backfillCoinsIfNeeded()
    }

    // MARK: - Coins & buddy

    /// People who earned XP before coins existed get their coins retroactively, once.
    private func backfillCoinsIfNeeded() {
        guard !progress.coinsBackfilled else { return }
        var p = progress
        let current = Self.levelInfo(xp: p.xp).index
        var coins = 0
        if current >= 1 {
            for i in 1...current { coins += Coins.levelReward(i) }
        }
        for r in p.records.values {
            if r.completed { coins += Coins.lessonReward }
            if r.stretchCompleted { coins += Coins.stretchReward }
        }
        p.coins += coins
        p.levelRewardsClaimed = current
        p.coinsBackfilled = true
        progress = p
    }

    /// Pays out coins for any levels reached but not yet rewarded. Returns coins paid.
    @discardableResult
    func claimLevelRewards() -> Int {
        let current = level.index
        guard current > progress.levelRewardsClaimed else { return 0 }
        var paid = 0
        for i in (progress.levelRewardsClaimed + 1)...current { paid += Coins.levelReward(i) }
        progress.coins += paid
        progress.levelRewardsClaimed = current
        return paid
    }

    func owns(_ item: ShopItem) -> Bool {
        item.isFree || progress.ownedItems.contains(item.id)
    }

    func isEquipped(_ item: ShopItem) -> Bool {
        progress.avatar.value(for: item.slot) == item.value
    }

    enum BuyResult { case bought, alreadyOwned, needsLevel(Int), needsCoins(Int) }

    func buy(_ item: ShopItem) -> BuyResult {
        if owns(item) { return .alreadyOwned }
        if level.index < item.minLevel { return .needsLevel(item.minLevel + 1) }
        if progress.coins < item.price { return .needsCoins(item.price - progress.coins) }
        progress.coins -= item.price
        progress.ownedItems.append(item.id)
        progress.avatar.set(item.slot, item.value)
        return .bought
    }

    func equip(_ item: ShopItem) {
        guard owns(item) else { return }
        progress.avatar.set(item.slot, item.value)
    }

    func markExplainerWatched(_ lessonID: String) {
        if !progress.explainersWatched.contains(lessonID) {
            progress.explainersWatched.append(lessonID)
        }
    }

    // MARK: - Lessons

    var allLessons: [Lesson] { course.units.flatMap { $0.lessons } }

    func lesson(id: String) -> Lesson? { allLessons.first(where: { $0.id == id }) }

    func unit(for lesson: Lesson) -> CourseUnit? {
        course.units.first(where: { u in u.lessons.contains(where: { $0.id == lesson.id }) })
    }

    func record(_ id: String) -> LessonRecord { progress.records[id] ?? LessonRecord() }

    func update(_ id: String, _ change: (inout LessonRecord) -> Void) {
        var r = record(id)
        change(&r)
        progress.records[id] = r
    }

    func isCompleted(_ lesson: Lesson) -> Bool { record(lesson.id).completed }

    /// A lesson is open once the one before it is done. Locked lessons can still be opened on purpose.
    func isUnlocked(_ lesson: Lesson) -> Bool {
        let lessons = allLessons
        guard let i = lessons.firstIndex(where: { $0.id == lesson.id }) else { return false }
        if i == 0 { return true }
        return record(lessons[i - 1].id).completed || record(lesson.id).completed
    }

    var nextLesson: Lesson? { allLessons.first(where: { !isCompleted($0) }) }

    func lessonAfter(_ lesson: Lesson) -> Lesson? {
        let lessons = allLessons
        guard let i = lessons.firstIndex(where: { $0.id == lesson.id }), i + 1 < lessons.count else { return nil }
        return lessons[i + 1]
    }

    var completedCount: Int { allLessons.filter { isCompleted($0) }.count }

    // MARK: - Career

    var career: Career { Career.find(progress.careerID) }

    var careerDisplayName: String {
        if career.id == "general" {
            let name = progress.customCareer.trimmingCharacters(in: .whitespaces)
            return name.isEmpty ? "your career" : name
        }
        return career.name
    }

    func careerText(for lesson: Lesson) -> String {
        lesson.career[career.id] ?? lesson.career["general"] ?? ""
    }

    // MARK: - Activity & streak

    private static let dayFormatter: DateFormatter = {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian)
        f.locale = Locale(identifier: "en_US_POSIX")
        f.dateFormat = "yyyy-MM-dd"
        return f
    }()

    static func dayKey(_ date: Date) -> String { dayFormatter.string(from: date) }

    func markActive() {
        let today = Self.dayKey(Date())
        if !progress.activeDays.contains(today) {
            progress.activeDays.append(today)
        }
    }

    var streak: Int {
        let days = Set(progress.activeDays)
        let cal = Calendar.current
        var date = Date()
        if !days.contains(Self.dayKey(date)) {
            guard let y = cal.date(byAdding: .day, value: -1, to: date), days.contains(Self.dayKey(y)) else { return 0 }
            date = y
        }
        var count = 0
        while days.contains(Self.dayKey(date)) {
            count += 1
            guard let prev = cal.date(byAdding: .day, value: -1, to: date) else { break }
            date = prev
        }
        return count
    }

    func wasActive(daysAgo: Int) -> Bool {
        guard let d = Calendar.current.date(byAdding: .day, value: -daysAgo, to: Date()) else { return false }
        return progress.activeDays.contains(Self.dayKey(d))
    }

    // MARK: - Levels

    static func levelInfo(xp: Int) -> LevelInfo {
        var index = 0
        for (i, l) in levels.enumerated() where xp >= l.0 { index = i }
        let floor = levels[index].0
        let next: Int? = index + 1 < levels.count ? levels[index + 1].0 : nil
        let fraction: Double
        if let next {
            fraction = Double(xp - floor) / Double(max(1, next - floor))
        } else {
            fraction = 1
        }
        return LevelInfo(index: index, name: levels[index].1, currentFloor: floor, nextThreshold: next, fraction: fraction)
    }

    var level: LevelInfo { Self.levelInfo(xp: progress.xp) }

    // MARK: - Mastery

    /// 0...1: how solidly a lesson has been learned.
    func mastery(of lesson: Lesson) -> Double {
        let r = record(lesson.id)
        guard r.completed else { return 0 }
        var s = 0.6
        if r.firstTryPass { s += 0.2 }
        if r.hintsUsed == 0 { s += 0.1 }
        let extraCredit: Bool = (lesson.stretch == nil) ? !r.solutionViewed : r.stretchCompleted
        if extraCredit { s += 0.1 }
        if r.solutionViewed { s -= 0.3 }
        if r.reviewPassed { s = max(s, 0.85) }
        return min(1, max(0.1, s))
    }

    var skills: [String] {
        var seen: [String] = []
        for l in allLessons { for s in l.skills where !seen.contains(s) { seen.append(s) } }
        return seen
    }

    func skillMastery(_ skill: String) -> Double {
        let lessons = allLessons.filter { $0.skills.contains(skill) }
        guard !lessons.isEmpty else { return 0 }
        return lessons.map { mastery(of: $0) }.reduce(0, +) / Double(lessons.count)
    }

    /// Completed lessons worth redoing, weakest first.
    var weakLessons: [Lesson] {
        allLessons.filter { isCompleted($0) && mastery(of: $0) < 0.8 }
            .sorted { mastery(of: $0) < mastery(of: $1) }
    }

    var openStretches: [Lesson] {
        allLessons.filter { $0.stretch != nil && isCompleted($0) && !record($0.id).stretchCompleted }
    }

    // MARK: - Completing challenges

    func completeChallenge(_ lesson: Lesson, mode: ChallengeMode) -> XPAward {
        let before = level
        var lines: [String] = []
        var total = 0
        var coins = 0
        let r = record(lesson.id)

        switch mode {
        case .main:
            if r.completed {
                lines.append("Already completed. Great practice!")
            } else {
                let clean = r.hintsUsed == 0 && !r.solutionViewed
                if r.solutionViewed {
                    total = lesson.xp / 2
                    lines.append("Lesson complete (solution viewed): +\(total) XP")
                } else {
                    total = lesson.xp
                    lines.append("Lesson complete: +\(lesson.xp) XP")
                    if r.attempts <= 1 && clean {
                        total += 10
                        lines.append("First try, no hints: +10 XP")
                    } else if clean {
                        total += 5
                        lines.append("Figured it out without hints: +5 XP")
                    }
                }
                coins += Coins.lessonReward
                lines.append("Lesson reward: +\(Coins.lessonReward) coins")
                update(lesson.id) { rec in
                    rec.completed = true
                    rec.completedAt = Date()
                    rec.firstTryPass = r.attempts <= 1 && clean
                    rec.xpEarned += total
                }
            }
        case .stretch:
            if r.stretchCompleted {
                lines.append("Stretch already completed. Nice repeat!")
            } else {
                if r.stretchSolutionViewed {
                    total = 5
                    lines.append("Stretch complete (solution viewed): +5 XP")
                } else {
                    total = 20
                    lines.append("Stretch challenge complete: +20 XP")
                    if r.stretchHintsUsed == 0 {
                        total += 10
                        lines.append("No hints needed: +10 XP")
                    }
                }
                coins += Coins.stretchReward
                lines.append("Stretch reward: +\(Coins.stretchReward) coins")
                update(lesson.id) { rec in
                    rec.stretchCompleted = true
                    rec.xpEarned += total
                }
            }
        case .review:
            let first = !r.reviewPassed
            total = first ? 10 : 0
            lines.append(first ? "Review passed, skill strengthened: +10 XP" : "Review passed. Staying sharp!")
            if first {
                coins += Coins.reviewReward
                lines.append("Review reward: +\(Coins.reviewReward) coins")
            }
            update(lesson.id) { rec in
                rec.reviewPassed = true
                rec.reviewCount += 1
                rec.xpEarned += total
            }
        }

        progress.xp += total
        progress.checksPassed += 1
        markActive()
        let after = level
        let levelCoins = claimLevelRewards()
        if levelCoins > 0 { lines.append("Level-up reward: +\(levelCoins) coins") }
        coins += levelCoins
        progress.coins += coins - levelCoins   // level coins were already added by claimLevelRewards
        return XPAward(total: total, lines: lines, leveledUp: after.index > before.index, newLevel: after.name, coins: coins)
    }

    func resetAll() {
        let career = progress.careerID
        let custom = progress.customCareer
        let name = progress.buddyName
        var fresh = UserProgress()
        fresh.onboarded = true
        fresh.careerID = career
        fresh.customCareer = custom
        fresh.buddyName = name
        fresh.coinsBackfilled = true
        progress = fresh
    }
}

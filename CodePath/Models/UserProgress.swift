import Foundation

struct LessonRecord: Codable {
    var completed = false
    var completedAt: Date?
    var attempts = 0
    var hintsUsed = 0
    var solutionViewed = false
    var firstTryPass = false
    var xpEarned = 0
    var savedCode: String?

    var stretchCompleted = false
    var stretchHintsUsed = 0
    var stretchSolutionViewed = false
    var stretchCode: String?

    var reviewPassed = false
    var reviewCount = 0

    init() {}

    // Tolerant decoding so new fields never wipe old progress.
    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        completed = try c.decodeIfPresent(Bool.self, forKey: .completed) ?? false
        completedAt = try c.decodeIfPresent(Date.self, forKey: .completedAt)
        attempts = try c.decodeIfPresent(Int.self, forKey: .attempts) ?? 0
        hintsUsed = try c.decodeIfPresent(Int.self, forKey: .hintsUsed) ?? 0
        solutionViewed = try c.decodeIfPresent(Bool.self, forKey: .solutionViewed) ?? false
        firstTryPass = try c.decodeIfPresent(Bool.self, forKey: .firstTryPass) ?? false
        xpEarned = try c.decodeIfPresent(Int.self, forKey: .xpEarned) ?? 0
        savedCode = try c.decodeIfPresent(String.self, forKey: .savedCode)
        stretchCompleted = try c.decodeIfPresent(Bool.self, forKey: .stretchCompleted) ?? false
        stretchHintsUsed = try c.decodeIfPresent(Int.self, forKey: .stretchHintsUsed) ?? 0
        stretchSolutionViewed = try c.decodeIfPresent(Bool.self, forKey: .stretchSolutionViewed) ?? false
        stretchCode = try c.decodeIfPresent(String.self, forKey: .stretchCode)
        reviewPassed = try c.decodeIfPresent(Bool.self, forKey: .reviewPassed) ?? false
        reviewCount = try c.decodeIfPresent(Int.self, forKey: .reviewCount) ?? 0
    }
}

struct UserProgress: Codable {
    var onboarded = false
    var careerID = "cyber"
    var customCareer = ""
    var xp = 0
    var records: [String: LessonRecord] = [:]
    var activeDays: [String] = []
    var playgroundCode = "# Playground: try anything here!\nname = input(\"Your name: \")\nprint(f\"Hello, {name}!\")\n"
    var playgroundInputs = "Ana"
    var codeRuns = 0
    var checksPassed = 0
    var checksFailed = 0

    // Buddy
    var coins = 0
    var avatar = AvatarConfig()
    var buddyName = "Byte"
    var ownedItems: [String] = []
    var levelRewardsClaimed = 0
    var coinsBackfilled = false
    var explainersWatched: [String] = []

    init() {}

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        let d = UserProgress()
        onboarded = try c.decodeIfPresent(Bool.self, forKey: .onboarded) ?? d.onboarded
        careerID = try c.decodeIfPresent(String.self, forKey: .careerID) ?? d.careerID
        customCareer = try c.decodeIfPresent(String.self, forKey: .customCareer) ?? d.customCareer
        xp = try c.decodeIfPresent(Int.self, forKey: .xp) ?? d.xp
        records = try c.decodeIfPresent([String: LessonRecord].self, forKey: .records) ?? d.records
        activeDays = try c.decodeIfPresent([String].self, forKey: .activeDays) ?? d.activeDays
        playgroundCode = try c.decodeIfPresent(String.self, forKey: .playgroundCode) ?? d.playgroundCode
        playgroundInputs = try c.decodeIfPresent(String.self, forKey: .playgroundInputs) ?? d.playgroundInputs
        codeRuns = try c.decodeIfPresent(Int.self, forKey: .codeRuns) ?? d.codeRuns
        checksPassed = try c.decodeIfPresent(Int.self, forKey: .checksPassed) ?? d.checksPassed
        checksFailed = try c.decodeIfPresent(Int.self, forKey: .checksFailed) ?? d.checksFailed
        coins = try c.decodeIfPresent(Int.self, forKey: .coins) ?? d.coins
        avatar = try c.decodeIfPresent(AvatarConfig.self, forKey: .avatar) ?? d.avatar
        buddyName = try c.decodeIfPresent(String.self, forKey: .buddyName) ?? d.buddyName
        ownedItems = try c.decodeIfPresent([String].self, forKey: .ownedItems) ?? d.ownedItems
        levelRewardsClaimed = try c.decodeIfPresent(Int.self, forKey: .levelRewardsClaimed) ?? d.levelRewardsClaimed
        coinsBackfilled = try c.decodeIfPresent(Bool.self, forKey: .coinsBackfilled) ?? d.coinsBackfilled
        explainersWatched = try c.decodeIfPresent([String].self, forKey: .explainersWatched) ?? d.explainersWatched
    }
}

enum ProgressStorage {
    private static var url: URL {
        let dir = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        return dir.appendingPathComponent("progress.json")
    }

    static func load() -> UserProgress {
        guard let data = try? Data(contentsOf: url) else { return UserProgress() }
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return (try? decoder.decode(UserProgress.self, from: data)) ?? UserProgress()
    }

    static func save(_ progress: UserProgress) {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        guard let data = try? encoder.encode(progress) else { return }
        try? data.write(to: url, options: .atomic)
    }
}

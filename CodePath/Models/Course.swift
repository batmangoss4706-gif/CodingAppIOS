import Foundation

struct Course: Codable {
    let id: String
    let language: String
    let title: String
    let tagline: String
    let units: [CourseUnit]

    static let empty = Course(id: "none", language: "Python", title: "No course loaded",
                              tagline: "The course file couldn't be read.", units: [])
}

struct CourseUnit: Codable, Identifiable {
    let id: String
    let title: String
    let icon: String
    let summary: String
    let lessons: [Lesson]
}

struct Lesson: Codable, Identifiable, Hashable {
    let id: String
    let title: String
    let summary: String
    let minutes: Int
    let xp: Int
    let skills: [String]
    let sections: [LessonSection]
    let career: [String: String]
    let challenge: Challenge
    let stretch: Challenge?
    let explainer: Explainer?

    static func == (lhs: Lesson, rhs: Lesson) -> Bool { lhs.id == rhs.id }
    func hash(into hasher: inout Hasher) { hasher.combine(id) }
}

struct LessonSection: Codable {
    let kind: String          // "text", "code" or "quiz"
    let text: String?
    let code: String?
    let caption: String?
    let question: String?
    let options: [String]?
    let answer: Int?
    let explanation: String?
}

struct Challenge: Codable {
    let prompt: String
    let starterCode: String
    let solution: String
    let tests: [ChallengeTest]
    let hints: [String]
    let mustUse: [CodeRule]?
    let mustNotUse: [CodeRule]?

    /// Inputs to pre-fill the Run box with, so "Run" behaves like the first visible test.
    var sampleInputs: [String] {
        tests.first(where: { $0.hidden != true })?.inputs ?? []
    }
}

struct ChallengeTest: Codable {
    let name: String
    let inputs: [String]?
    let expectedOutput: String?
    let assertCode: String?
    let hidden: Bool?
    let vars: [String: String]?
}

struct CodeRule: Codable {
    let pattern: String
    let message: String
}

enum ChallengeMode: String, Hashable {
    case main, stretch, review
}

struct ChallengeRoute: Hashable {
    let lessonID: String
    let mode: ChallengeMode
}

enum ContentLoader {
    static func loadCourse(named name: String) -> Course {
        guard let url = Bundle.main.url(forResource: name, withExtension: "json"),
              let data = try? Data(contentsOf: url) else {
            return .empty
        }
        do {
            return try JSONDecoder().decode(Course.self, from: data)
        } catch {
            print("Course decode error: \(error)")
            return .empty
        }
    }
}

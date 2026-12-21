import Foundation

struct Career: Identifiable, Hashable {
    let id: String
    let name: String
    let icon: String
    let blurb: String

    static let all: [Career] = [
        Career(id: "cyber", name: "Cybersecurity", icon: "lock.shield",
               blurb: "Defend systems, hunt threats, test security."),
        Career(id: "software", name: "Software Development", icon: "chevron.left.forwardslash.chevron.right",
               blurb: "Build apps, websites and tools."),
        Career(id: "data", name: "Data & AI", icon: "chart.xyaxis.line",
               blurb: "Find answers in data, train models."),
        Career(id: "it", name: "IT & Cloud", icon: "server.rack",
               blurb: "Run servers, networks and the cloud."),
        Career(id: "general", name: "Something else", icon: "sparkles",
               blurb: "Any field that could use code.")
    ]

    static func find(_ id: String) -> Career {
        all.first(where: { $0.id == id }) ?? all[0]
    }
}

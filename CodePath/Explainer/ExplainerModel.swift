import SwiftUI
import AVFoundation

// MARK: - Storyboard data (from the course JSON)

struct Explainer: Codable {
    let title: String
    let code: [String]
    let steps: [ExplainerStep]
}

struct ExplainerStep: Codable {
    let say: String
    let line: Int?
    let add: [ActorSpec]?
    let update: [ActorUpdate]?
    let remove: [String]?
    let focus: [String]?
    let out: String?
    let mood: String?
}

struct ActorSpec: Codable {
    let id: String
    let kind: String          // var, value, list, dict, func
    let label: String
    let value: String?
    let items: [String]?
    let pairs: [[String]]?
    let color: String?
}

struct ActorUpdate: Codable {
    let id: String
    let value: String?
    let items: [String]?
    let pairs: [[String]]?
    let mood: String?
    let label: String?
}

// MARK: - What the stage looks like at a given step

struct ActorState: Identifiable, Equatable {
    let id: String
    let kind: String
    var label: String
    var value: String
    var items: [String]
    var pairs: [[String]]
    var color: String
    var mood: String
    var focused: Bool
}

struct StageState {
    var actors: [ActorState] = []
    var output: [String] = []
    var line: Int?
    var say: String = ""
    var buddyMood: AvatarMood = .happy

    static func build(_ ex: Explainer, upTo index: Int) -> StageState {
        var s = StageState()
        guard !ex.steps.isEmpty else { return s }
        let last = min(max(0, index), ex.steps.count - 1)
        for i in 0...last {
            let step = ex.steps[i]
            for spec in step.add ?? [] {
                s.actors.removeAll { $0.id == spec.id }
                s.actors.append(ActorState(id: spec.id, kind: spec.kind, label: spec.label,
                                           value: spec.value ?? "", items: spec.items ?? [], pairs: spec.pairs ?? [],
                                           color: spec.color ?? ActorPalette.defaultColor(for: spec.kind, index: s.actors.count),
                                           mood: "happy", focused: false))
            }
            for u in step.update ?? [] {
                guard let k = s.actors.firstIndex(where: { $0.id == u.id }) else { continue }
                if let v = u.value { s.actors[k].value = v }
                if let it = u.items { s.actors[k].items = it }
                if let p = u.pairs { s.actors[k].pairs = p }
                if let m = u.mood { s.actors[k].mood = m }
                if let l = u.label { s.actors[k].label = l }
            }
            for id in step.remove ?? [] { s.actors.removeAll { $0.id == id } }
            if let out = step.out {
                s.output.append(contentsOf: out.components(separatedBy: "\n"))
            }
            if let line = step.line { s.line = line }
        }
        let current = ex.steps[last]
        let focus = Set(current.focus ?? [])
        for k in s.actors.indices { s.actors[k].focused = focus.contains(s.actors[k].id) }
        s.say = current.say
        switch current.mood {
        case "surprised": s.buddyMood = .surprised
        case "thinking": s.buddyMood = .thinking
        case "excited": s.buddyMood = .excited
        default: s.buddyMood = .happy
        }
        return s
    }
}

enum ActorPalette {
    static let order = ["sky", "orange", "green", "pink", "teal", "indigo", "gold", "red"]

    static func defaultColor(for kind: String, index: Int) -> String {
        switch kind {
        case "func": return "indigo"
        case "list": return "teal"
        case "dict": return "orange"
        default: return order[index % order.count]
        }
    }

    static func color(_ name: String) -> Color {
        Color(hex: AvatarRenderer.colors[name] ?? "#4DA8FF")
    }
}

// MARK: - Playback

final class ExplainerModel: NSObject, ObservableObject, AVSpeechSynthesizerDelegate {
    let explainer: Explainer
    @Published private(set) var index = 0
    @Published private(set) var playing = false
    @Published private(set) var talking = false
    @Published private(set) var finished = false
    @Published var voiceOn: Bool {
        didSet {
            UserDefaults.standard.set(voiceOn, forKey: "explainerVoiceOn")
            if !voiceOn { synth.stopSpeaking(at: .immediate) }
            if playing { speakCurrent() }
        }
    }

    private let synth = AVSpeechSynthesizer()
    private var generation = 0

    init(explainer: Explainer) {
        self.explainer = explainer
        let saved = UserDefaults.standard.object(forKey: "explainerVoiceOn") as? Bool
        self.voiceOn = saved ?? true
        super.init()
        synth.delegate = self
    }

    var stepCount: Int { explainer.steps.count }
    var state: StageState { StageState.build(explainer, upTo: index) }

    func start() {
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio, options: [.duckOthers])
        try? AVAudioSession.sharedInstance().setActive(true)
        play()
    }

    func stop() {
        generation += 1
        playing = false
        talking = false
        synth.stopSpeaking(at: .immediate)
        try? AVAudioSession.sharedInstance().setActive(false, options: [.notifyOthersOnDeactivation])
    }

    func play() {
        if finished {
            finished = false
            go(to: 0, speak: false)
        }
        playing = true
        speakCurrent()
    }

    func pause() {
        generation += 1
        playing = false
        talking = false
        synth.stopSpeaking(at: .immediate)
    }

    func togglePlay() { playing ? pause() : play() }

    func next() {
        if index < stepCount - 1 { go(to: index + 1, speak: true) }
    }

    func previous() {
        if index > 0 { go(to: index - 1, speak: true) }
    }

    func restart() {
        finished = false
        go(to: 0, speak: true)
        if !playing { play() }
    }

    func go(to i: Int, speak: Bool) {
        withAnimation(.spring(response: 0.5, dampingFraction: 0.72)) {
            index = min(max(0, i), max(0, stepCount - 1))
        }
        finished = false
        if speak && playing { speakCurrent() } else if speak {
            synth.stopSpeaking(at: .immediate)
            talking = false
        }
    }

    private func speakCurrent() {
        generation += 1
        let gen = generation
        synth.stopSpeaking(at: .immediate)
        let text = Self.spoken(explainer.steps[index].say)
        talking = true
        if voiceOn {
            let u = AVSpeechUtterance(string: text)
            u.voice = AVSpeechSynthesisVoice(language: "en-US")
            u.rate = 0.5
            u.pitchMultiplier = 1.15
            synth.speak(u)
        } else {
            let seconds = max(2.6, Double(text.split(separator: " ").count) * 0.36)
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds * 0.85) { [weak self] in
                guard let self, self.generation == gen else { return }
                self.talking = false
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { [weak self] in
                guard let self, self.generation == gen else { return }
                self.autoAdvance()
            }
        }
    }

    private func autoAdvance() {
        guard playing else { return }
        if index < stepCount - 1 {
            withAnimation(.spring(response: 0.5, dampingFraction: 0.72)) { index += 1 }
            speakCurrent()
        } else {
            playing = false
            talking = false
            finished = true
        }
    }

    func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
        DispatchQueue.main.async {
            let gen = self.generation
            self.talking = false
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.7) { [weak self] in
                guard let self, self.generation == gen else { return }
                self.autoAdvance()
            }
        }
    }

    /// Narration text without markdown symbols, and code read in a friendlier way.
    static func spoken(_ s: String) -> String {
        var t = s.replacingOccurrences(of: "`", with: "")
            .replacingOccurrences(of: "**", with: "")
            .replacingOccurrences(of: "==", with: " equals equals ")
            .replacingOccurrences(of: "!=", with: " not equal ")
            .replacingOccurrences(of: ">=", with: " greater than or equal to ")
            .replacingOccurrences(of: "<=", with: " less than or equal to ")
            .replacingOccurrences(of: "_", with: " ")
        t = t.replacingOccurrences(of: "  ", with: " ")
        return t
    }
}

import Foundation
import JavaScriptCore

struct RunResult: Decodable {
    var output: String
    var printed: String
    var error: String?
    var errorType: String?
    var line: Int?
    var timedOut: Bool
    var inputsUsed: Int
    var needsMoreInput: Bool

    static func failure(_ message: String) -> RunResult {
        RunResult(output: "", printed: "", error: message, errorType: "EngineError",
                  line: nil, timedOut: false, inputsUsed: 0, needsMoreInput: false)
    }
}

struct TestResult: Decodable {
    var name: String
    var hidden: Bool
    var passed: Bool
    var expected: String?
    var got: String
    var error: String?
    var errorType: String?
    var line: Int?
    var inputs: [String]
}

struct EngineErrorInfo: Decodable {
    var error: String
    var errorType: String?
    var line: Int?
}

struct GradeResult: Decodable {
    var passed: Bool
    var results: [TestResult]
    var ruleFailures: [String]
    var firstError: EngineErrorInfo?

    static func failure(_ message: String) -> GradeResult {
        GradeResult(passed: false, results: [], ruleFailures: [],
                    firstError: EngineErrorInfo(error: message, errorType: "EngineError", line: nil))
    }
}

/// Runs Python code with Skulpt (a Python interpreter written in JavaScript) inside
/// Apple's built-in JavaScriptCore. Everything happens offline, on one background queue.
final class PythonEngine {
    static let shared = PythonEngine()

    private let queue = DispatchQueue(label: "codepath.python-engine", qos: .userInitiated)
    private var context: JSContext?
    private var lastException: String?

    private init() {}

    /// Load the interpreter early so the first Run feels instant.
    func warmUp() {
        queue.async { _ = self.ensureContext() }
    }

    func run(code: String, inputs: [String], timeLimitMs: Int = 5000) async -> RunResult {
        await withCheckedContinuation { continuation in
            queue.async {
                let inputsJSON = Self.jsonString(inputs) ?? "[]"
                guard let json = self.call("codepathRun", [code, inputsJSON, timeLimitMs]),
                      let data = json.data(using: .utf8),
                      let result = try? JSONDecoder().decode(RunResult.self, from: data) else {
                    continuation.resume(returning: .failure(self.lastException ?? "The Python engine couldn't start."))
                    return
                }
                continuation.resume(returning: result)
            }
        }
    }

    func grade(code: String, challenge: Challenge, timeLimitMs: Int = 5000) async -> GradeResult {
        await withCheckedContinuation { continuation in
            queue.async {
                guard let challengeData = try? JSONEncoder().encode(challenge),
                      let challengeJSON = String(data: challengeData, encoding: .utf8) else {
                    continuation.resume(returning: .failure("Couldn't prepare the tests."))
                    return
                }
                guard let json = self.call("codepathGrade", [code, challengeJSON, timeLimitMs]),
                      let data = json.data(using: .utf8),
                      let result = try? JSONDecoder().decode(GradeResult.self, from: data) else {
                    continuation.resume(returning: .failure(self.lastException ?? "The Python engine couldn't start."))
                    return
                }
                continuation.resume(returning: result)
            }
        }
    }

    // MARK: - Private (always called on `queue`)

    private func ensureContext() -> JSContext? {
        if let context { return context }
        guard let ctx = JSContext() else { return nil }
        ctx.exceptionHandler = { [weak self] _, exception in
            self?.lastException = exception?.toString()
        }
        for name in ["skulpt.min", "skulpt-stdlib", "runner"] {
            guard let url = Bundle.main.url(forResource: name, withExtension: "js"),
                  let source = try? String(contentsOf: url, encoding: .utf8) else {
                lastException = "Missing engine file: \(name).js"
                return nil
            }
            ctx.evaluateScript(source, withSourceURL: url)
        }
        context = ctx
        return ctx
    }

    private func call(_ function: String, _ args: [Any]) -> String? {
        guard let ctx = ensureContext() else { return nil }
        lastException = nil
        guard let fn = ctx.objectForKeyedSubscript(function), !fn.isUndefined else {
            lastException = "Engine function \(function) is missing."
            return nil
        }
        guard let value = fn.call(withArguments: args), value.isString else { return nil }
        return value.toString()
    }

    private static func jsonString(_ array: [String]) -> String? {
        guard let data = try? JSONSerialization.data(withJSONObject: array) else { return nil }
        return String(data: data, encoding: .utf8)
    }
}

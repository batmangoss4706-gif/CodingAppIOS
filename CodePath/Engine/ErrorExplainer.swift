import Foundation

struct FriendlyError {
    let title: String
    let explanation: String
    let tip: String?
    let line: Int?
    let raw: String
}

/// Turns Python error messages into beginner-friendly explanations.
enum ErrorExplainer {
    static func explain(type: String?, message: String?, line: Int?) -> FriendlyError {
        let raw = cleaned(message ?? "Unknown error")
        let t = type ?? ""
        let where_ = line.map { " on line \($0)" } ?? ""

        switch t {
        case "SyntaxError", "ParseError":
            return FriendlyError(
                title: "Python couldn't read your code\(where_)",
                explanation: "Something on that line (or the one just before it) doesn't follow Python's grammar.",
                tip: "Check for: a missing colon : at the end of if/for/while/def, unmatched quotes or brackets, or = where you meant ==.",
                line: line, raw: raw)
        case "IndentationError", "TabError":
            return FriendlyError(
                title: "Indentation problem\(where_)",
                explanation: "Python uses indentation to know which lines belong inside an if, loop or function.",
                tip: "Lines inside a block need exactly 4 more spaces than the line ending in a colon. Use the ⇥ key for consistent spacing.",
                line: line, raw: raw)
        case "NameError":
            let name = firstMatch(#"name '([^']+)'"#, in: raw)
            let subject = name.map { "`\($0)`" } ?? "a name"
            return FriendlyError(
                title: "Python doesn't know \(subject)\(where_)",
                explanation: "You used \(subject) before creating it, or there's a typo. Names are case-sensitive: `Name` and `name` are different.",
                tip: "If it's meant to be text, put it in quotes. If it's a variable, make sure it's assigned above this line.",
                line: line, raw: raw)
        case "TypeError":
            var tip = "Check what type each value is. type(x) will tell you."
            if raw.contains("str") && (raw.contains("int") || raw.contains("concatenate")) {
                tip = "You're probably mixing text and numbers. Use str(number) to join it with text, or int(text) to do math with it."
            } else if raw.contains("argument") {
                tip = "Count the values you're passing to the function. It expects a different number."
            } else if raw.contains("not callable") {
                tip = "You put () after something that isn't a function. Did you reuse a function's name as a variable?"
            }
            return FriendlyError(
                title: "Wrong kind of value\(where_)",
                explanation: "You tried an operation on a type of value that doesn't support it.",
                tip: tip, line: line, raw: raw)
        case "ValueError":
            return FriendlyError(
                title: "Right type, wrong value\(where_)",
                explanation: "The value has the right type but can't be used this way, like int(\"abc\").",
                tip: "If you're converting input, make sure the input is really a number, or wrap it in try/except ValueError.",
                line: line, raw: raw)
        case "ZeroDivisionError":
            return FriendlyError(
                title: "Division by zero\(where_)",
                explanation: "Dividing by zero has no answer, so Python stops.",
                tip: "Check that the number you divide by isn't 0 first (for example, an empty list's length).",
                line: line, raw: raw)
        case "IndexError":
            return FriendlyError(
                title: "Index out of range\(where_)",
                explanation: "You asked for a position that doesn't exist. Positions start at 0, so a list of 3 items has indexes 0, 1 and 2.",
                tip: "Use len() to check the size, or [-1] for the last item.",
                line: line, raw: raw)
        case "KeyError":
            return FriendlyError(
                title: "That key isn't in the dictionary\(where_)",
                explanation: "You looked up a key that doesn't exist yet.",
                tip: "Use d.get(key, default) to avoid the crash, or check with `if key in d:` first.",
                line: line, raw: raw)
        case "AttributeError":
            return FriendlyError(
                title: "That method or attribute doesn't exist\(where_)",
                explanation: "The value doesn't have what you asked for after the dot. Lists, strings and dicts each have different methods.",
                tip: "Check the spelling, and check the value's type with type(x).",
                line: line, raw: raw)
        case "TimeoutError":
            return FriendlyError(
                title: "Your program ran too long",
                explanation: "It was stopped after a few seconds. This is almost always an infinite loop.",
                tip: "In a while loop, make sure something changes each time so the condition eventually becomes False, or use break.",
                line: line, raw: raw)
        case "EOFError":
            return FriendlyError(
                title: "Not enough input",
                explanation: "Your program called input() more times than there are lines in the Input box.",
                tip: "Add one line to the Input box for each input() call, in order.",
                line: line, raw: raw)
        case "NotImplementedError", "ImportError", "ModuleNotFoundError":
            return FriendlyError(
                title: "That isn't available here\(where_)",
                explanation: "The app's built-in Python doesn't include every module or feature of desktop Python.",
                tip: "random, math, string, re, time and collections work. On a computer, real Python has everything.",
                line: line, raw: raw)
        case "RecursionError", "RangeError":
            return FriendlyError(
                title: "Too much recursion\(where_)",
                explanation: "A function kept calling itself without stopping.",
                tip: "Make sure your function has a case where it returns without calling itself.",
                line: line, raw: raw)
        case "EngineError":
            return FriendlyError(
                title: "The Python engine had a problem",
                explanation: "This is an app problem, not a problem with your code.",
                tip: "Try again. If it keeps happening, restart the app.",
                line: nil, raw: raw)
        default:
            return FriendlyError(
                title: "\(t.isEmpty ? "Error" : t)\(where_)",
                explanation: "Python hit a problem running your code.",
                tip: "Read the message below. The last part usually says what went wrong.",
                line: line, raw: raw)
        }
    }

    /// Remove Skulpt's trailing " on line N" since we show the line separately.
    static func cleaned(_ s: String) -> String {
        s.replacingOccurrences(of: #" on line \d+$"#, with: "", options: .regularExpression)
    }

    private static func firstMatch(_ pattern: String, in s: String) -> String? {
        guard let re = try? NSRegularExpression(pattern: pattern),
              let m = re.firstMatch(in: s, range: NSRange(s.startIndex..., in: s)),
              m.numberOfRanges > 1,
              let r = Range(m.range(at: 1), in: s) else { return nil }
        return String(s[r])
    }
}

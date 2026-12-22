import SwiftUI

/// Renders the lesson text format: paragraphs separated by blank lines,
/// inline **bold** / `code` / *italic*, and "- " bullets.
struct MarkdownText: View {
    let text: String

    private struct Block {
        let isCode: Bool
        let text: String
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            ForEach(Array(blocks.enumerated()), id: \.offset) { _, block in
                if block.isCode {
                    ScrollView(.horizontal, showsIndicators: false) {
                        Text(block.text)
                            .font(.system(.footnote, design: .monospaced))
                            .padding(10)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .crt()
                } else {
                    Text(Self.attributed(block.text))
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    /// Splits on ``` fences first (code blocks may contain blank lines), then into paragraphs.
    private var blocks: [Block] {
        var result: [Block] = []
        let pieces = text.components(separatedBy: "```")
        for (i, piece) in pieces.enumerated() {
            if i % 2 == 1 {
                var lines = piece.components(separatedBy: "\n")
                // Drop the rest of the opening fence line (e.g. a language name) and blank edges.
                if let first = lines.first, !first.contains(" ") || first.trimmingCharacters(in: .whitespaces).isEmpty {
                    lines.removeFirst()
                }
                while let last = lines.last, last.trimmingCharacters(in: .whitespaces).isEmpty { lines.removeLast() }
                let code = lines.joined(separator: "\n")
                if !code.isEmpty { result.append(Block(isCode: true, text: code)) }
            } else {
                for para in piece.components(separatedBy: "\n\n") {
                    let trimmed = para.trimmingCharacters(in: .whitespacesAndNewlines)
                    if !trimmed.isEmpty { result.append(Block(isCode: false, text: trimmed)) }
                }
            }
        }
        return result
    }

    static func attributed(_ s: String) -> AttributedString {
        let bulleted = s.components(separatedBy: "\n").map { line -> String in
            line.hasPrefix("- ") ? "•  " + String(line.dropFirst(2)) : line
        }.joined(separator: "\n")
        let options = AttributedString.MarkdownParsingOptions(interpretedSyntax: .inlineOnlyPreservingWhitespace)
        var result = (try? AttributedString(markdown: bulleted, options: options)) ?? AttributedString(bulleted)
        let codeRanges = result.runs
            .filter { $0.inlinePresentationIntent?.contains(.code) == true }
            .map { $0.range }
        for range in codeRanges { result[range].foregroundColor = Theme.mustard }
        return result
    }
}

struct Card<Content: View>: View {
    var tint: Color?
    @ViewBuilder var content: Content

    var body: some View {
        VStack(alignment: .leading, spacing: 10) { content }
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .panel(tint: tint)
    }
}

struct Chip: View {
    let text: String
    var color: Color = Theme.mustard
    var body: some View {
        Text(text)
            .font(.caption.weight(.semibold))
            .padding(.horizontal, 8).padding(.vertical, 4)
            .crt(radius: 7)
            .foregroundStyle(color)
    }
}

struct ConsoleView: View {
    let output: String
    var title: String = "Output"

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Label(title, systemImage: "terminal")
                .font(.caption.weight(.semibold))
                .foregroundStyle(Theme.dim)
            ScrollView(.horizontal, showsIndicators: false) {
                Text(output.isEmpty ? "(no output)" : output)
                    .font(.system(.footnote, design: .monospaced))
                    .foregroundStyle(output.isEmpty ? Theme.dim : Theme.mustard)
                    .textSelection(.enabled)
                    .padding(10)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .crt()
        }
    }
}

struct FriendlyErrorView: View {
    let error: FriendlyError
    @State private var showRaw = false

    var body: some View {
        Card(tint: Theme.coral) {
            Label(error.title, systemImage: "exclamationmark.triangle.fill")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(Theme.coral)
            Text(MarkdownText.attributed(error.explanation)).font(.subheadline)
            if let tip = error.tip {
                HStack(alignment: .top, spacing: 6) {
                    Image(systemName: "lightbulb.fill").foregroundStyle(Theme.mustard)
                    Text(MarkdownText.attributed(tip)).font(.subheadline)
                }
            }
            DisclosureGroup(isExpanded: $showRaw) {
                Text(error.raw)
                    .font(.system(.caption, design: .monospaced))
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            } label: {
                Text("Python's exact message").font(.caption).foregroundStyle(Theme.dim)
            }
        }
    }
}

/// A multi-line field for program input, one value per line.
struct InputsField: View {
    @Binding var text: String

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Label("Input (one line per input() call)", systemImage: "keyboard")
                .font(.caption.weight(.semibold))
                .foregroundStyle(Theme.dim)
            TextField("Type what the user would enter", text: $text, axis: .vertical)
                .font(.system(.body, design: .monospaced))
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .lineLimit(1...5)
                .padding(10)
                .crt()
        }
    }

    static func lines(_ text: String) -> [String] {
        if text.isEmpty { return [] }
        return text.components(separatedBy: "\n")
    }
}

extension String {
    var usesInput: Bool { contains("input(") }
}

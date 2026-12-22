import SwiftUI
import UIKit

/// A code editor built on UITextView: monospaced, syntax highlighted, no autocorrect or
/// smart quotes (they break code), auto-indent after colons, and a row of coding keys.
struct CodeEditor: UIViewRepresentable {
    @Binding var text: String
    var minHeight: CGFloat = 180
    var isEditable: Bool = true
    var fontSize: CGFloat = 15

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> UITextView {
        let tv = UITextView()
        tv.delegate = context.coordinator
        tv.font = UIFont.monospacedSystemFont(ofSize: fontSize, weight: .regular)
        tv.autocorrectionType = .no
        tv.autocapitalizationType = .none
        tv.spellCheckingType = .no
        tv.smartQuotesType = .no
        tv.smartDashesType = .no
        tv.smartInsertDeleteType = .no
        tv.keyboardType = .asciiCapable
        tv.backgroundColor = .clear
        tv.tintColor = UIColor(Theme.mustard)
        tv.keyboardAppearance = .dark
        tv.textContainerInset = UIEdgeInsets(top: 12, left: 8, bottom: 12, right: 8)
        tv.isScrollEnabled = false
        tv.isEditable = isEditable
        tv.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)
        if isEditable {
            tv.inputAccessoryView = context.coordinator.makeKeyBar(for: tv)
        }
        tv.text = text
        context.coordinator.highlight(tv)
        return tv
    }

    func updateUIView(_ tv: UITextView, context: Context) {
        context.coordinator.parent = self
        tv.isEditable = isEditable
        if tv.text != text {
            tv.text = text
            context.coordinator.highlight(tv)
            tv.invalidateIntrinsicContentSize()
        }
    }

    func sizeThatFits(_ proposal: ProposedViewSize, uiView: UITextView, context: Context) -> CGSize? {
        let width = proposal.width ?? UIScreen.main.bounds.width - 32
        let fitted = uiView.sizeThatFits(CGSize(width: width, height: .greatestFiniteMagnitude))
        return CGSize(width: width, height: max(minHeight, fitted.height))
    }

    final class Coordinator: NSObject, UITextViewDelegate {
        var parent: CodeEditor
        private weak var textView: UITextView?

        init(_ parent: CodeEditor) { self.parent = parent }

        func textViewDidChange(_ tv: UITextView) {
            parent.text = tv.text
            highlight(tv)
            tv.invalidateIntrinsicContentSize()
        }

        // Auto-indent: keep the current indentation, and add 4 spaces after a line ending in ":".
        func textView(_ tv: UITextView, shouldChangeTextIn range: NSRange, replacementText string: String) -> Bool {
            guard string == "\n" else { return true }
            let ns = tv.text as NSString
            let lineRange = ns.lineRange(for: NSRange(location: range.location, length: 0))
            let lineEnd = min(range.location, ns.length)
            let line = ns.substring(with: NSRange(location: lineRange.location, length: lineEnd - lineRange.location))
            var indent = String(line.prefix(while: { $0 == " " }))
            if line.trimmingCharacters(in: .whitespaces).hasSuffix(":") {
                indent += "    "
            }
            tv.insertText("\n" + indent)
            return false
        }

        // MARK: Key bar

        private let keys: [String] = ["⇥", ":", "(", ")", "\"", "'", "[", "]", "=", "{", "}", "#", "_", "+", "-", "*", "/", "<", ">", ".", ","]

        func makeKeyBar(for tv: UITextView) -> UIView {
            textView = tv
            let bar = UIInputView(frame: CGRect(x: 0, y: 0, width: UIScreen.main.bounds.width, height: 48),
                                  inputViewStyle: .keyboard)
            let scroll = UIScrollView()
            scroll.showsHorizontalScrollIndicator = false
            scroll.translatesAutoresizingMaskIntoConstraints = false
            let stack = UIStackView()
            stack.axis = .horizontal
            stack.spacing = 6
            stack.translatesAutoresizingMaskIntoConstraints = false

            for (i, key) in keys.enumerated() {
                stack.addArrangedSubview(makeKey(title: key, tag: i))
            }
            let done = UIButton(type: .system)
            done.setTitle("Done", for: .normal)
            done.setTitleColor(UIColor(Theme.mustard), for: .normal)
            done.titleLabel?.font = .boldSystemFont(ofSize: 16)
            done.contentEdgeInsets = UIEdgeInsets(top: 0, left: 12, bottom: 0, right: 12)
            done.addTarget(self, action: #selector(doneTapped), for: .touchUpInside)

            scroll.addSubview(stack)
            bar.addSubview(scroll)
            bar.addSubview(done)
            done.translatesAutoresizingMaskIntoConstraints = false

            NSLayoutConstraint.activate([
                done.trailingAnchor.constraint(equalTo: bar.trailingAnchor, constant: -4),
                done.centerYAnchor.constraint(equalTo: bar.centerYAnchor),
                done.heightAnchor.constraint(equalToConstant: 36),
                scroll.leadingAnchor.constraint(equalTo: bar.leadingAnchor, constant: 6),
                scroll.trailingAnchor.constraint(equalTo: done.leadingAnchor, constant: -4),
                scroll.topAnchor.constraint(equalTo: bar.topAnchor),
                scroll.bottomAnchor.constraint(equalTo: bar.bottomAnchor),
                stack.leadingAnchor.constraint(equalTo: scroll.contentLayoutGuide.leadingAnchor),
                stack.trailingAnchor.constraint(equalTo: scroll.contentLayoutGuide.trailingAnchor),
                stack.centerYAnchor.constraint(equalTo: scroll.centerYAnchor),
                stack.heightAnchor.constraint(equalToConstant: 36)
            ])
            return bar
        }

        private func makeKey(title: String, tag: Int) -> UIButton {
            let b = UIButton(type: .system)
            b.setTitle(title, for: .normal)
            b.titleLabel?.font = UIFont.monospacedSystemFont(ofSize: 18, weight: .medium)
            b.setTitleColor(UIColor(Theme.ink), for: .normal)
            b.backgroundColor = UIColor(Theme.bone)
            b.layer.cornerRadius = 6
            b.layer.shadowColor = UIColor(KeyTone.bone.side).cgColor
            b.layer.shadowOffset = CGSize(width: 0, height: 3)
            b.layer.shadowRadius = 0
            b.layer.shadowOpacity = 1
            b.tag = tag
            b.widthAnchor.constraint(greaterThanOrEqualToConstant: 34).isActive = true
            b.addTarget(self, action: #selector(keyTapped(_:)), for: .touchUpInside)
            return b
        }

        @objc private func keyTapped(_ sender: UIButton) {
            guard let tv = textView, sender.tag < keys.count else { return }
            let key = keys[sender.tag]
            tv.insertText(key == "⇥" ? "    " : key)
            UIDevice.current.playInputClick()
        }

        @objc private func doneTapped() {
            textView?.resignFirstResponder()
        }

        // MARK: Syntax highlighting

        private static let plain = UIColor(Theme.mint)

        private static let keywordRegex = try! NSRegularExpression(
            pattern: #"\b(def|return|if|elif|else|for|while|in|not|and|or|import|from|as|class|try|except|finally|break|continue|pass|True|False|None|lambda|with|is|global|raise|assert)\b"#)
        private static let builtinRegex = try! NSRegularExpression(
            pattern: #"\b(print|input|len|range|int|str|float|list|dict|set|tuple|sorted|sum|max|min|abs|round|type|enumerate|any|all|ord|chr|self)\b"#)
        private static let numberRegex = try! NSRegularExpression(pattern: #"\b\d+(\.\d+)?\b"#)
        private static let stringRegex = try! NSRegularExpression(
            pattern: #"[fr]?("([^"\\\n]|\\.)*"?|'([^'\\\n]|\\.)*'?)"#)
        private static let commentRegex = try! NSRegularExpression(pattern: #"#[^\n]*"#)

        func highlight(_ tv: UITextView) {
            let font = UIFont.monospacedSystemFont(ofSize: parent.fontSize, weight: .regular)
            let storage = tv.textStorage
            let full = NSRange(location: 0, length: storage.length)
            let text = storage.string
            let selected = tv.selectedRange

            storage.beginEditing()
            storage.setAttributes([.font: font, .foregroundColor: Self.plain], range: full)
            let rules: [(NSRegularExpression, UIColor)] = [
                (Self.numberRegex, UIColor(Theme.tangerine)),
                (Self.builtinRegex, UIColor(Color(hex: "#6FD9E6"))),
                (Self.keywordRegex, UIColor(Color(hex: "#FF8A80"))),
                (Self.stringRegex, UIColor(Color(hex: "#FFD27A"))),
                (Self.commentRegex, UIColor(Color(hex: "#86AEA9")))
            ]
            for (regex, color) in rules {
                regex.enumerateMatches(in: text, range: full) { match, _, _ in
                    if let r = match?.range { storage.addAttribute(.foregroundColor, value: color, range: r) }
                }
            }
            storage.endEditing()

            tv.selectedRange = selected
            tv.typingAttributes = [.font: font, .foregroundColor: Self.plain]
        }
    }
}

/// Read-only highlighted code, for examples and solutions.
struct CodeBlock: View {
    let code: String
    var body: some View {
        CodeEditor(text: .constant(code), minHeight: 40, isEditable: false, fontSize: 14)
            .crt()
    }
}

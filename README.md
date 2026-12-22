# CodePath

An iPhone app (SwiftUI, iOS 17+) for learning to code from zero. Each lesson shows how its skill applies to the career you pick (Cybersecurity, Software, Data & AI, IT & Cloud, or your own field).

**First course: Python** — 51 lessons across 12 units, with 13 stretch challenges:

| # | Unit | What you learn |
|---|---|---|
| 1–6 | Foundations | print, variables, math, input, if/elif, loops, lists, dicts, sets, functions, strings, slicing, errors, modules |
| 7 | Career Projects | password strength checker, Caesar cipher plus cracker, SSH brute-force log analyzer, intro to classes |
| 8 | Power Tools | comprehensions, sorting with key/lambda, nested JSON-shaped data, *args/keyword args, zip/enumerate |
| 9 | Think Like a Programmer | debugging (fix-the-bugs challenge), testing with assert, recursion, binary search & Big-O, frequency analysis |
| 10 | Objects in Depth | special methods, inheritance (a tiny detection-rule framework), custom exceptions, class design |
| 11 | Security Toolkit | binary/hex & TCP flags, XOR encryption plus a known-plaintext attack, Base64 by hand, hashing & file integrity, CIDR subnets & firewall rules, injection defenses, IOC extraction with regex, CSV log parsing |
| 12 | Capstone: Mini SIEM | parse two log formats into Events, detect brute force / password spray / web scans / compromise, produce a ranked report |

## Features
- **Real Python on the phone, offline.** The app uses Skulpt (a Python interpreter written in JavaScript) running in Apple's built-in JavaScriptCore. Supports `input()`, stops infinite loops after 5 seconds, and includes random, math, string, re, time and collections. `runner.js` patches Skulpt's float printing so decimals display exactly as in real Python (9.8, not 9.800000000000001). Skulpt quirk to remember when writing lessons: use `super(ClassName, self)`, not bare `super()`.
- **Lessons** are short text sections, runnable examples, and quick-check quizzes.
- **Explainer videos ("Stuck?").** Every lesson has an animated walkthrough. The code pieces are characters: variables are box buddies holding their value, lists are a row of numbered slots, dictionaries are key-to-value cards, and functions are little machines. Your buddy narrates each step (spoken aloud with iOS text-to-speech, which can be muted) while the current code line is highlighted and the output appears in a console. The card appears on every lesson page and challenge, and it's highlighted once you've failed a check or used a hint. Each video uses a parallel example, so it shows the approach without giving away the answer.
- **Your buddy.** A customizable character with 4 bodies, 10 colors, 5 eye styles, 4 mouths, 7 hats, 3 glasses, 4 pieces of gear and 5 scenes. You earn coins for every level-up (40 + 20 per level), every lesson (10), stretch challenge (15) and review (5), and spend them in the Buddy tab. Some items also need a certain level to unlock. Your buddy shows up on the Learn screen, celebrates on the success screen, and narrates the videos.
- **Challenges** are checked automatically. Hidden tests swap in different values so you can't just hard-code the answer.
- **Figure-it-out flow.** Hints unlock one at a time. The solution only unlocks after 3 tries or all hints, and asks "try once more?" first.
- **Plain-English errors.** NameError, TypeError, IndentationError and the rest each come with an explanation and a tip.
- **Career connection** on every lesson for your chosen path, with the other paths one tap away.
- **Growth tools:** stretch challenges, a weak-spots review queue, skill mastery, XP and levels, a daily streak, and a Playground.
- **Phone-friendly editor:** syntax highlighting, no smart quotes or autocorrect, auto-indent after `:`, and a key row for `⇥ : ( ) " ' [ ] = # …`.

## Building (no Mac needed)
1. Push this folder to a GitHub repo.
2. Go to the **Actions** tab → **Build CodePath IPA** → **Run workflow**.
   The workflow is **manual only**: pushing code never starts a build, so it won't use your Actions minutes without you.
3. Download the `CodePath-ipa` artifact, unzip it, and sideload `CodePath.ipa` (Sideloadly, AltStore, etc.).

The workflow uses XcodeGen to generate the Xcode project from `project.yml`, builds unsigned, and zips the `.app` into an `.ipa`.

## Project layout
```
project.yml                     XcodeGen project definition
.github/workflows/build.yml     manual-only IPA build
CodePath/
  App/        app entry, tabs, Router
  Models/     Course / Lesson / Challenge, Career, UserProgress (+ storage)
  Engine/     PythonEngine (JavaScriptCore bridge), ErrorExplainer
  Store/      AppStore: progress, XP, levels, streaks, mastery
  Theme/      the retro-futuristic look: colours, keys, screens, panels, meters, stripe track
  Views/      Learn, Lesson, Challenge, Practice/Playground, Progress, Profile, CodeEditor
  Buddy/      AvatarRenderer (Canvas drawing), Shop catalog & coin rules, BuddyView
  Explainer/  storyboard model, playback + narration, character views, Stuck card
  Resources/  python.json (the course), runner.js (run + grading), skulpt*.js
tools/content/  Python source that generates python.json (lessons_*.py, explainers_*.py)
tools/buddy/    Python/cairo prototype of the buddy drawing (same geometry as AvatarRenderer.swift)
tools/validate/ Node harness that checks every lesson
```

## Editing or adding lessons
The course lives in `tools/content/lessons_a.py` and `lessons_b.py`. After editing:
```
cd tools/content && python3 build_python.py ../../CodePath/Resources/python.json
cd ../validate && node validate.js && node validate_explainers.js
```
`validate.js` (needs Node) runs every example, checks that every solution passes and every starter fails, and uses the app's own engine files in a bare JavaScript sandbox like the one on the phone.

Each challenge test can use:
- `expectedOutput`: compares only what `print()` wrote. Prompts and typed input are ignored.
- `inputs`: lines fed to `input()`
- `vars`: replaces a variable's starting value, e.g. `{"port": "22"}`
- `assertCode`: Python run after the learner's code; a failed `assert` shows its message
- `hidden`: shows only pass/fail
- challenge-level `mustUse` / `mustNotUse`: regex checks on the code (comments and strings are ignored)

## Adding another language later
Everything is data-driven by `Course` JSON. A new language needs its own JSON file and a runner. JavaScript would be easiest, since JavaScriptCore runs it natively.

## Licenses
Skulpt is MIT licensed (see `SKULPT-LICENSE.txt`).

## Writing explainer videos
Each lesson's `explainer` is a storyboard in `tools/content/explainers_*.py`:
```python
ex("Title", '''code lines''', [
  st("What the buddy says", line=0, add=[var("x", "x", "5")], focus=["x"]),
  st("Next step", line=1, up=[U("x", "6")], out="6", mood="excited"),
])
```
Characters: `var` (box buddy), `val` (floating value), `lst` (list), `dct` (dict), `fn` (function machine).
Steps can `add`, update (`up`), `rm`, `focus` characters, print to the console (`out`), highlight a `line`, and set the buddy's `mood` (happy, thinking, surprised, excited).
`validate_explainers.js` runs each example and fails if the printed output doesn't match the `out` steps.

Michroma (titles) is under the SIL Open Font License (see `MICHROMA-OFL.txt`).

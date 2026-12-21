"""Explainer 'videos' for units 1-7. Each is a storyboard the app animates:
code pieces are characters (var = box buddy, list = train of slots, dict = key cards,
func = machine, value = floating blob). Validated by running `code` and comparing to `out`s."""
import textwrap

def ex(title, code, steps, inputs=None):
    lines = textwrap.dedent(code).strip("\n").split("\n")
    return {"title": title, "code": lines, "steps": steps, "_inputs": inputs or []}

def st(say, line=None, add=None, up=None, rm=None, focus=None, out=None, mood=None):
    d = {"say": say}
    if line is not None: d["line"] = line
    if add: d["add"] = add
    if up: d["update"] = up
    if rm: d["remove"] = rm
    if focus: d["focus"] = focus
    if out is not None: d["out"] = out
    if mood: d["mood"] = mood
    return d

def var(id, label, value, color=None):
    d = {"id": id, "kind": "var", "label": label, "value": value}
    if color: d["color"] = color
    return d

def val(id, value, label="", color=None):
    d = {"id": id, "kind": "value", "label": label, "value": value}
    if color: d["color"] = color
    return d

def lst(id, label, items, color=None):
    d = {"id": id, "kind": "list", "label": label, "items": items}
    if color: d["color"] = color
    return d

def dct(id, label, pairs, color=None):
    d = {"id": id, "kind": "dict", "label": label, "pairs": pairs}
    if color: d["color"] = color
    return d

def fn(id, label, value="", color=None):
    d = {"id": id, "kind": "func", "label": label, "value": value}
    if color: d["color"] = color
    return d

def U(id, value=None, items=None, pairs=None, mood=None, label=None):
    d = {"id": id}
    if value is not None: d["value"] = value
    if items is not None: d["items"] = items
    if pairs is not None: d["pairs"] = pairs
    if mood: d["mood"] = mood
    if label is not None: d["label"] = label
    return d

EXPLAINERS_A = {
# ── Unit 1 ──
"py-hello": ex("How print() works", '''
print("Hi there!")
print("Learning Python")
''', [
  st("Python reads your code from **top to bottom**, one line at a time. Let's watch!", mood="excited"),
  st("Line 1: the text in quotes is a **string**. Here it is, a little value with a job to do.", line=0, add=[val("s1", '"Hi there!"')], focus=["s1"]),
  st("`print()` takes the string and shows it on the screen. The quotes don't get printed, only what's inside.", line=0, out="Hi there!", focus=["s1"]),
  st("Line 2: a new string, and a new print. Each `print()` makes its **own line**.", line=1, rm=["s1"], add=[val("s2", '"Learning Python"', color="orange")], out="Learning Python", focus=["s2"]),
  st("So for your challenge: one `print()` per line you want, with the text **exactly** as written, commas and periods included!", mood="excited"),
]),
"py-variables": ex("Variables are labeled boxes", '''
city = "Austin"
year = 2026
print(city)
print(year)
''', [
  st("A variable is a **box with a name tag**. You make one with `=`.", mood="excited"),
  st("`city = \"Austin\"`: Python makes a box called city and puts the text \"Austin\" inside.", line=0, add=[var("city", "city", '"Austin"')], focus=["city"]),
  st("`year = 2026`: a number goes in **without quotes**. Quotes would make it text.", line=1, add=[var("year", "year", "2026", "orange")], focus=["year"]),
  st("`print(city)` has no quotes, so Python looks **inside the box** and prints what's there.", line=2, out="Austin", focus=["city"]),
  st("Same for year. If you wrote `print(\"year\")` with quotes, you'd get the word year instead!", line=3, out="2026", focus=["year"]),
  st("For the challenge: make two boxes with the right names, then print each one by name.", mood="excited"),
]),
"py-numbers": ex("Dividing in three ways", '''
minutes = 135
print(minutes / 60)
print(minutes // 60)
print(minutes % 60)
''', [
  st("Let's split **135 minutes** into hours three different ways.", mood="thinking"),
  st("First we store 135 in a box called minutes.", line=0, add=[var("m", "minutes", "135")], focus=["m"]),
  st("`/` is normal division. It always gives a decimal: 2.25 hours.", line=1, add=[val("r1", "2.25", "/ result", "orange")], out="2.25", focus=["r1"]),
  st("`//` divides and **drops the decimal part**: 2 whole hours.", line=2, rm=["r1"], add=[val("r2", "2", "// whole part", "green")], out="2", focus=["r2"]),
  st("`%` gives the **leftover**: 2 hours is 120 minutes, and 135 minus 120 leaves 15.", line=3, rm=["r2"], add=[val("r3", "15", "% remainder", "pink")], out="15", focus=["r3"]),
  st("Your challenge is the same idea with bytes and megabytes. Use the variable in each line, not a typed-in number!", mood="excited"),
]),
"py-input": ex("input() always gives text", '''
weeks = input("Weeks? ")
days = int(weeks) * 7
print(days)
''', [
  st("`input()` waits for the user to type. Let's pretend they type **2**.", line=0, mood="thinking"),
  st("Careful! input() hands back **text**: the string \"2\", not the number 2.", line=0, add=[var("w", "weeks", '"2"')], focus=["w"], mood="surprised"),
  st("Text times 7 would just repeat it: \"2222222\". So `int()` turns the text into a real number first.", line=1, add=[fn("int", "int()", '"2" → 2')], focus=["int"]),
  st("Now real math: 2 times 7 is 14, stored in days.", line=1, rm=["int"], add=[var("d", "days", "14", "green")], focus=["d"]),
  st("And we print it. Remember: convert first, then do the math.", line=2, out="14", focus=["d"], mood="excited"),
], inputs=["2"]),
"py-fstrings": ex("f-strings fill in the blanks", '''
user = "ana"
tries = 3
print(f"{user} has {tries} tries left")
''', [
  st("An f-string is like a form with blanks. The **f** in front tells Python to fill them in.", mood="excited"),
  st("Here are our two values.", line=0, add=[var("u", "user", '"ana"'), var("t", "tries", "3", "orange")]),
  st("Inside the f-string, `{user}` is a blank. Python grabs the value from the user box...", line=2, focus=["u"]),
  st("...and `{tries}` gets filled from the tries box.", line=2, focus=["t"]),
  st("The finished sentence prints with the values dropped in.", line=2, out="ana has 3 tries left", mood="excited"),
  st("Tip for the challenge: `{price:.2f}` means show this number with exactly **2 decimal places**.", mood="thinking"),
]),
# ── Unit 2 ──
"py-booleans": ex("Comparisons answer True or False", '''
age = 20
print(age >= 18)
print(age == 30)
print("a" in "cat")
''', [
  st("A comparison asks a **yes-or-no question**, and Python answers True or False.", mood="thinking"),
  st("Our box holds 20.", line=0, add=[var("age", "age", "20")]),
  st("Is age at least 18? Yes, so the answer is **True**.", line=1, add=[val("q1", "True", "age >= 18")], out="True", focus=["q1"], mood="excited"),
  st("`==` (two equals!) asks \"are these the same?\" 20 isn't 30, so **False**.", line=2, rm=["q1"], add=[val("q2", "False", "age == 30")], out="False", focus=["q2"]),
  st("`in` checks if something is inside. Is the letter a in \"cat\"? Yes!", line=3, rm=["q2"], add=[val("q3", "True", '"a" in "cat"')], out="True", focus=["q3"]),
  st("In the challenge, print the comparison itself, like `print(x > 5)`. Python works out the True or False for you.", mood="excited"),
]),
"py-if": ex("if / elif / else picks ONE path", '''
temp = 75
if temp >= 90:
    print("Hot")
elif temp >= 60:
    print("Nice")
else:
    print("Cold")
''', [
  st("Python checks conditions **from top to bottom** and runs only the **first** one that's True.", mood="thinking"),
  st("temp is 75.", line=0, add=[var("t", "temp", "75")]),
  st("Is 75 at least 90? No, so Python skips that block.", line=1, add=[val("c1", "False", "temp >= 90")], focus=["c1"]),
  st("Next, the elif: is 75 at least 60? Yes!", line=3, rm=["c1"], add=[val("c2", "True", "temp >= 60")], focus=["c2"], mood="excited"),
  st("So it runs the indented line under it and prints Nice.", line=4, out="Nice", focus=["c2"]),
  st("Once one block runs, Python **skips the rest**, even the else. Order matters: check the biggest number first!", line=5, mood="thinking"),
]),
"py-logic": ex("and, or, not", '''
has_key = True
has_badge = False
if has_key and not has_badge:
    print("Key only")
if has_key or has_badge:
    print("Can enter")
''', [
  st("Two true-or-false boxes. Green means True, red means False.", line=0, add=[var("k", "has_key", "True"), var("b", "has_badge", "False")]),
  st("`not` flips a value. not False becomes **True**.", line=2, add=[val("n", "True", "not has_badge")], focus=["n", "b"]),
  st("`and` needs **both** sides True. has_key is True and not has_badge is True, so this passes.", line=2, focus=["k", "n"], mood="excited"),
  st("So it prints Key only.", line=3, out="Key only"),
  st("`or` needs just **one** side True. has_key is True, which is enough!", line=4, rm=["n"], focus=["k"]),
  st("So it prints Can enter. In your challenge, use parentheses to group the or part, then combine it with and.", line=5, out="Can enter", mood="thinking"),
]),
# ── Unit 3 ──
"py-while": ex("while keeps going until it's False", '''
tries = 0
while tries < 3:
    tries += 1
    print("Try", tries)
print("Done")
''', [
  st("A while loop repeats **as long as** its condition is True. Something has to change, or it never stops!", mood="thinking"),
  st("Start the counter at 0.", line=0, add=[var("t", "tries", "0")]),
  st("Is 0 less than 3? Yes. Go inside: add 1, then print.", line=2, up=[U("t", "1")], out="Try 1", focus=["t"]),
  st("Back to the top. Is 1 less than 3? Yes: add 1 and print again.", line=3, up=[U("t", "2")], out="Try 2", focus=["t"]),
  st("2 is less than 3, so one more time: now tries is 3.", line=3, up=[U("t", "3")], out="Try 3", focus=["t"]),
  st("Is 3 less than 3? **No!** The loop stops, and Python moves on.", line=1, up=[U("t", mood="surprised")], focus=["t"], mood="surprised"),
  st("For the PIN challenge, loop while tries < 3 **and** they haven't gotten it right yet.", line=4, out="Done", up=[U("t", mood="happy")], mood="excited"),
]),
"py-for": ex("for walks through a range", '''
for n in range(3, 0, -1):
    print(n)
print("Go!")
''', [
  st("`range(3, 0, -1)` means: start at 3, stop **before** 0, and count by -1.", line=0, add=[lst("r", "range(3, 0, -1)", ["3", "2", "1"])], mood="thinking"),
  st("The loop hands each number to n, one at a time. First n is 3...", line=1, add=[var("n", "n", "3", "orange")], out="3", focus=["n"]),
  st("...then 2...", line=1, up=[U("n", "2")], out="2", focus=["n"]),
  st("...then 1. The stop value, 0, is never included!", line=1, up=[U("n", "1")], out="1", focus=["n"]),
  st("The loop is over, so the un-indented line runs once.", line=2, out="Go!", mood="excited"),
  st("For your countdown, start from the user's number instead of 3.", mood="thinking"),
]),
"py-loop-patterns": ex("Counting with a loop + break", '''
count = 0
for word in ["ok", "bad", "bad", "stop", "bad"]:
    if word == "stop":
        break
    if word == "bad":
        count += 1
print("Bad:", count)
''', [
  st("Two patterns here: a **counter** that starts at 0, and **break** to stop early.", line=0, add=[var("c", "count", "0")]),
  st("The loop goes word by word.", line=1, add=[lst("w", "words", ['"ok"', '"bad"', '"bad"', '"stop"', '"bad"']), var("x", "word", '"ok"', "orange")]),
  st("\"ok\" isn't bad, so the count stays 0.", line=4, focus=["x"]),
  st("\"bad\"! Add 1.", line=5, up=[U("x", '"bad"'), U("c", "1")], focus=["c"]),
  st("Another \"bad\": now count is 2.", line=5, up=[U("x", '"bad"'), U("c", "2")], focus=["c"]),
  st("\"stop\": **break** leaves the loop right away. The last \"bad\" is never checked!", line=3, up=[U("x", '"stop"', mood="surprised")], focus=["x"], mood="surprised"),
  st("After the loop, print the result. In your challenge, \"end\" works like \"stop\" here.", line=6, out="Bad: 2", mood="excited"),
]),
# ── Unit 4 ──
"py-lists": ex("Lists hold items in order", '''
tools = ["nmap", "wireshark"]
tools.append("burp")
print(tools)
print(len(tools))
print("nmap" in tools)
''', [
  st("A list is a **train of slots**. Each slot has a number called an index, and it starts at 0!", line=0, add=[lst("t", "tools", ['"nmap"', '"wireshark"'])], mood="excited"),
  st("`.append()` hooks a new car onto the **end** of the train.", line=1, up=[U("t", items=['"nmap"', '"wireshark"', '"burp"'])], focus=["t"]),
  st("Printing the list shows all of it, brackets included.", line=2, out="['nmap', 'wireshark', 'burp']"),
  st("`len()` counts the slots: 3.", line=3, add=[val("l", "3", "len(tools)", "orange")], out="3", focus=["l"]),
  st("`in` checks whether an item is in the list. True!", line=4, rm=["l"], add=[val("i", "True", '"nmap" in tools')], out="True", focus=["i"], mood="excited"),
]),
"py-list-loops": ex("Filtering a list", '''
scores = [40, 95, 72, 88]
passed = []
for s in scores:
    if s >= 70:
        passed.append(s)
print(passed)
''', [
  st("Filtering means: start with an **empty** list, then keep only the items you want.", line=1, add=[lst("sc", "scores", ["40", "95", "72", "88"]), lst("p", "passed", [], "green")]),
  st("s takes each score in turn. 40 isn't at least 70, so skip it.", line=3, add=[var("s", "s", "40", "orange")], focus=["s"]),
  st("95 passes! Append it.", line=4, up=[U("s", "95"), U("p", items=["95"])], focus=["p"]),
  st("72 passes too.", line=4, up=[U("s", "72"), U("p", items=["95", "72"])], focus=["p"]),
  st("88: yes!", line=4, up=[U("s", "88"), U("p", items=["95", "72", "88"])], focus=["p"]),
  st("For the challenge, swap the check for `name.endswith(\".exe\")` (or .ps1), then print the list and its len().", line=5, out="[95, 72, 88]", mood="excited"),
]),
"py-dicts": ex("Counting with a dictionary", '''
colors = ["red", "blue", "red"]
counts = {}
for c in colors:
    counts[c] = counts.get(c, 0) + 1
print(counts)
''', [
  st("A dictionary is a set of **labeled cards**: each key points to a value.", line=1, add=[lst("l", "colors", ['"red"', '"blue"', '"red"']), dct("d", "counts", [])]),
  st("First \"red\". `.get(c, 0)` means: give me red's count, or **0** if red isn't there yet.", line=3, add=[var("c", "c", '"red"', "pink")], focus=["c", "d"], mood="thinking"),
  st("0 + 1 = 1. Now there's a card: red → 1.", line=3, up=[U("d", pairs=[['"red"', "1"]])], focus=["d"]),
  st("\"blue\" is new too, so blue → 1.", line=3, up=[U("c", '"blue"'), U("d", pairs=[['"red"', "1"], ['"blue"', "1"]])], focus=["d"]),
  st("\"red\" again! get finds 1, adds 1, and red → 2.", line=3, up=[U("c", '"red"'), U("d", pairs=[['"red"', "2"], ['"blue"', "1"]])], focus=["d"], mood="excited"),
  st("That one line counts anything. Then loop over `.items()` to print each key and value.", line=4, out="{'red': 2, 'blue': 1}"),
]),
"py-tuples-sets": ex("Set difference finds what's new", '''
before = {"a", "b"}
after = {"a", "b", "x"}
new = after - before
print(sorted(new))
''', [
  st("Sets are bags of **unique** items. Order doesn't matter.", line=0, add=[lst("b", "before", ['"a"', '"b"']), lst("a", "after", ['"a"', '"b"', '"x"'], "orange")]),
  st("`after - before` asks: what's in after that **isn't** in before?", line=2, focus=["a", "b"], mood="thinking"),
  st("Only \"x\" is new. That's how you spot something that appeared, like a sneaky new process!", line=2, add=[lst("n", "new", ['"x"'], "red")], focus=["n"], mood="surprised"),
  st("`sorted()` turns the set into a neat, sorted list for printing.", line=3, out="['x']", mood="excited"),
]),
# ── Unit 5 ──
"py-functions": ex("def builds a reusable machine", '''
def shout(word):
    print(word.upper() + "!")

shout("hello")
shout("python")
''', [
  st("`def` builds a little machine and gives it a name. Building it doesn't run it yet!", line=0, add=[fn("f", "shout(word)")], mood="excited"),
  st("Calling `shout(\"hello\")` drops \"hello\" into the machine. Inside, it's called word.", line=3, add=[var("w", "word", '"hello"', "orange")], focus=["f", "w"]),
  st("The machine runs its indented code: shout it in capitals.", line=1, out="HELLO!", focus=["f"]),
  st("Call it again with something different. Same machine, new input!", line=4, up=[U("w", '"python"')], focus=["f", "w"]),
  st("For the challenge, put the message parameter inside the print, then call your function twice.", line=1, out="PYTHON!", mood="excited"),
]),
"py-return": ex("return hands back an answer", '''
def double(n):
    return n * 2

x = double(4)
print(x + 1)
''', [
  st("This machine doesn't print. It **returns**: it hands its answer back to whoever called it.", line=0, add=[fn("f", "double(n)")]),
  st("We call double with 4.", line=3, add=[var("n", "n", "4", "orange")], up=[U("f", value="4 → ?")], focus=["f"]),
  st("Inside, n times 2 is 8, and `return` sends 8 back out.", line=1, up=[U("f", value="4 → 8")], focus=["f"], mood="excited"),
  st("The 8 lands in x. Now the rest of the program can **use** it.", line=3, rm=["n"], add=[var("x", "x", "8", "green")], focus=["x"]),
  st("Like this: x + 1 is 9. A printed value couldn't be reused like that!", line=4, out="9"),
  st("For the challenge, return the True/False result of your startswith checks. Don't print it!", mood="thinking"),
]),
"py-functions-together": ex("Functions calling functions", '''
def total(nums):
    return sum(nums)

def summary(name, nums):
    return f"{name}: {total(nums)}"

print(summary("cpu", [3, 4]))
''', [
  st("Two small machines, each doing **one** job.", line=0, add=[fn("t", "total(nums)"), fn("s", "summary(name, nums)")]),
  st("We call summary with \"cpu\" and [3, 4].", line=6, up=[U("s", value='"cpu", [3, 4]')], focus=["s"]),
  st("summary needs a total, so it **calls the other machine**.", line=4, up=[U("t", value="[3, 4] → ?")], focus=["t"], mood="thinking"),
  st("total returns 7 back to summary.", line=1, up=[U("t", value="[3, 4] → 7")], focus=["t"]),
  st("summary builds the text \"cpu: 7\" and returns it, and print shows it.", line=4, up=[U("s", value='→ "cpu: 7"')], out="cpu: 7", focus=["s"], mood="excited"),
  st("In the challenge, handle the empty list in average first, so you never divide by zero!", mood="surprised"),
]),
# ── Unit 6 ──
"py-string-methods": ex("Cleaning text step by step", '''
raw = "  Ben@Mail.com "
clean = raw.strip()
clean = clean.lower()
clean = clean.replace("@mail.com", "")
print(clean)
''', [
  st("Messy text in! Let's clean it one step at a time.", line=0, add=[var("r", "raw", '"  Ben@Mail.com "')]),
  st("`.strip()` trims the spaces off both ends.", line=1, add=[var("c", "clean", '"Ben@Mail.com"', "green")], focus=["c"]),
  st("`.lower()` makes everything lowercase. Text never changes in place, so we store the new version back in clean.", line=2, up=[U("c", '"ben@mail.com"')], focus=["c"]),
  st("`.replace()` swaps a piece of text for something else, here nothing at all.", line=3, up=[U("c", '"ben"')], focus=["c"], mood="excited"),
  st("You can also chain these in one line: raw.strip().lower().replace(...)", line=4, out="ben", mood="thinking"),
]),
"py-slicing": ex("Slicing grabs a piece", '''
word = "password"
print(word[:4])
print(word[-4:])
print("#" * 4 + word[-4:])
''', [
  st("Each letter has a position, starting at 0. Negative positions count from the end.", line=0, add=[lst("w", "word", ['"p"', '"a"', '"s"', '"s"', '"w"', '"o"', '"r"', '"d"'])]),
  st("`[:4]` means from the start up to, but **not including**, position 4.", line=1, add=[val("a", '"pass"', "word[:4]", "orange")], out="pass", focus=["a"]),
  st("`[-4:]` means the last 4 characters.", line=2, rm=["a"], add=[val("b", '"word"', "word[-4:]", "green")], out="word", focus=["b"]),
  st("Multiplying a string repeats it: \"#\" * 4 is \"####\". Glue that on and you've masked the start!", line=3, up=[U("b", '"####word"', label="masked")], out="####word", focus=["b"], mood="excited"),
  st("For the card challenge, the number of stars is len(number) - 4.", mood="thinking"),
]),
"py-errors": ex("try / except catches problems", '''
for text in ["42", "oops"]:
    try:
        n = int(text)
        print("number", n)
    except ValueError:
        print("not a number:", text)
''', [
  st("`int(\"oops\")` would normally **crash** the program. try/except lets us catch that instead.", mood="thinking"),
  st("First text is \"42\".", line=0, add=[var("t", "text", '"42"')]),
  st("Inside try: int works fine, so n is 42 and it prints.", line=3, add=[var("n", "n", "42", "green")], out="number 42", focus=["n"]),
  st("Next text is \"oops\". int() can't convert it, and a **ValueError** pops up!", line=2, up=[U("t", '"oops"', mood="surprised")], rm=["n"], add=[val("e", "ValueError", "", "red")], focus=["e"], mood="surprised"),
  st("except ValueError catches it, so we print a friendly message instead of crashing.", line=5, out="not a number: oops", focus=["e"]),
  st("For parse_port: return None in the except, then check the range after it.", up=[U("t", mood="happy")], mood="excited"),
]),
"py-modules": ex("Regex finds patterns", r'''
import re
text = "call 555-1234 or 555-9876"
nums = re.findall(r"\d+-\d+", text)
print(nums)
''', [
  st("`import re` brings in Python's pattern-matching toolbox.", line=0, add=[fn("re", "re module")]),
  st("Here's some text with phone numbers hidden in it.", line=1, add=[var("t", "text", '"call 555-1234 or 555-9876"')]),
  st("The pattern `\\d+-\\d+` means: some digits, a dash, then more digits.", line=2, focus=["re"], mood="thinking"),
  st("`findall` hunts through the text and collects **every** match into a list.", line=2, add=[lst("n", "nums", ['"555-1234"', '"555-9876"'], "green")], focus=["n"], mood="excited"),
  st("For IPs it's the same idea: digits, a dot, digits... Remember `\\.` means a real dot.", line=3, out="['555-1234', '555-9876']"),
]),
# ── Unit 7 ──
"py-proj-password": ex("Scoring with rules", '''
pw = "Cat5"
score = 0
if len(pw) >= 4:
    score += 1
if any(ch.isdigit() for ch in pw):
    score += 1
if any(ch.isupper() for ch in pw):
    score += 1
print(score)
''', [
  st("Plan first: start a score at 0, and add 1 for each rule the password passes.", line=1, add=[var("p", "pw", '"Cat5"'), var("s", "score", "0", "orange")], mood="thinking"),
  st("Rule 1: is it at least 4 characters long? Yes! +1", line=3, up=[U("s", "1")], focus=["s"]),
  st("`any(...)` asks: is **at least one** character a digit? The 5 is! +1", line=5, up=[U("s", "2")], focus=["s"]),
  st("Is any letter uppercase? The C is! +1", line=7, up=[U("s", "3")], focus=["s"], mood="excited"),
  st("Final score: 3. In your challenge, check the common-password list **first** and return Weak right away.", line=8, out="3"),
]),
"py-proj-caesar": ex("Shifting a letter", '''
ch = "y"
pos = ord(ch) - ord("a")
new = (pos + 3) % 26
print(chr(new + ord("a")))
''', [
  st("Every character has a secret number. `ord(\"a\")` is 97 and `ord(\"y\")` is 121.", line=0, add=[var("c", "ch", '"y"')], mood="thinking"),
  st("Subtract ord(\"a\") to number the alphabet from 0 to 25. y is letter 24.", line=1, add=[var("p", "pos", "24", "orange")], focus=["p"]),
  st("Shift by 3: 24 + 3 is 27, but there's no letter 27! `% 26` **wraps around**: 27 % 26 is 1.", line=2, add=[var("n", "new", "1", "green")], focus=["n"], mood="surprised"),
  st("Add ord(\"a\") back and `chr()` turns the number into a letter: b!", line=3, out="b", focus=["n"], mood="excited"),
  st("Do this for every lowercase letter in a loop, and leave all other characters as they are.", mood="thinking"),
]),
"py-proj-logs": ex("Pulling the IP out of a line", '''
line = "Failed password for root from 9.9.9.9 port 22"
parts = line.split()
i = parts.index("from")
ip = parts[i + 1]
print(ip)
''', [
  st("Here's one log line. We want just the IP address.", line=0, add=[var("l", "line", '"Failed ... 9.9.9.9 ..."')]),
  st("`split()` chops it into words.", line=1, add=[lst("p", "parts", ['"Failed"', '"password"', '"for"', '"root"', '"from"', '"9.9.9.9"', '"port"', '"22"'])], focus=["p"]),
  st("`.index(\"from\")` finds where the word from sits: slot 4.", line=2, add=[var("i", "i", "4", "orange")], focus=["i"], mood="thinking"),
  st("The IP is always the word **after** from, so it's in slot i + 1.", line=3, add=[var("ip", "ip", '"9.9.9.9"', "green")], focus=["ip"], mood="excited"),
  st("Do that for every Failed line, count each IP in a dict, and keep the ones at or above the threshold.", line=4, out="9.9.9.9"),
]),
"py-classes": ex("A class is a blueprint", '''
class Door:
    def __init__(self, name):
        self.name = name
        self.open = False

    def unlock(self):
        self.open = True

d = Door("lab")
d.unlock()
print(d.name, d.open)
''', [
  st("A class is a **blueprint**. It describes what every Door has and can do.", line=0, add=[fn("c", "class Door")], mood="thinking"),
  st("`Door(\"lab\")` builds a real door from the blueprint. `__init__` runs right away to set it up.", line=8, add=[dct("d", "d (a Door)", [["name", '"lab"'], ["open", "False"]])], focus=["d"]),
  st("`self` means **this particular door**. self.name is the door's own name.", line=2, focus=["d"]),
  st("Calling `d.unlock()` runs the method on d, which changes its own open value.", line=9, up=[U("d", pairs=[["name", '"lab"'], ["open", "True"]])], focus=["d"], mood="excited"),
  st("Each object keeps its own data. For Host, store ip and an empty open_ports list in __init__.", line=10, out="lab True"),
]),
}

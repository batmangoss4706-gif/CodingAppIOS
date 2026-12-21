def text(t): return {"kind": "text", "text": t.strip()}
def code(c, caption=None): return {"kind": "code", "code": c, "caption": caption}
def quiz(q, options, answer, explanation):
    return {"kind": "quiz", "question": q, "options": options, "answer": answer, "explanation": explanation}

UNITS_A = [
# ─────────────────────────────── UNIT 1 ───────────────────────────────
{
 "id": "u1", "title": "First Steps", "icon": "figure.walk",
 "summary": "Make Python talk, store information, and do math.",
 "lessons": [
  {
   "id": "py-hello", "title": "Hello, Python", "minutes": 5, "xp": 20,
   "skills": ["Output", "Strings"],
   "summary": "Use print() to make your program say things.",
   "sections": [
    text("""
A **program** is a list of instructions the computer follows from top to bottom.

`print()` is your first instruction. Whatever you put inside the parentheses gets shown on the screen. Text goes inside quotes, and text in quotes is called a **string**.
"""),
    code("""
print("Hello, world!")
print('Single quotes work too')
print("Python can do math:", 2 + 3)
""", "Tap Run. Each print() makes a new line."),
    text("""
Lines that start with `#` are **comments**. Python skips them. They're notes for humans, so use them to explain your thinking.
"""),
    code("""
# This line is ignored by Python
print("Comments are for people")  # you can put them at the end of a line too
"""),
    quiz("What does print(\"5 + 5\") show?", ["10", "5 + 5", "An error"], 1,
         "The quotes make it a string, so Python prints the text exactly as written. Without quotes, print(5 + 5) would show 10."),
   ],
   "career": {
    "cyber": "Security tools constantly print findings: open ports, suspicious log lines, alerts. Almost every script you'll write as an analyst or pentester ends with output a human reads, so clear print() messages matter.",
    "software": "Printing is the oldest debugging trick there is. Developers still drop print() lines in to see what their code is doing.",
    "data": "Data work starts by printing things out to look at them: a row, a count, a total.",
    "it": "Admin scripts print status messages like \"Backup finished\" so you know what happened when they ran overnight.",
    "general": "Any job that uses code needs to show results to people. print() is the simplest way to do it."
   },
   "challenge": {
    "prompt": "Write a program that prints exactly these two lines:\n\n`Hello, CodePath!`\n`I am learning Python.`",
    "starterCode": "# Print the two lines below this comment\n",
    "tests": [
      {"name": "Prints both lines", "expectedOutput": "Hello, CodePath!\nI am learning Python.\n"}
    ],
    "mustUse": [{"pattern": r"print\s*\(", "message": "Use print() to show the text."}],
    "hints": [
      "You need two print() calls, one for each line.",
      "Text has to be inside quotes: print(\"like this\")",
      "Check punctuation carefully: there's a comma after Hello and a period at the end of the second line."
    ],
    "solution": """
print("Hello, CodePath!")
print("I am learning Python.")
"""
   }
  },
  {
   "id": "py-variables", "title": "Variables", "minutes": 7, "xp": 20,
   "skills": ["Variables"],
   "summary": "Give names to values so you can reuse them.",
   "sections": [
    text("""
A **variable** is a name that points to a value. You create one with `=`.

Think of it as a labeled box: `username = "ana"` puts the text "ana" in a box labeled `username`.
"""),
    code("""
username = "ana"
attempts = 3
print(username)
print(attempts)
"""),
    text("""
You can change what a variable holds at any time. Python always uses the **latest** value.

Names can have letters, numbers and underscores, but can't start with a number. Python style is `snake_case`: lowercase words joined by underscores.
"""),
    code("""
level = 1
print("Level:", level)
level = 2
print("Level:", level)
level = level + 1   # take the current value, add 1, store it back
print("Level:", level)
"""),
    quiz("After these lines, what is x?\n\nx = 4\nx = x + 6", ["4", "6", "10"], 2,
         "Python reads the right side first: x + 6 is 4 + 6 = 10, and then stores 10 back in x."),
   ],
   "career": {
    "cyber": "Security scripts store things like a target IP address, a port number, or a username in variables, e.g. target = \"10.0.0.5\". Changing one variable lets you point the whole script at a different machine.",
    "software": "Every app stores its state in variables: the logged-in user, the items in a cart, the current screen.",
    "data": "Variables hold your data while you work on it, like a dataset, a column name or a running total.",
    "it": "Scripts keep settings such as server names, folder paths and email addresses in variables at the top so they're easy to change.",
    "general": "Variables let a program remember things. That idea shows up in every language you'll ever learn."
   },
   "challenge": {
    "prompt": "Create a variable `tool` set to `\"nmap\"` and a variable `version` set to `7`.\n\nThen print them so the output is:\n\n`nmap`\n`7`",
    "starterCode": "# Create your variables here\n\n\n# Print them here\n",
    "tests": [
      {"name": "Prints the values", "expectedOutput": "nmap\n7\n"},
      {"name": "Variables exist", "assertCode": "assert tool == 'nmap', 'tool should be \"nmap\"'\nassert version == 7, 'version should be the number 7 (no quotes)'"}
    ],
    "mustNotUse": [{"pattern": r"print\s*\(\s*\"\"\s*\)", "message": "Print the variables, not text in quotes."}],
    "hints": [
      "A variable is created like this: name = value",
      "Text values need quotes (\"nmap\"), numbers don't (7).",
      "print(tool) prints the value stored in tool."
    ],
    "solution": """
tool = "nmap"
version = 7
print(tool)
print(version)
"""
   }
  },
  {
   "id": "py-numbers", "title": "Numbers & Math", "minutes": 8, "xp": 25,
   "skills": ["Numbers", "Operators"],
   "summary": "Add, divide, find remainders, and more.",
   "sections": [
    text("""
Python has two main number types: **integers** (`int`, whole numbers like `42`) and **floats** (`float`, decimals like `3.5`).

The math operators:
- `+` add, `-` subtract, `*` multiply
- `/` divide (always gives a float)
- `//` divide and round down to a whole number
- `%` remainder ("modulo")
- `**` power
"""),
    code("""
print(7 + 3)
print(7 / 2)    # 3.5
print(7 // 2)   # 3
print(7 % 2)    # 1, the remainder
print(2 ** 8)   # 256
"""),
    text("""
`%` is more useful than it looks. `n % 2 == 0` tells you if `n` is even, and it's how clocks, rotations and ciphers "wrap around".
"""),
    code("""
total_seconds = 125
minutes = total_seconds // 60
seconds = total_seconds % 60
print(minutes, "min", seconds, "sec")
"""),
    quiz("What does 17 % 5 give?", ["3", "2", "3.4"], 1,
         "17 divided by 5 is 3 with 2 left over. % gives you the left-over part: 2."),
   ],
   "career": {
    "cyber": "Security math is everywhere: 2 ** 8 = 256 values in a byte, subnet sizes are powers of 2, and % powers classic ciphers and hashing. Estimating how long a brute-force attack takes is just multiplication and division.",
    "software": "Apps do this math constantly, for pagination (// and %), timers, prices and layout.",
    "data": "Averages, percentages and growth rates are the bread and butter of data work.",
    "it": "Converting bytes to GB, working out disk usage percentages, and uptime math all use these operators.",
    "general": "Most programs crunch numbers somewhere, and these seven operators cover almost all of it."
   },
   "challenge": {
    "prompt": "A file is `5000000` bytes. A megabyte is `1000000` bytes.\n\nStore the size in a variable `size_bytes`, then print:\n1. the size in megabytes using `/`\n2. how many **whole** megabytes using `//`\n3. the leftover bytes using `%`\n\nExpected output:\n`5.0`\n`5`\n`0`",
    "starterCode": "size_bytes = 5000000\n\n# print the three results\n",
    "tests": [
      {"name": "5,000,000 bytes", "expectedOutput": "5.0\n5\n0\n"},
      {"name": "Different file size (hidden)", "hidden": True, "vars": {"size_bytes": "2500001"},
       "expectedOutput": "2.500001\n2\n500001\n"}
    ],
    "mustUse": [{"pattern": r"//", "message": "Use // for the whole megabytes."},
                {"pattern": r"%", "message": "Use % for the leftover bytes."}],
    "hints": [
      "You need three print() lines, each doing math on size_bytes.",
      "Divide by 1000000 each time, using /, then //, then %.",
      "print(size_bytes / 1000000) is the first line."
    ],
    "solution": """
size_bytes = 5000000
print(size_bytes / 1000000)
print(size_bytes // 1000000)
print(size_bytes % 1000000)
"""
   },
   "stretch": {
    "prompt": "**Stretch:** Given `seconds = 98765`, print how many hours, minutes and seconds that is, in the format:\n\n`27h 26m 5s`\n\n(Hint: there are 3600 seconds in an hour.)",
    "starterCode": "seconds = 98765\n",
    "tests": [
      {"name": "98765 seconds", "expectedOutput": "27h 26m 5s\n"},
      {"name": "3661 seconds (hidden)", "hidden": True, "vars": {"seconds": "3661"}, "expectedOutput": "1h 1m 1s\n"}
    ],
    "hints": [
      "hours = seconds // 3600",
      "What's left after the hours? seconds % 3600. Then split that into minutes the same way.",
      "print(hours, \"h \", ...) adds spaces you don't want. Try an f-string preview: print(str(h) + \"h \" + ...)"
    ],
    "solution": """
seconds = 98765
h = seconds // 3600
m = (seconds % 3600) // 60
s = seconds % 60
print(str(h) + "h " + str(m) + "m " + str(s) + "s")
"""
   }
  },
  {
   "id": "py-input", "title": "Input & Types", "minutes": 8, "xp": 25,
   "skills": ["Input", "Type conversion"],
   "summary": "Ask the user for information and convert it.",
   "sections": [
    text("""
`input()` pauses the program and waits for the user to type something. It **always** gives you back a string, even if they typed a number.
"""),
    code("""
name = input("What's your name? ")
print("Nice to meet you,", name)
""", "In the app, you type inputs in the Input box before tapping Run."),
    text("""
Because input is text, `"5" + "5"` would give `"55"`. To do math, convert it:

- `int("5")` makes the whole number 5
- `float("2.5")` makes the decimal 2.5
- `str(5)` turns a number back into text

`type(x)` tells you what type something is.
"""),
    code("""
age_text = "20"
age = int(age_text)
print(age + 1)
print(type(age_text), type(age))
print("I am " + str(age) + " years old")
"""),
    quiz("The user types 4 at x = input(). What does print(x * 2) show?", ["8", "44", "An error"], 1,
         "x is the string \"4\". Multiplying a string by 2 repeats it, giving \"44\". Use int(x) * 2 to get 8."),
   ],
   "career": {
    "cyber": "Anything a user types is untrusted. Converting and checking input (is it really a number? is it in range?) is the first defense against injection attacks, which are among the most common vulnerabilities in the world.",
    "software": "Forms, command-line tools and chat boxes all take user input, and converting it safely is a daily job.",
    "data": "Data often arrives as text, even the numbers, so converting types is one of the first cleaning steps.",
    "it": "Interactive admin scripts ask things like \"Which server?\" or \"How many days of logs?\" using input().",
    "general": "Programs get useful when people can give them information. Just remember that input is always text."
   },
   "challenge": {
    "prompt": "Ask the user for a number of **days** using `input()`. Print how many **hours** that is.\n\nIf the user enters `3`, the program prints:\n`72`\n\n(The prompt text inside input() can say anything; only print() output is checked.)",
    "starterCode": "days = input(\"How many days? \")\n\n",
    "tests": [
      {"name": "3 days", "inputs": ["3"], "expectedOutput": "72\n"},
      {"name": "10 days", "inputs": ["10"], "expectedOutput": "240\n"},
      {"name": "Hidden value", "hidden": True, "inputs": ["7"], "expectedOutput": "168\n"}
    ],
    "mustUse": [{"pattern": r"input\s*\(", "message": "Use input() to ask for the number of days."}],
    "hints": [
      "input() gives you text. What do you need to do before multiplying?",
      "Wrap it with int(), e.g. int(days)",
      "There are 24 hours in a day: print(int(days) * 24)"
    ],
    "solution": """
days = input("How many days? ")
print(int(days) * 24)
"""
   }
  },
  {
   "id": "py-fstrings", "title": "Formatting with f-strings", "minutes": 6, "xp": 20,
   "skills": ["Strings", "Formatting"],
   "summary": "Build clean messages by dropping variables into text.",
   "sections": [
    text("""
Gluing text together with `+` and `str()` gets messy. An **f-string** is a string with an `f` in front, where anything inside `{curly braces}` gets filled in.
"""),
    code("""
user = "ana"
failed = 4
print(f"User {user} has {failed} failed logins")
print(f"Next attempt will be number {failed + 1}")
"""),
    text("""
You can also format numbers. `{value:.2f}` shows exactly 2 decimal places.
"""),
    code("""
percent = 87.456
print(f"Scan complete: {percent:.1f}%")
print(f"Price: ${19.5:.2f}")
"""),
    quiz("What prints?\n\nn = 3\nprint(f\"{n} x {n} = {n*n}\")", ["{n} x {n} = {n*n}", "3 x 3 = 9", "n x n = 9"], 1,
         "Everything inside {} is run as Python code and the result is inserted into the text."),
   ],
   "career": {
    "cyber": "Security reports and alerts need readable, consistent messages: f\"[ALERT] {ip} failed login {count} times\". Analysts read hundreds of these a day, so clean formatting really matters.",
    "software": "f-strings are how modern Python code builds messages, log lines and user-facing text.",
    "data": "Showing results like f\"Accuracy: {acc:.2%}\" makes your findings readable to non-technical people.",
    "it": "Status lines like f\"{server}: disk {used:.1f}% full\" are perfect for monitoring scripts.",
    "general": "Turning raw values into clear sentences is a skill you'll use everywhere."
   },
   "challenge": {
    "prompt": "You're given `host`, `port` and `ms` (a response time). Use **one** f-string to print:\n\n`10.0.0.5:443 responded in 12.35 ms`\n\nShow the time with exactly 2 decimal places.",
    "starterCode": "host = \"10.0.0.5\"\nport = 443\nms = 12.3456\n\n",
    "tests": [
      {"name": "Formatted line", "expectedOutput": "10.0.0.5:443 responded in 12.35 ms\n"},
      {"name": "Other values (hidden)", "hidden": True,
       "vars": {"host": "\"192.168.1.1\"", "port": "22", "ms": "3.14159"},
       "expectedOutput": "192.168.1.1:22 responded in 3.14 ms\n"}
    ],
    "mustUse": [{"pattern": r"\bf\"|\bf'", "message": "Use an f-string (a string starting with f\")."}],
    "hints": [
      "Start with print(f\"...\") and put each variable in {}.",
      "host and port go together with a colon between: {host}:{port}",
      "For 2 decimal places use {ms:.2f}"
    ],
    "solution": """
host = "10.0.0.5"
port = 443
ms = 12.3456
print(f"{host}:{port} responded in {ms:.2f} ms")
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 2 ───────────────────────────────
{
 "id": "u2", "title": "Making Decisions", "icon": "arrow.triangle.branch",
 "summary": "Teach your programs to choose what to do.",
 "lessons": [
  {
   "id": "py-booleans", "title": "True, False & Comparisons", "minutes": 6, "xp": 20,
   "skills": ["Booleans", "Comparisons"],
   "summary": "Ask yes-or-no questions in code.",
   "sections": [
    text("""
A **boolean** is either `True` or `False`. You get one whenever you compare things:

- `==` equal to (two equals signs! one `=` means "store")
- `!=` not equal
- `<` `>` `<=` `>=`
"""),
    code("""
print(5 > 3)
print(5 == 3)
print("admin" == "admin")
print("Admin" == "admin")   # capital letters matter!
port = 22
print(port != 80)
"""),
    text("""
`in` checks if something is inside something else, which is very handy with text.
"""),
    code("""
print("@" in "ana@example.com")
print("password" in "my password is 1234")
"""),
    quiz("What is \"Root\" == \"root\"?", ["True", "False"], 1,
         "Comparisons are case-sensitive. \"R\" and \"r\" are different characters. Use .lower() on both sides to ignore case (you'll learn that soon)."),
   ],
   "career": {
    "cyber": "Detection rules are comparisons at heart: is the port == 22? Is failed_logins > 5? Is \"powershell -enc\" in the command line? Writing SIEM rules and detections is mostly writing good true/false questions.",
    "software": "Every feature flag, permission check and validation in an app is a True/False question.",
    "data": "Filtering data means comparing, like keeping every row where sales > 1000.",
    "it": "Monitoring checks ask questions like \"is disk usage >= 90?\" and alert when the answer is True.",
    "general": "Comparisons are how programs ask questions. Everything else in decision-making builds on them."
   },
   "challenge": {
    "prompt": "Given `failed_logins = 7`, print three booleans, one per line:\n1. Is it greater than 5?\n2. Is it equal to 10?\n3. Is `\"root\"` in the string `username`?\n\nExpected output:\n`True`\n`False`\n`True`",
    "starterCode": "failed_logins = 7\nusername = \"root_backup\"\n\n",
    "tests": [
      {"name": "Three comparisons", "expectedOutput": "True\nFalse\nTrue\n"},
      {"name": "Other values (hidden)", "hidden": True, "vars": {"failed_logins": "10", "username": "\"admin\""}, "expectedOutput": "True\nTrue\nFalse\n"}
    ],
    "mustUse": [{"pattern": r">", "message": "Use > for the first comparison."},
                {"pattern": r"==", "message": "Use == to check equality."},
                {"pattern": r"\bin\b", "message": "Use the in keyword for the third check."}],
    "mustNotUse": [{"pattern": r"print\s*\(\s*(True|False)\s*\)", "message": "Print the comparison itself, not True/False typed by hand."}],
    "hints": [
      "You can print a comparison directly: print(failed_logins > 5)",
      "Equality uses two equals signs: ==",
      "print(\"root\" in username)"
    ],
    "solution": """
failed_logins = 7
username = "root_backup"
print(failed_logins > 5)
print(failed_logins == 10)
print("root" in username)
"""
   }
  },
  {
   "id": "py-if", "title": "if, elif & else", "minutes": 9, "xp": 25,
   "skills": ["Conditionals"],
   "summary": "Run different code depending on a condition.",
   "sections": [
    text("""
`if` runs a block of code only when its condition is `True`. The block is everything **indented** (4 spaces) under the line ending with a colon `:`.
"""),
    code("""
temperature = 31
if temperature > 30:
    print("It's hot")
    print("Drink water")
print("This always runs")
"""),
    text("""
`elif` ("else if") checks another condition if the earlier ones were False. `else` catches everything left over. Python checks from top to bottom and runs **only the first** matching block.
"""),
    code("""
score = 72
if score >= 90:
    print("A")
elif score >= 70:
    print("C or B")
elif score >= 50:
    print("D")
else:
    print("F")
"""),
    quiz("Why does Python need the indentation under an if?", ["It's just for style", "It shows which lines belong to the if", "It makes the code run faster"], 1,
         "Indentation is part of Python's grammar. Indented lines are inside the if block; un-indented lines are outside it. Forgetting it causes an IndentationError."),
   ],
   "career": {
    "cyber": "Triage logic is if/elif/else: if the severity is critical, page someone; elif it's high, open a ticket; else, just log it. Firewalls, WAFs and alert pipelines all run decision trees like this.",
    "software": "Apps branch constantly. Is the user logged in? Is the cart empty? Did the request fail?",
    "data": "Categorizing data (high/medium/low value customers, for example) is a chain of if/elif.",
    "it": "Scripts decide things like \"if the service is down, restart it, else do nothing\".",
    "general": "if/else is how programs make decisions. It's the same idea in every language."
   },
   "challenge": {
    "prompt": "Ask for a CVSS score (a vulnerability severity from 0 to 10, may have decimals) with `input()` and print its rating:\n\n- 9.0 or higher: `Critical`\n- 7.0 to 8.9: `High`\n- 4.0 to 6.9: `Medium`\n- below 4.0: `Low`",
    "starterCode": "score = float(input(\"CVSS score: \"))\n\n",
    "tests": [
      {"name": "9.8 is Critical", "inputs": ["9.8"], "expectedOutput": "Critical\n"},
      {"name": "7.5 is High", "inputs": ["7.5"], "expectedOutput": "High\n"},
      {"name": "5.0 is Medium", "inputs": ["5.0"], "expectedOutput": "Medium\n"},
      {"name": "2.1 is Low", "inputs": ["2.1"], "expectedOutput": "Low\n"},
      {"name": "Edge: exactly 7.0", "hidden": True, "inputs": ["7.0"], "expectedOutput": "High\n"},
      {"name": "Edge: exactly 4.0", "hidden": True, "inputs": ["4.0"], "expectedOutput": "Medium\n"}
    ],
    "mustUse": [{"pattern": r"\belif\b", "message": "Use elif for the middle ratings."}],
    "hints": [
      "Check from the highest rating down: if score >= 9.0 first.",
      "Then elif score >= 7.0, then elif score >= 4.0, then else.",
      "Make sure each print is indented 4 spaces under its condition."
    ],
    "solution": """
score = float(input("CVSS score: "))
if score >= 9.0:
    print("Critical")
elif score >= 7.0:
    print("High")
elif score >= 4.0:
    print("Medium")
else:
    print("Low")
"""
   }
  },
  {
   "id": "py-logic", "title": "and, or & not", "minutes": 7, "xp": 25,
   "skills": ["Conditionals", "Booleans"],
   "summary": "Combine conditions.",
   "sections": [
    text("""
- `and`: True only if **both** sides are True
- `or`: True if **at least one** side is True
- `not`: flips True and False
"""),
    code("""
has_password = True
has_2fa_code = False
print(has_password and has_2fa_code)   # False
print(has_password or has_2fa_code)    # True
print(not has_2fa_code)                # True
"""),
    code("""
hour = 3
country = "US"
if (hour < 6 or hour > 22) and country != "US":
    print("Suspicious login")
else:
    print("Looks normal")
""", "Parentheses make the order clear: decide the hour part first."),
    quiz("is_admin = False, is_owner = True. What is is_admin or is_owner?", ["True", "False"], 0,
         "or only needs one side to be True, and is_owner is True."),
   ],
   "career": {
    "cyber": "Real detections combine signals: a login from a new country AND at 3 AM AND followed by a password change. Combining weak signals with and/or is how analysts cut false positives without missing real attacks.",
    "software": "Permission checks combine conditions: the user is the owner or an admin, and the account is not suspended.",
    "data": "Filters like \"age >= 18 and country == 'CA'\" select exactly the rows you need.",
    "it": "Alert only if CPU is high and it's been high for 5 minutes, so you're not woken up for a blip.",
    "general": "Real-world rules are rarely one condition. and/or/not let code express them."
   },
   "challenge": {
    "prompt": "A login is **allowed** only if the password is correct **and** (the user has 2FA **or** they're on the office network). Also, a locked account is **never** allowed.\n\nAll four variables are booleans. Print `Allowed` or `Denied`.",
    "starterCode": "password_ok = True\nhas_2fa = False\non_office_network = True\nlocked = False\n\n",
    "tests": [
      {"name": "Starting values", "expectedOutput": "Allowed\n"},
      {"name": "Locked account", "vars": {"locked": "True"}, "expectedOutput": "Denied\n"},
      {"name": "Wrong password", "vars": {"password_ok": "False"}, "expectedOutput": "Denied\n"},
      {"name": "No 2FA, off network (hidden)", "hidden": True, "vars": {"on_office_network": "False"}, "expectedOutput": "Denied\n"},
      {"name": "2FA, off network (hidden)", "hidden": True, "vars": {"has_2fa": "True", "on_office_network": "False"}, "expectedOutput": "Allowed\n"}
    ],
    "hints": [
      "Build it in pieces. The 2FA-or-network part is (has_2fa or on_office_network).",
      "Combine with and: password_ok and (...) and not locked",
      "if password_ok and (has_2fa or on_office_network) and not locked:\n    print(\"Allowed\")\nelse:\n    print(\"Denied\")"
    ],
    "solution": """
password_ok = True
has_2fa = False
on_office_network = True
locked = False
if password_ok and (has_2fa or on_office_network) and not locked:
    print("Allowed")
else:
    print("Denied")
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 3 ───────────────────────────────
{
 "id": "u3", "title": "Loops", "icon": "repeat",
 "summary": "Repeat work without repeating code.",
 "lessons": [
  {
   "id": "py-while", "title": "while Loops", "minutes": 8, "xp": 25,
   "skills": ["Loops"],
   "summary": "Keep going while something is true.",
   "sections": [
    text("""
A `while` loop repeats its block **as long as** its condition stays True. Something inside the loop has to change, or it never stops (an **infinite loop**). The app stops runaway programs after a few seconds.
"""),
    code("""
count = 1
while count <= 3:
    print("Attempt", count)
    count = count + 1
print("Done")
"""),
    text("""
`count += 1` is shorthand for `count = count + 1`. You'll see `+=`, `-=` and `*=` everywhere.
"""),
    code("""
balance = 100
months = 0
while balance < 200:
    balance *= 1.1
    months += 1
print(f"Doubled after {months} months")
"""),
    quiz("What's wrong here?\n\nx = 0\nwhile x < 5:\n    print(x)", ["Nothing", "x never changes, so it loops forever", "print can't be in a loop"], 1,
         "x stays 0, so x < 5 is always True. Add x += 1 inside the loop."),
   ],
   "career": {
    "cyber": "Monitoring tools are while loops: keep watching the log and react when something appears. Account lockout logic is one too (allow attempts while tries < 3), and so is a brute-force tool that keeps guessing until it succeeds or runs out.",
    "software": "Game loops, servers waiting for requests and retry logic are all while loops.",
    "data": "Some algorithms repeat until the result stops changing, like training until accuracy improves enough.",
    "it": "\"Wait until the server comes back online\" scripts loop and check every few seconds.",
    "general": "while loops handle \"keep going until...\" situations, which come up constantly."
   },
   "challenge": {
    "prompt": "Build a PIN lockout. The correct PIN is `\"4321\"`. Use a `while` loop to ask for the PIN with `input()`, up to **3 tries**.\n\n- If they get it right, print `Access granted` and stop asking.\n- If they use all 3 tries, print `Locked out`.",
    "starterCode": "correct = \"4321\"\ntries = 0\n\n",
    "tests": [
      {"name": "Right on first try", "inputs": ["4321"], "expectedOutput": "Access granted\n"},
      {"name": "Right on third try", "inputs": ["1111", "2222", "4321"], "expectedOutput": "Access granted\n"},
      {"name": "Three wrong", "inputs": ["0000", "1234", "9999"], "expectedOutput": "Locked out\n"},
      {"name": "Stops asking after success", "hidden": True, "inputs": ["1", "4321"], "expectedOutput": "Access granted\n"}
    ],
    "mustUse": [{"pattern": r"\bwhile\b", "message": "Use a while loop."}],
    "hints": [
      "Keep track with a variable, e.g. granted = False. Loop while tries < 3 and not granted.",
      "Inside the loop: read a guess, add 1 to tries, and if the guess == correct set granted = True.",
      "After the loop, check granted to decide which message to print."
    ],
    "solution": """
correct = "4321"
tries = 0
granted = False
while tries < 3 and not granted:
    guess = input("PIN: ")
    tries += 1
    if guess == correct:
        granted = True
if granted:
    print("Access granted")
else:
    print("Locked out")
"""
   }
  },
  {
   "id": "py-for", "title": "for Loops & range()", "minutes": 8, "xp": 25,
   "skills": ["Loops"],
   "summary": "Repeat a set number of times, or go through items one by one.",
   "sections": [
    text("""
A `for` loop goes through items **one at a time**. `range()` makes a sequence of numbers to loop over:

- `range(5)` gives 0, 1, 2, 3, 4 (it stops *before* 5)
- `range(1, 6)` gives 1 to 5
- `range(0, 10, 2)` gives 0, 2, 4, 6, 8 (counting by 2)
"""),
    code("""
for i in range(3):
    print("Scan", i)

for port in range(20, 26):
    print("Checking port", port)
"""),
    text("""
A `for` loop can also go through each character of a string.
"""),
    code("""
for ch in "abc":
    print(ch.upper())
"""),
    quiz("How many times does this print?\n\nfor i in range(2, 7):\n    print(i)", ["5", "6", "7"], 0,
         "range(2, 7) is 2, 3, 4, 5, 6: five numbers. The end value is never included."),
   ],
   "career": {
    "cyber": "A basic port scanner is a for loop over range(1, 1025), trying each port. Scanning a subnet means looping 10.0.0.1 through 10.0.0.254. Most recon automation boils down to doing the same check for every item.",
    "software": "Rendering a list of messages, processing each file in an upload: that's for loops.",
    "data": "Data work is mostly \"for each row, do something\".",
    "it": "For each server in the list, check it's up. For each user, reset their password.",
    "general": "for loops are the main way code does the same thing to many items."
   },
   "challenge": {
    "prompt": "Ask the user for a number `n` with `input()`. Use a `for` loop to print a countdown from `n` down to `1`, then print `Liftoff!`\n\nFor `3`, the output is:\n`3`\n`2`\n`1`\n`Liftoff!`",
    "starterCode": "n = int(input(\"Start from: \"))\n\n",
    "tests": [
      {"name": "From 3", "inputs": ["3"], "expectedOutput": "3\n2\n1\nLiftoff!\n"},
      {"name": "From 1", "inputs": ["1"], "expectedOutput": "1\nLiftoff!\n"},
      {"name": "From 6 (hidden)", "hidden": True, "inputs": ["6"], "expectedOutput": "6\n5\n4\n3\n2\n1\nLiftoff!\n"}
    ],
    "mustUse": [{"pattern": r"\bfor\b", "message": "Use a for loop."}],
    "hints": [
      "range can count backwards with a negative step: range(start, stop, -1)",
      "You want to stop after 1, so the stop value is 0: range(n, 0, -1)",
      "Print Liftoff! after the loop, not indented inside it."
    ],
    "solution": """
n = int(input("Start from: "))
for i in range(n, 0, -1):
    print(i)
print("Liftoff!")
"""
   },
   "stretch": {
    "prompt": "**Stretch: FizzBuzz** (a famous interview question). Print the numbers 1 to 15, but:\n- for multiples of 3 print `Fizz`\n- for multiples of 5 print `Buzz`\n- for multiples of both print `FizzBuzz`",
    "starterCode": "",
    "tests": [
      {"name": "1 to 15", "expectedOutput": "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n"}
    ],
    "mustUse": [{"pattern": r"\bfor\b", "message": "Use a for loop."}],
    "hints": [
      "% tells you about multiples: i % 3 == 0 means i is a multiple of 3.",
      "Order matters! Check the \"both\" case first.",
      "i % 15 == 0 is the same as being a multiple of both 3 and 5."
    ],
    "solution": """
for i in range(1, 16):
    if i % 15 == 0:
        print("FizzBuzz")
    elif i % 3 == 0:
        print("Fizz")
    elif i % 5 == 0:
        print("Buzz")
    else:
        print(i)
"""
   }
  },
  {
   "id": "py-loop-patterns", "title": "Loop Patterns: Counting, Totals, break", "minutes": 9, "xp": 30,
   "skills": ["Loops", "Problem solving"],
   "summary": "The handful of loop recipes you'll use forever.",
   "sections": [
    text("""
Most loops follow one of a few patterns:

1. **Accumulator:** start a total at 0 and add to it each time.
2. **Counter:** start at 0 and add 1 when something matches.
3. **Search:** stop early with `break` once you find what you want.

`continue` skips the rest of the current pass and jumps to the next item.
"""),
    code("""
total = 0
for n in range(1, 6):
    total += n
print("Sum:", total)

vowels = 0
for ch in "cybersecurity":
    if ch in "aeiou":
        vowels += 1
print("Vowels:", vowels)
"""),
    code("""
for port in range(1, 100):
    if port % 2 == 0:
        continue          # skip even ports
    if port > 7:
        break             # stop the whole loop
    print("Odd port", port)
"""),
    quiz("What does break do?", ["Skips to the next pass of the loop", "Exits the loop completely", "Crashes the program"], 1,
         "break leaves the loop entirely. continue is the one that skips to the next pass."),
   ],
   "career": {
    "cyber": "Counting failed logins per user, totaling bytes sent to an IP, stopping a password-cracking loop the moment a hash matches: these three patterns are the core of log analysis and many attack and defense tools.",
    "software": "Totals in a shopping cart, counting unread messages, finding the first matching item: daily developer work.",
    "data": "Sums, counts and searches are the building blocks of every statistic you'll compute.",
    "it": "Count how many servers are down, total the disk space used, stop at the first failure.",
    "general": "Once you know these patterns, most \"how do I...\" loop problems are already solved."
   },
   "challenge": {
    "prompt": "The user enters login results one at a time with `input()`: each is `ok` or `fail`. The word `end` means there are no more.\n\nCount the failures and print:\n`Failures: X`\n\nThen if there were **3 or more**, also print `ALERT`.",
    "starterCode": "failures = 0\n\nwhile True:\n    result = input(\"Result: \")\n    # your code here\n",
    "tests": [
      {"name": "Two failures", "inputs": ["ok", "fail", "ok", "fail", "end"], "expectedOutput": "Failures: 2\n"},
      {"name": "Brute force!", "inputs": ["fail", "fail", "fail", "fail", "ok", "end"], "expectedOutput": "Failures: 4\nALERT\n"},
      {"name": "No logins", "inputs": ["end"], "expectedOutput": "Failures: 0\n"},
      {"name": "Exactly three (hidden)", "hidden": True, "inputs": ["fail", "ok", "fail", "fail", "end"], "expectedOutput": "Failures: 3\nALERT\n"}
    ],
    "mustUse": [{"pattern": r"\bbreak\b", "message": "Use break to leave the loop when you see \"end\"."}],
    "hints": [
      "Inside the loop: if result == \"end\": break",
      "Otherwise, if result == \"fail\", add 1 to failures.",
      "After the loop (not indented), print with an f-string, then check if failures >= 3."
    ],
    "solution": """
failures = 0

while True:
    result = input("Result: ")
    if result == "end":
        break
    if result == "fail":
        failures += 1

print(f"Failures: {failures}")
if failures >= 3:
    print("ALERT")
"""
   }
  },
 ]
},
]

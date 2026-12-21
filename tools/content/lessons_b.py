from lessons_a import text, code, quiz

UNITS_B = [
# ─────────────────────────────── UNIT 4 ───────────────────────────────
{
 "id": "u4", "title": "Collections", "icon": "square.stack.3d.up",
 "summary": "Store many values together: lists, dictionaries, sets.",
 "lessons": [
  {
   "id": "py-lists", "title": "Lists", "minutes": 8, "xp": 25,
   "skills": ["Lists"],
   "summary": "Keep an ordered collection of items.",
   "sections": [
    text("""
A **list** holds many values in order, inside square brackets: `[1, 2, 3]`.

Each item has an **index**, its position, and **counting starts at 0**. Negative indexes count from the end: `-1` is the last item.
"""),
    code("""
ports = [22, 80, 443, 3389]
print(ports[0])     # first
print(ports[-1])    # last
print(len(ports))   # how many items
ports[1] = 8080     # lists can be changed
print(ports)
"""),
    text("""
Useful list tools:
- `.append(x)` adds to the end
- `.remove(x)` removes the first `x`
- `x in my_list` checks membership
- `sorted(my_list)` gives a sorted copy
"""),
    code("""
blocked = ["1.2.3.4"]
blocked.append("5.6.7.8")
print(blocked)
print("1.2.3.4" in blocked)
print(sorted([30, 10, 20]))
"""),
    quiz("items = [\"a\", \"b\", \"c\"]. What is items[3]?", ["\"c\"", "An IndexError", "None"], 1,
         "The indexes are 0, 1 and 2. There's no index 3, so Python raises an IndexError (\"list index out of range\")."),
   ],
   "career": {
    "cyber": "Blocklists of IPs, lists of open ports, wordlists for password testing, lists of suspicious processes: security data is full of lists. Tools like Nmap and Burp hand you lists that you'll filter and act on in Python.",
    "software": "Feeds, search results, shopping carts and to-do items are all lists under the hood.",
    "data": "A column of data is basically a list, and most analysis starts there.",
    "it": "Lists of servers, users, or folders to back up drive most admin scripts.",
    "general": "Lists are the most common way to hold \"many of something\" in any language."
   },
   "challenge": {
    "prompt": "Start with `open_ports = [22, 80]`.\n\n1. Add `443` to the end.\n2. Print the list.\n3. Print how many ports are in it.\n4. Print whether `3389` is in it.\n\nExpected:\n`[22, 80, 443]`\n`3`\n`False`",
    "starterCode": "open_ports = [22, 80]\n\n",
    "tests": [
      {"name": "Expected output", "expectedOutput": "[22, 80, 443]\n3\nFalse\n"},
      {"name": "Different start list (hidden)", "hidden": True, "vars": {"open_ports": "[3389]"}, "expectedOutput": "[3389, 443]\n2\nTrue\n"}
    ],
    "mustUse": [{"pattern": r"\.append\s*\(", "message": "Use .append() to add 443."},
                {"pattern": r"\blen\s*\(", "message": "Use len() to count the ports."}],
    "hints": [
      "open_ports.append(443) adds the port.",
      "len(open_ports) gives the count.",
      "print(3389 in open_ports)"
    ],
    "solution": """
open_ports = [22, 80]
open_ports.append(443)
print(open_ports)
print(len(open_ports))
print(3389 in open_ports)
"""
   }
  },
  {
   "id": "py-list-loops", "title": "Looping Through Lists", "minutes": 9, "xp": 30,
   "skills": ["Lists", "Loops"],
   "summary": "Process every item, filter, and build new lists.",
   "sections": [
    text("""
`for item in my_list:` visits each item in order. That's how you process collections.

A very common pattern is **filtering**: start with an empty list and append only the items you want.
"""),
    code("""
logins = [3, 0, 12, 1, 7]
risky = []
for n in logins:
    if n > 5:
        risky.append(n)
print(risky)
print("Total:", sum(logins), "Max:", max(logins), "Min:", min(logins))
"""),
    text("""
Need the position as well as the item? `enumerate()` gives you both.

There's also a one-line way to filter called a **list comprehension**: `[n for n in logins if n > 5]`. Learn the loop version first; the comprehension is a shortcut for later.
"""),
    code("""
hosts = ["web01", "db01", "mail01"]
for i, h in enumerate(hosts):
    print(i, h)

print([n * 2 for n in [1, 2, 3]])
"""),
    quiz("What does this print?\n\nnums = [4, 9, 2]\nout = []\nfor n in nums:\n    if n % 2 == 0:\n        out.append(n)\nprint(out)", ["[4, 2]", "[9]", "[4, 9, 2]"], 0,
         "Only the even numbers (n % 2 == 0) get appended: 4 and 2."),
   ],
   "career": {
    "cyber": "Filtering is half of security analysis: from 50,000 connections, keep the ones to ports that shouldn't be open; from 200 processes, keep the ones running from a temp folder. Filter, then investigate.",
    "software": "Showing only unread messages, or only items in stock, is filtering a list.",
    "data": "Filtering and aggregating (sum, max, min) is the heart of data analysis. Tools like pandas do the same thing at scale.",
    "it": "Find every server whose disk is over 90% full, then email the list.",
    "general": "\"Go through everything and keep what matches\" is one of the most useful patterns in programming."
   },
   "challenge": {
    "prompt": "You have a list of file names. Build a new list `suspicious` containing only the names ending in `.exe` or `.ps1`, then print it and how many there are.\n\nTip: `name.endswith(\".exe\")` returns True or False.",
    "starterCode": "files = [\"report.pdf\", \"update.exe\", \"notes.txt\", \"run.ps1\", \"photo.jpg\"]\nsuspicious = []\n\n",
    "tests": [
      {"name": "Expected output", "expectedOutput": "['update.exe', 'run.ps1']\n2\n"},
      {"name": "Other files (hidden)", "hidden": True,
       "vars": {"files": "[\"a.exe\", \"b.exe\", \"c.txt\", \"d.ps1\"]"},
       "expectedOutput": "['a.exe', 'b.exe', 'd.ps1']\n3\n"},
      {"name": "Nothing suspicious (hidden)", "hidden": True, "vars": {"files": "[\"a.txt\"]"}, "expectedOutput": "[]\n0\n"}
    ],
    "mustUse": [{"pattern": r"\bfor\b", "message": "Loop through the files with a for loop."}],
    "hints": [
      "for name in files: then check the ending.",
      "if name.endswith(\".exe\") or name.endswith(\".ps1\"): suspicious.append(name)",
      "After the loop: print(suspicious) and print(len(suspicious))"
    ],
    "solution": """
files = ["report.pdf", "update.exe", "notes.txt", "run.ps1", "photo.jpg"]
suspicious = []
for name in files:
    if name.endswith(".exe") or name.endswith(".ps1"):
        suspicious.append(name)
print(suspicious)
print(len(suspicious))
"""
   }
  },
  {
   "id": "py-dicts", "title": "Dictionaries", "minutes": 10, "xp": 30,
   "skills": ["Dictionaries"],
   "summary": "Look things up by name instead of position.",
   "sections": [
    text("""
A **dictionary** (`dict`) stores **key: value** pairs inside curly braces. You look values up by their key, like a word in a real dictionary.
"""),
    code("""
user = {"name": "ana", "role": "admin", "failed_logins": 2}
print(user["role"])
user["failed_logins"] += 1      # change a value
user["locked"] = False          # add a new key
print(user)
"""),
    text("""
Looking up a missing key raises a `KeyError`. `.get(key, default)` is the safe way: it returns the default instead of crashing.

Loop through a dict with `.items()` to get each key and value.
"""),
    code("""
service_ports = {"ssh": 22, "http": 80, "https": 443}
print(service_ports.get("ftp", "unknown"))
for service, port in service_ports.items():
    print(f"{service} -> {port}")
"""),
    text("""
**Counting with a dict** is a pattern you'll use constantly: start empty, and for each item, add 1 to its count.
"""),
    code("""
ips = ["1.1.1.1", "2.2.2.2", "1.1.1.1", "1.1.1.1"]
counts = {}
for ip in ips:
    counts[ip] = counts.get(ip, 0) + 1
print(counts)
"""),
    quiz("d = {\"a\": 1}. What does d.get(\"b\", 0) return?", ["A KeyError", "0", "None"], 1,
         "\"b\" isn't a key, so .get returns the default you gave it: 0."),
   ],
   "career": {
    "cyber": "Counting events per IP or per user with a dict is how you spot brute-force attacks and data exfiltration. Security data also arrives as JSON (API responses, alerts, cloud logs), which turns into dictionaries in Python.",
    "software": "Web APIs send and receive JSON, which is dictionaries. Settings and user profiles live in dicts too.",
    "data": "Counting categories, grouping data and storing records all use dicts.",
    "it": "Config files (JSON, YAML) load into dictionaries, and inventories map hostnames to details.",
    "general": "Dictionaries are how programs store labeled information. Almost every language has them."
   },
   "challenge": {
    "prompt": "Count how many times each username appears in `attempts`, using a dictionary.\n\nThen print each user and their count, **in the order they first appeared**, like:\n`root: 3`",
    "starterCode": "attempts = [\"root\", \"ana\", \"root\", \"admin\", \"root\", \"ana\"]\ncounts = {}\n\n",
    "tests": [
      {"name": "Expected output", "expectedOutput": "root: 3\nana: 2\nadmin: 1\n"},
      {"name": "Other list (hidden)", "hidden": True, "vars": {"attempts": "[\"x\", \"y\", \"y\"]"}, "expectedOutput": "x: 1\ny: 2\n"},
      {"name": "Dictionary is right", "assertCode": "assert counts == {'root': 3, 'ana': 2, 'admin': 1}, 'counts should be a dict of user -> count'"}
    ],
    "hints": [
      "Loop over attempts. For each name: counts[name] = counts.get(name, 0) + 1",
      "Dictionaries remember the order keys were added in.",
      "Print with: for user, n in counts.items(): print(f\"{user}: {n}\")"
    ],
    "solution": """
attempts = ["root", "ana", "root", "admin", "root", "ana"]
counts = {}
for name in attempts:
    counts[name] = counts.get(name, 0) + 1
for user, n in counts.items():
    print(f"{user}: {n}")
"""
   }
  },
  {
   "id": "py-tuples-sets", "title": "Tuples & Sets", "minutes": 7, "xp": 25,
   "skills": ["Sets", "Tuples"],
   "summary": "Fixed groups of values, and collections with no duplicates.",
   "sections": [
    text("""
A **tuple** is like a list that can't be changed, written with parentheses: `("10.0.0.1", 22)`. Use tuples for small groups of values that belong together.

You can **unpack** a tuple into separate variables.
"""),
    code("""
connection = ("10.0.0.7", 443)
ip, port = connection
print(ip)
print(port)
"""),
    text("""
A **set** holds unique values with no duplicates and no order: `{1, 2, 3}`. Sets are great for removing duplicates and comparing groups:

- `a | b` union: in either
- `a & b` intersection: in both
- `a - b` difference: in a but not b
"""),
    code("""
seen = ["a", "b", "a", "c", "b"]
print(set(seen))   # duplicates are gone

allowed = {"ana", "ben", "cy"}
logged_in = {"ana", "zed"}
print(logged_in - allowed)   # who logged in without being allowed?
"""),
    quiz("What's len(set([1, 1, 2, 2, 2, 3]))?", ["6", "3", "2"], 1,
         "A set keeps only unique values: {1, 2, 3}, so there are 3 items."),
   ],
   "career": {
    "cyber": "Set difference is a real detection technique: (accounts that logged in) - (accounts that should exist) = possible backdoor accounts. Comparing a baseline of known-good processes to what's running now works the same way.",
    "software": "Sets are perfect for fast \"have I seen this?\" checks, like de-duplicating tags or IDs.",
    "data": "Removing duplicates and finding overlaps between groups of customers or products are everyday data tasks.",
    "it": "Compare the software installed on two machines, or the users in two systems, with set math.",
    "general": "Tuples group related values; sets answer \"what's unique\" and \"what's different\" quickly."
   },
   "challenge": {
    "prompt": "`baseline` is the set of processes normally running. `current` is what's running now.\n\nPrint the **new** processes (in current but not in baseline) as a **sorted list**, then print how many there are.",
    "starterCode": "baseline = {\"explorer.exe\", \"svchost.exe\", \"chrome.exe\"}\ncurrent = {\"explorer.exe\", \"svchost.exe\", \"chrome.exe\", \"mimikatz.exe\", \"nc.exe\"}\n\n",
    "tests": [
      {"name": "Expected output", "expectedOutput": "['mimikatz.exe', 'nc.exe']\n2\n"},
      {"name": "Nothing new (hidden)", "hidden": True, "vars": {"current": "{\"chrome.exe\"}"}, "expectedOutput": "[]\n0\n"}
    ],
    "mustUse": [{"pattern": r"current\s*-\s*baseline", "message": "Use set difference: current - baseline"}],
    "hints": [
      "new = current - baseline",
      "sorted() works on sets and gives back a list.",
      "print(sorted(new)) then print(len(new))"
    ],
    "solution": """
baseline = {"explorer.exe", "svchost.exe", "chrome.exe"}
current = {"explorer.exe", "svchost.exe", "chrome.exe", "mimikatz.exe", "nc.exe"}
new = current - baseline
print(sorted(new))
print(len(new))
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 5 ───────────────────────────────
{
 "id": "u5", "title": "Functions", "icon": "function",
 "summary": "Package code into reusable tools.",
 "lessons": [
  {
   "id": "py-functions", "title": "Defining Functions", "minutes": 8, "xp": 30,
   "skills": ["Functions"],
   "summary": "Name a block of code and run it whenever you want.",
   "sections": [
    text("""
A **function** is a named, reusable block of code. You **define** it with `def`, and it does nothing until you **call** it by name with parentheses.

You've been calling functions all along: `print()`, `len()`, `input()`.
"""),
    code("""
def banner():
    print("==========")
    print(" CodePath ")
    print("==========")

banner()
banner()
"""),
    text("""
Functions can take **parameters**: inputs that change what they do.
"""),
    code("""
def greet(name):
    print(f"Welcome back, {name}!")

greet("Ana")
greet("Ben")
"""),
    quiz("What happens when Python reads a def block?", ["It runs the code inside immediately", "It remembers the function so you can call it later", "It prints the function's name"], 1,
         "def only creates the function. The code inside runs each time you call it, like greet(\"Ana\")."),
   ],
   "career": {
    "cyber": "Security tooling is built from small functions: check_port(), is_private_ip(), parse_log_line(). Reading other people's tools (exploit proof-of-concepts, detection scripts) means reading functions, so recognizing the structure helps a lot.",
    "software": "Functions are the basic building block of all software. Good developers write small, well-named ones.",
    "data": "Cleaning steps like clean_phone_number() get written once and applied to millions of rows.",
    "it": "Wrap repeated admin tasks in functions (restart_service(name)) so your scripts stay short and safe.",
    "general": "Functions let you solve a problem once and reuse the solution. That's the core of writing bigger programs."
   },
   "challenge": {
    "prompt": "Define a function `alert(message)` that prints the message with `[!] ` in front.\n\nThen call it twice so the output is:\n`[!] Port scan detected`\n`[!] New admin account`",
    "starterCode": "def alert(message):\n    # your code here\n    pass\n\n",
    "tests": [
      {"name": "Expected output", "expectedOutput": "[!] Port scan detected\n[!] New admin account\n"},
      {"name": "Function works on its own", "assertCode": "alert(\"test\")", "expectedOutput": "[!] Port scan detected\n[!] New admin account\n[!] test\n"}
    ],
    "mustUse": [{"pattern": r"def\s+alert\s*\(", "message": "Define a function named alert."}],
    "hints": [
      "Replace pass with a print that uses the message parameter.",
      "print(f\"[!] {message}\") or print(\"[!] \" + message)",
      "Call it at the bottom (not indented): alert(\"Port scan detected\")"
    ],
    "solution": """
def alert(message):
    print(f"[!] {message}")

alert("Port scan detected")
alert("New admin account")
"""
   }
  },
  {
   "id": "py-return", "title": "Return Values", "minutes": 9, "xp": 30,
   "skills": ["Functions"],
   "summary": "Make functions hand back answers instead of just printing.",
   "sections": [
    text("""
`return` sends a value **back** to whoever called the function. Printing only shows a value on screen; returning lets the rest of your program **use** it.

When Python hits `return`, the function ends immediately.
"""),
    code("""
def square(n):
    return n * n

result = square(4)
print(result + 1)
print(square(3) + square(4))
"""),
    code("""
def is_even(n):
    return n % 2 == 0

for x in [3, 8]:
    if is_even(x):
        print(x, "is even")
    else:
        print(x, "is odd")
"""),
    text("""
Parameters can have **default values**, which are used when the caller leaves them out.
"""),
    code("""
def mask(text, keep=4):
    return "*" * (len(text) - keep) + text[-keep:]

print(mask("4111222233334444"))
print(mask("secretpassword", 2))
"""),
    quiz("What does this print?\n\ndef f():\n    print(\"hi\")\n\nx = f()\nprint(x)", ["hi then None", "hi then hi", "None"], 0,
         "f() prints \"hi\" but doesn't return anything, so it returns None, and x is None."),
   ],
   "career": {
    "cyber": "Detection logic is written as functions that return verdicts: is_malicious(url) returns True or False, risk_score(event) returns a number. Returning values lets you combine checks into bigger tools and test each one on its own.",
    "software": "Most functions in real codebases return values; printing is mainly for debugging.",
    "data": "Functions that return cleaned or computed values can be chained together into a data pipeline.",
    "it": "A check_disk(server) that returns a percentage can feed alerts, reports and dashboards.",
    "general": "Returning values is what lets functions work together like Lego bricks."
   },
   "challenge": {
    "prompt": "Write a function `is_private_ip(ip)` that returns `True` if the IP address string starts with `\"10.\"` or `\"192.168.\"`, and `False` otherwise.\n\n**Return** the result. Don't print it.",
    "starterCode": "def is_private_ip(ip):\n    pass\n",
    "tests": [
      {"name": "10.x is private", "assertCode": "assert is_private_ip(\"10.0.0.5\") == True, 'is_private_ip(\"10.0.0.5\") should return True'"},
      {"name": "192.168.x is private", "assertCode": "assert is_private_ip(\"192.168.1.20\") == True, 'is_private_ip(\"192.168.1.20\") should return True'"},
      {"name": "Public IP", "assertCode": "assert is_private_ip(\"8.8.8.8\") == False, 'is_private_ip(\"8.8.8.8\") should return False'"},
      {"name": "Tricky (hidden)", "hidden": True, "assertCode": "assert is_private_ip(\"110.0.0.1\") == False, '110.0.0.1 is not private'\nassert is_private_ip(\"192.169.0.1\") == False, '192.169.0.1 is not private'"},
      {"name": "Returns a value", "assertCode": "assert is_private_ip(\"10.1.1.1\") is not None, 'Your function returned None. Did you use return?'"}
    ],
    "mustUse": [{"pattern": r"\breturn\b", "message": "Use return to give back the answer."}],
    "hints": [
      "Strings have a .startswith() method: ip.startswith(\"10.\")",
      "Combine two checks with or.",
      "return ip.startswith(\"10.\") or ip.startswith(\"192.168.\")"
    ],
    "solution": """
def is_private_ip(ip):
    return ip.startswith("10.") or ip.startswith("192.168.")
"""
   },
   "stretch": {
    "prompt": "**Stretch:** Real private ranges also include `172.16.0.0` to `172.31.255.255`. Write `is_private_ip(ip)` that handles **all three** ranges correctly.\n\nTip: `ip.split(\".\")` turns `\"172.20.1.1\"` into `[\"172\", \"20\", \"1\", \"1\"]`.",
    "starterCode": "def is_private_ip(ip):\n    parts = ip.split(\".\")\n",
    "tests": [
      {"name": "172.20.x is private", "assertCode": "assert is_private_ip(\"172.20.1.1\") == True, '172.20.1.1 should be private'"},
      {"name": "172.32.x is public", "assertCode": "assert is_private_ip(\"172.32.0.1\") == False, '172.32.0.1 should NOT be private'"},
      {"name": "Edges", "assertCode": "assert is_private_ip(\"172.16.0.0\") == True, '172.16.0.0 is private'\nassert is_private_ip(\"172.31.255.255\") == True, '172.31.255.255 is private'\nassert is_private_ip(\"172.15.9.9\") == False, '172.15.9.9 is public'"},
      {"name": "Old ranges still work", "assertCode": "assert is_private_ip(\"10.9.9.9\") and is_private_ip(\"192.168.0.1\"), '10.x and 192.168.x should still be private'\nassert not is_private_ip(\"8.8.8.8\"), '8.8.8.8 is public'"}
    ],
    "hints": [
      "Turn the parts into numbers: a = int(parts[0]), b = int(parts[1])",
      "172 range: a == 172 and 16 <= b <= 31",
      "Check each range with an if and return True; return False at the very end."
    ],
    "solution": """
def is_private_ip(ip):
    parts = ip.split(".")
    a = int(parts[0])
    b = int(parts[1])
    if a == 10:
        return True
    if a == 192 and b == 168:
        return True
    if a == 172 and 16 <= b <= 31:
        return True
    return False
"""
   }
  },
  {
   "id": "py-functions-together", "title": "Functions Working Together", "minutes": 10, "xp": 35,
   "skills": ["Functions", "Problem solving"],
   "summary": "Break a problem into small functions, and understand scope.",
   "sections": [
    text("""
Big problems get easier when you split them into small functions that each do **one thing**, then have one function call the others.

Variables created inside a function are **local**: they only exist inside it. That's a good thing, because functions can't accidentally mess with each other's variables.
"""),
    code("""
def clean(word):
    return word.strip().lower()

def is_banned(word, banned):
    return clean(word) in banned

banned = ["password", "123456", "qwerty"]
for guess in ["  Password ", "Tr0ub4dor&3"]:
    print(guess.strip(), "->", is_banned(guess, banned))
"""),
    code("""
def add_one(n):
    result = n + 1
    return result

print(add_one(5))
# print(result)   # NameError: result only exists inside add_one
""", "Try uncommenting the last line to see the error."),
    quiz("A variable created inside a function...", ["can be used anywhere in the program", "only exists inside that function", "becomes a global variable"], 1,
         "It's local to the function. To get a value out, return it."),
   ],
   "career": {
    "cyber": "Security tools are pipelines: fetch data, parse it, check it against rules, report. Writing each step as its own small function makes tools easier to test, reuse and trust, which matters a lot when a bug could hide an attack.",
    "software": "\"Each function does one thing\" is one of the most important principles of clean code.",
    "data": "Data pipelines are chains of functions: load, clean, transform, analyze, visualize.",
    "it": "Small, tested helper functions make automation scripts safer to run in production.",
    "general": "Breaking problems into small parts is the core skill of programming, in any language."
   },
   "challenge": {
    "prompt": "Write two functions:\n\n1. `average(nums)` returns the average of a list of numbers (sum divided by length). Return `0` for an empty list.\n2. `report(name, nums)` **returns** a string like `web01: avg 42.5` using `average`, with 1 decimal place.\n\nThen print `report(\"web01\", [40, 45])`.",
    "starterCode": "def average(nums):\n    pass\n\ndef report(name, nums):\n    pass\n\n",
    "tests": [
      {"name": "Printed report", "expectedOutput": "web01: avg 42.5\n"},
      {"name": "average works", "assertCode": "assert average([1, 2, 3]) == 2, 'average([1, 2, 3]) should be 2'\nassert average([10]) == 10, 'average([10]) should be 10'"},
      {"name": "Empty list", "assertCode": "assert average([]) == 0, 'average([]) should return 0, not crash'"},
      {"name": "report returns text", "assertCode": "assert report(\"db\", [1, 2]) == 'db: avg 1.5', 'report(\"db\", [1, 2]) should return \"db: avg 1.5\"'"}
    ],
    "mustUse": [{"pattern": r"average\s*\(", "message": "report should use your average function."}],
    "hints": [
      "Handle the empty case first: if len(nums) == 0: return 0",
      "return sum(nums) / len(nums)",
      "In report: return f\"{name}: avg {average(nums):.1f}\""
    ],
    "solution": """
def average(nums):
    if len(nums) == 0:
        return 0
    return sum(nums) / len(nums)

def report(name, nums):
    return f"{name}: avg {average(nums):.1f}"

print(report("web01", [40, 45]))
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 6 ───────────────────────────────
{
 "id": "u6", "title": "Text, Errors & Modules", "icon": "text.magnifyingglass",
 "summary": "Work with text like a pro, handle errors, and use Python's toolbox.",
 "lessons": [
  {
   "id": "py-string-methods", "title": "String Methods", "minutes": 9, "xp": 30,
   "skills": ["Strings"],
   "summary": "Clean, split, search and transform text.",
   "sections": [
    text("""
Strings come with built-in **methods**, functions you call with a dot:

- `.lower()` / `.upper()` change case
- `.strip()` removes spaces from both ends
- `.replace(old, new)` swaps text
- `.split(sep)` breaks text into a list
- `"sep".join(list)` glues a list back together
- `.startswith()` / `.endswith()` / `.count()` / `.find()`
"""),
    code("""
line = "  Failed password for ROOT from 203.0.113.9  "
clean = line.strip().lower()
print(clean)
print(clean.split(" "))
print(clean.replace("root", "[user]"))
print("-".join(["a", "b", "c"]))
"""),
    text("""
Strings are **immutable**: methods return a *new* string and never change the original. That's why you write `s = s.lower()`, not just `s.lower()`.
"""),
    code("""
word = "Admin"
word.lower()
print(word)          # still "Admin"
word = word.lower()
print(word)          # now "admin"
"""),
    quiz("What is \"a,b,,c\".split(\",\")?", ["['a', 'b', 'c']", "['a', 'b', '', 'c']", "['a,b,,c']"], 1,
         "split cuts at every comma, so two commas in a row produce an empty string between them."),
   ],
   "career": {
    "cyber": "Logs are text. Pulling the IP, username and timestamp out of a line with split() and strip() is the everyday work of a SOC analyst or incident responder, and normalizing case with lower() stops attackers from slipping past filters using \"ADMIN\" instead of \"admin\".",
    "software": "Cleaning user input, building URLs and formatting text are constant tasks.",
    "data": "Real data is messy text: extra spaces, inconsistent capitals, values crammed into one column. String methods clean it up.",
    "it": "Parsing command output (like a list of disks or users) is mostly split() and strip().",
    "general": "Almost every program handles text, and these methods are the toolkit."
   },
   "challenge": {
    "prompt": "Write `normalize_username(raw)` that returns the username with spaces trimmed from both ends, lowercased, and any `\"@company.com\"` ending removed.\n\n`normalize_username(\"  Ana@Company.com \")` returns `\"ana\"`.",
    "starterCode": "def normalize_username(raw):\n    pass\n",
    "tests": [
      {"name": "Email form", "assertCode": "assert normalize_username(\"  Ana@Company.com \") == 'ana', 'expected \"ana\"'"},
      {"name": "Plain username", "assertCode": "assert normalize_username(\"BEN\") == 'ben', 'expected \"ben\"'"},
      {"name": "Spaces only", "assertCode": "assert normalize_username(\"  cy  \") == 'cy', 'expected \"cy\"'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert normalize_username(\"DAN@COMPANY.COM\") == 'dan', 'expected \"dan\"'"}
    ],
    "hints": [
      "Do the steps in order: strip, then lower.",
      "After lowering, the ending is always \"@company.com\". Use .replace(\"@company.com\", \"\")",
      "return raw.strip().lower().replace(\"@company.com\", \"\")"
    ],
    "solution": """
def normalize_username(raw):
    return raw.strip().lower().replace("@company.com", "")
"""
   }
  },
  {
   "id": "py-slicing", "title": "Indexing & Slicing", "minutes": 8, "xp": 30,
   "skills": ["Strings", "Lists"],
   "summary": "Grab exactly the piece of text or list you need.",
   "sections": [
    text("""
Strings and lists both support **slicing**: `thing[start:end]` gives the part from `start` up to, but **not including**, `end`.

- Leave out `start` to begin at the beginning: `s[:3]`
- Leave out `end` to go to the end: `s[3:]`
- Negative numbers count from the end: `s[-4:]` is the last 4
- A third number is the step: `s[::-1]` reverses
"""),
    code("""
s = "2026-12-21T05:41:00"
print(s[:10])     # the date
print(s[11:16])   # hours:minutes
print(s[-2:])     # seconds
print("stressed"[::-1])
"""),
    code("""
ports = [21, 22, 23, 25, 80, 443]
print(ports[:3])
print(ports[2:4])
"""),
    quiz("What is \"python\"[1:4]?", ["\"pyt\"", "\"yth\"", "\"ytho\""], 1,
         "Index 1 is 'y'. The slice stops before index 4, so you get indexes 1, 2, 3: \"yth\"."),
   ],
   "career": {
    "cyber": "Many log formats and network protocols use fixed positions: the first 10 characters are the date, bytes 0 to 3 are a header. Slicing is also how you show only part of a secret, like a card number's last 4 digits, so logs don't leak sensitive data.",
    "software": "Truncating long titles, taking the first page of results, reading parts of IDs: all slicing.",
    "data": "Extracting the year from a date string or a prefix from a code is slicing.",
    "it": "Pulling a date out of a log file name, or a prefix from a hostname, is slicing.",
    "general": "Slicing is the quickest way to grab part of a sequence, and it works on strings and lists alike."
   },
   "challenge": {
    "prompt": "Write `mask_card(number)` that takes a card number string and returns it with every digit **except the last 4** replaced by `*`.\n\n`mask_card(\"4111222233334444\")` returns `\"************4444\"`",
    "starterCode": "def mask_card(number):\n    pass\n",
    "tests": [
      {"name": "16 digits", "assertCode": "assert mask_card(\"4111222233334444\") == '************4444', 'expected ************4444'"},
      {"name": "Different length", "assertCode": "assert mask_card(\"123456\") == '**3456', 'expected **3456'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert mask_card(\"9876543210\") == '******3210', 'expected ******3210'"}
    ],
    "mustUse": [{"pattern": r"\[\s*-\s*4\s*:\s*\]", "message": "Use a slice like number[-4:] to get the last 4."}],
    "hints": [
      "number[-4:] gives the last four characters.",
      "\"*\" * 3 gives \"***\". How many stars do you need? len(number) - 4.",
      "return \"*\" * (len(number) - 4) + number[-4:]"
    ],
    "solution": """
def mask_card(number):
    return "*" * (len(number) - 4) + number[-4:]
"""
   }
  },
  {
   "id": "py-errors", "title": "Handling Errors", "minutes": 9, "xp": 30,
   "skills": ["Errors"],
   "summary": "Catch problems with try/except instead of crashing.",
   "sections": [
    text("""
When something goes wrong, Python raises an **exception**, and if nothing handles it, the program crashes. You've seen a few: `NameError`, `ValueError`, `ZeroDivisionError`, `KeyError`.

Wrap risky code in `try`, and handle problems in `except`:
"""),
    code("""
for raw in ["42", "abc", "7"]:
    try:
        n = int(raw)
        print("Got", n)
    except ValueError:
        print(f"'{raw}' is not a number, skipping")
"""),
    text("""
Catch **specific** exceptions like `except ValueError:` rather than a bare `except:`. A bare except hides bugs you'd want to know about.

Reading error messages is a skill in itself. The **last line** tells you the error type and what happened, and the line number tells you where. When your code fails in this app, you'll get a plain-English explanation too.
"""),
    code("""
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None

print(safe_divide(10, 2))
print(safe_divide(1, 0))
"""),
    quiz("Which is the better habit?", ["except: (catch everything)", "except ValueError: (catch what you expect)"], 1,
         "Catching specific errors handles the problem you expect while still letting real bugs show up."),
   ],
   "career": {
    "cyber": "Security tools have to survive hostile, malformed input: broken log lines, weird packets, files crafted to crash parsers. A scanner that dies on the first bad host is useless. Unhandled errors can also leak internal details to attackers, which is a vulnerability in itself.",
    "software": "Apps handle network failures, bad input and missing files gracefully instead of crashing.",
    "data": "Real datasets have bad rows. try/except lets you skip or log them instead of stopping the whole job.",
    "it": "Automation that handles errors (server unreachable, file missing) can keep going and report what failed.",
    "general": "Every language has error handling, and reading error messages is a skill that grows with practice."
   },
   "challenge": {
    "prompt": "Write `parse_port(text)` that converts `text` to an int and returns it, **but**:\n- returns `None` if `text` isn't a number (catch the `ValueError`)\n- returns `None` if the number is outside `1` to `65535`",
    "starterCode": "def parse_port(text):\n    pass\n",
    "tests": [
      {"name": "Valid port", "assertCode": "assert parse_port(\"443\") == 443, 'parse_port(\"443\") should return 443'"},
      {"name": "Not a number", "assertCode": "assert parse_port(\"https\") is None, 'parse_port(\"https\") should return None'"},
      {"name": "Out of range", "assertCode": "assert parse_port(\"70000\") is None, '70000 is too big'\nassert parse_port(\"0\") is None, '0 is not a valid port'"},
      {"name": "Edges (hidden)", "hidden": True, "assertCode": "assert parse_port(\"1\") == 1\nassert parse_port(\"65535\") == 65535\nassert parse_port(\"-5\") is None"}
    ],
    "mustUse": [{"pattern": r"\btry\s*:", "message": "Use try/except."},
                {"pattern": r"except\s+ValueError", "message": "Catch ValueError specifically."}],
    "hints": [
      "try:\n    n = int(text)\nexcept ValueError:\n    return None",
      "After the try/except, check the range: if 1 <= n <= 65535: return n",
      "Otherwise return None."
    ],
    "solution": """
def parse_port(text):
    try:
        n = int(text)
    except ValueError:
        return None
    if 1 <= n <= 65535:
        return n
    return None
"""
   }
  },
  {
   "id": "py-modules", "title": "Modules: Python's Toolbox", "minutes": 8, "xp": 30,
   "skills": ["Modules"],
   "summary": "Import ready-made tools: random, math, string, re.",
   "sections": [
    text("""
Python ships with a huge **standard library** of modules. You `import` a module to use its tools.

This app includes common ones such as `random`, `math`, `string`, `re` (regular expressions) and `time`. Some, like `hashlib` and `json`, aren't available in the app's Python; on a real computer they are.
"""),
    code("""
import random
import string

print(random.randint(1, 6))            # a dice roll
print(random.choice(["red", "blue"]))
print(string.ascii_lowercase)
print(string.digits)
"""),
    text("""
`re` lets you search text with **patterns**. `\\d+` means "one or more digits". Regular expressions are a superpower for searching logs.
"""),
    code(r"""
import re
log = "Failed login from 203.0.113.9 port 51234"
print(re.findall(r"\d+\.\d+\.\d+\.\d+", log))
print(re.findall(r"port (\d+)", log))
"""),
    quiz("Why is random NOT safe for generating real passwords?", ["It's too slow", "Its output can be predicted", "It only makes numbers"], 1,
         "random is designed for games and simulations, and its sequence can be predicted. Real Python has a secrets module that's built for security."),
   ],
   "career": {
    "cyber": "Regular expressions are used all over security: YARA rules, SIEM searches, WAF rules and grep through logs. And knowing why random isn't safe for secrets (use the secrets module) is exactly the kind of thing that comes up in code reviews and interviews.",
    "software": "Using libraries instead of reinventing them is how real software gets built. pip gives you hundreds of thousands more.",
    "data": "Data science is mostly great modules: pandas, numpy, matplotlib. Importing is step one.",
    "it": "Modules like os, subprocess and shutil (on a real computer) automate files, processes and systems.",
    "general": "Knowing what's already in the toolbox saves you writing code from scratch."
   },
   "challenge": {
    "prompt": "Write `extract_ips(text)` that uses `re.findall` to return a **list of all IPv4-looking addresses** in the text (four groups of digits separated by dots).",
    "starterCode": "import re\n\ndef extract_ips(text):\n    pass\n",
    "tests": [
      {"name": "One IP", "assertCode": "assert extract_ips(\"from 10.0.0.1 ok\") == ['10.0.0.1'], 'expected [\"10.0.0.1\"]'"},
      {"name": "Several IPs", "assertCode": "assert extract_ips(\"a 1.2.3.4 b 55.66.77.88\") == ['1.2.3.4', '55.66.77.88'], 'expected both IPs'"},
      {"name": "No IPs", "assertCode": "assert extract_ips(\"nothing here\") == [], 'expected an empty list'"}
    ],
    "mustUse": [{"pattern": r"re\.findall", "message": "Use re.findall."}],
    "hints": [
      "\\d+ matches one or more digits, and \\. matches a literal dot.",
      "The pattern is digits-dot-digits-dot-digits-dot-digits: r\"\\d+\\.\\d+\\.\\d+\\.\\d+\"",
      "return re.findall(r\"\\d+\\.\\d+\\.\\d+\\.\\d+\", text)"
    ],
    "solution": r"""
import re

def extract_ips(text):
    return re.findall(r"\d+\.\d+\.\d+\.\d+", text)
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 7 ───────────────────────────────
{
 "id": "u7", "title": "Career Projects", "icon": "shield.lefthalf.filled",
 "summary": "Build real mini-tools that combine everything you've learned.",
 "lessons": [
  {
   "id": "py-proj-password", "title": "Project: Password Strength Checker", "minutes": 15, "xp": 50,
   "skills": ["Problem solving", "Strings", "Functions"],
   "summary": "Score passwords the way real policy checkers do.",
   "sections": [
    text("""
Time to build something real. Password checkers combine loops, conditions, string tests and functions.

Useful string tests that return True/False:
- `ch.isupper()`, `ch.islower()`, `ch.isdigit()`
- `ch in string.punctuation` for symbols
"""),
    code("""
import string
pw = "Hello123!"
print(any(ch.isdigit() for ch in pw))   # is there at least one digit?
print(sum(1 for ch in pw if ch.isupper()))  # count capitals
""", "any() is True if at least one item is True. Handy, but a loop works just as well."),
    text("""
**Plan before you code.** Write the steps in plain English first:
1. start score at 0
2. +1 for each rule passed
3. turn the score into a label

Professionals do this too, and it's the best habit you can build.
"""),
    quiz("Which password is stronger against guessing?", ["P@ssw0rd!", "correct-horse-battery-staple"], 1,
         "Length beats complexity. Long passphrases have far more possible combinations, and P@ssw0rd! is in every attacker's wordlist."),
   ],
   "career": {
    "cyber": "Password policy is core security work. NIST's current guidance (SP 800-63B) favors length and blocking known-breached passwords over forced symbol rules. Building a checker teaches you how attackers think about guessing, and checking against common-password lists is the same idea as checking against breach corpora.",
    "software": "Sign-up forms need password validation; this is the logic behind that little strength meter.",
    "data": "Scoring rules like this are a simple form of the feature engineering used in machine learning.",
    "it": "IT teams enforce password policies and help users pick passwords that meet them.",
    "general": "Turning a set of rules into a score is a pattern you'll reuse in many projects."
   },
   "challenge": {
    "prompt": "Write `strength(pw)` that returns `\"Weak\"`, `\"Medium\"` or `\"Strong\"`.\n\nIf `pw.lower()` is in `COMMON`, return `\"Weak\"` right away. Otherwise score +1 for each:\n1. length 12 or more\n2. has a lowercase letter\n3. has an uppercase letter\n4. has a digit\n5. has a symbol (in `string.punctuation`)\n\nScore 0–2: `Weak`, 3–4: `Medium`, 5: `Strong`.",
    "starterCode": "import string\n\nCOMMON = [\"password\", \"123456\", \"qwerty\", \"letmein\", \"p@ssw0rd!\"]\n\ndef strength(pw):\n    pass\n",
    "tests": [
      {"name": "Common password", "assertCode": "assert strength(\"P@ssw0rd!\") == 'Weak', 'P@ssw0rd! is a common password, so Weak'"},
      {"name": "Short and simple", "assertCode": "assert strength(\"abc\") == 'Weak', '\"abc\" scores 1, so Weak'"},
      {"name": "Medium", "assertCode": "assert strength(\"Summer2026\") == 'Medium', '\"Summer2026\" has lower, upper, digit but is short and has no symbol: Medium'"},
      {"name": "Strong", "assertCode": "assert strength(\"Blue-Kettle-Rain-77\") == 'Strong', '\"Blue-Kettle-Rain-77\" passes all 5 rules'"},
      {"name": "Hidden cases", "hidden": True, "assertCode": "assert strength(\"QWERTY\") == 'Weak'\nassert strength(\"averylongpassphrase\") == 'Weak'\nassert strength(\"averylongpassphrase7\") == 'Medium'"}
    ],
    "mustUse": [{"pattern": r"def\s+strength", "message": "Define a function named strength."}],
    "hints": [
      "Start with: if pw.lower() in COMMON: return \"Weak\". Then score = 0.",
      "For rules 2–5, loop over the characters, or use any(): if any(ch.islower() for ch in pw): score += 1",
      "Finish with: if score == 5: return \"Strong\" / elif score >= 3: return \"Medium\" / else return \"Weak\""
    ],
    "solution": """
import string

COMMON = ["password", "123456", "qwerty", "letmein", "p@ssw0rd!"]

def strength(pw):
    if pw.lower() in COMMON:
        return "Weak"
    score = 0
    if len(pw) >= 12:
        score += 1
    if any(ch.islower() for ch in pw):
        score += 1
    if any(ch.isupper() for ch in pw):
        score += 1
    if any(ch.isdigit() for ch in pw):
        score += 1
    if any(ch in string.punctuation for ch in pw):
        score += 1
    if score == 5:
        return "Strong"
    elif score >= 3:
        return "Medium"
    return "Weak"
"""
   }
  },
  {
   "id": "py-proj-caesar", "title": "Project: Caesar Cipher", "minutes": 15, "xp": 50,
   "skills": ["Problem solving", "Strings", "Loops"],
   "summary": "Encrypt and decrypt messages, then break the cipher.",
   "sections": [
    text("""
The **Caesar cipher** shifts each letter a fixed number of places: with shift 3, A becomes D and Z wraps around to C.

Every character has a number code. `ord("a")` is 97 and `chr(97)` is "a". To shift a lowercase letter:
1. turn it into 0–25: `ord(ch) - ord("a")`
2. add the shift and wrap with `% 26`
3. turn it back: `chr(... + ord("a"))`
"""),
    code("""
ch = "y"
shift = 3
pos = ord(ch) - ord("a")
new_pos = (pos + shift) % 26
print(chr(new_pos + ord("a")))
"""),
    text("""
With only 26 possible keys, you can **brute-force** a Caesar cipher by trying every shift. That's why it's a teaching tool, not real security. Modern ciphers like AES have so many possible keys that trying them all would take longer than the age of the universe.
"""),
    quiz("Why does the code use % 26?", ["To make letters uppercase", "So shifting past z wraps back to a", "To remove spaces"], 1,
         "% 26 keeps the position between 0 and 25, so 25 + 3 = 28 becomes 2, which is 'c'."),
   ],
   "career": {
    "cyber": "Cryptography is a core cybersecurity domain. The Caesar cipher teaches the key ideas you'll meet again: keys, keyspace, and brute force. CTF (capture the flag) competitions, a great way to build cyber skills, regularly feature classic ciphers you'll solve with scripts exactly like this.",
    "software": "Character codes (ord/chr) and wrap-around math show up in encoding, URL handling and game logic.",
    "data": "Encoding and transforming text is common in data cleaning and NLP.",
    "it": "Understanding encryption basics helps when setting up TLS, VPNs and disk encryption.",
    "general": "This combines loops, conditions, math and strings, which is a real milestone."
   },
   "challenge": {
    "prompt": "Write `caesar(text, shift)` that shifts every **lowercase** letter by `shift` places (wrapping around), and leaves everything else (spaces, digits, punctuation, uppercase) unchanged.\n\n`caesar(\"attack at dawn\", 3)` returns `\"dwwdfn dw gdzq\"`.\n\nA negative shift should decrypt.",
    "starterCode": "def caesar(text, shift):\n    result = \"\"\n    for ch in text:\n        pass\n    return result\n",
    "tests": [
      {"name": "Encrypt", "assertCode": "assert caesar(\"attack at dawn\", 3) == 'dwwdfn dw gdzq', 'expected \"dwwdfn dw gdzq\"'"},
      {"name": "Wraps around", "assertCode": "assert caesar(\"xyz\", 3) == 'abc', 'xyz shifted 3 should wrap to abc'"},
      {"name": "Decrypt", "assertCode": "assert caesar(\"dwwdfn\", -3) == 'attack', 'a shift of -3 should decrypt'"},
      {"name": "Leaves others alone", "assertCode": "assert caesar(\"hi, 42!\", 1) == 'ij, 42!', 'only lowercase letters should change'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert caesar(\"hello world\", 13) == 'uryyb jbeyq'\nassert caesar(caesar(\"round trip\", 7), -7) == 'round trip'"}
    ],
    "hints": [
      "Inside the loop: if \"a\" <= ch <= \"z\": shift it, else: result += ch",
      "pos = (ord(ch) - ord(\"a\") + shift) % 26",
      "result += chr(pos + ord(\"a\"))"
    ],
    "solution": """
def caesar(text, shift):
    result = ""
    for ch in text:
        if "a" <= ch <= "z":
            pos = (ord(ch) - ord("a") + shift) % 26
            result += chr(pos + ord("a"))
        else:
            result += ch
    return result
"""
   },
   "stretch": {
    "prompt": "**Stretch: break it.** Write `crack(ciphertext, word)` that tries every shift from 0 to 25 and returns the **shift** that decrypts the text so it contains `word`. Return `None` if no shift works.\n\nYour `caesar` function is provided.",
    "starterCode": "def caesar(text, shift):\n    result = \"\"\n    for ch in text:\n        if \"a\" <= ch <= \"z\":\n            result += chr((ord(ch) - 97 + shift) % 26 + 97)\n        else:\n            result += ch\n    return result\n\ndef crack(ciphertext, word):\n    pass\n",
    "tests": [
      {"name": "Finds shift 3", "assertCode": "assert crack(\"dwwdfn dw gdzq\", \"attack\") == 3, 'the shift used was 3'"},
      {"name": "Finds shift 13", "assertCode": "assert crack(caesar(\"meet me at noon\", 13), \"noon\") == 13, 'expected 13'"},
      {"name": "No match", "assertCode": "assert crack(\"abc\", \"zzzz\") is None, 'should return None when nothing works'"}
    ],
    "mustUse": [{"pattern": r"\bfor\b", "message": "Loop over all 26 shifts."}],
    "hints": [
      "for shift in range(26):",
      "Encryption used +shift, so decrypt with caesar(ciphertext, -shift).",
      "If word in the decrypted text, return shift. After the loop, return None."
    ],
    "solution": """
def caesar(text, shift):
    result = ""
    for ch in text:
        if "a" <= ch <= "z":
            result += chr((ord(ch) - 97 + shift) % 26 + 97)
        else:
            result += ch
    return result

def crack(ciphertext, word):
    for shift in range(26):
        if word in caesar(ciphertext, -shift):
            return shift
    return None
"""
   }
  },
  {
   "id": "py-proj-logs", "title": "Project: Brute-Force Log Analyzer", "minutes": 20, "xp": 60,
   "skills": ["Problem solving", "Dictionaries", "Strings"],
   "summary": "Find attacking IPs in real-looking SSH logs.",
   "sections": [
    text("""
Here's a real security task: a Linux server's auth log shows every SSH login attempt. Attackers run scripts that try thousands of passwords. Your job is to find the IPs doing it.

A line looks like this:
`Dec 21 05:41:02 web01 sshd[812]: Failed password for root from 203.0.113.9 port 51234 ssh2`
"""),
    code("""
line = "Dec 21 05:41:02 web01 sshd[812]: Failed password for root from 203.0.113.9 port 51234 ssh2"
parts = line.split()
print(parts)
i = parts.index("from")
print("IP is", parts[i + 1])
""", "split() with no argument splits on any whitespace."),
    text("""
The plan:
1. Keep only lines containing `"Failed password"`
2. Pull out the IP (the word after `"from"`)
3. Count per IP with a dict
4. Report IPs at or above a threshold, worst first
"""),
    code("""
counts = {"1.1.1.1": 2, "9.9.9.9": 7, "5.5.5.5": 4}
worst_first = sorted(counts, key=counts.get, reverse=True)
print(worst_first)
""", "sorted(..., key=counts.get) sorts the keys by their count."),
    quiz("Why count by IP instead of just counting all failed lines?", ["It's faster", "One user mistyping a password is normal; one IP failing 500 times is an attack", "IPs are shorter"], 1,
         "Grouping by source turns noise into a signal. That's the core idea behind most detections."),
   ],
   "career": {
    "cyber": "This is genuine SOC analyst and incident-response work. Tools like fail2ban do exactly this automatically, and SIEM queries in Splunk or Microsoft Sentinel express the same logic: filter, extract, group by source, threshold. You've just written a detection rule in Python.",
    "software": "Parsing logs is how developers debug production issues and find error hot spots.",
    "data": "Filter, extract, group and count is the same \"group by\" you'll use in SQL and pandas.",
    "it": "Sysadmins read auth logs to spot attacks and tune firewalls. Automating it saves hours.",
    "general": "Turning messy text into a short answer is one of the most valuable things code can do."
   },
   "challenge": {
    "prompt": "Write `find_attackers(lines, threshold)` that returns a **list of IPs** with `threshold` or more `\"Failed password\"` lines, sorted from **most** failures to fewest.\n\nThe IP is the word right after `\"from\"`. Ignore every other kind of line.",
    "starterCode": "LOG = [\n    \"Dec 21 05:41:02 web01 sshd[812]: Failed password for root from 203.0.113.9 port 51234 ssh2\",\n    \"Dec 21 05:41:03 web01 sshd[812]: Failed password for root from 203.0.113.9 port 51240 ssh2\",\n    \"Dec 21 05:41:05 web01 sshd[815]: Accepted password for ana from 10.0.0.12 port 50111 ssh2\",\n    \"Dec 21 05:41:07 web01 sshd[812]: Failed password for admin from 203.0.113.9 port 51302 ssh2\",\n    \"Dec 21 05:42:10 web01 sshd[901]: Failed password for ana from 10.0.0.12 port 50190 ssh2\",\n    \"Dec 21 05:43:00 web01 sshd[930]: Failed password for invalid user test from 198.51.100.4 port 40000 ssh2\",\n    \"Dec 21 05:43:01 web01 sshd[930]: Failed password for invalid user oracle from 198.51.100.4 port 40001 ssh2\",\n]\n\ndef find_attackers(lines, threshold):\n    pass\n\nprint(find_attackers(LOG, 2))\n",
    "tests": [
      {"name": "Threshold 2", "expectedOutput": "['203.0.113.9', '198.51.100.4']\n"},
      {"name": "Threshold 3", "assertCode": "assert find_attackers(LOG, 3) == ['203.0.113.9'], 'only 203.0.113.9 has 3+ failures'"},
      {"name": "Threshold 1", "assertCode": "assert find_attackers(LOG, 1) == ['203.0.113.9', '198.51.100.4', '10.0.0.12'], 'everyone with 1+ failure, worst first'"},
      {"name": "Ignores accepted logins (hidden)", "hidden": True, "assertCode": "assert find_attackers([\"x: Accepted password for a from 1.1.1.1 port 1 ssh2\"], 1) == []"},
      {"name": "Empty log", "assertCode": "assert find_attackers([], 1) == [], 'an empty log has no attackers'"}
    ],
    "hints": [
      "Start with counts = {} and loop over lines. Skip a line unless \"Failed password\" in line.",
      "parts = line.split(); ip = parts[parts.index(\"from\") + 1]; counts[ip] = counts.get(ip, 0) + 1",
      "Keep the IPs with counts[ip] >= threshold, then return sorted(keep, key=counts.get, reverse=True)"
    ],
    "solution": """
LOG = [
    "Dec 21 05:41:02 web01 sshd[812]: Failed password for root from 203.0.113.9 port 51234 ssh2",
    "Dec 21 05:41:03 web01 sshd[812]: Failed password for root from 203.0.113.9 port 51240 ssh2",
    "Dec 21 05:41:05 web01 sshd[815]: Accepted password for ana from 10.0.0.12 port 50111 ssh2",
    "Dec 21 05:41:07 web01 sshd[812]: Failed password for admin from 203.0.113.9 port 51302 ssh2",
    "Dec 21 05:42:10 web01 sshd[901]: Failed password for ana from 10.0.0.12 port 50190 ssh2",
    "Dec 21 05:43:00 web01 sshd[930]: Failed password for invalid user test from 198.51.100.4 port 40000 ssh2",
    "Dec 21 05:43:01 web01 sshd[930]: Failed password for invalid user oracle from 198.51.100.4 port 40001 ssh2",
]

def find_attackers(lines, threshold):
    counts = {}
    for line in lines:
        if "Failed password" not in line:
            continue
        parts = line.split()
        ip = parts[parts.index("from") + 1]
        counts[ip] = counts.get(ip, 0) + 1
    keep = []
    for ip in counts:
        if counts[ip] >= threshold:
            keep.append(ip)
    return sorted(keep, key=counts.get, reverse=True)

print(find_attackers(LOG, 2))
"""
   }
  },
  {
   "id": "py-classes", "title": "Next Level: Classes & Objects", "minutes": 12, "xp": 50,
   "skills": ["Classes"],
   "summary": "Bundle data and behavior together.",
   "sections": [
    text("""
A **class** is a blueprint for creating **objects** that hold their own data (**attributes**) and have their own functions (**methods**).

`__init__` runs when you create an object, and `self` means "this particular object".
"""),
    code("""
class Account:
    def __init__(self, username):
        self.username = username
        self.failed = 0
        self.locked = False

    def fail_login(self):
        self.failed += 1
        if self.failed >= 3:
            self.locked = True

a = Account("ana")
b = Account("ben")
for _ in range(3):
    a.fail_login()
print(a.username, a.failed, a.locked)
print(b.username, b.failed, b.locked)
"""),
    text("""
Each object keeps its own state: `a` got locked, `b` didn't. Classes are how large programs stay organized, and you'll see them in nearly every real codebase.
"""),
    quiz("What is self in a method?", ["The class itself", "The specific object the method was called on", "A keyword that ends the method"], 1,
         "When you call a.fail_login(), Python passes a in as self, so self.failed means a's failed count."),
   ],
   "career": {
    "cyber": "Security frameworks and tools are built from classes: a Host with open ports, an Alert with a severity, a Session with tokens. Reading tools like Impacket or Scapy, and writing your own, means being comfortable with objects.",
    "software": "Object-oriented programming is everywhere in software: Swift, Java, C#, Python. Classes are fundamental.",
    "data": "Libraries like pandas are built from classes (a DataFrame is an object with methods).",
    "it": "Modeling servers, users and devices as objects makes inventory and automation code cleaner.",
    "general": "Classes are the gateway to building larger, organized programs in any language."
   },
   "challenge": {
    "prompt": "Create a class `Host` with:\n- `__init__(self, ip)` storing `ip` and an empty list `self.open_ports`\n- `add_port(self, port)` that appends a port **only if it isn't already in the list**\n- `is_risky(self)` that returns `True` if any port is `23` (telnet) or `3389` (RDP)",
    "starterCode": "class Host:\n    def __init__(self, ip):\n        pass\n",
    "tests": [
      {"name": "Stores the IP", "assertCode": "h = Host(\"10.0.0.5\")\nassert h.ip == '10.0.0.5', 'h.ip should be \"10.0.0.5\"'\nassert h.open_ports == [], 'open_ports should start empty'"},
      {"name": "Adds ports without duplicates", "assertCode": "h = Host(\"x\")\nh.add_port(80)\nh.add_port(443)\nh.add_port(80)\nassert h.open_ports == [80, 443], 'expected [80, 443] with no duplicates'"},
      {"name": "Risky check", "assertCode": "h = Host(\"x\")\nh.add_port(22)\nassert h.is_risky() == False, 'only port 22: not risky'\nh.add_port(3389)\nassert h.is_risky() == True, 'port 3389 open: risky'"},
      {"name": "Objects are separate (hidden)", "hidden": True, "assertCode": "a = Host(\"a\")\nb = Host(\"b\")\na.add_port(23)\nassert b.open_ports == [] and a.is_risky() and not b.is_risky()"}
    ],
    "mustUse": [{"pattern": r"class\s+Host", "message": "Define a class named Host."}],
    "hints": [
      "In __init__: self.ip = ip and self.open_ports = []",
      "def add_port(self, port):\n    if port not in self.open_ports:\n        self.open_ports.append(port)",
      "def is_risky(self):\n    return 23 in self.open_ports or 3389 in self.open_ports"
    ],
    "solution": """
class Host:
    def __init__(self, ip):
        self.ip = ip
        self.open_ports = []

    def add_port(self, port):
        if port not in self.open_ports:
            self.open_ports.append(port)

    def is_risky(self):
        return 23 in self.open_ports or 3389 in self.open_ports
"""
   }
  },
 ]
},
]

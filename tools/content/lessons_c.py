from lessons_a import text, code, quiz

UNITS_C = [
# ─────────────────────────────── UNIT 8 ───────────────────────────────
{
 "id": "u8", "title": "Power Tools", "icon": "wrench.and.screwdriver",
 "summary": "Intermediate Python: comprehensions, sorting, nested data, flexible functions.",
 "lessons": [
  {
   "id": "py-comprehensions", "title": "Comprehensions", "minutes": 9, "xp": 35,
   "skills": ["Lists", "Dictionaries", "Loops"],
   "summary": "Build lists, dicts and sets in one readable line.",
   "sections": [
    text("""
You've written the "start empty, loop, append" pattern many times. A **list comprehension** says the same thing in one line: `[something for x in items if condition]`.

Read it as "give me *something*, for each *x* in *items*, if *condition*."
"""),
    code("""
nums = [3, 8, 1, 12]

# the loop way
big = []
for n in nums:
    if n > 2:
        big.append(n * 10)
print(big)

# the comprehension way: same result
print([n * 10 for n in nums if n > 2])
"""),
    code("""
ports = [21, 22, 80, 443, 3389, 8080]
high = [p for p in ports if p > 1000]
labels = [f"port-{p}" for p in ports[:3]]
print(high)
print(labels)
"""),
    text("""
The same idea works for **dictionaries** `{key: value for ...}` and **sets** `{value for ...}`.
"""),
    code("""
users = ["ana", "ben", "cy"]
lengths = {u: len(u) for u in users}
print(lengths)

emails = ["a@x.com", "b@y.com", "c@x.com"]
domains = {e.split("@")[1] for e in emails}
print(domains)
"""),
    text("""
**When not to use one:** if the logic needs several steps, or you'd need to squint to read it, a normal loop is clearer. Readable beats clever.
"""),
    quiz("What is [n * 10 for n in range(4) if n != 2]?", ["[0, 10, 20, 30]", "[0, 10, 30]", "[10, 30]"], 1,
         "range(4) is 0, 1, 2, 3. The if skips 2, and each remaining n is multiplied by 10."),
   ],
   "career": {
    "cyber": "Comprehensions show up all over security scripts and exploit proofs-of-concept: [ip for ip in hosts if not is_private(ip)] or {user: count for user, count in tally.items() if count > 10}. Reading them fluently makes other people's tools much easier to understand.",
    "software": "Comprehensions are idiomatic Python. Code reviewers will expect them for simple transforms and filters.",
    "data": "Transforming and filtering columns with comprehensions is constant in data work, before you even reach pandas.",
    "it": "Build lists of hostnames or file paths in one line: [f\"web{n:02d}\" for n in range(1, 11)].",
    "general": "This is your first taste of writing code that's short and still clear, a skill that matters in every language."
   },
   "challenge": {
    "prompt": "Write `public_ips(ips)` that uses a **list comprehension** to return only the IPs that do **not** start with `\"10.\"` or `\"192.168.\"`.\n\nThen write `port_names(ports, names)` that uses a **dict comprehension** to return `{port: name}` for each port, where the name is `names.get(port, \"unknown\")`.",
    "starterCode": "def public_ips(ips):\n    pass\n\ndef port_names(ports, names):\n    pass\n",
    "tests": [
      {"name": "Filters private IPs", "assertCode": "assert public_ips([\"10.0.0.1\", \"8.8.8.8\", \"192.168.1.5\", \"1.1.1.1\"]) == ['8.8.8.8', '1.1.1.1'], 'expected [\"8.8.8.8\", \"1.1.1.1\"]'"},
      {"name": "Empty list", "assertCode": "assert public_ips([]) == [], 'an empty list gives an empty list'"},
      {"name": "Names ports", "assertCode": "assert port_names([22, 80, 9999], {22: 'ssh', 80: 'http'}) == {22: 'ssh', 80: 'http', 9999: 'unknown'}, 'expected {22: \"ssh\", 80: \"http\", 9999: \"unknown\"}'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert public_ips([\"10.1.1.1\"]) == []\nassert port_names([], {}) == {}"}
    ],
    "mustUse": [{"pattern": r"\[[^\]]*\bfor\b[^\]]*\]", "message": "Use a list comprehension: [ip for ip in ips if ...]"},
                {"pattern": r"\{[^}]*:[^}]*\bfor\b[^}]*\}", "message": "Use a dict comprehension: {port: ... for port in ports}"}],
    "hints": [
      "Start with: return [ip for ip in ips if ...]",
      "The condition is: not (ip.startswith(\"10.\") or ip.startswith(\"192.168.\"))",
      "return {p: names.get(p, \"unknown\") for p in ports}"
    ],
    "solution": """
def public_ips(ips):
    return [ip for ip in ips if not (ip.startswith("10.") or ip.startswith("192.168."))]

def port_names(ports, names):
    return {p: names.get(p, "unknown") for p in ports}
"""
   }
  },
  {
   "id": "py-sorting", "title": "Sorting with key & lambda", "minutes": 9, "xp": 35,
   "skills": ["Lists", "Functions"],
   "summary": "Sort anything by any rule, and rank things to find the worst.",
   "sections": [
    text("""
`sorted(items)` sorts in natural order (numbers small to big, strings A to Z). Add `reverse=True` for the opposite.

The real power is `key=`: a function that tells `sorted` **what to compare**. Python calls it on each item and sorts by the results.
"""),
    code("""
words = ["banana", "Kiwi", "apple"]
print(sorted(words))                  # capitals sort first!
print(sorted(words, key=str.lower))   # case-insensitive
print(sorted(words, key=len))         # by length
"""),
    text("""
A **lambda** is a tiny, unnamed function written inline: `lambda x: x * 2` is the same as `def f(x): return x * 2`. It's perfect for `key=`.
"""),
    code("""
alerts = [("brute force", 7), ("malware", 9), ("scan", 3)]
by_severity = sorted(alerts, key=lambda a: a[1], reverse=True)
print(by_severity)
print("Worst:", max(alerts, key=lambda a: a[1])[0])

counts = {"1.1.1.1": 4, "9.9.9.9": 12, "5.5.5.5": 7}
top = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:2]
print(top)
"""),
    text("""
To sort by two things, return a **tuple** from the key. To sort by highest count, then name A to Z, use `key=lambda kv: (-kv[1], kv[0])`. The minus sign flips the number order.
"""),
    quiz("What does sorted([\"bb\", \"a\", \"ccc\"], key=len, reverse=True) return?", ["['a', 'bb', 'ccc']", "['ccc', 'bb', 'a']", "['bb', 'a', 'ccc']"], 1,
         "key=len compares lengths (2, 1, 3), and reverse=True puts the biggest first."),
   ],
   "career": {
    "cyber": "Triage is ranking: sort hosts by number of critical CVEs, sort alerts by severity then time, find the top 10 talkers in network traffic. \"Show me the worst first\" is the most common question in a SOC.",
    "software": "Leaderboards, \"sort by price\" buttons and newest-first feeds are all key-based sorting.",
    "data": "Ranking and top-N queries are everyday analysis. pandas' sort_values works the same way.",
    "it": "Find the 5 biggest folders or the servers with the least free disk space.",
    "general": "key= and lambda let you sort by any rule you can describe."
   },
   "challenge": {
    "prompt": "`vulns` is a list of `(host, cvss_score)` tuples.\n\nWrite `top_risks(vulns, n)` that returns the `n` tuples with the **highest** scores, highest first. When scores tie, put hosts in **alphabetical** order.",
    "starterCode": "def top_risks(vulns, n):\n    pass\n\nvulns = [(\"web01\", 7.5), (\"db01\", 9.8), (\"mail\", 5.3), (\"app02\", 9.8), (\"dns\", 4.0)]\nprint(top_risks(vulns, 3))\n",
    "tests": [
      {"name": "Top 3", "expectedOutput": "[('app02', 9.8), ('db01', 9.8), ('web01', 7.5)]\n"},
      {"name": "Top 1", "assertCode": "assert top_risks([('a', 1.0), ('b', 2.0)], 1) == [('b', 2.0)], 'the highest score comes first'"},
      {"name": "n bigger than the list", "assertCode": "assert top_risks([('a', 1.0)], 5) == [('a', 1.0)], 'asking for more than exist returns them all'"},
      {"name": "Ties (hidden)", "hidden": True, "assertCode": "assert top_risks([('z', 5.0), ('m', 5.0), ('a', 5.0)], 2) == [('a', 5.0), ('m', 5.0)]"}
    ],
    "mustUse": [{"pattern": r"\blambda\b|key\s*=", "message": "Use sorted(..., key=...)"}],
    "hints": [
      "sorted(vulns, key=lambda v: ...) and then slice the first n with [:n].",
      "Return a tuple from the key: score first (negated, so highest comes first), then host.",
      "return sorted(vulns, key=lambda v: (-v[1], v[0]))[:n]"
    ],
    "solution": """
def top_risks(vulns, n):
    return sorted(vulns, key=lambda v: (-v[1], v[0]))[:n]

vulns = [("web01", 7.5), ("db01", 9.8), ("mail", 5.3), ("app02", 9.8), ("dns", 4.0)]
print(top_risks(vulns, 3))
"""
   }
  },
  {
   "id": "py-nested-data", "title": "Nested Data (JSON-shaped)", "minutes": 11, "xp": 40,
   "skills": ["Dictionaries", "Lists"],
   "summary": "Work with lists of dictionaries, the shape of almost every API.",
   "sections": [
    text("""
Real data is **nested**: a list of records, where each record is a dictionary, and some values are lists or dicts themselves. This is exactly the shape of **JSON**, the format almost every web API and security tool uses.
"""),
    code("""
hosts = [
    {"ip": "10.0.0.5", "os": "linux", "ports": [22, 80]},
    {"ip": "10.0.0.9", "os": "windows", "ports": [135, 445, 3389]},
    {"ip": "10.0.0.12", "os": "linux", "ports": []},
]
print(hosts[1]["ip"])
print(hosts[1]["ports"][-1])
for h in hosts:
    print(f"{h['ip']} ({h['os']}): {len(h['ports'])} open")
"""),
    text("""
Read nested access **left to right**: `hosts[1]` is the second dict, `["ports"]` is its list, and `[-1]` is that list's last item.

Common moves with nested data:
- **filter** records: `[h for h in hosts if h["os"] == "linux"]`
- **pull out** one field: `[h["ip"] for h in hosts]`
- **group**: a dict whose values are lists
"""),
    code("""
hosts = [
    {"ip": "10.0.0.5", "os": "linux"},
    {"ip": "10.0.0.9", "os": "windows"},
    {"ip": "10.0.0.12", "os": "linux"},
]
by_os = {}
for h in hosts:
    by_os.setdefault(h["os"], []).append(h["ip"])
print(by_os)
""", "setdefault(key, []) returns the list for key, creating an empty one the first time."),
    quiz("Given event = {\"user\": {\"name\": \"ana\", \"roles\": [\"dev\", \"admin\"]}}, how do you get \"admin\"?",
         ["event[\"roles\"][1]", "event[\"user\"][\"roles\"][1]", "event.user.roles[1]"], 1,
         "Go one level at a time: event[\"user\"] is the inner dict, [\"roles\"] is its list, and [1] is the second role."),
   ],
   "career": {
    "cyber": "Security APIs (VirusTotal, Shodan, EDR consoles, cloud audit logs like AWS CloudTrail) all return nested JSON. Pulling the one field you need out of a deeply nested alert is a daily task for SOC analysts and detection engineers.",
    "software": "Every web API sends and receives nested JSON. Navigating it confidently is a core developer skill.",
    "data": "Before data becomes a neat table, it's often nested JSON that you flatten into rows.",
    "it": "Cloud and config tools (Azure, AWS, Kubernetes) describe everything as nested JSON or YAML.",
    "general": "Lists of dictionaries are how most real-world data looks inside a program."
   },
   "challenge": {
    "prompt": "`hosts` is a list of dicts like the example. Write two functions:\n\n1. `exposed(hosts, port)` returns the **IPs** of hosts that have `port` in their `\"ports\"` list.\n2. `group_by_os(hosts)` returns a dict mapping each OS to a **list of IPs**, in the order they appear.",
    "starterCode": "hosts = [\n    {\"ip\": \"10.0.0.5\", \"os\": \"linux\", \"ports\": [22, 80]},\n    {\"ip\": \"10.0.0.9\", \"os\": \"windows\", \"ports\": [135, 445, 3389]},\n    {\"ip\": \"10.0.0.12\", \"os\": \"linux\", \"ports\": []},\n    {\"ip\": \"10.0.0.20\", \"os\": \"windows\", \"ports\": [3389]},\n]\n\ndef exposed(hosts, port):\n    pass\n\ndef group_by_os(hosts):\n    pass\n",
    "tests": [
      {"name": "RDP exposed", "assertCode": "assert exposed(hosts, 3389) == ['10.0.0.9', '10.0.0.20'], 'two hosts have 3389 open'"},
      {"name": "Nobody exposed", "assertCode": "assert exposed(hosts, 23) == [], 'no host has 23 open'"},
      {"name": "Grouped", "assertCode": "assert group_by_os(hosts) == {'linux': ['10.0.0.5', '10.0.0.12'], 'windows': ['10.0.0.9', '10.0.0.20']}, 'group the IPs by OS'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert group_by_os([]) == {}\nassert exposed([{'ip': 'x', 'os': 'mac', 'ports': [22]}], 22) == ['x']"}
    ],
    "hints": [
      "exposed: return [h[\"ip\"] for h in hosts if port in h[\"ports\"]]",
      "group_by_os: start with groups = {} and loop over hosts.",
      "groups.setdefault(h[\"os\"], []).append(h[\"ip\"]), then return groups."
    ],
    "solution": """
hosts = [
    {"ip": "10.0.0.5", "os": "linux", "ports": [22, 80]},
    {"ip": "10.0.0.9", "os": "windows", "ports": [135, 445, 3389]},
    {"ip": "10.0.0.12", "os": "linux", "ports": []},
    {"ip": "10.0.0.20", "os": "windows", "ports": [3389]},
]

def exposed(hosts, port):
    return [h["ip"] for h in hosts if port in h["ports"]]

def group_by_os(hosts):
    groups = {}
    for h in hosts:
        groups.setdefault(h["os"], []).append(h["ip"])
    return groups
"""
   },
   "stretch": {
    "prompt": "**Stretch:** Alerts arrive nested. Write `flatten(alert)` that turns\n\n`{\"id\": 7, \"src\": {\"ip\": \"1.2.3.4\", \"port\": 51000}, \"rule\": {\"name\": \"SSH brute force\", \"severity\": 8}}`\n\ninto one flat dict with joined keys:\n\n`{\"id\": 7, \"src.ip\": \"1.2.3.4\", \"src.port\": 51000, \"rule.name\": \"SSH brute force\", \"rule.severity\": 8}`\n\nIt must work for **any depth** of nesting (hint: a function that calls itself).",
    "starterCode": "def flatten(d, prefix=\"\"):\n    out = {}\n    # your code here\n    return out\n",
    "tests": [
      {"name": "One level", "assertCode": "a = {'id': 7, 'src': {'ip': '1.2.3.4', 'port': 51000}}\nassert flatten(a) == {'id': 7, 'src.ip': '1.2.3.4', 'src.port': 51000}, 'flatten one level of nesting'"},
      {"name": "Already flat", "assertCode": "assert flatten({'a': 1}) == {'a': 1}, 'a flat dict stays the same'"},
      {"name": "Deep", "assertCode": "assert flatten({'a': {'b': {'c': 1}}, 'd': 2}) == {'a.b.c': 1, 'd': 2}, 'works at any depth'"}
    ],
    "hints": [
      "Loop with for key, value in d.items(): and build the full key: full = prefix + key if there's no prefix yet, otherwise prefix + \".\" + key.",
      "If value is a dict (isinstance(value, dict)), flatten it with the full key as the new prefix and merge the result into out using out.update(...).",
      "Otherwise, out[full] = value."
    ],
    "solution": """
def flatten(d, prefix=""):
    out = {}
    for key, value in d.items():
        full = key if prefix == "" else prefix + "." + key
        if isinstance(value, dict):
            out.update(flatten(value, full))
        else:
            out[full] = value
    return out
"""
   }
  },
  {
   "id": "py-func-args", "title": "Flexible Function Arguments", "minutes": 9, "xp": 35,
   "skills": ["Functions"],
   "summary": "Defaults, keyword arguments and *args.",
   "sections": [
    text("""
You can pass arguments **by name** (keyword arguments). It makes calls easier to read, and the order no longer matters:
"""),
    code("""
def connect(host, port=22, timeout=5):
    return f"connecting to {host}:{port} (timeout {timeout}s)"

print(connect("10.0.0.5"))
print(connect("10.0.0.5", 443))
print(connect("10.0.0.5", timeout=30))
print(connect(port=8080, host="example.com"))
"""),
    text("""
`*args` collects **any number** of extra positional arguments into a tuple. `**kwargs` collects extra keyword arguments into a dict. You'll see these constantly in libraries.
"""),
    code("""
def log(level, *messages, sep=" | "):
    print(f"[{level}] " + sep.join(messages))

log("INFO", "service started")
log("WARN", "disk 91%", "cpu 88%", "mem 70%")

def tag(**fields):
    return ", ".join(f"{k}={v}" for k, v in fields.items())

print(tag(user="ana", action="login", ok=True))
"""),
    text("""
**A classic bug to avoid:** never use a mutable default like `def add(item, bucket=[])`. That list is created once and **shared between calls**. Use `bucket=None`, then create a new list inside the function.
"""),
    code("""
def add_bad(item, bucket=[]):
    bucket.append(item)
    return bucket

print(add_bad("a"))
print(add_bad("b"))   # surprise! ['a', 'b']

def add_good(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket

print(add_good("a"))
print(add_good("b"))
"""),
    quiz("def f(a, b=2, c=3): return a + b + c\n\nWhat is f(1, c=10)?", ["16", "13", "6"], 1,
         "a=1, b keeps its default of 2, and c=10. 1 + 2 + 10 = 13."),
   ],
   "career": {
    "cyber": "Security tools expose options as keyword arguments (timeout=, retries=, verify=False). Spotting verify=False in someone's requests.get() call, which turns off TLS certificate checking, is a real finding in code reviews.",
    "software": "Well-designed APIs use sensible defaults and keyword arguments so the common case is simple.",
    "data": "Data libraries are full of keyword arguments: read_csv(path, sep=\";\", header=None) and so on.",
    "it": "Automation scripts take optional settings (dry_run=True, verbose=False) as keyword arguments.",
    "general": "Knowing how arguments work lets you read and use almost any library."
   },
   "challenge": {
    "prompt": "Write `build_rule(action, *ports, proto=\"tcp\")` that returns a firewall rule string.\n\n`build_rule(\"allow\", 80, 443)` returns `\"allow tcp 80,443\"`\n`build_rule(\"deny\", 53, proto=\"udp\")` returns `\"deny udp 53\"`\n`build_rule(\"deny\")` (no ports) returns `\"deny tcp any\"`",
    "starterCode": "def build_rule(action, *ports, proto=\"tcp\"):\n    pass\n",
    "tests": [
      {"name": "Two ports", "assertCode": "assert build_rule('allow', 80, 443) == 'allow tcp 80,443', 'expected \"allow tcp 80,443\"'"},
      {"name": "UDP", "assertCode": "assert build_rule('deny', 53, proto='udp') == 'deny udp 53', 'expected \"deny udp 53\"'"},
      {"name": "No ports", "assertCode": "assert build_rule('deny') == 'deny tcp any', 'with no ports, use \"any\"'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert build_rule('allow', 1, 2, 3, proto='udp') == 'allow udp 1,2,3'"}
    ],
    "hints": [
      "ports is a tuple of numbers. Turn each into a string to join them: \",\".join(str(p) for p in ports)",
      "If ports is empty (if not ports:), use \"any\" instead.",
      "return f\"{action} {proto} {port_text}\""
    ],
    "solution": """
def build_rule(action, *ports, proto="tcp"):
    if ports:
        port_text = ",".join(str(p) for p in ports)
    else:
        port_text = "any"
    return f"{action} {proto} {port_text}"
"""
   }
  },
  {
   "id": "py-zip-enumerate", "title": "zip, enumerate & friends", "minutes": 8, "xp": 35,
   "skills": ["Loops", "Lists"],
   "summary": "Loop over several lists at once, with positions.",
   "sections": [
    text("""
- `enumerate(items, start=1)` gives `(position, item)` pairs.
- `zip(a, b)` pairs up items from two (or more) lists, and stops at the shortest.
- `any(...)` / `all(...)` ask whether at least one, or every, item is True.
"""),
    code("""
names = ["web01", "db01", "mail01"]
cpu = [35, 92, 60]
for i, (name, c) in enumerate(zip(names, cpu), start=1):
    flag = " <-- HIGH" if c > 90 else ""
    print(f"{i}. {name}: {c}%{flag}")

print(dict(zip(names, cpu)))
print(any(c > 90 for c in cpu), all(c > 10 for c in cpu))
"""),
    text("""
`zip` is also great for comparing two sequences position by position, such as two versions of a config, or a received checksum against an expected one.
"""),
    code("""
expected = ["root", "daemon", "bin", "sys"]
actual   = ["root", "daemon", "backdoor", "sys"]
for line_no, (e, a) in enumerate(zip(expected, actual), start=1):
    if e != a:
        print(f"Line {line_no}: expected {e!r}, found {a!r}")
""", "!r shows the value with quotes, which is handy for spotting spaces."),
    quiz("What is list(zip([1, 2, 3], [\"a\", \"b\"]))?", ["[(1, 'a'), (2, 'b'), (3, None)]", "[(1, 'a'), (2, 'b')]", "An error"], 1,
         "zip stops at the shortest input, so the 3 has no partner and is dropped."),
   ],
   "career": {
    "cyber": "File integrity monitoring and config drift detection compare an expected baseline to what's actually there, line by line. That's zip plus enumerate. It's how you spot a sneaky new account in /etc/passwd or a changed firewall rule.",
    "software": "Pairing labels with values, or comparing expected and actual results in tests, uses zip constantly.",
    "data": "Combining columns into rows, and numbering rows, are everyday zip and enumerate jobs.",
    "it": "Compare two servers' package lists or settings to find differences.",
    "general": "These built-ins replace a lot of clumsy index-counting code."
   },
   "challenge": {
    "prompt": "Write `diff_lines(old, new)` that compares two lists of strings **position by position** and returns a list of messages for each line that changed, numbered from 1:\n\n`\"line 3: 'bin' -> 'backdoor'\"`\n\nIf `new` is longer, report each extra line as `\"line 5: added 'evil'\"`.",
    "starterCode": "def diff_lines(old, new):\n    changes = []\n    # your code here\n    return changes\n",
    "tests": [
      {"name": "One change", "assertCode": "assert diff_lines(['a', 'b', 'c'], ['a', 'x', 'c']) == [\"line 2: 'b' -> 'x'\"], \"expected [\\\"line 2: 'b' -> 'x'\\\"]\""},
      {"name": "No changes", "assertCode": "assert diff_lines(['a'], ['a']) == [], 'identical lists have no changes'"},
      {"name": "Added lines", "assertCode": "assert diff_lines(['a'], ['a', 'evil', 'worse']) == [\"line 2: added 'evil'\", \"line 3: added 'worse'\"], 'report extra lines as added'"},
      {"name": "Both (hidden)", "hidden": True, "assertCode": "assert diff_lines(['root', 'bin'], ['root', 'backdoor', 'x']) == [\"line 2: 'bin' -> 'backdoor'\", \"line 3: added 'x'\"]"}
    ],
    "mustUse": [{"pattern": r"\bzip\s*\(", "message": "Use zip() to compare the lines."}],
    "hints": [
      "for i, (o, n) in enumerate(zip(old, new), start=1): if o != n, append a message.",
      "Use f\"line {i}: {o!r} -> {n!r}\". !r adds the quotes for you.",
      "For extras: for i in range(len(old), len(new)): the line number is i + 1 and the text is new[i]."
    ],
    "solution": """
def diff_lines(old, new):
    changes = []
    for i, (o, n) in enumerate(zip(old, new), start=1):
        if o != n:
            changes.append(f"line {i}: {o!r} -> {n!r}")
    for i in range(len(old), len(new)):
        changes.append(f"line {i + 1}: added {new[i]!r}")
    return changes
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 9 ───────────────────────────────
{
 "id": "u9", "title": "Think Like a Programmer", "icon": "brain.head.profile",
 "summary": "Debugging, testing, recursion and classic algorithms.",
 "lessons": [
  {
   "id": "py-debugging", "title": "Debugging Like a Pro", "minutes": 12, "xp": 40,
   "skills": ["Errors", "Problem solving"],
   "summary": "Find and fix bugs methodically instead of guessing.",
   "sections": [
    text("""
Every programmer writes bugs. Good programmers find them fast, and it's a skill you can learn:

1. **Reproduce it.** Find an input that makes it fail every time.
2. **Read the error.** The last line says *what* went wrong, and the line number says *where*.
3. **Check your assumptions.** Print the values right before the failure. Is the variable what you think it is? Is it the type you think it is?
4. **Shrink the problem.** Test the smallest piece that still fails.
5. **Fix one thing at a time**, then re-run.
"""),
    code("""
def average(nums):
    total = 0
    for n in nums:
        total += n
    print("DEBUG total:", total, "count:", len(nums))   # check assumptions
    return total / len(nums)

print(average([4, 8, 6]))
""", "A temporary DEBUG print is the oldest and still one of the best tools there is."),
    text("""
**Logic bugs** are trickier than crashes: the code runs but gives the wrong answer. The usual suspects:
- **Off-by-one:** `range(1, n)` stops before `n`.
- **Wrong comparison:** `>` where you meant `>=`.
- **Indentation:** a `return` inside the loop ends the function on the first pass.
- **Reset in the wrong place:** a counter set to 0 *inside* a loop.
- **Comparing different types:** `"5" == 5` is False.
"""),
    code("""
def count_admins(users):
    for u in users:
        count = 0            # BUG: resets every pass
        if u == "admin":
            count += 1
    return count

print(count_admins(["admin", "ana", "admin"]))   # should be 2
"""),
    quiz("A function that should return the sum of a list always returns just the first item. What's the most likely cause?",
         ["The list is empty", "The return is indented inside the for loop", "sum() is broken"], 1,
         "If return sits inside the loop, the function ends during the first pass."),
   ],
   "career": {
    "cyber": "Debugging and security research are the same skill: form a hypothesis, test it, observe, narrow down. Exploit development, malware analysis and incident response all come down to methodical debugging, often of code someone else wrote.",
    "software": "Developers spend more time debugging than writing new code. A methodical approach is what separates seniors from juniors.",
    "data": "Wrong numbers in a report are logic bugs. Checking assumptions with prints and small samples catches them.",
    "it": "Troubleshooting a broken server uses the same steps: reproduce, read the logs, check assumptions, change one thing.",
    "general": "Debugging is problem solving. It's useful far beyond code."
   },
   "challenge": {
    "prompt": "This function should return how many failed logins each user has, but **only** for users with **3 or more** failures. It has **three bugs**. Find and fix them all.\n\n`flag_users([\"ana:fail\", \"ana:fail\", \"ben:ok\", \"ana:fail\", \"cy:fail\"])` should return `{\"ana\": 3}`.",
    "starterCode": "def flag_users(events):\n    counts = {}\n    for e in events:\n        user, result = e.split(\":\")\n        if result == \"fail\":\n            counts[user] = counts.get(user, 1) + 1\n    flagged = {}\n    for user, n in counts.items():\n        if n > 3:\n            flagged[user] = n\n        return flagged\n",
    "tests": [
      {"name": "The example", "assertCode": "assert flag_users(['ana:fail', 'ana:fail', 'ben:ok', 'ana:fail', 'cy:fail']) == {'ana': 3}, 'expected {\"ana\": 3}'"},
      {"name": "Several flagged users", "assertCode": "ev = ['a:fail'] * 4 + ['b:fail'] * 3 + ['c:fail'] * 2\nassert flag_users(ev) == {'a': 4, 'b': 3}, 'a has 4 and b has 3, so both are flagged'"},
      {"name": "Nobody flagged", "assertCode": "assert flag_users(['x:ok', 'y:fail']) == {}, 'nobody reaches 3, so return {}'"},
      {"name": "Order doesn't hide users (hidden)", "hidden": True, "assertCode": "ev = ['low:fail', 'hi:fail', 'hi:fail', 'hi:fail']\nassert flag_users(ev) == {'hi': 3}"}
    ],
    "hints": [
      "Bug 1 is in the counting line. What should a user's count start at before their first failure?",
      "Bug 2: \"3 or more\" isn't what n > 3 checks.",
      "Bug 3: look at how far return is indented. It ends the function during the first pass of the loop."
    ],
    "solution": """
def flag_users(events):
    counts = {}
    for e in events:
        user, result = e.split(":")
        if result == "fail":
            counts[user] = counts.get(user, 0) + 1
    flagged = {}
    for user, n in counts.items():
        if n >= 3:
            flagged[user] = n
    return flagged
"""
   }
  },
  {
   "id": "py-testing", "title": "Testing with assert", "minutes": 10, "xp": 40,
   "skills": ["Errors", "Problem solving"],
   "summary": "Prove your code works, especially at the edges.",
   "sections": [
    text("""
`assert condition, "message"` does nothing if the condition is True, and stops with an `AssertionError` if it's False. It's the simplest way to **test** your code. (This app checks your challenges with asserts too!)
"""),
    code("""
def clamp(n, low, high):
    return max(low, min(n, high))

assert clamp(5, 0, 10) == 5
assert clamp(-3, 0, 10) == 0, "below the range should become low"
assert clamp(99, 0, 10) == 10
print("all tests passed")
"""),
    text("""
The bugs hide at the **edges**. When you test a function, try:
- **empty** input: `""`, `[]`, `{}`
- **one** item
- **boundaries:** exactly the limit, one below, one above
- **weird but valid** input: uppercase, extra spaces, negative numbers
- **invalid** input: does it fail the way you intended?

Writing tests *before* the code (called **test-driven development**) forces you to decide exactly what "correct" means.
"""),
    quiz("You wrote is_adult(age) returning age >= 18. Which test catches the most common bug?", ["is_adult(30)", "is_adult(18)", "is_adult(5)"], 1,
         "18 is the boundary. Writing > instead of >= only shows up there."),
   ],
   "career": {
    "cyber": "Attackers live at the edges: empty passwords, negative lengths, huge inputs, odd Unicode. Thinking in edge cases is exactly how penetration testers and bug bounty hunters find vulnerabilities, and how defenders write validation that holds up.",
    "software": "Automated tests (pytest, unit tests) are standard in professional software. Code without tests rarely makes it through review.",
    "data": "Asserting your data's shape (no missing IDs, totals add up) catches silent errors before they reach a report.",
    "it": "Testing scripts against edge cases (an empty folder, a server that's down) keeps automation from breaking things.",
    "general": "Tests turn \"I think it works\" into \"I know it works\"."
   },
   "challenge": {
    "prompt": "Write `valid_username(name)` that returns `True` only if **all** of these hold:\n- 3 to 16 characters long (inclusive)\n- only lowercase letters, digits and underscores\n- starts with a letter\n\nThe tests probe the edges, so think about each rule's boundary before you check.",
    "starterCode": "def valid_username(name):\n    pass\n\n# Write a few asserts of your own here to test it!\n",
    "tests": [
      {"name": "Normal names", "assertCode": "assert valid_username('ana_99') == True, 'ana_99 is valid'\nassert valid_username('bob') == True, 'bob is valid'"},
      {"name": "Length boundaries", "assertCode": "assert valid_username('ab') == False, '2 characters is too short'\nassert valid_username('abc') == True, '3 characters is fine'\nassert valid_username('a' * 16) == True, '16 characters is fine'\nassert valid_username('a' * 17) == False, '17 characters is too long'"},
      {"name": "Bad characters", "assertCode": "assert valid_username('Ana') == False, 'uppercase is not allowed'\nassert valid_username('ana-b') == False, 'a hyphen is not allowed'\nassert valid_username('ana b') == False, 'a space is not allowed'"},
      {"name": "Must start with a letter", "assertCode": "assert valid_username('9lives') == False, 'cannot start with a digit'\nassert valid_username('_ana') == False, 'cannot start with an underscore'"},
      {"name": "Empty (hidden)", "hidden": True, "assertCode": "assert valid_username('') == False\nassert valid_username('a1_') == True"}
    ],
    "hints": [
      "Check the length first: if not 3 <= len(name) <= 16: return False. That also protects name[0] from crashing on \"\".",
      "Check the first character: \"a\" <= name[0] <= \"z\".",
      "Check every character: allowed = \"abcdefghijklmnopqrstuvwxyz0123456789_\" and all(ch in allowed for ch in name)"
    ],
    "solution": """
def valid_username(name):
    if not 3 <= len(name) <= 16:
        return False
    if not ("a" <= name[0] <= "z"):
        return False
    allowed = "abcdefghijklmnopqrstuvwxyz0123456789_"
    return all(ch in allowed for ch in name)

assert valid_username("ana_99")
assert not valid_username("ab")
"""
   }
  },
  {
   "id": "py-recursion", "title": "Recursion", "minutes": 11, "xp": 40,
   "skills": ["Functions", "Problem solving"],
   "summary": "Functions that call themselves, for problems shaped like trees.",
   "sections": [
    text("""
A **recursive** function solves a problem by calling **itself** on a smaller piece of it. Every recursive function needs:

1. a **base case**: a simple input it answers directly, without recursing
2. a **recursive case**: break the problem down and call itself on the smaller part

Forget the base case and it never stops (a `RecursionError`).
"""),
    code("""
def countdown(n):
    if n == 0:              # base case
        print("Go!")
        return
    print(n)
    countdown(n - 1)        # smaller problem

countdown(3)

def total(nums):
    if not nums:
        return 0
    return nums[0] + total(nums[1:])

print(total([5, 10, 20]))
"""),
    text("""
Recursion shines on **nested, tree-shaped** data: folders inside folders, menus inside menus, JSON inside JSON, a network of systems where each one links to others.
"""),
    code("""
tree = {"name": "/", "children": [
    {"name": "etc", "children": [{"name": "passwd", "children": []}]},
    {"name": "tmp", "children": [{"name": "x.sh", "children": []}, {"name": "y.sh", "children": []}]},
]}

def count_files(node):
    if not node["children"]:
        return 1
    return sum(count_files(c) for c in node["children"])

print(count_files(tree))
"""),
    quiz("What happens if a recursive function has no base case?", ["It returns None", "It calls itself until Python stops it with a RecursionError", "It runs once"], 1,
         "Without a stopping point it keeps calling itself until it hits Python's recursion limit."),
   ],
   "career": {
    "cyber": "Attack-path analysis is recursion: if I own this machine, what else can I reach from it, and from those? Tools like BloodHound map Active Directory this way. Walking a file system to hunt for malware, or unpacking nested archives, is recursive too.",
    "software": "Parsers, file explorers, UI component trees and many algorithms are naturally recursive.",
    "data": "Tree-based models (decision trees) and nested data processing use recursion.",
    "it": "Walking directory trees to find large or old files is the classic sysadmin recursion.",
    "general": "Recursion is a new way of thinking: solve a small version, and trust it to handle the rest."
   },
   "challenge": {
    "prompt": "A file tree is a dict: `{\"name\": ..., \"size\": ..., \"children\": [...]}`. Folders have children, and files have an empty list.\n\nWrite **recursive** functions:\n1. `total_size(node)` returns the sum of `size` for the node and everything under it.\n2. `find(node, ext)` returns a list of names ending with `ext`, anywhere in the tree, in top-to-bottom order.",
    "starterCode": "tree = {\"name\": \"home\", \"size\": 0, \"children\": [\n    {\"name\": \"notes.txt\", \"size\": 4, \"children\": []},\n    {\"name\": \"tools\", \"size\": 0, \"children\": [\n        {\"name\": \"scan.py\", \"size\": 10, \"children\": []},\n        {\"name\": \"old\", \"size\": 0, \"children\": [\n            {\"name\": \"payload.py\", \"size\": 30, \"children\": []}\n        ]}\n    ]}\n]}\n\ndef total_size(node):\n    pass\n\ndef find(node, ext):\n    pass\n",
    "tests": [
      {"name": "Total size", "assertCode": "assert total_size(tree) == 44, 'the sizes add up to 44'"},
      {"name": "Find .py files", "assertCode": "assert find(tree, '.py') == ['scan.py', 'payload.py'], 'finds .py files at every depth'"},
      {"name": "Single file", "assertCode": "leaf = {'name': 'a.txt', 'size': 7, 'children': []}\nassert total_size(leaf) == 7, 'a single file is just its own size'\nassert find(leaf, '.txt') == ['a.txt'], 'a single matching file returns its own name'"},
      {"name": "Nothing found (hidden)", "hidden": True, "assertCode": "assert find(tree, '.exe') == []"}
    ],
    "mustNotUse": [{"pattern": r"\bwhile\b", "message": "Solve this one with recursion, not a while loop."}],
    "hints": [
      "total_size: start with node[\"size\"], then add total_size(child) for every child.",
      "find: start with result = [node[\"name\"]] if the name ends with ext, otherwise [].",
      "Then for each child: result.extend(find(child, ext)). Return result."
    ],
    "solution": """
tree = {"name": "home", "size": 0, "children": [
    {"name": "notes.txt", "size": 4, "children": []},
    {"name": "tools", "size": 0, "children": [
        {"name": "scan.py", "size": 10, "children": []},
        {"name": "old", "size": 0, "children": [
            {"name": "payload.py", "size": 30, "children": []}
        ]}
    ]}
]}

def total_size(node):
    return node["size"] + sum(total_size(c) for c in node["children"])

def find(node, ext):
    result = [node["name"]] if node["name"].endswith(ext) else []
    for child in node["children"]:
        result.extend(find(child, ext))
    return result
"""
   }
  },
  {
   "id": "py-searching", "title": "Searching: Linear vs Binary", "minutes": 11, "xp": 40,
   "skills": ["Problem solving", "Lists"],
   "summary": "Your first real algorithm, and why speed matters.",
   "sections": [
    text("""
How do you find something in a list?

**Linear search** checks every item, one by one. For a million items, that's up to a million checks.

**Binary search** works on **sorted** data. Check the middle: if the target is smaller, throw away the right half, otherwise the left half. Repeat. For a million items, that's at most about **20 checks**.
"""),
    code("""
def binary_search(items, target):
    low, high = 0, len(items) - 1
    steps = 0
    while low <= high:
        steps += 1
        mid = (low + high) // 2
        if items[mid] == target:
            return mid, steps
        elif items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, steps

nums = list(range(0, 1000000, 3))
print(len(nums), "items")
print(binary_search(nums, 299997))
"""),
    text("""
This is the idea behind **Big-O notation**, a way to describe how work grows as data grows:
- **O(n):** linear. Twice the data, twice the work.
- **O(log n):** binary search. Twice the data, *one* more step.
- **O(1):** constant. A dict or set lookup is (nearly) instant at any size.

That's why `x in some_set` is much faster than `x in some_list` for big data.
"""),
    quiz("Roughly how many steps does binary search need for about 1,000,000 sorted items?", ["About 20", "About 1,000", "About 500,000"], 0,
         "Each step halves the remaining items. 2 to the power 20 is about a million, so about 20 halvings."),
   ],
   "career": {
    "cyber": "Checking millions of IPs against a threat-intel blocklist, or hashes against a malware database, has to be fast. Using a set (O(1)) instead of a list (O(n)) can turn hours into seconds. Big-O also comes up in job interviews, and in reasoning about how long password cracking takes.",
    "software": "Algorithms and Big-O are core interview topics, and they decide whether an app is fast or painfully slow.",
    "data": "Choosing the right structure and algorithm decides whether an analysis takes seconds or hours on big data.",
    "it": "Knowing what slows down at scale helps you diagnose sluggish scripts and databases.",
    "general": "Thinking about how work grows with input size is one of computer science's most useful ideas."
   },
   "challenge": {
    "prompt": "Write `binary_search(items, target)` that returns the **index** of `target` in the sorted list `items`, or `-1` if it's not there.\n\nUse the halving method, **not** `.index()`, `in`, or a loop over every item.",
    "starterCode": "def binary_search(items, target):\n    low = 0\n    high = len(items) - 1\n    # your code here\n    return -1\n",
    "tests": [
      {"name": "Finds items", "assertCode": "a = [2, 5, 8, 12, 16, 23, 38]\nassert binary_search(a, 23) == 5, '23 is at index 5'\nassert binary_search(a, 2) == 0, 'the first item is at index 0'\nassert binary_search(a, 38) == 6, 'the last item is at index 6'"},
      {"name": "Missing item", "assertCode": "assert binary_search([1, 3, 5], 4) == -1, '4 is not in the list'"},
      {"name": "Empty list", "assertCode": "assert binary_search([], 1) == -1, 'an empty list contains nothing'"},
      {"name": "Big list, fast (hidden)", "hidden": True, "assertCode": "big = list(range(0, 3000000, 2))\nassert binary_search(big, 2999998) == 1499999\nassert binary_search(big, 7) == -1"}
    ],
    "mustUse": [{"pattern": r"\bwhile\b", "message": "Use a while loop that narrows low and high."}],
    "mustNotUse": [{"pattern": r"\.index\s*\(", "message": "Don't use .index(). Write the search yourself."},
                   {"pattern": r"\bfor\b", "message": "Don't loop over every item. Halve the range instead."}],
    "hints": [
      "Loop while low <= high. Compute mid = (low + high) // 2.",
      "If items[mid] == target, return mid. If items[mid] < target, the target is to the right: low = mid + 1.",
      "Otherwise high = mid - 1. If the loop ends, return -1."
    ],
    "solution": """
def binary_search(items, target):
    low = 0
    high = len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        elif items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
"""
   }
  },
  {
   "id": "py-frequency", "title": "Counting & Frequency Analysis", "minutes": 11, "xp": 45,
   "skills": ["Dictionaries", "Problem solving", "Modules"],
   "summary": "Counter, most_common, and breaking ciphers with statistics.",
   "sections": [
    text("""
Counting things is so common that Python has a tool for it: `collections.Counter`. It's a dictionary that counts.
"""),
    code("""
from collections import Counter

ips = ["1.1.1.1", "2.2.2.2", "1.1.1.1", "3.3.3.3", "1.1.1.1", "2.2.2.2"]
c = Counter(ips)
print(c)
print(c["1.1.1.1"])
print(c.most_common(2))
print(Counter("hello world").most_common(3))
"""),
    text("""
**Frequency analysis** is a classic cryptanalysis trick. In English, `e` is the most common letter (then `t`, `a`, `o`...). In a Caesar-encrypted message, the most common letter is *probably* `e` shifted, so you can work out the key without trying all 26.

The same idea, "what's normal, and what stands out?", powers anomaly detection: an IP that suddenly makes 1000 times more requests than usual stands out.
"""),
    code("""
from collections import Counter
cipher = "wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj dqg wkhq vohhsv"
letters = [ch for ch in cipher if ch.isalpha()]
top_letter = Counter(letters).most_common(1)[0][0]
shift = (ord(top_letter) - ord("e")) % 26
print("Most common:", top_letter, "-> guessed shift", shift)
"""),
    quiz("What does Counter([\"a\", \"b\", \"a\"]).most_common(1) return?", ["['a']", "[('a', 2)]", "{'a': 2}"], 1,
         "most_common returns a list of (item, count) tuples, most frequent first."),
   ],
   "career": {
    "cyber": "Frequency analysis broke real ciphers for centuries. It's a staple of CTF crypto challenges, and the principle (model normal, flag outliers) is behind beaconing detection, DGA domain detection and UEBA tools in modern SOCs.",
    "software": "Counting words, tags, events and errors is constant, and Counter makes it a one-liner.",
    "data": "Value counts and frequency distributions are the first thing you compute on any new dataset.",
    "it": "Find which error message, host or user shows up most in the logs.",
    "general": "\"Count it, then look at what's most and least common\" works on almost any data."
   },
   "challenge": {
    "prompt": "Write `guess_shift(ciphertext)` that guesses a Caesar cipher's shift by assuming the **most common letter** in the ciphertext stands for `\"e\"`. Ignore non-letters. Return a number from 0 to 25.\n\nThen write `decrypt(ciphertext)` that decrypts lowercase letters using your guessed shift and leaves everything else unchanged.",
    "starterCode": "from collections import Counter\n\ndef guess_shift(ciphertext):\n    pass\n\ndef decrypt(ciphertext):\n    pass\n",
    "tests": [
      {"name": "Guesses shift 3", "assertCode": "c = 'wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj dqg wkhq vohhsv'\nassert guess_shift(c) == 3, 'the most common letter is h, and h - e = 3'"},
      {"name": "Decrypts", "assertCode": "c = 'wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj dqg wkhq vohhsv'\nassert decrypt(c) == 'the quick brown fox jumps over the lazy dog and then sleeps', 'should decrypt to readable English'"},
      {"name": "Wraps around", "assertCode": "assert guess_shift('b') == 23, 'b is 23 places after e when you wrap around (b - e = -3, which is 23)'"},
      {"name": "Hidden message", "hidden": True, "assertCode": "c = 'rcc pvt ytt tsc eti eep'\nassert guess_shift(c) == 15"}
    ],
    "mustUse": [{"pattern": r"Counter|most_common|count", "message": "Count the letters (Counter makes it easy)."}],
    "hints": [
      "letters = [ch for ch in ciphertext if ch.isalpha()], then top = Counter(letters).most_common(1)[0][0]",
      "shift = (ord(top) - ord(\"e\")) % 26. The % 26 handles wrapping around.",
      "decrypt: shift each lowercase letter back with chr((ord(ch) - 97 - s) % 26 + 97)"
    ],
    "solution": """
from collections import Counter

def guess_shift(ciphertext):
    letters = [ch for ch in ciphertext if ch.isalpha()]
    top = Counter(letters).most_common(1)[0][0]
    return (ord(top) - ord("e")) % 26

def decrypt(ciphertext):
    s = guess_shift(ciphertext)
    out = ""
    for ch in ciphertext:
        if "a" <= ch <= "z":
            out += chr((ord(ch) - 97 - s) % 26 + 97)
        else:
            out += ch
    return out
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 10 ───────────────────────────────
{
 "id": "u10", "title": "Objects in Depth", "icon": "cube.transparent",
 "summary": "Design programs with classes: special methods, inheritance, custom errors.",
 "lessons": [
  {
   "id": "py-dunder", "title": "Special Methods", "minutes": 10, "xp": 40,
   "skills": ["Classes"],
   "summary": "Make your objects print nicely, compare and sort.",
   "sections": [
    text("""
Methods with double underscores (people say "dunder") let your objects work with Python's built-in features:

- `__str__`: what `print(obj)` and `str(obj)` show
- `__repr__`: the developer view, used inside lists and in the REPL
- `__eq__`: what `==` means
- `__lt__`: what `<` means, which also lets `sorted()` work
- `__len__`: what `len(obj)` returns
"""),
    code("""
class Alert:
    def __init__(self, name, severity):
        self.name = name
        self.severity = severity

    def __str__(self):
        return f"[sev {self.severity}] {self.name}"

    def __repr__(self):
        return f"Alert({self.name!r}, {self.severity})"

    def __lt__(self, other):
        return self.severity < other.severity

alerts = [Alert("port scan", 3), Alert("ransomware", 10), Alert("brute force", 7)]
print(alerts[0])
print(alerts)
for a in sorted(alerts, reverse=True):
    print(a)
"""),
    text("""
Without `__str__`, printing an object shows something unhelpful like `<__main__.Alert object>`. Adding these methods makes your classes feel like built-in types.
"""),
    quiz("Which method makes sorted() work on your objects?", ["__str__", "__lt__", "__len__"], 1,
         "sorted compares items with <, which calls __lt__."),
   ],
   "career": {
    "cyber": "Security libraries rely on these. Scapy's packets print in a readable way thanks to __repr__ and __str__, and IP address objects from the ipaddress module compare and sort properly. Defining them for your own Host, Alert and Finding classes makes tool output and triage clean.",
    "software": "Well-behaved classes with good __repr__, __eq__ and __lt__ are easier to debug, test and use.",
    "data": "Libraries like pandas override dunder methods heavily: df[col], df + 1 and len(df) are all special methods.",
    "it": "Objects for servers and devices that print clearly make inventory scripts easy to read.",
    "general": "Special methods are how Python lets your own types plug into the language."
   },
   "challenge": {
    "prompt": "Create a class `Finding(title, severity)` where severity is one of `\"low\"`, `\"medium\"`, `\"high\"`, `\"critical\"`.\n\n- `str(f)` returns `\"HIGH: SQL injection in /login\"` (severity uppercased, a colon, then the title)\n- `f1 < f2` compares by severity rank (low < medium < high < critical), so `sorted()` works\n- `f1 == f2` is True when both title **and** severity match",
    "starterCode": "RANK = {\"low\": 1, \"medium\": 2, \"high\": 3, \"critical\": 4}\n\nclass Finding:\n    def __init__(self, title, severity):\n        self.title = title\n        self.severity = severity\n",
    "tests": [
      {"name": "Prints nicely", "assertCode": "assert str(Finding('SQL injection in /login', 'high')) == 'HIGH: SQL injection in /login', 'expected \"HIGH: SQL injection in /login\"'"},
      {"name": "Compares by rank", "assertCode": "assert Finding('a', 'low') < Finding('b', 'critical'), 'low should be less than critical'\nassert not (Finding('a', 'high') < Finding('b', 'medium')), 'high is not less than medium'"},
      {"name": "Sorts", "assertCode": "fs = [Finding('x', 'medium'), Finding('y', 'critical'), Finding('z', 'low')]\nassert [f.severity for f in sorted(fs)] == ['low', 'medium', 'critical'], 'sorted() should order by rank'"},
      {"name": "Equality", "assertCode": "assert Finding('a', 'low') == Finding('a', 'low'), 'same title and severity are equal'\nassert Finding('a', 'low') != Finding('a', 'high'), 'a different severity is not equal'"}
    ],
    "mustUse": [{"pattern": r"__lt__", "message": "Define __lt__ so findings can be compared."}],
    "hints": [
      "def __str__(self): return f\"{self.severity.upper()}: {self.title}\"",
      "def __lt__(self, other): return RANK[self.severity] < RANK[other.severity]",
      "def __eq__(self, other): return self.title == other.title and self.severity == other.severity"
    ],
    "solution": """
RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}

class Finding:
    def __init__(self, title, severity):
        self.title = title
        self.severity = severity

    def __str__(self):
        return f"{self.severity.upper()}: {self.title}"

    def __lt__(self, other):
        return RANK[self.severity] < RANK[other.severity]

    def __eq__(self, other):
        return self.title == other.title and self.severity == other.severity
"""
   }
  },
  {
   "id": "py-inheritance", "title": "Inheritance", "minutes": 11, "xp": 40,
   "skills": ["Classes"],
   "summary": "Build specialized classes on top of general ones.",
   "sections": [
    text("""
**Inheritance** lets a class reuse and extend another class. Write `class Child(Parent):`. The child gets all the parent's methods, and can **override** any of them or add new ones.

To run the parent's version of a method inside the child, call `super(Child, self).method(...)`.
"""),
    code("""
class Device:
    def __init__(self, name, ip):
        self.name = name
        self.ip = ip

    def describe(self):
        return f"{self.name} ({self.ip})"

    def risk(self):
        return 1

class Server(Device):
    def __init__(self, name, ip, services):
        super(Server, self).__init__(name, ip)
        self.services = services

    def risk(self):                     # override
        return 1 + len(self.services)

class Camera(Device):
    def risk(self):
        return 5                        # IoT cameras: famously weak defaults

for d in [Device("laptop", "10.0.0.2"), Server("web", "10.0.0.5", ["http", "ssh"]), Camera("lobby-cam", "10.0.0.50")]:
    print(d.describe(), "risk", d.risk())
"""),
    text("""
That loop calls `d.risk()` without caring which kind of device `d` is. Each class answers in its own way. This is called **polymorphism**, and it lets you add new device types without changing the loop.

`isinstance(obj, Class)` checks the type, and it counts parent classes too: a `Server` *is a* `Device`.
"""),
    quiz("class B(A) defines no __init__. What happens when you create B(...)?", ["An error", "A's __init__ is used", "Nothing is initialized"], 1,
         "B inherits everything from A, including __init__."),
   ],
   "career": {
    "cyber": "Security frameworks are built on inheritance. Metasploit modules, Scapy protocol layers and detection-rule classes all extend a base class and override a few methods. Writing a new scanner check or rule is often just subclassing and filling in one method.",
    "software": "Inheritance and polymorphism are core object-oriented design tools in Swift, Java, C# and Python.",
    "data": "ML libraries like scikit-learn have you subclass base classes to build custom transformers and models.",
    "it": "Model different device types (servers, switches, printers) that share common behavior.",
    "general": "Inheritance is how large programs share code without copy-pasting it."
   },
   "challenge": {
    "prompt": "Build a tiny detection framework.\n\n- `Rule` (already written) has `name` and a method `matches(event)` that returns False.\n- Write `KeywordRule(Rule)` with `__init__(self, name, keyword)` that calls the parent `__init__`, and `matches(event)` returning True if `keyword` is in the event text (case-insensitive).\n- Write `ThresholdRule(Rule)` with `__init__(self, name, field, limit)` and `matches(event)` returning True when `event[field] > limit`. Events are dicts with a `\"text\"` key and number fields.\n- Write `run_rules(rules, event)` that returns the **names** of the rules that match.",
    "starterCode": "class Rule:\n    def __init__(self, name):\n        self.name = name\n\n    def matches(self, event):\n        return False\n\n\n",
    "tests": [
      {"name": "Keyword rule", "assertCode": "r = KeywordRule('mimikatz', 'mimikatz')\nassert r.matches({'text': 'Process MIMIKATZ.exe started'}), 'keyword matching should ignore case'\nassert not r.matches({'text': 'notepad.exe'}), 'notepad.exe should not match'\nassert r.name == 'mimikatz', 'the name should be stored by the parent __init__'"},
      {"name": "Threshold rule", "assertCode": "r = ThresholdRule('big upload', 'bytes_out', 1000)\nassert r.matches({'text': '', 'bytes_out': 5000}), '5000 > 1000 should match'\nassert not r.matches({'text': '', 'bytes_out': 1000}), 'exactly the limit should not match'"},
      {"name": "Inherits from Rule", "assertCode": "assert isinstance(KeywordRule('a', 'b'), Rule) and isinstance(ThresholdRule('a', 'b', 1), Rule), 'both classes should inherit from Rule'"},
      {"name": "run_rules", "assertCode": "rules = [KeywordRule('enc ps', 'powershell -enc'), ThresholdRule('exfil', 'bytes_out', 10000), Rule('base')]\nev = {'text': 'cmd: PowerShell -enc SQBFAFgA', 'bytes_out': 50000}\nassert run_rules(rules, ev) == ['enc ps', 'exfil'], 'expected [\"enc ps\", \"exfil\"]'"}
    ],
    "mustUse": [{"pattern": r"class\s+KeywordRule\s*\(\s*Rule\s*\)", "message": "KeywordRule should inherit from Rule: class KeywordRule(Rule):"},
                {"pattern": r"super\s*\(|Rule\.__init__", "message": "Call the parent __init__ (super(KeywordRule, self).__init__(name))."}],
    "hints": [
      "class KeywordRule(Rule):\n    def __init__(self, name, keyword):\n        super(KeywordRule, self).__init__(name)\n        self.keyword = keyword",
      "matches: return self.keyword.lower() in event[\"text\"].lower(). ThresholdRule's matches is return event[self.field] > self.limit.",
      "run_rules: return [r.name for r in rules if r.matches(event)]"
    ],
    "solution": """
class Rule:
    def __init__(self, name):
        self.name = name

    def matches(self, event):
        return False


class KeywordRule(Rule):
    def __init__(self, name, keyword):
        super(KeywordRule, self).__init__(name)
        self.keyword = keyword

    def matches(self, event):
        return self.keyword.lower() in event["text"].lower()


class ThresholdRule(Rule):
    def __init__(self, name, field, limit):
        super(ThresholdRule, self).__init__(name)
        self.field = field
        self.limit = limit

    def matches(self, event):
        return event[self.field] > self.limit


def run_rules(rules, event):
    return [r.name for r in rules if r.matches(event)]
"""
   }
  },
  {
   "id": "py-raise", "title": "Raising Your Own Errors", "minutes": 9, "xp": 40,
   "skills": ["Errors", "Classes"],
   "summary": "Reject bad input loudly, with custom exception types.",
   "sections": [
    text("""
You've caught errors. Now you'll **raise** them. When your function gets input it can't handle, failing loudly with a clear message beats silently returning something wrong.
"""),
    code("""
def set_port(p):
    if not isinstance(p, int):
        raise TypeError(f"port must be an int, got {type(p).__name__}")
    if not 1 <= p <= 65535:
        raise ValueError(f"port out of range: {p}")
    return p

for test in [443, 70000, "80"]:
    try:
        print("ok:", set_port(test))
    except (TypeError, ValueError) as e:
        print("rejected:", e)
"""),
    text("""
You can create your **own exception types** by inheriting from `Exception`. Callers can then catch exactly your errors. `finally:` runs no matter what happened, which is perfect for cleanup.
"""),
    code("""
class AuthError(Exception):
    pass

def login(user, pw):
    if pw != "hunter2":
        raise AuthError(f"bad password for {user}")
    return "welcome"

try:
    print(login("ana", "guess"))
except AuthError as e:
    print("Auth failed:", e)
finally:
    print("attempt logged")
"""),
    quiz("Why raise an error instead of returning None for bad input?", ["It's faster", "The problem can't be silently ignored, and the message says what went wrong", "None isn't allowed in Python"], 1,
         "A None can slip through and cause a confusing failure much later. An exception stops right at the problem and explains it."),
   ],
   "career": {
    "cyber": "\"Fail closed\" is a core security principle: when validation fails, deny and stop rather than carry on with bad data. Many real vulnerabilities come from code that quietly kept going after a failed check. Clear exceptions, without leaking secrets in the message, are part of secure coding.",
    "software": "Raising meaningful exceptions is how libraries communicate misuse to developers.",
    "data": "Raising on bad data (a negative age, a missing ID) stops corrupt data from spreading downstream.",
    "it": "Automation that raises on unexpected states (a missing config, a wrong environment) avoids doing damage.",
    "general": "Good error messages save hours, for you and for anyone using your code."
   },
   "challenge": {
    "prompt": "Create a custom exception `InvalidIP` (inheriting from `Exception`).\n\nWrite `parse_ip(text)` that returns a **list of 4 ints**, or raises `InvalidIP` with a helpful message if:\n- there aren't exactly 4 parts separated by dots\n- any part isn't a number\n- any number is outside 0–255\n\n`parse_ip(\"192.168.1.10\")` returns `[192, 168, 1, 10]`",
    "starterCode": "class InvalidIP(Exception):\n    pass\n\ndef parse_ip(text):\n    pass\n",
    "tests": [
      {"name": "Valid IP", "assertCode": "assert parse_ip('192.168.1.10') == [192, 168, 1, 10], 'expected [192, 168, 1, 10]'"},
      {"name": "Wrong number of parts", "assertCode": "try:\n    parse_ip('1.2.3')\n    assert False, '1.2.3 should raise InvalidIP'\nexcept InvalidIP:\n    pass"},
      {"name": "Not a number", "assertCode": "try:\n    parse_ip('1.2.x.4')\n    assert False, '1.2.x.4 should raise InvalidIP'\nexcept InvalidIP:\n    pass"},
      {"name": "Out of range", "assertCode": "try:\n    parse_ip('1.2.3.256')\n    assert False, '256 is out of range, so it should raise InvalidIP'\nexcept InvalidIP:\n    pass"},
      {"name": "Edges (hidden)", "hidden": True, "assertCode": "assert parse_ip('0.0.0.0') == [0, 0, 0, 0]\nassert parse_ip('255.255.255.255') == [255, 255, 255, 255]\ntry:\n    parse_ip('')\n    assert False\nexcept InvalidIP:\n    pass"}
    ],
    "mustUse": [{"pattern": r"\braise\s+InvalidIP", "message": "raise InvalidIP(...) when the input is bad."}],
    "hints": [
      "parts = text.split(\".\"). If len(parts) != 4: raise InvalidIP(f\"expected 4 parts: {text}\")",
      "Convert each part inside try/except ValueError, and raise InvalidIP in the except.",
      "After converting, check 0 <= n <= 255 for each number, then return the list."
    ],
    "solution": """
class InvalidIP(Exception):
    pass

def parse_ip(text):
    parts = text.split(".")
    if len(parts) != 4:
        raise InvalidIP(f"expected 4 parts, got {len(parts)}: {text!r}")
    nums = []
    for p in parts:
        try:
            n = int(p)
        except ValueError:
            raise InvalidIP(f"not a number: {p!r}")
        if not 0 <= n <= 255:
            raise InvalidIP(f"out of range: {n}")
        nums.append(n)
    return nums
"""
   }
  },
  {
   "id": "py-class-design", "title": "Designing with Classes", "minutes": 13, "xp": 45,
   "skills": ["Classes", "Problem solving"],
   "summary": "Objects that hold other objects: build a small asset inventory.",
   "sections": [
    text("""
Bigger programs are built from objects that **contain** other objects (called **composition**). An `Inventory` holds `Asset`s, a `Network` holds `Host`s, a `Case` holds `Evidence`.

Design tips:
- One class, **one responsibility**.
- Keep data and the methods that use it **together**.
- A class can keep a **dict** for fast lookups by ID or name.
- Methods should **return** results, and printing happens at the edges of the program.
"""),
    code("""
class Asset:
    def __init__(self, hostname, owner, patched=True):
        self.hostname = hostname
        self.owner = owner
        self.patched = patched

class Inventory:
    def __init__(self):
        self.assets = {}

    def add(self, asset):
        self.assets[asset.hostname] = asset

    def unpatched(self):
        return [a.hostname for a in self.assets.values() if not a.patched]

    def owned_by(self, owner):
        return [a.hostname for a in self.assets.values() if a.owner == owner]

inv = Inventory()
inv.add(Asset("web01", "ana"))
inv.add(Asset("db01", "ben", patched=False))
inv.add(Asset("hr-laptop", "ana", patched=False))
print(inv.unpatched())
print(inv.owned_by("ana"))
print(len(inv.assets), "assets")
"""),
    quiz("Why store assets in a dict keyed by hostname instead of a list?", ["Dicts use less memory", "Finding one asset by name is instant, and duplicates are impossible", "Lists can't hold objects"], 1,
         "Dict lookups are O(1), and adding the same hostname again replaces the old entry instead of duplicating it."),
   ],
   "career": {
    "cyber": "Asset inventory is control #1 in the CIS Critical Security Controls: you can't protect what you don't know you have. Vulnerability management tools are essentially an Inventory of Assets with Findings attached, which is exactly this design.",
    "software": "Composition (objects containing objects) is how real apps are structured: a User has Orders, an Order has Items.",
    "data": "Modeling entities and their relationships is the foundation of database and data model design.",
    "it": "CMDBs (configuration management databases) track assets, owners and patch status just like this.",
    "general": "Breaking a system into cooperating objects is how big programs stay understandable."
   },
   "challenge": {
    "prompt": "Build a vulnerability tracker.\n\n- `Host(name)` has `name` and a list `vulns` of `(cve_id, score)` tuples, plus `add_vuln(cve_id, score)` and `max_score()` (0 if none).\n- `Tracker()` stores hosts in a dict. Give it:\n  - `add_host(name)`: creates and stores a Host, returns it\n  - `report(min_score)`: a list of `\"name: max X\"` strings for hosts whose `max_score()` is at least `min_score`, sorted by max score **highest first**",
    "starterCode": "class Host:\n    def __init__(self, name):\n        pass\n\nclass Tracker:\n    def __init__(self):\n        pass\n",
    "tests": [
      {"name": "Host basics", "assertCode": "h = Host('web')\nassert h.max_score() == 0, 'a host with no vulns has max_score 0'\nh.add_vuln('CVE-2024-1', 5.0)\nh.add_vuln('CVE-2024-2', 9.1)\nassert h.max_score() == 9.1, 'max_score should be the highest score'\nassert len(h.vulns) == 2, 'two vulns were added'"},
      {"name": "add_host returns the Host", "assertCode": "t = Tracker()\nh = t.add_host('db')\nassert isinstance(h, Host) and h.name == 'db', 'add_host should return the new Host'"},
      {"name": "Report", "assertCode": "t = Tracker()\nt.add_host('web').add_vuln('CVE-1', 7.5)\nt.add_host('db').add_vuln('CVE-2', 9.8)\nt.add_host('mail').add_vuln('CVE-3', 4.0)\nt.add_host('dns')\nassert t.report(7.0) == ['db: max 9.8', 'web: max 7.5'], 'expected [\"db: max 9.8\", \"web: max 7.5\"]'"},
      {"name": "Hidden", "hidden": True, "assertCode": "t = Tracker()\nt.add_host('a')\nassert t.report(0) == ['a: max 0']\nassert t.report(1) == []"}
    ],
    "hints": [
      "Host.__init__: self.name = name; self.vulns = []. max_score: return max((s for _, s in self.vulns), default=0)... or loop and track the biggest.",
      "Tracker.__init__: self.hosts = {}. add_host: h = Host(name); self.hosts[name] = h; return h",
      "report: hits = [h for h in self.hosts.values() if h.max_score() >= min_score], sort by max_score reverse=True, then build the strings."
    ],
    "solution": """
class Host:
    def __init__(self, name):
        self.name = name
        self.vulns = []

    def add_vuln(self, cve_id, score):
        self.vulns.append((cve_id, score))

    def max_score(self):
        best = 0
        for _, s in self.vulns:
            if s > best:
                best = s
        return best


class Tracker:
    def __init__(self):
        self.hosts = {}

    def add_host(self, name):
        h = Host(name)
        self.hosts[name] = h
        return h

    def report(self, min_score):
        hits = [h for h in self.hosts.values() if h.max_score() >= min_score]
        hits = sorted(hits, key=lambda h: h.max_score(), reverse=True)
        return [f"{h.name}: max {h.max_score()}" for h in hits]
"""
   }
  },
 ]
},
]

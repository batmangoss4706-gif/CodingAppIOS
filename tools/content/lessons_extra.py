"""Stretch challenges added to earlier lessons (merged in by build_python.py)."""

EXTRA_STRETCHES = {
 "py-dicts": {
  "prompt": "**Stretch: invert a dictionary.** `roles` maps each user to their role. Write `by_role(roles)` that returns a dict mapping each **role** to a **sorted list** of its users.\n\n`by_role({\"ana\": \"admin\", \"ben\": \"dev\", \"cy\": \"admin\"})` returns `{\"admin\": [\"ana\", \"cy\"], \"dev\": [\"ben\"]}`",
  "starterCode": "def by_role(roles):\n    pass\n",
  "tests": [
    {"name": "Example", "assertCode": "assert by_role({'ana': 'admin', 'ben': 'dev', 'cy': 'admin'}) == {'admin': ['ana', 'cy'], 'dev': ['ben']}, 'group the users by role'"},
    {"name": "Sorted users", "assertCode": "assert by_role({'zed': 'x', 'amy': 'x'}) == {'x': ['amy', 'zed']}, 'each list should be sorted'"},
    {"name": "Empty", "assertCode": "assert by_role({}) == {}, 'empty in, empty out'"}
  ],
  "hints": [
    "Start with result = {} and loop: for user, role in roles.items():",
    "If role isn't a key yet, set result[role] = []. Then result[role].append(user).",
    "Before returning, sort each list: for role in result: result[role] = sorted(result[role])"
  ],
  "solution": """
def by_role(roles):
    result = {}
    for user, role in roles.items():
        if role not in result:
            result[role] = []
        result[role].append(user)
    for role in result:
        result[role] = sorted(result[role])
    return result
"""
 },
 "py-string-methods": {
  "prompt": "**Stretch: parse key=value logs.** Many tools log like this:\n\n`user=ana action=login src=10.0.0.5 ok=true`\n\nWrite `parse_kv(line)` that returns a dict of the pairs. Skip any word without an `=`, and if a value contains `=`, keep everything after the **first** one (`token=a=b` gives `\"a=b\"`).",
  "starterCode": "def parse_kv(line):\n    pass\n",
  "tests": [
    {"name": "Basic", "assertCode": "assert parse_kv('user=ana action=login ok=true') == {'user': 'ana', 'action': 'login', 'ok': 'true'}, 'parse each key=value pair'"},
    {"name": "Skips junk", "assertCode": "assert parse_kv('hello user=ben') == {'user': 'ben'}, 'words without = are skipped'"},
    {"name": "Equals in value", "assertCode": "assert parse_kv('token=a=b') == {'token': 'a=b'}, 'split only at the first ='"},
    {"name": "Empty", "assertCode": "assert parse_kv('') == {}, 'an empty line gives {}'"}
  ],
  "hints": [
    "Loop over line.split(). Use continue if \"=\" not in the word.",
    "word.split(\"=\", 1) splits at the first = only, giving exactly two parts.",
    "key, value = word.split(\"=\", 1); result[key] = value"
  ],
  "solution": """
def parse_kv(line):
    result = {}
    for word in line.split():
        if "=" not in word:
            continue
        key, value = word.split("=", 1)
        result[key] = value
    return result
"""
 },
 "py-errors": {
  "prompt": "**Stretch:** A user typed a messy list of ports: `\"22, 80, abc, 443, 99999, , 8080\"`.\n\nWrite `parse_ports(text)` that returns a tuple `(good, bad)`:\n- `good`: a list of valid port ints (1–65535)\n- `bad`: a list of the original **stripped** text of every invalid entry (skip entries that are empty after stripping)",
  "starterCode": "def parse_ports(text):\n    good = []\n    bad = []\n    # your code here\n    return good, bad\n",
  "tests": [
    {"name": "Messy input", "assertCode": "assert parse_ports('22, 80, abc, 443, 99999, , 8080') == ([22, 80, 443, 8080], ['abc', '99999']), 'got ' + str(parse_ports('22, 80, abc, 443, 99999, , 8080'))"},
    {"name": "All good", "assertCode": "assert parse_ports('1,65535') == ([1, 65535], []), 'both are valid ports'"},
    {"name": "Empty", "assertCode": "assert parse_ports('') == ([], []), 'empty in, empty out'"}
  ],
  "mustUse": [{"pattern": r"except\s+ValueError", "message": "Catch ValueError from int()."}],
  "hints": [
    "for part in text.split(\",\"): part = part.strip(), and continue if it's empty.",
    "Inside try: n = int(part). In except ValueError: bad.append(part) and continue.",
    "If 1 <= n <= 65535 append to good, otherwise append part to bad."
  ],
  "solution": """
def parse_ports(text):
    good = []
    bad = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            n = int(part)
        except ValueError:
            bad.append(part)
            continue
        if 1 <= n <= 65535:
            good.append(n)
        else:
            bad.append(part)
    return good, bad
"""
 },
 "py-proj-logs": {
  "prompt": "**Stretch: who are they targeting?** Count failed logins **per username**. Careful: lines for unknown accounts say `Failed password for invalid user test from ...`, where the username comes after `\"invalid user\"`.\n\nWrite `targeted_users(lines)` that returns a dict of username to failed count.",
  "starterCode": "LOG = [\n    \"sshd[1]: Failed password for root from 1.1.1.1 port 1 ssh2\",\n    \"sshd[1]: Failed password for invalid user test from 2.2.2.2 port 2 ssh2\",\n    \"sshd[1]: Failed password for root from 3.3.3.3 port 3 ssh2\",\n    \"sshd[1]: Accepted password for ana from 4.4.4.4 port 4 ssh2\",\n    \"sshd[1]: Failed password for invalid user oracle from 2.2.2.2 port 5 ssh2\",\n]\n\ndef targeted_users(lines):\n    pass\n\nprint(targeted_users(LOG))\n",
  "tests": [
    {"name": "Sample", "assertCode": "assert targeted_users(LOG) == {'root': 2, 'test': 1, 'oracle': 1}, 'got ' + str(targeted_users(LOG))"},
    {"name": "Only failures", "assertCode": "assert targeted_users(['x: Accepted password for ana from 1.1.1.1 port 1 ssh2']) == {}, 'accepted logins are not failures'"}
  ],
  "hints": [
    "Skip lines without \"Failed password\". Split the line and find i = parts.index(\"for\").",
    "If parts[i + 1] == \"invalid\", the user is parts[i + 3]. Otherwise it's parts[i + 1].",
    "Count with counts[user] = counts.get(user, 0) + 1"
  ],
  "solution": """
LOG = [
    "sshd[1]: Failed password for root from 1.1.1.1 port 1 ssh2",
    "sshd[1]: Failed password for invalid user test from 2.2.2.2 port 2 ssh2",
    "sshd[1]: Failed password for root from 3.3.3.3 port 3 ssh2",
    "sshd[1]: Accepted password for ana from 4.4.4.4 port 4 ssh2",
    "sshd[1]: Failed password for invalid user oracle from 2.2.2.2 port 5 ssh2",
]

def targeted_users(lines):
    counts = {}
    for line in lines:
        if "Failed password" not in line:
            continue
        parts = line.split()
        i = parts.index("for")
        if parts[i + 1] == "invalid":
            user = parts[i + 3]
        else:
            user = parts[i + 1]
        counts[user] = counts.get(user, 0) + 1
    return counts

print(targeted_users(LOG))
"""
 },
 "py-classes": {
  "prompt": "**Stretch: a rate limiter.** Build `RateLimiter(limit)`:\n- `allow(ip)` returns `True` and counts the request if that IP has made **fewer than** `limit` requests, otherwise `False`\n- `blocked()` returns a sorted list of IPs that have been refused at least once\n- `reset()` clears everything\n\nRate limiting is how login pages slow down brute-force attacks.",
  "starterCode": "class RateLimiter:\n    def __init__(self, limit):\n        pass\n",
  "tests": [
    {"name": "Allows up to the limit", "assertCode": "r = RateLimiter(3)\nassert [r.allow('a') for _ in range(5)] == [True, True, True, False, False], 'allow 3 requests, then refuse'"},
    {"name": "IPs are separate", "assertCode": "r = RateLimiter(1)\nassert r.allow('a') and r.allow('b'), 'each IP gets its own count'\nassert not r.allow('a'), 'a has used up its limit'"},
    {"name": "blocked and reset", "assertCode": "r = RateLimiter(1)\nr.allow('z'); r.allow('z'); r.allow('m'); r.allow('m'); r.allow('ok')\nassert r.blocked() == ['m', 'z'], 'got ' + str(r.blocked())\nr.reset()\nassert r.blocked() == [] and r.allow('z'), 'reset should clear everything'"}
  ],
  "hints": [
    "In __init__: self.limit = limit, self.counts = {} and self.refused = set()",
    "allow: n = self.counts.get(ip, 0). If n < self.limit: save n + 1 and return True. Otherwise add ip to self.refused and return False.",
    "blocked returns sorted(self.refused). reset sets both back to empty."
  ],
  "solution": """
class RateLimiter:
    def __init__(self, limit):
        self.limit = limit
        self.counts = {}
        self.refused = set()

    def allow(self, ip):
        n = self.counts.get(ip, 0)
        if n < self.limit:
            self.counts[ip] = n + 1
            return True
        self.refused.add(ip)
        return False

    def blocked(self):
        return sorted(self.refused)

    def reset(self):
        self.counts = {}
        self.refused = set()
"""
 },
}

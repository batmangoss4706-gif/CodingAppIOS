from explainers_a import ex, st, var, val, lst, dct, fn, U

EXPLAINERS_B = {
# ── Unit 8 ──
"py-comprehensions": ex("A comprehension in slow motion", '''
nums = [3, 8, 1, 12]
big = [n * 10 for n in nums if n > 2]
print(big)
''', [
  st("Read it like a sentence: give me **n times 10**, for each **n** in nums, **if** n is more than 2.", line=1, add=[lst("a", "nums", ["3", "8", "1", "12"])], mood="thinking"),
  st("n is 3. Is it more than 2? Yes, so 30 goes in.", line=1, add=[var("n", "n", "3", "orange"), lst("b", "big", ["30"], "green")], focus=["n", "b"]),
  st("8 passes: 80.", line=1, up=[U("n", "8"), U("b", items=["30", "80"])], focus=["b"]),
  st("1 fails the if, so it's skipped. Nothing is added.", line=1, up=[U("n", "1", mood="sad")], focus=["n"]),
  st("12 passes: 120. Same result as a loop with append, in one line!", line=1, up=[U("n", "12", mood="happy"), U("b", items=["30", "80", "120"])], focus=["b"], mood="excited"),
  st("Dict comprehensions work the same way, with `key: value` at the front: {p: names.get(p) for p in ports}.", line=2, out="[30, 80, 120]"),
]),
"py-sorting": ex("Sorting with a key", '''
pets = [("rex", 7), ("ace", 9), ("bo", 9)]
ranked = sorted(pets, key=lambda p: (-p[1], p[0]))
print(ranked)
''', [
  st("Each pet is a tuple: (name, score). We want the **highest score first**.", line=0, add=[lst("p", "pets", ['("rex", 7)', '("ace", 9)', '("bo", 9)'])]),
  st("`key=` is a little machine sorted() runs on every item to decide what to compare.", line=1, add=[fn("k", "lambda p: (-p[1], p[0])")], focus=["k"], mood="thinking"),
  st("For each pet, the key makes a tuple: the **negative** score, then the name. Negative makes big scores sort first.", line=1, up=[U("k", value='("ace",9) → (-9, "ace")')], focus=["k"]),
  st("ace and bo both have -9, so the name breaks the tie: ace before bo.", line=1, up=[U("k", value='("bo",9) → (-9, "bo")')], focus=["k"]),
  st("The sorted result, worst-first. Slice it with `[:n]` to keep the top n.", line=1, add=[lst("r", "ranked", ['("ace", 9)', '("bo", 9)', '("rex", 7)'], "green")], focus=["r"], mood="excited"),
  st("And print it!", line=2, out="[('ace', 9), ('bo', 9), ('rex', 7)]"),
]),
"py-nested-data": ex("Reaching into nested data", '''
hosts = [{"ip": "10.0.0.1", "ports": [22, 80]},
         {"ip": "10.0.0.2", "ports": [443]}]
print(hosts[0]["ip"])
print(hosts[0]["ports"][1])
print([h["ip"] for h in hosts if 443 in h["ports"]])
''', [
  st("A list of dictionaries: each host is a card with an ip and a list of ports.", line=0, add=[dct("h0", "hosts[0]", [['"ip"', '"10.0.0.1"'], ['"ports"', "[22, 80]"]]), dct("h1", "hosts[1]", [['"ip"', '"10.0.0.2"'], ['"ports"', "[443]"]], "pink")]),
  st("Read left to right: `hosts[0]` is the first card, then `[\"ip\"]` opens its ip value.", line=2, out="10.0.0.1", focus=["h0"]),
  st("`hosts[0][\"ports\"]` is a list, so `[1]` takes its second port: 80.", line=3, out="80", focus=["h0"], mood="thinking"),
  st("To filter, loop over the cards and keep the ip of each one whose ports contain 443.", line=4, focus=["h1"]),
  st("Only the second host matches. Grouping works the same way, with setdefault building lists.", line=4, out="['10.0.0.2']", mood="excited"),
]),
"py-func-args": ex("Defaults and *args", '''
def tag(label, *items, sep="/"):
    if not items:
        return label + ": none"
    return label + ": " + sep.join(str(i) for i in items)

print(tag("ports", 22, 80))
print(tag("ports", 53, sep="+"))
print(tag("ports"))
''', [
  st("`*items` scoops up **any number** of extra arguments into a tuple. `sep=\"/\"` is a default.", line=0, add=[fn("f", "tag(label, *items, sep)")], mood="thinking"),
  st("Call 1: \"ports\" goes to label, and 22 and 80 get scooped into items.", line=5, add=[var("l", "label", '"ports"'), lst("i", "items", ["22", "80"], "orange"), var("s", "sep", '"/"', "pink")], focus=["i"]),
  st("str() each item, then join them with sep.", line=3, out="ports: 22/80", focus=["f"]),
  st("Call 2 passes `sep=\"+\"` **by name**, replacing the default.", line=6, up=[U("i", items=["53"]), U("s", '"+"')], out="ports: 53", focus=["s"]),
  st("Call 3 has no items at all, so the tuple is empty and we take the \"none\" path.", line=7, up=[U("i", items=[]), U("s", '"/"')], out="ports: none", focus=["i"], mood="excited"),
]),
"py-zip-enumerate": ex("zip pairs things up", '''
old = ["a", "b", "c"]
new = ["a", "X", "c"]
for i, (o, n) in enumerate(zip(old, new), start=1):
    if o != n:
        print(f"line {i}: {o} -> {n}")
''', [
  st("Two lists to compare, position by position.", line=0, add=[lst("o", "old", ['"a"', '"b"', '"c"']), lst("n", "new", ['"a"', '"X"', '"c"'], "orange")]),
  st("`zip` pairs them up like a zipper: (a, a), (b, X), (c, c). `enumerate` adds a line number, starting at 1.", line=2, add=[val("p", '1: ("a", "a")', "pair")], focus=["p"], mood="thinking"),
  st("Line 1: a and a match, so nothing to report.", line=3, focus=["p"]),
  st("Line 2: b and X are different!", line=3, up=[U("p", '2: ("b", "X")', mood="surprised")], focus=["p"], mood="surprised"),
  st("So we print the change.", line=4, out="line 2: b -> X"),
  st("Line 3 matches. In your challenge, also loop over any **extra** lines in new, since zip stops at the shorter list!", line=3, up=[U("p", '3: ("c", "c")', mood="happy")], mood="thinking"),
]),
# ── Unit 9 ──
"py-debugging": ex("Hunting a bug", '''
def total_fails(events):
    count = 0
    for e in events:
        if e == "fail":
            count += 1
    return count

print(total_fails(["fail", "ok", "fail"]))
''', [
  st("Detective mode! Here's a working function. Let's see the three bugs you'll hunt in the challenge.", mood="thinking"),
  st("**Bug type 1, wrong start:** a counter must start at 0. Starting at 1 makes every count off by one.", line=1, add=[var("c", "count", "0")], focus=["c"]),
  st("**Bug type 2, reset in the loop:** if `count = 0` were indented inside the for, it would wipe the count every pass.", line=2, focus=["c"], mood="surprised"),
  st("Each \"fail\" adds 1.", line=4, up=[U("c", "2")], focus=["c"]),
  st("**Bug type 3, return too early:** this return is lined up with `for`, so it runs **after** the loop. Indent it more and it would quit during the first pass!", line=5, mood="thinking"),
  st("Also check the comparisons: `> 3` and `>= 3` differ exactly at 3. Test the edge!", line=7, out="2", mood="excited"),
]),
"py-testing": ex("Testing the edges", '''
def in_range(n):
    return 1 <= n <= 10

assert in_range(5)
assert in_range(1)
assert in_range(10)
assert not in_range(11)
print("all tests passed")
''', [
  st("`assert` is a tiny guard: if the check is False, it stops everything with an error.", line=0, add=[fn("f", "in_range(n)")], mood="thinking"),
  st("Testing the middle (5) is easy, but bugs hide at the **edges**!", line=3, add=[val("t", "True", "in_range(5)")], focus=["t"]),
  st("Exactly 1: the smallest allowed value. Did we write <= or <?", line=4, up=[U("t", "True", label="in_range(1)")], focus=["t"]),
  st("Exactly 10: the biggest allowed value.", line=5, up=[U("t", "True", label="in_range(10)")], focus=["t"]),
  st("One past the edge, 11, must be False.", line=6, up=[U("t", "False", label="in_range(11)")], focus=["t"]),
  st("For usernames, test lengths 2, 3, 16 and 17, plus the empty string. Check the length **first**, so name[0] can't crash.", line=7, out="all tests passed", mood="excited"),
]),
"py-recursion": ex("A function that calls itself", '''
def count(node):
    total = 1
    for child in node["kids"]:
        total += count(child)
    return total

tree = {"kids": [{"kids": []}, {"kids": [{"kids": []}]}]}
print(count(tree))
''', [
  st("A tree: a top node with two kids, and the second kid has a kid of its own. How many nodes in total?", line=6, add=[dct("t", "top", [["kids", "A, B"]]), dct("a", "A", [["kids", "none"]], "pink"), dct("b", "B", [["kids", "C"]], "green"), dct("c", "C", [["kids", "none"]], "gold")]),
  st("count(top) counts itself (1), then asks count() to handle each kid. It **trusts** the smaller calls!", line=3, focus=["t"], mood="thinking"),
  st("count(A): no kids, so it just returns 1. That's the **base case**, where the calling stops.", line=4, focus=["a"]),
  st("count(B) counts itself, then calls count(C), which returns 1. So B returns 2.", line=3, focus=["b", "c"]),
  st("Back at the top: 1 + 1 + 2 = 4.", line=7, out="4", focus=["t"], mood="excited"),
  st("For total_size, start with the node's own size. For find, start with its name if it matches, then extend with each child's results.", mood="thinking"),
]),
"py-searching": ex("Binary search halves the work", '''
items = [3, 7, 11, 15, 19, 23, 27]
low, high = 0, len(items) - 1
target = 23
while low <= high:
    mid = (low + high) // 2
    if items[mid] == target:
        print("found at", mid)
        break
    elif items[mid] < target:
        low = mid + 1
    else:
        high = mid - 1
''', [
  st("The list is **sorted**, so we can throw away half of it every step. We're looking for 23.", line=0, add=[lst("l", "items", ["3", "7", "11", "15", "19", "23", "27"]), var("lo", "low", "0", "green"), var("hi", "high", "6", "red")]),
  st("The middle of 0 to 6 is index 3, which holds 15.", line=4, add=[var("m", "mid", "3", "orange")], focus=["m"]),
  st("15 is less than 23, so the target must be to the **right**. Move low to mid + 1.", line=9, up=[U("lo", "4")], focus=["lo"], mood="thinking"),
  st("The new middle of 4 to 6 is index 5...", line=4, up=[U("m", "5")], focus=["m"]),
  st("...and items[5] is 23. Found it in just **2 checks**, not 6!", line=6, out="found at 5", up=[U("m", mood="excited")], focus=["m"], mood="excited"),
  st("If the target isn't there, low passes high, the loop ends, and you return -1.", mood="thinking"),
]),
"py-frequency": ex("Count, then find the most common", '''
from collections import Counter
text = "hello"
c = Counter(text)
top = c.most_common(1)[0][0]
print(top)
''', [
  st("Counter is a dictionary that counts for you.", line=2, add=[dct("c", "Counter", [['"h"', "1"], ['"e"', "1"], ['"l"', "2"], ['"o"', "1"]])], focus=["c"]),
  st("`most_common(1)` gives a list with the top (item, count) pair: [('l', 2)].", line=3, add=[val("m", "[('l', 2)]", "most_common(1)", "orange")], focus=["m"], mood="thinking"),
  st("`[0]` takes the first pair, and `[0]` again takes the letter out of it.", line=3, up=[U("m", '"l"', label="top")], focus=["m"]),
  st("For the cipher: if the top letter in the secret message is h, then h probably stands for e, so the shift is h − e = 3.", line=4, out="l", mood="excited"),
]),
# ── Unit 10 ──
"py-dunder": ex("Teaching objects to compare", '''
class Card:
    def __init__(self, rank):
        self.rank = rank
    def __lt__(self, other):
        return self.rank < other.rank
    def __str__(self):
        return f"Card {self.rank}"

cards = sorted([Card(9), Card(2)])
print(cards[0])
''', [
  st("Python doesn't know how to compare two Cards, or how to print one. We teach it with special methods!", line=0, add=[dct("a", "Card(9)", [["rank", "9"]]), dct("b", "Card(2)", [["rank", "2"]], "pink")], mood="thinking"),
  st("`sorted()` asks: is Card(9) < Card(2)? That `<` calls our `__lt__`.", line=8, add=[fn("lt", "__lt__", "9 < 2 → False")], focus=["lt"]),
  st("We compare by rank, so Card(2) goes first.", line=4, focus=["b"]),
  st("`print()` calls `__str__` to get the friendly text.", line=9, rm=["lt"], add=[fn("s", "__str__", '→ "Card 2"', "pink")], focus=["s"], mood="excited"),
  st("For Finding, compare RANK[severity] values in __lt__, and check both fields in __eq__.", line=9, out="Card 2"),
]),
"py-inheritance": ex("Child classes reuse the parent", '''
class Animal:
    def __init__(self, name):
        self.name = name
    def sound(self):
        return "..."

class Dog(Animal):
    def sound(self):
        return "woof"

d = Dog("rex")
print(d.name, d.sound())
''', [
  st("Animal is the **parent** blueprint. Dog(Animal) means a Dog **is an** Animal and gets everything it has.", line=6, add=[fn("p", "class Animal"), fn("c", "class Dog(Animal)", "", "teal")], mood="thinking"),
  st("Dog has no __init__ of its own, so the parent's runs and sets the name.", line=10, add=[dct("d", "d (a Dog)", [["name", '"rex"']], "orange")], focus=["d", "p"]),
  st("Dog **overrides** sound(): it writes its own version, which beats the parent's \"...\".", line=7, focus=["c"]),
  st("So d.sound() is woof.", line=11, out="rex woof", mood="excited"),
  st("When a child does need its own __init__, call the parent's first: `super(Dog, self).__init__(name)`.", mood="thinking"),
]),
"py-raise": ex("raise stops bad input", '''
class TooBig(Exception):
    pass

def check(n):
    if n > 100:
        raise TooBig(f"{n} is too big")
    return n

try:
    check(500)
except TooBig as e:
    print("caught:", e)
''', [
  st("We make our own error type by inheriting from Exception.", line=0, add=[fn("e", "class TooBig(Exception)", "", "red")]),
  st("check(500) runs. 500 is more than 100...", line=9, add=[var("n", "n", "500")], focus=["n"], mood="thinking"),
  st("...so `raise` throws a TooBig error, and the function stops **right there**. return never runs!", line=5, add=[val("x", "TooBig", "", "red")], up=[U("n", mood="surprised")], focus=["x"], mood="surprised"),
  st("The except catches exactly that type and prints the message.", line=11, out="caught: 500 is too big", focus=["x"]),
  st("For parse_ip, raise InvalidIP for each bad case: the wrong number of parts, not a number, or out of range.", mood="excited"),
]),
"py-class-design": ex("Objects that hold objects", '''
class Room:
    def __init__(self, name):
        self.name = name
        self.items = []

class House:
    def __init__(self):
        self.rooms = {}
    def add(self, name):
        r = Room(name)
        self.rooms[name] = r
        return r

h = House()
h.add("lab").items.append("laptop")
print(list(h.rooms))
''', [
  st("A House holds Rooms in a dictionary, so it can find any room by its name instantly.", line=13, add=[dct("h", "House.rooms", [])], mood="thinking"),
  st("`add(\"lab\")` builds a new Room...", line=9, add=[dct("r", "Room", [["name", '"lab"'], ["items", "[]"]], "pink")], focus=["r"]),
  st("...files it in the dictionary under its name...", line=10, up=[U("h", pairs=[['"lab"', "Room"]])], focus=["h"]),
  st("...and **returns** it, so we can use it straight away: .items.append(\"laptop\").", line=14, up=[U("r", pairs=[["name", '"lab"'], ["items", '["laptop"]']])], focus=["r"], mood="excited"),
  st("Same pattern for Tracker: add_host creates, stores and returns a Host.", line=15, out="['lab']"),
]),
# ── Unit 11 ──
"py-binary-hex": ex("Testing bits with &", '''
READ, WRITE, EXEC = 4, 2, 1
perm = 6
print(f"{perm:03b}")
print(bool(perm & READ), bool(perm & EXEC))
''', [
  st("Each permission is one **bit**: READ is 100, WRITE is 010, EXEC is 001 in binary.", line=0, add=[var("r", "READ", "100"), var("w", "WRITE", "010", "orange"), var("x", "EXEC", "001", "pink")]),
  st("6 in binary is 110: READ and WRITE are switched on.", line=2, add=[var("p", "perm", "110", "green")], out="110", focus=["p"]),
  st("`&` keeps only the bits that are 1 in **both**: 110 & 100 = 100, which isn't zero. READ is on!", line=3, focus=["p", "r"], mood="excited"),
  st("110 & 001 = 000, so EXEC is off.", line=3, out="True False", focus=["p", "x"]),
  st("TCP flags work exactly like this. For IPs, `f\"{n:08b}\"` shows a number as 8 binary digits.", mood="thinking"),
]),
"py-xor": ex("XOR locks and unlocks", '''
key = 5
secret = ord("A") ^ key
back = secret ^ key
print(secret, chr(back))
''', [
  st("The letter A is the number 65. Our key is 5.", line=0, add=[val("a", "65", 'ord("A")'), var("k", "key", "5", "orange")]),
  st("XOR flips the bits wherever the key has a 1: 65 ^ 5 is 68. Scrambled!", line=1, add=[var("s", "secret", "68", "red")], focus=["s"], mood="thinking"),
  st("XOR with the **same key** flips them right back: 68 ^ 5 is 65 again.", line=2, add=[var("b", "back", "65", "green")], focus=["b"], mood="excited"),
  st("And chr(65) is A. The same operation locks and unlocks!", line=3, out="68 A"),
  st("For whole messages, the key repeats with `key[i % len(key)]`, and each result is written as 2 hex digits: `f\"{b:02x}\"`.", mood="thinking"),
]),
"py-base64": ex("Base64: regroup the bits", '''
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
bits = "".join(f"{ord(c):08b}" for c in "Hi")
while len(bits) % 6 != 0:
    bits += "0"
out = "".join(ALPHA[int(bits[i:i+6], 2)] for i in range(0, len(bits), 6))
print(out + "=")
''', [
  st("Base64 turns every character into 8 bits, then regroups them into chunks of **6**.", line=1, add=[val("h", "01001000", '"H"'), val("i", "01101001", '"i"', "orange")]),
  st("Glued together, that's 16 bits. 16 isn't a multiple of 6, so pad with zeros to 18.", line=3, rm=["h", "i"], add=[var("b", "bits", "010010000110100100")], focus=["b"], mood="thinking"),
  st("Cut it into 6-bit chunks: 010010, 000110, 100100.", line=4, add=[lst("c", "chunks", ["010010", "000110", "100100"], "orange")], focus=["c"]),
  st("Each chunk is a number from 0 to 63 that picks a letter: 18 is S, 6 is G, 36 is k.", line=4, up=[U("c", items=['"S"', '"G"', '"k"'])], focus=["c"], mood="excited"),
  st("Pad with = until the length is a multiple of 4: SGk=", line=5, out="SGk="),
]),
"py-hashing": ex("Hashes catch tampering", '''
def h(text):
    n = 5381
    for ch in text:
        n = (n * 33 + ord(ch)) % 4294967296
    return n

saved = h("admin:x:0")
now = h("admin:x:0 hacked")
print(saved == now)
''', [
  st("A hash function is a machine that turns any text into a **fingerprint** number.", line=0, add=[fn("f", "h(text)")]),
  st("We save the fingerprint of the file today. That's our baseline.", line=6, add=[var("s", "saved", "fingerprint A")], focus=["s"]),
  st("Later, someone sneaks in a change. Even a tiny edit gives a **completely different** fingerprint.", line=7, add=[var("n", "now", "fingerprint B", "red")], focus=["n"], mood="surprised"),
  st("Comparing fingerprints reveals the change, without storing or comparing the whole files!", line=8, out="False", mood="excited"),
  st("For the challenge: hash both dicts, then sort files into modified, added and deleted.", mood="thinking"),
]),
"py-subnets": ex("Is this IP in the network?", '''
def to_int(ip):
    a, b, c, d = [int(x) for x in ip.split(".")]
    return (a << 24) | (b << 16) | (c << 8) | d

mask = ((1 << 24) - 1) << 8
print(to_int("192.168.1.77") & mask == to_int("192.168.1.0") & mask)
''', [
  st("An IP is really **one big 32-bit number**. `<<` slides each part into place.", line=2, add=[fn("f", "to_int(ip)", '"192.168.1.77" → 3232235853')], focus=["f"]),
  st("A /24 mask is 24 ones followed by 8 zeros: it keeps the **network** part and erases the host part.", line=4, add=[var("m", "mask", "255.255.255.0", "orange")], focus=["m"], mood="thinking"),
  st("Mask our IP: 192.168.1.77 becomes 192.168.1.0.", line=5, add=[val("x", "192.168.1.0", "IP & mask", "green")], focus=["x"]),
  st("Mask the network: still 192.168.1.0. They match, so the IP is inside!", line=5, out="True", focus=["x", "m"], mood="excited"),
  st("For any prefix, build the mask from the number after the slash, and remember /0 matches everything.", mood="thinking"),
]),
"py-validation": ex("Text vs. code", '''
name = "x' OR '1'='1"
query = "SELECT * FROM users WHERE name = '" + name + "'"
print(query)
safe = name.replace("'", "&#x27;")
print(safe)
''', [
  st("An attacker types something sneaky as their **name**.", line=0, add=[var("n", "name", '"x\' OR \'1\'=\'1"', "red")], mood="thinking"),
  st("Gluing it into a query turns their text into **code**. Now the query matches every user!", line=1, add=[var("q", "query", "...name = 'x' OR '1'='1'", "red")], out="SELECT * FROM users WHERE name = 'x' OR '1'='1'", focus=["q"], mood="surprised"),
  st("The real fix is parameterized queries. For HTML, we **escape** dangerous characters so they stay plain text.", line=3, add=[fn("f", ".replace()", "' → &#x27;")], focus=["f"]),
  st("Now the quote can't break out. Remember to escape & **first**, or you'll escape your own escapes!", line=4, out="x&#x27; OR &#x27;1&#x27;=&#x27;1", up=[U("n", mood="sad")], mood="excited"),
]),
"py-ioc-regex": ex("Hunting indicators", r'''
import re
report = "beacon to hxxp://bad[.]site/x from 45.9.1.7"
clean = report.replace("hxxp", "http").replace("[.]", ".")
print(re.findall(r"https?://\S+", clean))
print(re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", clean))
''', [
  st("Threat reports **defang** links like hxxp://bad[.]site so nobody clicks them by accident.", line=1, add=[var("r", "report", '"...hxxp://bad[.]site/x..."')], mood="thinking"),
  st("Step 1: **refang**. Turn hxxp back into http and [.] back into a dot.", line=2, add=[var("c", "clean", '"...http://bad.site/x..."', "green")], focus=["c"]),
  st("Step 2: a regex for URLs. `s?` means the s is optional, and `\\S+` means everything up to the next space.", line=3, out="['http://bad.site/x']", focus=["c"]),
  st("Step 3: a regex for IPs. `\\b` word boundaries stop it from matching part of a longer number.", line=4, out="['45.9.1.7']", mood="excited"),
  st("Do the same for 32- and 64-character hashes, and keep each list free of duplicates.", mood="thinking"),
]),
"py-csv-logs": ex("CSV rows become dictionaries", '''
text = "src,port,action\\n1.1.1.1,22,deny\\n2.2.2.2,80,allow"
lines = text.split("\\n")
header = lines[0].split(",")
row = dict(zip(header, lines[1].split(",")))
print(row["action"], int(row["port"]) + 1)
''', [
  st("CSV is just text: the first line names the columns, and every other line is a record.", line=0, add=[var("t", "text", '"src,port,action\\n..."')]),
  st("Split into lines, then split the header on commas.", line=2, add=[lst("h", "header", ['"src"', '"port"', '"action"'])], focus=["h"]),
  st("`zip` pairs each column name with that row's value, and dict() makes them into cards.", line=3, add=[dct("r", "row", [['"src"', '"1.1.1.1"'], ['"port"', '"22"'], ['"action"', '"deny"']], "orange")], focus=["r"], mood="excited"),
  st("Careful: every value is **text**. int() the port before doing math with it.", line=4, out="deny 23", focus=["r"], mood="thinking"),
  st("Skip blank lines and rows with the wrong number of fields, then count the denies by src.", mood="thinking"),
]),
# ── Unit 12 ──
"py-cap-parse": ex("Parsing one line into an Event", '''
line = "T1 sshd Failed password for root from 9.9.9.9"
parts = line.split()
if len(parts) == 8 and parts[2] == "Failed":
    event = {"ip": parts[7], "user": parts[5], "action": "fail"}
    print(event)
''', [
  st("A SIEM's first job is to turn messy text into neat, **same-shaped** records.", line=0, add=[var("l", "line", '"T1 sshd Failed ... 9.9.9.9"')], mood="thinking"),
  st("Split it into words. Each word has a position.", line=1, add=[lst("p", "parts", ['"T1"', '"sshd"', '"Failed"', '"password"', '"for"', '"root"', '"from"', '"9.9.9.9"'])], focus=["p"]),
  st("**Check the shape first!** The right number of words, and the right words in the right places. Anything else gets None.", line=2, focus=["p"], mood="thinking"),
  st("Then pick the pieces out by position: the user is word 5 and the IP is word 7.", line=3, add=[dct("e", "Event", [["ip", '"9.9.9.9"'], ["user", '"root"'], ["action", '"fail"']], "green")], focus=["e"], mood="excited"),
  st("In the challenge, build an Event object instead of a dict, and handle web lines with an int() status.", line=4, out="{'ip': '9.9.9.9', 'user': 'root', 'action': 'fail'}"),
]),
"py-cap-detect": ex("Counting per IP to catch attackers", '''
events = [("1.1.1.1", "fail"), ("1.1.1.1", "fail"), ("1.1.1.1", "fail"), ("1.1.1.1", "success")]
fails = {}
for ip, action in events:
    if action == "fail":
        fails[ip] = fails.get(ip, 0) + 1
    elif action == "success" and fails.get(ip, 0) >= 3:
        print("compromise from", ip, "after", fails[ip], "failures")
''', [
  st("Detections watch **many** events and keep a tally for each IP.", line=1, add=[dct("f", "fails", [])], mood="thinking"),
  st("Failure 1 from 1.1.1.1.", line=4, add=[val("e", '("1.1.1.1", "fail")', "event")], up=[U("f", pairs=[['"1.1.1.1"', "1"]])], focus=["f"]),
  st("Failure 2...", line=4, up=[U("f", pairs=[['"1.1.1.1"', "2"]])], focus=["f"]),
  st("Failure 3. On its own that might be a typo... but watch what happens next.", line=4, up=[U("f", pairs=[['"1.1.1.1"', "3"]])], focus=["f"], mood="thinking"),
  st("A **success** after 3 or more failures! The attacker probably guessed the password. Raise the alarm!", line=6, up=[U("e", '("1.1.1.1", "success")', mood="surprised")], out="compromise from 1.1.1.1 after 3 failures", focus=["e"], mood="surprised"),
  st("Keep similar tallies for users per IP (a set) and 404s per IP, then check thresholds after the loop.", mood="excited"),
]),
"py-cap-report": ex("Worst first, in neat columns", '''
alerts = [("scan", 5), ("compromise", 10)]
for rule, sev in sorted(alerts, key=lambda a: -a[1]):
    print(f"[{sev:>2}] {rule:<12}|")
''', [
  st("Analysts are busy, so the scariest alert goes **first**.", line=0, add=[lst("a", "alerts", ['("scan", 5)', '("compromise", 10)'])], mood="thinking"),
  st("Sorting by negative severity puts 10 before 5.", line=1, up=[U("a", items=['("compromise", 10)', '("scan", 5)'])], focus=["a"]),
  st("`{sev:>2}` right-aligns the number in 2 spaces, and `{rule:<12}` left-aligns the text in 12. That makes neat columns!", line=2, out="[10] compromise  |", mood="excited"),
  st("Every line lines up the same way.", line=2, out="[ 5] scan        |"),
  st("Finish with a summary line, and **return** the joined text instead of printing it.", mood="thinking"),
]),
}

from lessons_a import text, code, quiz

# Shared capstone code, reused as starter/solution text across the three capstone lessons.
CAP_EVENT = '''class Event:
    def __init__(self, time, source, ip, action, user=None, path=None, status=None):
        self.time = time
        self.source = source
        self.ip = ip
        self.action = action
        self.user = user
        self.path = path
        self.status = status

    def __repr__(self):
        return f"Event({self.time}, {self.source}, {self.ip}, {self.action})"
'''

CAP_PARSE = '''def parse_line(line):
    parts = line.split()
    if len(parts) < 3:
        return None
    time, source = parts[0], parts[1]
    if source == "sshd":
        if len(parts) != 8 or parts[3] != "password" or parts[4] != "for" or parts[6] != "from":
            return None
        if parts[2] == "Failed":
            action = "fail"
        elif parts[2] == "Accepted":
            action = "success"
        else:
            return None
        return Event(time, source, parts[7], action, user=parts[5])
    if source == "web":
        if len(parts) != 6:
            return None
        try:
            status = int(parts[5])
        except ValueError:
            return None
        return Event(time, source, parts[2], "http", path=parts[4], status=status)
    return None
'''

CAP_DETECT = '''def detect(events):
    fails = {}        # ip -> number of failed logins
    users = {}        # ip -> set of users it failed against
    not_found = {}    # ip -> number of 404s
    alerts = []
    seen_compromise = set()

    for e in events:
        if e.source == "sshd" and e.action == "fail":
            fails[e.ip] = fails.get(e.ip, 0) + 1
            users.setdefault(e.ip, set()).add(e.user)
        elif e.source == "sshd" and e.action == "success":
            n = fails.get(e.ip, 0)
            if n >= 3 and e.ip not in seen_compromise:
                seen_compromise.add(e.ip)
                alerts.append({"rule": "compromise", "ip": e.ip, "severity": 10,
                               "detail": f"success for {e.user} after {n} failures"})
        elif e.source == "web" and e.status == 404:
            not_found[e.ip] = not_found.get(e.ip, 0) + 1

    for ip, n in fails.items():
        if n >= 5:
            alerts.append({"rule": "brute_force", "ip": ip, "severity": 7, "detail": f"{n} failed logins"})
    for ip, targeted in users.items():
        if len(targeted) >= 3:
            alerts.append({"rule": "password_spray", "ip": ip, "severity": 8, "detail": f"{len(targeted)} users targeted"})
    for ip, n in not_found.items():
        if n >= 4:
            alerts.append({"rule": "web_scan", "ip": ip, "severity": 5, "detail": f"{n} not-found requests"})
    return alerts
'''

CAP_LOG = '''LOG = """2026-12-21T05:40:01 sshd Failed password for root from 203.0.113.9
2026-12-21T05:40:02 sshd Failed password for root from 203.0.113.9
2026-12-21T05:40:03 sshd Failed password for admin from 203.0.113.9
2026-12-21T05:40:04 sshd Failed password for oracle from 203.0.113.9
2026-12-21T05:40:05 sshd Failed password for root from 203.0.113.9
2026-12-21T05:40:09 sshd Accepted password for oracle from 203.0.113.9
2026-12-21T05:41:00 sshd Accepted password for ana from 10.0.0.12
2026-12-21T05:41:30 web 198.51.100.7 GET /admin 404
2026-12-21T05:41:31 web 198.51.100.7 GET /wp-login.php 404
2026-12-21T05:41:32 web 198.51.100.7 GET /.env 404
2026-12-21T05:41:33 web 198.51.100.7 GET /.git/config 404
2026-12-21T05:41:40 web 10.0.0.12 GET /index.html 200
garbage line that should be skipped
2026-12-21T05:42:00 sshd Failed password for ben from 10.0.0.12"""
'''

UNITS_D = [
# ─────────────────────────────── UNIT 11 ───────────────────────────────
{
 "id": "u11", "title": "Security Toolkit", "icon": "lock.shield",
 "summary": "Bits, encodings, XOR, hashing, subnets, validation and threat hunting.",
 "lessons": [
  {
   "id": "py-binary-hex", "title": "Binary, Hex & Bitwise", "minutes": 12, "xp": 45,
   "skills": ["Numbers", "Operators"],
   "summary": "Think like the machine: bits, bytes and flags.",
   "sections": [
    text("""
Computers store everything as **bits** (0 or 1). Eight bits make a **byte**, which can hold 0 to 255.

- **Binary** (base 2): `0b1010` is 10
- **Hexadecimal** (base 16, digits 0–9 then a–f): `0xff` is 255. One hex digit is exactly 4 bits, which is why hex is everywhere in security: hashes, memory addresses, MAC addresses, packet dumps.
"""),
    code("""
n = 202
print(bin(n), hex(n))
print(int("11001010", 2), int("ca", 16))
print(f"{n:08b}")   # 8-digit binary, padded with zeros
print(f"{n:02x}")   # 2-digit hex
"""),
    text("""
**Bitwise operators** work on individual bits:
- `&` (AND): 1 only where **both** bits are 1. Used to **test** or **mask** bits.
- `|` (OR): 1 where **either** is 1. Used to **set** bits.
- `^` (XOR): 1 where the bits **differ**.
- `<<` / `>>`: shift bits left or right (multiply or divide by 2).

Many protocols pack several on/off **flags** into one number. TCP does this: SYN is 2, ACK is 16, and a SYN-ACK packet has flags 2 | 16 = 18.
"""),
    code("""
SYN, ACK = 2, 16
flags = 18
print("SYN set?", flags & SYN != 0)
print("ACK set?", flags & ACK != 0)
print(f"{flags:08b}")
"""),
    quiz("What is 0b1100 & 0b1010?", ["0b1110 (14)", "0b1000 (8)", "0b0110 (6)"], 1,
         "AND keeps only the bits that are 1 in both: 1100 and 1010 share just the left bit, giving 1000, which is 8."),
   ],
   "career": {
    "cyber": "Packet analysis in Wireshark and tcpdump, reading hex dumps of malware, file signatures (\"magic bytes\" like 4D 5A for Windows executables), and Linux permission bits (chmod 755) all need comfort with binary and hex. Nmap's SYN scan is literally about which TCP flag bits are set.",
    "software": "Bit flags, colors (#FF8800), permissions and low-level protocols all use hex and bitwise ops.",
    "data": "Binary file formats and compression work at the bit level, and hex shows up when inspecting raw data.",
    "it": "Subnet masks, MAC addresses and file permissions are all binary or hex under the hood.",
    "general": "Understanding bits and bytes demystifies how computers actually store everything."
   },
   "challenge": {
    "prompt": "TCP flags: `FIN=1, SYN=2, RST=4, PSH=8, ACK=16, URG=32`.\n\n1. Write `decode_flags(n)` that returns the list of flag **names** set in `n`, in the order above. `decode_flags(18)` returns `[\"SYN\", \"ACK\"]`.\n2. Write `ip_to_binary(ip)` that returns each octet as 8-digit binary, joined by dots. `ip_to_binary(\"192.168.1.10\")` returns `\"11000000.10101000.00000001.00001010\"`.",
    "starterCode": "FLAGS = [(\"FIN\", 1), (\"SYN\", 2), (\"RST\", 4), (\"PSH\", 8), (\"ACK\", 16), (\"URG\", 32)]\n\ndef decode_flags(n):\n    pass\n\ndef ip_to_binary(ip):\n    pass\n",
    "tests": [
      {"name": "SYN-ACK", "assertCode": "assert decode_flags(18) == ['SYN', 'ACK'], 'flags 18 = SYN (2) + ACK (16)'"},
      {"name": "Other flags", "assertCode": "assert decode_flags(2) == ['SYN'], 'flags 2 is just SYN'\nassert decode_flags(0) == [], 'flags 0 means no flags'\nassert decode_flags(41) == ['FIN', 'PSH', 'URG'], '41 = 1 + 8 + 32'"},
      {"name": "IP to binary", "assertCode": "assert ip_to_binary('192.168.1.10') == '11000000.10101000.00000001.00001010', 'each octet should be 8 binary digits'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert ip_to_binary('0.255.7.128') == '00000000.11111111.00000111.10000000'\nassert decode_flags(63) == ['FIN', 'SYN', 'RST', 'PSH', 'ACK', 'URG']"}
    ],
    "mustUse": [{"pattern": r"&", "message": "Use & to test each flag bit."}],
    "hints": [
      "decode_flags: return [name for name, bit in FLAGS if n & bit]",
      "ip_to_binary: split on \".\", convert each part with int(), and format each one with f\"{num:08b}\"",
      "return \".\".join(f\"{int(p):08b}\" for p in ip.split(\".\"))"
    ],
    "solution": """
FLAGS = [("FIN", 1), ("SYN", 2), ("RST", 4), ("PSH", 8), ("ACK", 16), ("URG", 32)]

def decode_flags(n):
    return [name for name, bit in FLAGS if n & bit]

def ip_to_binary(ip):
    return ".".join(f"{int(p):08b}" for p in ip.split("."))
"""
   }
  },
  {
   "id": "py-xor", "title": "XOR Encryption", "minutes": 12, "xp": 50,
   "skills": ["Operators", "Strings", "Problem solving"],
   "summary": "The building block of real ciphers, and how it breaks.",
   "sections": [
    text("""
XOR has a magic property: `(a ^ k) ^ k == a`. XOR a value with a key to scramble it, then XOR with the **same key** to get it back. The same function encrypts and decrypts.

Text becomes numbers with `ord()`, and numbers become text with `chr()`. A short key **repeats** across the message.
"""),
    code("""
def xor_text(message, key):
    out = []
    for i, ch in enumerate(message):
        k = key[i % len(key)]          # repeat the key
        out.append(ord(ch) ^ ord(k))
    return out

secret = xor_text("attack at dawn", "key")
print(secret)
print("".join(f"{b:02x}" for b in secret))   # as hex

back = "".join(chr(b ^ ord("key"[i % 3])) for i, b in enumerate(secret))
print(back)
"""),
    text("""
**Why repeating-key XOR is weak:** if an attacker knows (or guesses) part of the plaintext, XOR-ing it with the ciphertext **reveals the key**, because `plain ^ cipher == key`. Files start with predictable headers, and messages start with "Hello" or "{"...

Real ciphers like AES still use XOR inside, but with keys that never repeat in a predictable way. A **one-time pad** (a truly random key as long as the message, never reused) is provably unbreakable.
"""),
    quiz("If cipher = plain ^ key, what is plain ^ cipher?", ["0", "key", "plain"], 1,
         "plain ^ (plain ^ key) = (plain ^ plain) ^ key = 0 ^ key = key. That's the known-plaintext attack."),
   ],
   "career": {
    "cyber": "Malware authors love simple XOR to hide strings and payloads from antivirus. Reverse engineers and analysts decode XOR-obfuscated malware constantly (tools like CyberChef have an \"XOR brute force\" button for this reason). It's also a CTF favorite.",
    "software": "XOR appears in checksums, hashing, graphics and the internals of real crypto libraries.",
    "data": "XOR-based hashing tricks show up in data structures like Bloom filters and hash functions.",
    "it": "RAID 5 storage uses XOR parity to rebuild a failed disk from the others.",
    "general": "XOR shows how simple operations combine into powerful ideas."
   },
   "challenge": {
    "prompt": "1. Write `encrypt(message, key)` that repeating-key XORs the message and returns a **hex string** (two lowercase hex digits per character).\n2. Write `decrypt(hex_text, key)` that reverses it and returns the original text.\n\n`encrypt(\"hi\", \"k\")` returns `\"0302\"` (since 104 ^ 107 = 3 and 105 ^ 107 = 2).\n\nTip: `int(\"0f\", 16)` turns two hex digits back into a number.",
    "starterCode": "def encrypt(message, key):\n    pass\n\ndef decrypt(hex_text, key):\n    pass\n",
    "tests": [
      {"name": "Encrypt", "assertCode": "assert encrypt('hi', 'k') == '0302', 'expected \"0302\"'"},
      {"name": "Round trip", "assertCode": "c = encrypt('meet at the docks at midnight', 'secret')\nassert decrypt(c, 'secret') == 'meet at the docks at midnight', 'decrypting with the same key should give back the original text'"},
      {"name": "Key repeats", "assertCode": "assert encrypt('aaaa', 'ab') == '00030003', 'the key should repeat: a^a=0, a^b=3, ...'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert decrypt(encrypt('x', 'longkey'), 'longkey') == 'x'\nassert len(encrypt('abc', 'k')) == 6"}
    ],
    "mustUse": [{"pattern": r"\^", "message": "Use the ^ (XOR) operator."}],
    "hints": [
      "encrypt: for i, ch in enumerate(message): b = ord(ch) ^ ord(key[i % len(key)]) and add f\"{b:02x}\" to the result.",
      "decrypt: walk through the hex two characters at a time: for i in range(0, len(hex_text), 2): b = int(hex_text[i:i+2], 16)",
      "The key index for byte number j is j % len(key), where j = i // 2. Then out += chr(b ^ ord(key[j % len(key)]))"
    ],
    "solution": """
def encrypt(message, key):
    out = ""
    for i, ch in enumerate(message):
        b = ord(ch) ^ ord(key[i % len(key)])
        out += f"{b:02x}"
    return out

def decrypt(hex_text, key):
    out = ""
    for i in range(0, len(hex_text), 2):
        j = i // 2
        b = int(hex_text[i:i + 2], 16)
        out += chr(b ^ ord(key[j % len(key)]))
    return out
"""
   },
   "stretch": {
    "prompt": "**Stretch: known-plaintext attack.** You intercepted a hex ciphertext, and you know the message starts with `\"Report:\"`. You also know the key is `key_len` characters long.\n\nWrite `recover_key(hex_text, known, key_len)` that returns the key by XOR-ing the known start with the ciphertext.",
    "starterCode": "def recover_key(hex_text, known, key_len):\n    pass\n",
    "tests": [
      {"name": "Recovers the key", "assertCode": "c = '39001e010b1f5f4e0f1507451d170a1f00031d590c0a'\nassert recover_key(c, 'Report:', 5) == 'kenny', 'the key should be \"kenny\"'"},
      {"name": "Another key", "assertCode": "m = 'Report: all clear'\nk = 'zx'\nc = ''.join(f\"{ord(ch) ^ ord(k[i % 2]):02x}\" for i, ch in enumerate(m))\nassert recover_key(c, 'Report:', 2) == 'zx', 'the key should be \"zx\"'"}
    ],
    "hints": [
      "Only the first key_len bytes are needed. Key character i = known[i] XOR cipher byte i.",
      "Cipher byte i is int(hex_text[2*i:2*i+2], 16).",
      "return \"\".join(chr(ord(known[i]) ^ int(hex_text[2*i:2*i+2], 16)) for i in range(key_len))"
    ],
    "solution": """
def recover_key(hex_text, known, key_len):
    key = ""
    for i in range(key_len):
        c = int(hex_text[2 * i:2 * i + 2], 16)
        key += chr(ord(known[i]) ^ c)
    return key
"""
   }
  },
  {
   "id": "py-base64", "title": "Encoding: Base64 by Hand", "minutes": 15, "xp": 55,
   "skills": ["Strings", "Operators", "Problem solving"],
   "summary": "Encoding is not encryption. Build Base64 yourself to really get it.",
   "sections": [
    text("""
**Encoding** changes how data is represented so it can travel safely (in email, URLs, JSON). There's **no key**, and anyone can reverse it. **Encryption** needs a secret key. Mixing these up is a classic security mistake: Base64 "protects" nothing.

**Base64** turns bytes into 64 safe characters: `A–Z a–z 0–9 + /`. How it works:
1. Turn the text into bytes (8 bits each).
2. Glue all the bits together.
3. Cut them into **6-bit** chunks. 6 bits is 0 to 63, which picks a character from the alphabet.
4. If the last chunk is short, pad it with zeros, then add `=` signs so the output length is a multiple of 4.
"""),
    code("""
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
text = "Man"
bits = "".join(f"{ord(c):08b}" for c in text)
print(bits)
chunks = [bits[i:i+6] for i in range(0, len(bits), 6)]
print(chunks)
print("".join(ALPHA[int(c, 2)] for c in chunks))
""", "3 bytes = 24 bits = exactly 4 Base64 characters. \"Man\" becomes \"TWFu\"."),
    text("""
You'll spot Base64 everywhere: email attachments, JWT tokens (`eyJ...`), basic-auth headers, and in attacks such as `powershell -enc <base64>`, which hides commands from casual inspection.
"""),
    quiz("An app stores passwords Base64-encoded. Is that secure?", ["Yes, it's scrambled", "No, anyone can decode it instantly, because encoding has no key", "Only if the passwords are long"], 1,
         "Base64 is reversible by anyone. Passwords should be hashed with a slow, salted algorithm like bcrypt or Argon2."),
   ],
   "career": {
    "cyber": "Decoding Base64 is a daily SOC task: obfuscated PowerShell (-enc), suspicious email attachments, JWTs and web payloads. Knowing that encoding is not encryption also helps you spot real vulnerabilities, like \"encrypted\" secrets that are only Base64.",
    "software": "Base64 is used for data URLs, API tokens, file uploads in JSON and auth headers.",
    "data": "Binary data (images, files) is often Base64-encoded inside JSON and CSV exports.",
    "it": "Kubernetes secrets, certificates (PEM files) and many configs store data as Base64.",
    "general": "Building Base64 yourself teaches bits, chunking and lookup tables, all fundamental skills."
   },
   "challenge": {
    "prompt": "Write `b64encode(text)` that Base64-encodes an ASCII string **without** any library.\n\n- `\"Man\"` gives `\"TWFu\"`\n- `\"Ma\"` gives `\"TWE=\"`\n- `\"M\"` gives `\"TQ==\"`\n\nPadding rule: if the bit string's length isn't a multiple of 6, add zeros on the right. Then add `=` until the output length is a multiple of 4.",
    "starterCode": "ALPHA = \"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/\"\n\ndef b64encode(text):\n    pass\n",
    "tests": [
      {"name": "Man", "assertCode": "assert b64encode('Man') == 'TWFu', 'expected \"TWFu\"'"},
      {"name": "Padding", "assertCode": "assert b64encode('Ma') == 'TWE=', 'expected \"TWE=\"'\nassert b64encode('M') == 'TQ==', 'expected \"TQ==\"'"},
      {"name": "Longer text", "assertCode": "assert b64encode('hello world') == 'aGVsbG8gd29ybGQ=', 'expected \"aGVsbG8gd29ybGQ=\"'"},
      {"name": "Empty", "assertCode": "assert b64encode('') == '', 'empty in, empty out'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert b64encode('admin:hunter2') == 'YWRtaW46aHVudGVyMg=='\nassert b64encode('Cyber!') == 'Q3liZXIh'"}
    ],
    "mustNotUse": [{"pattern": r"import\s+base64", "message": "Build it yourself, without the base64 module."}],
    "hints": [
      "bits = \"\".join(f\"{ord(c):08b}\" for c in text). Then while len(bits) % 6 != 0: bits += \"0\"",
      "Build the output: for i in range(0, len(bits), 6): out += ALPHA[int(bits[i:i+6], 2)]",
      "Finally pad: while len(out) % 4 != 0: out += \"=\""
    ],
    "solution": """
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

def b64encode(text):
    bits = "".join(f"{ord(c):08b}" for c in text)
    while len(bits) % 6 != 0:
        bits += "0"
    out = ""
    for i in range(0, len(bits), 6):
        out += ALPHA[int(bits[i:i + 6], 2)]
    while len(out) % 4 != 0:
        out += "="
    return out
"""
   },
   "stretch": {
    "prompt": "**Stretch:** Write `b64decode(data)` that reverses it and returns the original text. Strip the `=` padding, turn each character into its 6-bit value, join the bits, and read 8 bits at a time (ignoring leftover bits at the end).",
    "starterCode": "ALPHA = \"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/\"\n\ndef b64decode(data):\n    pass\n",
    "tests": [
      {"name": "Decodes", "assertCode": "assert b64decode('TWFu') == 'Man', 'expected \"Man\"'\nassert b64decode('TQ==') == 'M', 'expected \"M\"'"},
      {"name": "Suspicious command", "assertCode": "assert b64decode('d2hvYW1pIC9hbGw=') == 'whoami /all', 'expected \"whoami /all\"'"},
      {"name": "Basic auth header", "assertCode": "assert b64decode('YWRtaW46aHVudGVyMg==') == 'admin:hunter2', 'expected \"admin:hunter2\"'"}
    ],
    "mustNotUse": [{"pattern": r"import\s+base64", "message": "Build it yourself."}],
    "hints": [
      "data = data.rstrip(\"=\"), then bits = \"\".join(f\"{ALPHA.index(c):06b}\" for c in data)",
      "Read whole bytes: for i in range(0, len(bits) - 7, 8):",
      "out += chr(int(bits[i:i+8], 2))"
    ],
    "solution": """
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

def b64decode(data):
    data = data.rstrip("=")
    bits = "".join(f"{ALPHA.index(c):06b}" for c in data)
    out = ""
    for i in range(0, len(bits) - 7, 8):
        out += chr(int(bits[i:i + 8], 2))
    return out
"""
   }
  },
  {
   "id": "py-hashing", "title": "Hashing & Integrity", "minutes": 12, "xp": 50,
   "skills": ["Operators", "Dictionaries", "Problem solving"],
   "summary": "Fingerprint data, detect tampering, and store passwords properly.",
   "sections": [
    text("""
A **hash function** turns any input into a fixed-size "fingerprint". Good cryptographic hashes (like SHA-256):
- always give the **same output** for the same input
- change **completely** if even one character changes
- can't be **reversed**: you can't get the input back from the hash
- make it practically impossible to find two inputs with the same hash

Uses: checking files haven't been tampered with, identifying malware by hash, and storing passwords.
"""),
    code("""
def djb2(text):
    h = 5381
    for ch in text:
        h = (h * 33 + ord(ch)) % (2 ** 32)
    return f"{h:08x}"

print(djb2("hello"))
print(djb2("hello!"))   # tiny change, very different output
print(djb2("hello"))    # same input, same hash
""", "djb2 is a simple, fast, non-cryptographic hash. Good for learning, NOT for security."),
    text("""
**Passwords:** never store them in plain text, and never just encrypt them. Store a **slow, salted hash** (bcrypt, scrypt, Argon2). The **salt** is random data added to each password before hashing, so two users with the same password get different hashes, and attackers can't use precomputed tables.

**File integrity monitoring:** record the hash of every important file (a **baseline**). Later, re-hash and compare. Any difference means the file changed.
"""),
    quiz("Why are fast hashes like MD5 bad for storing passwords?", ["They're too long", "Attackers can try billions of guesses per second", "They can't hash numbers"], 1,
         "Speed helps attackers brute-force. Password hashes are deliberately slow and salted."),
   ],
   "career": {
    "cyber": "Hashes are everywhere in security: malware is shared and searched by SHA-256 on VirusTotal, forensic evidence is hashed to prove it wasn't altered, tools like Tripwire and OSSEC do file integrity monitoring, and cracking leaked password hashes (with hashcat or John the Ripper) is a whole specialty.",
    "software": "Hashes power dictionaries and sets, git commit IDs, caching and password storage.",
    "data": "Hashing is used to de-duplicate records and anonymize identifiers like emails.",
    "it": "Verifying downloaded installers against their published SHA-256 protects against tampered software.",
    "general": "A hash is a fingerprint for data, one of computing's most useful ideas."
   },
   "challenge": {
    "prompt": "Build a mini file-integrity monitor (using `djb2`, provided).\n\nWrite `check_integrity(baseline, current)` where both are dicts mapping **filename to file contents**. Hash each file and return a dict with three **sorted** lists:\n- `\"modified\"`: in both, but the hashes differ\n- `\"added\"`: only in current\n- `\"deleted\"`: only in baseline",
    "starterCode": "def djb2(text):\n    h = 5381\n    for ch in text:\n        h = (h * 33 + ord(ch)) % (2 ** 32)\n    return f\"{h:08x}\"\n\ndef check_integrity(baseline, current):\n    pass\n",
    "tests": [
      {"name": "Detects changes", "assertCode": "b = {'/etc/passwd': 'root:x:0:0', '/etc/hosts': '127.0.0.1 localhost', '/bin/ls': 'ELF...'}\nc = {'/etc/passwd': 'root:x:0:0\\nhacker:x:0:0', '/etc/hosts': '127.0.0.1 localhost', '/tmp/x.sh': 'nc -e /bin/sh'}\nr = check_integrity(b, c)\nassert r == {'modified': ['/etc/passwd'], 'added': ['/tmp/x.sh'], 'deleted': ['/bin/ls']}, 'got ' + str(r)"},
      {"name": "Nothing changed", "assertCode": "b = {'a': '1'}\nassert check_integrity(b, dict(b)) == {'modified': [], 'added': [], 'deleted': []}, 'identical files: nothing to report'"},
      {"name": "Uses hashes", "assertCode": "calls = []\n_orig = djb2\ndef djb2(t):\n    calls.append(t)\n    return _orig(t)\ncheck_integrity({'a': 'x'}, {'a': 'y'})\nassert len(calls) >= 2, 'compare hashes made with djb2, not the raw contents'"},
      {"name": "Hidden", "hidden": True, "assertCode": "r = check_integrity({}, {'b': '1', 'a': '2'})\nassert r['added'] == ['a', 'b'] and r['deleted'] == [] and r['modified'] == []"}
    ],
    "hints": [
      "Hash both sides first: base_h = {name: djb2(data) for name, data in baseline.items()}, and the same for current.",
      "modified: names in both where base_h[n] != cur_h[n]. added: names in cur_h not in base_h. deleted: the reverse.",
      "Return {\"modified\": sorted(...), \"added\": sorted(...), \"deleted\": sorted(...)}"
    ],
    "solution": """
def djb2(text):
    h = 5381
    for ch in text:
        h = (h * 33 + ord(ch)) % (2 ** 32)
    return f"{h:08x}"

def check_integrity(baseline, current):
    base_h = {name: djb2(data) for name, data in baseline.items()}
    cur_h = {name: djb2(data) for name, data in current.items()}
    modified = [n for n in base_h if n in cur_h and base_h[n] != cur_h[n]]
    added = [n for n in cur_h if n not in base_h]
    deleted = [n for n in base_h if n not in cur_h]
    return {"modified": sorted(modified), "added": sorted(added), "deleted": sorted(deleted)}
"""
   }
  },
  {
   "id": "py-subnets", "title": "IP Addresses & Subnets", "minutes": 14, "xp": 55,
   "skills": ["Operators", "Numbers", "Problem solving"],
   "summary": "CIDR notation, masks, and checking whether an IP is in a network.",
   "sections": [
    text("""
An IPv4 address is really a **32-bit number**, written as four bytes. `10.0.0.5` is `10×256³ + 0×256² + 0×256 + 5`.

**CIDR notation** like `192.168.1.0/24` means "the first **24 bits** are the network, and the rest identify hosts". A /24 has 2^(32−24) = 256 addresses, a /16 has 65,536, and a /32 is a single host.

To test whether an IP is in a network, build a **mask** of 24 one-bits followed by 8 zero-bits, then compare the network bits: `(ip & mask) == (network & mask)`.
"""),
    code("""
def ip_to_int(ip):
    a, b, c, d = [int(x) for x in ip.split(".")]
    return (a << 24) | (b << 16) | (c << 8) | d

print(ip_to_int("10.0.0.5"))
prefix = 24
mask = ((1 << prefix) - 1) << (32 - prefix)
print(f"{mask:032b}")
print(ip_to_int("192.168.1.77") & mask == ip_to_int("192.168.1.0") & mask)
print(ip_to_int("192.168.2.77") & mask == ip_to_int("192.168.1.0") & mask)
"""),
    text("""
`x << 24` shifts bits left by 24 places (multiplying by 2²⁴). `|` combines the pieces. `(1 << n) - 1` makes n one-bits in a row.
"""),
    quiz("How many addresses are in a /28 network?", ["28", "16", "256"], 1,
         "32 − 28 = 4 host bits, and 2⁴ = 16 addresses."),
   ],
   "career": {
    "cyber": "Firewall rules, security group configs, allowlists, threat-intel feeds and network segmentation are all written in CIDR. \"Is this attacker IP inside our network?\" and \"which subnet is this host in?\" are daily questions. Subnetting is also on Security+, Network+ and CCNA exams.",
    "software": "Rate limiters, geo-IP lookups and access controls check whether IPs fall in CIDR ranges.",
    "data": "Network data analysis groups traffic by subnet to spot patterns.",
    "it": "Network engineers design subnets, VLANs and cloud VPCs with exactly this math.",
    "general": "This shows how bitwise operations solve a very practical real-world problem."
   },
   "challenge": {
    "prompt": "Write:\n1. `ip_to_int(ip)`: dotted IP to a 32-bit integer\n2. `in_cidr(ip, cidr)`: True if `ip` is inside a network like `\"10.0.0.0/8\"`\n3. `matching_rule(ip, rules)`: `rules` is a list of `(cidr, action)` tuples. Return the action of the **first** matching rule, or `\"deny\"` if none match (default deny!).",
    "starterCode": "def ip_to_int(ip):\n    pass\n\ndef in_cidr(ip, cidr):\n    pass\n\ndef matching_rule(ip, rules):\n    pass\n",
    "tests": [
      {"name": "ip_to_int", "assertCode": "assert ip_to_int('0.0.0.1') == 1, '0.0.0.1 is 1'\nassert ip_to_int('1.0.0.0') == 16777216, '1.0.0.0 is 16777216'\nassert ip_to_int('192.168.1.10') == 3232235786, '192.168.1.10 is 3232235786'"},
      {"name": "in_cidr", "assertCode": "assert in_cidr('10.20.30.40', '10.0.0.0/8'), '10.20.30.40 is in 10.0.0.0/8'\nassert not in_cidr('11.0.0.1', '10.0.0.0/8'), '11.0.0.1 is not in 10.0.0.0/8'\nassert in_cidr('192.168.1.255', '192.168.1.0/24'), '.255 is still in the /24'\nassert not in_cidr('192.168.2.0', '192.168.1.0/24'), '192.168.2.0 is the next network'"},
      {"name": "Edge prefixes", "assertCode": "assert in_cidr('8.8.8.8', '0.0.0.0/0'), '/0 contains every address'\nassert in_cidr('8.8.8.8', '8.8.8.8/32'), 'a /32 contains exactly that IP'\nassert not in_cidr('8.8.8.9', '8.8.8.8/32'), 'a /32 contains only one IP'"},
      {"name": "Firewall rules", "assertCode": "rules = [('10.0.5.0/24', 'deny'), ('10.0.0.0/8', 'allow')]\nassert matching_rule('10.0.5.9', rules) == 'deny', 'the first matching rule wins'\nassert matching_rule('10.9.9.9', rules) == 'allow', '10.9.9.9 matches the second rule'\nassert matching_rule('8.8.8.8', rules) == 'deny', 'no match means default deny'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert in_cidr('172.31.255.255', '172.16.0.0/12')\nassert not in_cidr('172.32.0.0', '172.16.0.0/12')"}
    ],
    "mustUse": [{"pattern": r"<<|>>", "message": "Use bit shifts (<<) to build the number and the mask."}],
    "hints": [
      "ip_to_int: a, b, c, d = [int(x) for x in ip.split(\".\")], then return (a << 24) | (b << 16) | (c << 8) | d",
      "in_cidr: net, prefix = cidr.split(\"/\"), prefix = int(prefix), mask = ((1 << prefix) - 1) << (32 - prefix). Careful: for /0 the mask must be 0, and this formula gives that.",
      "return ip_to_int(ip) & mask == ip_to_int(net) & mask. matching_rule: loop, return the action on the first match, then return \"deny\"."
    ],
    "solution": """
def ip_to_int(ip):
    a, b, c, d = [int(x) for x in ip.split(".")]
    return (a << 24) | (b << 16) | (c << 8) | d

def in_cidr(ip, cidr):
    net, prefix = cidr.split("/")
    prefix = int(prefix)
    mask = ((1 << prefix) - 1) << (32 - prefix)
    return ip_to_int(ip) & mask == ip_to_int(net) & mask

def matching_rule(ip, rules):
    for cidr, action in rules:
        if in_cidr(ip, cidr):
            return action
    return "deny"
"""
   }
  },
  {
   "id": "py-validation", "title": "Input Validation & Injection", "minutes": 13, "xp": 50,
   "skills": ["Strings", "Errors", "Problem solving"],
   "summary": "Why string-building is dangerous, and how allowlists and escaping fix it.",
   "sections": [
    text("""
**Injection** happens when user input is treated as **code** instead of **data**. It's been one of the top web vulnerabilities for over 20 years (see the OWASP Top 10).

Here's a vulnerable SQL query built by gluing strings together:
"""),
    code("""
def build_query(username):
    return "SELECT * FROM users WHERE name = '" + username + "'"

print(build_query("ana"))
print(build_query("' OR '1'='1"))   # now it matches every user!
""", "Never build queries like this. Real code uses parameterized queries: cursor.execute(\"... WHERE name = ?\", (username,))"),
    text("""
The defenses, in order of preference:
1. **Keep code and data separate:** parameterized queries and safe APIs.
2. **Allowlist validation:** define exactly what's allowed (like `^[a-z0-9_]{3,16}$`) and reject everything else. Denylists ("block the word DROP") always miss something.
3. **Escape output for its context:** when showing user text in HTML, turn `<` into `&lt;` so a `<script>` can't run (that's how **XSS** is prevented).

**Path traversal** is another classic: a user asks for the file `../../etc/passwd` and escapes the folder they were supposed to stay in.
"""),
    code(r"""
import re
USERNAME = re.compile(r"^[a-z0-9_]{3,16}$")
for name in ["ana_99", "ana'; DROP TABLE users;--", "AB"]:
    print(name, "->", bool(USERNAME.match(name)))
"""),
    quiz("Which is the strongest defense against SQL injection?", ["Removing the word SELECT from input", "Parameterized queries", "Making the input uppercase"], 1,
         "Parameterized queries send the data separately from the SQL code, so input can never change the query's structure."),
   ],
   "career": {
    "cyber": "Injection (SQL, command, XSS, path traversal) is core to web application security. Pentesters and bug bounty hunters test for it, and AppSec engineers review code and build defenses against it. Burp Suite, a key tool of the trade, is largely about finding these flaws.",
    "software": "Every developer who touches user input needs to know this. Secure coding is part of professional code review.",
    "data": "Data pipelines that build SQL from strings can be injected too. Data engineers use parameterized queries.",
    "it": "Admin scripts that pass user input into shell commands risk command injection, so validate and use safe APIs.",
    "general": "\"Never trust user input\" is one of the most important rules in all of programming."
   },
   "challenge": {
    "prompt": "Write two defensive functions:\n\n1. `escape_html(text)` replaces `&` `<` `>` `\"` `'` with `&amp;` `&lt;` `&gt;` `&quot;` `&#x27;`. **Replace `&` first!** (Why? Think about what happens to `&lt;` otherwise.)\n\n2. `safe_path(filename)` returns `\"/var/app/files/\" + filename` for safe names, or raises `ValueError` if the name is empty, contains `..`, `/`, or `\\`, or starts with a `.`",
    "starterCode": "def escape_html(text):\n    pass\n\ndef safe_path(filename):\n    pass\n",
    "tests": [
      {"name": "Escapes a script tag", "assertCode": "assert escape_html('<script>alert(1)</script>') == '&lt;script&gt;alert(1)&lt;/script&gt;', 'the script tag should be escaped'"},
      {"name": "Escapes quotes and &", "assertCode": "r = escape_html('Tom & \"Jerry\" \\'s')\nassert r == 'Tom &amp; &quot;Jerry&quot; &#x27;s', 'got ' + r"},
      {"name": "No double escaping", "assertCode": "assert escape_html('<') == '&lt;', 'escape & first so &lt; does not become &amp;lt;'"},
      {"name": "Safe filename", "assertCode": "assert safe_path('report.pdf') == '/var/app/files/report.pdf', 'a normal filename is allowed'"},
      {"name": "Blocks traversal", "assertCode": "for bad in ['../../etc/passwd', '/etc/passwd', '..', 'a\\\\b', '.env', '']:\n    try:\n        safe_path(bad)\n        assert False, repr(bad) + ' should raise ValueError'\n    except ValueError:\n        pass"}
    ],
    "mustUse": [{"pattern": r"raise\s+ValueError", "message": "Raise ValueError for unsafe filenames."}],
    "hints": [
      "Chain replaces: text.replace(\"&\", \"&amp;\").replace(\"<\", \"&lt;\")... and so on.",
      "safe_path: if not filename or filename.startswith(\".\"): raise ValueError(...)",
      "Then: if \"..\" in filename or \"/\" in filename or \"\\\\\" in filename: raise ValueError(...). Otherwise return the joined path."
    ],
    "solution": """
def escape_html(text):
    return (text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#x27;"))

def safe_path(filename):
    if not filename or filename.startswith("."):
        raise ValueError(f"unsafe filename: {filename!r}")
    if ".." in filename or "/" in filename or "\\\\" in filename:
        raise ValueError(f"unsafe filename: {filename!r}")
    return "/var/app/files/" + filename
"""
   }
  },
  {
   "id": "py-ioc-regex", "title": "Threat Hunting with Regex", "minutes": 14, "xp": 55,
   "skills": ["Modules", "Strings", "Problem solving"],
   "summary": "Extract indicators of compromise (IPs, hashes, URLs) from messy text.",
   "sections": [
    text("""
Threat reports, emails and logs are full of **IOCs** (indicators of compromise): IPs, domains, URLs, file hashes. Pulling them out by hand is slow, and **regular expressions** do it instantly.

Regex building blocks:
- `\\d` digit, `\\w` letter/digit/underscore, `\\s` whitespace, `.` any character (`\\.` is a real dot)
- `[a-f0-9]` any one of those characters
- `+` one or more, `*` zero or more, `{32}` exactly 32, `{1,3}` 1 to 3
- `\\b` a word boundary, so you don't match part of a longer word
- `( )` a group: `findall` returns just the group
"""),
    code(r"""
import re
report = '''Beacon to 45.77.12.9 and hxxp://evil[.]example/payload observed.
Dropped file md5 44d88612fea8a8f36de82e1278abb02f, also seen from 103.21.244.1.
Contact: soc@company.com'''

print(re.findall(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", report))
print(re.findall(r"\b[a-fA-F0-9]{32}\b", report))
print(re.findall(r"[\w.]+@[\w.]+", report))
"""),
    text("""
**Defanging:** analysts write URLs as `hxxp://evil[.]com` so nobody accidentally clicks them, and so email filters don't block the report. Tools need to **refang** them back (`hxxp` to `http`, `[.]` to `.`) before matching, and defang them again when writing reports.
"""),
    quiz("Why add \\b around a hash pattern like [a-f0-9]{32}?", ["To make it faster", "So it doesn't match 32 characters taken from the middle of a longer hex string", "Regex requires it"], 1,
         "Without word boundaries, a 64-character SHA-256 hash would also produce bogus 32-character \"MD5\" matches."),
   ],
   "career": {
    "cyber": "Threat intelligence analysts extract IOCs from reports every day, then feed them into SIEMs, firewalls and EDR blocklists. Tools like CyberChef, YARA and Splunk all lean on regex. Defanging and refanging is standard practice when sharing intel.",
    "software": "Regex validates input (emails, phone numbers) and powers search-and-replace in every editor.",
    "data": "Extracting structured fields from messy free text is a common data-cleaning task.",
    "it": "grep with regex is the sysadmin's fastest way to search logs and configs.",
    "general": "Regex is a mini-language for describing text patterns, and it works almost the same in every programming language."
   },
   "challenge": {
    "prompt": "Write `extract_iocs(text)` that returns a dict with these keys, each a list in order of appearance with **no duplicates**:\n- `\"ips\"`: IPv4 addresses\n- `\"md5\"`: 32-hex-character hashes\n- `\"sha256\"`: 64-hex-character hashes\n- `\"urls\"`: URLs starting with `http://` or `https://`, matched **after refanging** (`hxxp` to `http`, `[.]` to `.`)\n\nAlso write `defang(url)`: `http` becomes `hxxp`, and every `.` becomes `[.]`.",
    "starterCode": "import re\n\ndef refang(text):\n    return text.replace(\"hxxp\", \"http\").replace(\"[.]\", \".\")\n\ndef unique(items):\n    out = []\n    for x in items:\n        if x not in out:\n            out.append(x)\n    return out\n\ndef extract_iocs(text):\n    pass\n\ndef defang(url):\n    pass\n",
    "tests": [
      {"name": "IPs and MD5", "assertCode": "t = 'seen 45.77.12.9 then 45.77.12.9 again, md5 44d88612fea8a8f36de82e1278abb02f'\nr = extract_iocs(t)\nassert r['ips'] == ['45.77.12.9'], 'IPs should have no duplicates'\nassert r['md5'] == ['44d88612fea8a8f36de82e1278abb02f'], 'should find the md5'"},
      {"name": "SHA-256 isn't mistaken for MD5", "assertCode": "h = 'a' * 64\nr = extract_iocs('hash ' + h)\nassert r['sha256'] == [h], 'should find the sha256'\nassert r['md5'] == [], 'part of a sha256 must not count as an md5. Use \\\\b'"},
      {"name": "Defanged URLs", "assertCode": "r = extract_iocs('get hxxp://evil[.]example/payload and https://ok.com/x now')\nassert r['urls'] == ['http://evil.example/payload', 'https://ok.com/x'], 'got ' + str(r['urls'])"},
      {"name": "defang", "assertCode": "assert defang('http://evil.example/a.exe') == 'hxxp://evil[.]example/a[.]exe', 'expected \"hxxp://evil[.]example/a[.]exe\"'"},
      {"name": "Empty text (hidden)", "hidden": True, "assertCode": "assert extract_iocs('nothing here') == {'ips': [], 'md5': [], 'sha256': [], 'urls': []}"}
    ],
    "mustUse": [{"pattern": r"re\.findall|re\.finditer|re\.search", "message": "Use the re module."}],
    "hints": [
      "Refang first: t = refang(text). IPs: r\"\\b\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\b\"",
      "Hashes: r\"\\b[a-fA-F0-9]{32}\\b\" and r\"\\b[a-fA-F0-9]{64}\\b\". URLs: r\"https?://[^\\s]+\" (s? means the s is optional)",
      "Wrap each findall in unique(...). defang: url.replace(\"http\", \"hxxp\").replace(\".\", \"[.]\")"
    ],
    "solution": r"""
import re

def refang(text):
    return text.replace("hxxp", "http").replace("[.]", ".")

def unique(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

def extract_iocs(text):
    t = refang(text)
    return {
        "ips": unique(re.findall(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", t)),
        "md5": unique(re.findall(r"\b[a-fA-F0-9]{32}\b", t)),
        "sha256": unique(re.findall(r"\b[a-fA-F0-9]{64}\b", t)),
        "urls": unique(re.findall(r"https?://[^\s]+", t)),
    }

def defang(url):
    return url.replace("http", "hxxp").replace(".", "[.]")
"""
   }
  },
  {
   "id": "py-csv-logs", "title": "Parsing CSV Logs", "minutes": 13, "xp": 50,
   "skills": ["Strings", "Dictionaries", "Problem solving"],
   "summary": "Turn firewall exports into records and summarize them.",
   "sections": [
    text("""
Many tools export **CSV** (comma-separated values): the first line is a **header** naming the columns, and each later line is one record.

The trick: `zip` the header with each row to make a dictionary.
"""),
    code("""
data = '''time,src,dst,dport,action
05:40:01,10.0.0.5,8.8.8.8,53,allow
05:40:02,203.0.113.9,10.0.0.5,22,deny
05:40:03,203.0.113.9,10.0.0.5,3389,deny'''

lines = data.strip().split("\\n")
header = lines[0].split(",")
rows = [dict(zip(header, line.split(","))) for line in lines[1:]]
print(rows[1])
print(rows[1]["action"], int(rows[1]["dport"]) + 1)
"""),
    text("""
Watch out:
- Every CSV value is a **string**. Convert numbers with `int()`.
- Skip **blank lines** and lines with the **wrong number** of fields instead of crashing.
- Real CSV can have quoted commas (`"Smith, Ana"`). On a real computer, Python's `csv` module handles that for you.
"""),
    quiz("After dict(zip(header, values)), what type is row[\"dport\"]?", ["int", "str", "It depends on the value"], 1,
         "split() always produces strings, so convert numbers yourself."),
   ],
   "career": {
    "cyber": "Firewall, VPN, proxy and EDR exports often come as CSV. During an incident you may get a 500,000-line CSV and a single question: \"which external IPs did we block the most, and on which ports?\" A quick Python parser answers it in seconds.",
    "software": "CSV import and export features are in countless apps, and parsing them robustly is a classic task.",
    "data": "CSV is the most common data format in analytics. This is exactly what pandas.read_csv does for you.",
    "it": "User lists, asset exports and audit reports from admin consoles usually come as CSV.",
    "general": "Turning a text export into records you can query is a hugely practical skill."
   },
   "challenge": {
    "prompt": "Write `parse_csv(text)` that returns a list of row dicts. Skip blank lines and rows whose field count doesn't match the header.\n\nThen write `summarize(rows)` that returns:\n`{\"total\": ..., \"denied\": ..., \"top_denied_src\": ..., \"denied_ports\": [...]}`\n- `top_denied_src`: the src with the most denies (None if there are none)\n- `denied_ports`: the unique denied ports as **ints**, sorted",
    "starterCode": "LOG = \"\"\"time,src,dst,dport,action\n05:40:01,10.0.0.5,8.8.8.8,53,allow\n05:40:02,203.0.113.9,10.0.0.5,22,deny\n\n05:40:03,203.0.113.9,10.0.0.5,3389,deny\n05:40:04,198.51.100.4,10.0.0.7,22,deny\nbroken,row\n05:40:05,10.0.0.5,1.1.1.1,443,allow\"\"\"\n\ndef parse_csv(text):\n    pass\n\ndef summarize(rows):\n    pass\n\nprint(summarize(parse_csv(LOG)))\n",
    "tests": [
      {"name": "Parses rows", "assertCode": "rows = parse_csv(LOG)\nassert len(rows) == 5, 'expected 5 valid rows, got ' + str(len(rows))\nassert rows[0] == {'time': '05:40:01', 'src': '10.0.0.5', 'dst': '8.8.8.8', 'dport': '53', 'action': 'allow'}, 'each row should be a dict keyed by the header'"},
      {"name": "Summary", "assertCode": "s = summarize(parse_csv(LOG))\nassert s == {'total': 5, 'denied': 3, 'top_denied_src': '203.0.113.9', 'denied_ports': [22, 3389]}, 'got ' + str(s)"},
      {"name": "No denies", "assertCode": "s = summarize(parse_csv('a,action\\n1,allow'))\nassert s == {'total': 1, 'denied': 0, 'top_denied_src': None, 'denied_ports': []}, 'got ' + str(s)"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert parse_csv('h1,h2') == []\nassert parse_csv('') == []"}
    ],
    "hints": [
      "lines = [l for l in text.split(\"\\n\") if l.strip()]. If there are no lines, return []. header = lines[0].split(\",\")",
      "For each later line: values = line.split(\",\"). Skip it if len(values) != len(header), otherwise append dict(zip(header, values)).",
      "summarize: denied = [r for r in rows if r[\"action\"] == \"deny\"]. Count srcs in a dict, take max(counts, key=counts.get) if counts else None. Ports: sorted(set(int(r[\"dport\"]) for r in denied))"
    ],
    "solution": """
LOG = \"\"\"time,src,dst,dport,action
05:40:01,10.0.0.5,8.8.8.8,53,allow
05:40:02,203.0.113.9,10.0.0.5,22,deny

05:40:03,203.0.113.9,10.0.0.5,3389,deny
05:40:04,198.51.100.4,10.0.0.7,22,deny
broken,row
05:40:05,10.0.0.5,1.1.1.1,443,allow\"\"\"

def parse_csv(text):
    lines = [l for l in text.split("\\n") if l.strip()]
    if not lines:
        return []
    header = lines[0].split(",")
    rows = []
    for line in lines[1:]:
        values = line.split(",")
        if len(values) == len(header):
            rows.append(dict(zip(header, values)))
    return rows

def summarize(rows):
    denied = [r for r in rows if r["action"] == "deny"]
    counts = {}
    for r in denied:
        counts[r["src"]] = counts.get(r["src"], 0) + 1
    top = max(counts, key=counts.get) if counts else None
    ports = sorted(set(int(r["dport"]) for r in denied))
    return {"total": len(rows), "denied": len(denied), "top_denied_src": top, "denied_ports": ports}

print(summarize(parse_csv(LOG)))
"""
   }
  },
 ]
},
# ─────────────────────────────── UNIT 12 ───────────────────────────────
{
 "id": "u12", "title": "Capstone: Build a Mini SIEM", "icon": "rectangle.3.group",
 "summary": "Parse logs, detect attacks and report, all in one real tool.",
 "lessons": [
  {
   "id": "py-cap-parse", "title": "Capstone 1: Parsing Events", "minutes": 18, "xp": 70,
   "skills": ["Classes", "Strings", "Problem solving"],
   "summary": "Turn raw log lines from two systems into Event objects.",
   "sections": [
    text("""
A **SIEM** (Security Information and Event Management) system collects logs from everywhere, normalizes them into one shape, runs detection rules, and alerts analysts. Splunk, Microsoft Sentinel and Elastic are SIEMs. Over the next three lessons, you'll build a tiny one using everything you've learned.

**Step 1: normalize.** Our logs come from two systems with different formats:

`2026-12-21T05:40:01 sshd Failed password for root from 203.0.113.9`
`2026-12-21T05:41:30 web 198.51.100.7 GET /admin 404`

Both become the same `Event` class, so the detection rules don't care where an event came from.
"""),
    code(CAP_EVENT + '''
e = Event("05:40:01", "sshd", "203.0.113.9", "fail", user="root")
print(e, e.user)
'''),
    text("""
**Plan the parser** before you write it:
1. Split the line on whitespace.
2. Look at the second word (the source) to decide the format.
3. Check the line has the right shape, and return `None` for anything unexpected. **Never crash on bad input.**
4. Build and return an `Event`.
"""),
    quiz("Why convert every log format into one Event class?", ["It uses less memory", "Detection rules can be written once and work on every source", "Python requires it"], 1,
         "Normalization is the heart of a SIEM. Rules match on fields like ip and action, not raw text."),
   ],
   "career": {
    "cyber": "Log normalization is real detection-engineering work. It's what Splunk's field extraction, Elastic's ECS schema and Sentinel's ASIM parsers do. A junior SOC analyst who can write a parser for an unsupported log source is genuinely valuable.",
    "software": "Parsing several input formats into one internal model is a core software design pattern (the adapter pattern).",
    "data": "This is the \"T\" in ETL (extract, transform, load): normalizing messy sources into one schema.",
    "it": "Centralized logging (syslog servers, the ELK stack) depends on parsing many formats into one.",
    "general": "This capstone combines strings, classes, errors and design into a real tool."
   },
   "challenge": {
    "prompt": "Write `parse_line(line)` that returns an `Event` or `None`.\n\n**sshd lines** (exactly 8 words): `TIME sshd Failed|Accepted password for USER from IP`\n- action is `\"fail\"` for Failed and `\"success\"` for Accepted, and set `user=`\n\n**web lines** (exactly 6 words): `TIME web IP METHOD PATH STATUS`\n- action is `\"http\"`, set `path=` and `status=` (as an **int**)\n\nReturn `None` for any other source, the wrong word count, unexpected words, or a non-numeric status.",
    "starterCode": CAP_EVENT + "\ndef parse_line(line):\n    pass\n",
    "tests": [
      {"name": "Failed SSH", "assertCode": "e = parse_line('2026-12-21T05:40:01 sshd Failed password for root from 203.0.113.9')\nassert e is not None, 'should parse a failed SSH line'\nassert (e.time, e.source, e.ip, e.action, e.user) == ('2026-12-21T05:40:01', 'sshd', '203.0.113.9', 'fail', 'root'), 'got ' + str((e.time, e.source, e.ip, e.action, e.user))"},
      {"name": "Accepted SSH", "assertCode": "e = parse_line('T sshd Accepted password for ana from 10.0.0.12')\nassert e.action == 'success' and e.user == 'ana' and e.ip == '10.0.0.12', 'Accepted should become action \"success\"'"},
      {"name": "Web request", "assertCode": "e = parse_line('T web 198.51.100.7 GET /admin 404')\nassert (e.source, e.ip, e.action, e.path, e.status) == ('web', '198.51.100.7', 'http', '/admin', 404), 'got ' + str((e.source, e.ip, e.action, e.path, e.status))\nassert isinstance(e.status, int), 'status should be an int'"},
      {"name": "Rejects junk", "assertCode": "for bad in ['', 'garbage line here', 'T sshd Failed password for root', 'T web 1.2.3.4 GET /x abc', 'T ftp something else entirely', 'T sshd Exploded password for root from 1.2.3.4']:\n    assert parse_line(bad) is None, repr(bad) + ' should return None'"},
      {"name": "Hidden", "hidden": True, "assertCode": "assert parse_line('T web 1.1.1.1 POST /login 200').status == 200\nassert parse_line('T sshd Failed key for root from 1.2.3.4') is None"}
    ],
    "mustNotUse": [{"pattern": r"except\s*:", "message": "Catch a specific exception (ValueError), not a bare except:"}],
    "hints": [
      "parts = line.split(). If len(parts) < 3: return None. time, source = parts[0], parts[1]",
      "sshd: check len(parts) == 8 and parts[3] == \"password\" and parts[4] == \"for\" and parts[6] == \"from\". Then map parts[2] to fail or success (or return None). The user is parts[5] and the IP is parts[7].",
      "web: check len(parts) == 6, convert parts[5] with int() inside try/except ValueError, then return Event(time, source, parts[2], \"http\", path=parts[4], status=status). Return None at the end for unknown sources."
    ],
    "solution": CAP_EVENT + "\n" + CAP_PARSE
   }
  },
  {
   "id": "py-cap-detect", "title": "Capstone 2: Detection Rules", "minutes": 20, "xp": 80,
   "skills": ["Dictionaries", "Sets", "Problem solving"],
   "summary": "Spot brute force, password spraying, web scanning and compromise.",
   "sections": [
    text("""
**Step 2: detect.** Real detection rules look for patterns across **many** events. You'll write four, each a classic:

- `brute_force` (severity 7): an IP with **5+** failed SSH logins
- `password_spray` (severity 8): an IP failing against **3+ different users**
- `web_scan` (severity 5): an IP with **4+** web responses of status 404
- `compromise` (severity 10): an IP with **3+** failures, then a **success**

The last one matters most: failures followed by a success often means the attacker **got in**.
"""),
    text("""
Your parser from Capstone 1 is provided. Each alert is a dict:

`{"rule": "brute_force", "ip": "203.0.113.9", "severity": 7, "detail": "5 failed logins"}`

Detail formats:
- brute_force: `"N failed logins"`
- password_spray: `"N users targeted"`
- web_scan: `"N not-found requests"`
- compromise: `"success for USER after N failures"` (N = the failures **before** that success; alert only **once** per IP)
"""),
    quiz("An IP fails 3 times as 3 different users, then succeeds as one of them. Which rules fire?",
         ["Only brute_force", "password_spray and compromise", "brute_force and compromise"], 1,
         "3 failures isn't enough for brute_force (5+), but it's 3 different users (spray), and failures followed by a success is compromise."),
   ],
   "career": {
    "cyber": "These four are real detections in every SOC's rule library. They map to MITRE ATT&CK techniques T1110.001 (password guessing), T1110.003 (password spraying), T1595 (active scanning) and T1078 (valid accounts). Writing, tuning and testing rules like these is the day job of a detection engineer.",
    "software": "Stateful event processing (tracking counts per key across a stream) is used in fraud detection, rate limiting and analytics.",
    "data": "Group-by-and-threshold is anomaly detection's simplest form, the same as a SQL GROUP BY with HAVING.",
    "it": "Monitoring alerts like \"5 failures in a row\" or \"disk high for 10 minutes\" use the same counting logic.",
    "general": "Turning a stream of events into a few meaningful signals is what makes data useful."
   },
   "challenge": {
    "prompt": "Write `detect(events)` that takes a list of `Event`s (in time order) and returns a list of alert dicts for the four rules.\n\nThe **order** of alerts doesn't matter (the tests sort them), but the fields must match exactly. The sample `LOG` should produce 4 alerts. Run it to see!",
    "starterCode": CAP_EVENT + "\n" + CAP_PARSE + "\n" + CAP_LOG + "\nevents = [e for e in (parse_line(l) for l in LOG.split(\"\\n\")) if e]\n\ndef detect(events):\n    alerts = []\n    # your rules here\n    return alerts\n\nfor a in detect(events):\n    print(a)\n",
    "tests": [
      {"name": "Finds all four on the sample", "assertCode": "got = sorted((a['rule'], a['ip'], a['severity']) for a in detect(events))\nwant = [('brute_force', '203.0.113.9', 7), ('compromise', '203.0.113.9', 10), ('password_spray', '203.0.113.9', 8), ('web_scan', '198.51.100.7', 5)]\nassert got == want, 'got ' + str(got)"},
      {"name": "Details", "assertCode": "d = {a['rule']: a['detail'] for a in detect(events)}\nassert d.get('brute_force') == '5 failed logins', 'brute_force detail: ' + str(d.get('brute_force'))\nassert d.get('password_spray') == '3 users targeted', 'password_spray detail: ' + str(d.get('password_spray'))\nassert d.get('web_scan') == '4 not-found requests', 'web_scan detail: ' + str(d.get('web_scan'))\nassert d.get('compromise') == 'success for oracle after 5 failures', 'compromise detail: ' + str(d.get('compromise'))"},
      {"name": "No false alarms", "assertCode": "quiet = [Event('t', 'sshd', '1.1.1.1', 'fail', user='ana'), Event('t', 'sshd', '1.1.1.1', 'success', user='ana'), Event('t', 'web', '2.2.2.2', 'http', path='/', status=404)]\nassert detect(quiet) == [], 'normal activity should not alert: ' + str(detect(quiet))"},
      {"name": "Success before failures isn't compromise", "assertCode": "ev = [Event('t', 'sshd', '9.9.9.9', 'success', user='x')] + [Event('t', 'sshd', '9.9.9.9', 'fail', user='x')] * 3\nassert [a['rule'] for a in detect(ev)] == [], 'the success must come after the failures'"},
      {"name": "Compromise alerts once (hidden)", "hidden": True, "assertCode": "ev = [Event('t', 'sshd', '5.5.5.5', 'fail', user='u')] * 3 + [Event('t', 'sshd', '5.5.5.5', 'success', user='u')] * 2\nr = [a for a in detect(ev) if a['rule'] == 'compromise']\nassert len(r) == 1 and r[0]['detail'] == 'success for u after 3 failures'"}
    ],
    "hints": [
      "Make one pass over events, keeping fails = {} (ip to count), users = {} (ip to a set of users), and not_found = {} (ip to count).",
      "On a success: n = fails.get(e.ip, 0). If n >= 3 and the ip hasn't already been alerted (keep a set), append the compromise alert right away.",
      "After the loop, go through fails, users and not_found and append alerts for those at or over their thresholds."
    ],
    "solution": CAP_EVENT + "\n" + CAP_PARSE + "\n" + CAP_LOG + "\nevents = [e for e in (parse_line(l) for l in LOG.split(\"\\n\")) if e]\n\n" + CAP_DETECT + "\nfor a in detect(events):\n    print(a)\n"
   }
  },
  {
   "id": "py-cap-report", "title": "Capstone 3: The Report", "minutes": 15, "xp": 70,
   "skills": ["Strings", "Lists", "Formatting"],
   "summary": "Rank alerts and produce a report an analyst would actually read.",
   "sections": [
    text("""
**Step 3: report.** Detections are useless if nobody can act on them. A good report puts the **worst first**, lines things up in **columns**, and ends with a **summary**.

f-strings can pad text to a fixed width: `{name:<15}` left-aligns in 15 characters, and `{n:>3}` right-aligns a number in 3.
"""),
    code("""
rows = [("compromise", 10), ("web_scan", 5)]
for rule, sev in rows:
    print(f"[{sev:>2}] {rule:<15}|")
"""),
    text("""
When you finish this lesson you'll have built a working mini SIEM: **parse, normalize, detect, rank, report**. That's the same pipeline as real security tooling, just smaller. 🎉
"""),
    quiz("Why sort alerts by severity before showing them?", ["It looks nicer", "Analysts have limited time, so the most dangerous alerts should be seen first", "Python needs sorted data"], 1,
         "Triage is about time. The compromise alert must never be buried under scanner noise."),
   ],
   "career": {
    "cyber": "Clear reporting is a career skill that's often overlooked. Incident reports, SOC shift handovers and pentest findings are all judged on clarity, and \"worst first, with evidence\" is the standard format. Automating it is exactly what SOAR platforms do.",
    "software": "Formatting output for humans (CLIs, logs, dashboards) is part of building usable tools.",
    "data": "A ranked, readable summary is how analysis becomes a decision.",
    "it": "Daily status reports that are automated and easy to scan save the whole team time.",
    "general": "You've built a complete pipeline: input, processing, output. Every big program has this shape."
   },
   "challenge": {
    "prompt": "Write `report(alerts)` that **returns** the report as one string (lines joined with `\\n`):\n\n```\n=== Mini SIEM Report ===\n[10] compromise      203.0.113.9     success for oracle after 5 failures\n[ 8] password_spray  203.0.113.9     3 users targeted\n...\n4 alerts, 1 critical (severity 9+)\n```\n\n- Sort by severity **highest first**, then IP alphabetically.\n- Each line: `f\"[{sev:>2}] {rule:<15} {ip:<15} {detail}\"`\n- With no alerts, return the title line plus `No alerts. All quiet.`",
    "starterCode": CAP_EVENT + "\n" + CAP_PARSE + "\n" + CAP_DETECT + "\n" + CAP_LOG + "\ndef report(alerts):\n    pass\n\nevents = [e for e in (parse_line(l) for l in LOG.split(\"\\n\")) if e]\nprint(report(detect(events)))\n",
    "tests": [
      {"name": "Full report", "expectedOutput": "=== Mini SIEM Report ===\n[10] compromise      203.0.113.9     success for oracle after 5 failures\n[ 8] password_spray  203.0.113.9     3 users targeted\n[ 7] brute_force     203.0.113.9     5 failed logins\n[ 5] web_scan        198.51.100.7    4 not-found requests\n4 alerts, 1 critical (severity 9+)\n"},
      {"name": "No alerts", "assertCode": "assert report([]) == '=== Mini SIEM Report ===\\nNo alerts. All quiet.', 'got ' + repr(report([]))"},
      {"name": "Ties sort by IP", "assertCode": "a = [{'rule': 'web_scan', 'ip': '9.9.9.9', 'severity': 5, 'detail': 'x'}, {'rule': 'web_scan', 'ip': '1.1.1.1', 'severity': 5, 'detail': 'y'}]\nlines = report(a).split('\\n')\nassert '1.1.1.1' in lines[1] and '9.9.9.9' in lines[2], 'equal severity: sort by IP'\nassert lines[-1] == '2 alerts, 0 critical (severity 9+)', 'got ' + lines[-1]"},
      {"name": "Returns, doesn't print", "assertCode": "assert isinstance(report([]), str), 'report should return a string'"}
    ],
    "hints": [
      "ordered = sorted(alerts, key=lambda a: (-a[\"severity\"], a[\"ip\"])). Start lines = [\"=== Mini SIEM Report ===\"]",
      "If not alerts: lines.append(\"No alerts. All quiet.\") and return \"\\n\".join(lines)",
      "Append one formatted line per alert, then the summary: crit = sum(1 for a in alerts if a[\"severity\"] >= 9)"
    ],
    "solution": CAP_EVENT + "\n" + CAP_PARSE + "\n" + CAP_DETECT + "\n" + CAP_LOG + '''
def report(alerts):
    lines = ["=== Mini SIEM Report ==="]
    if not alerts:
        lines.append("No alerts. All quiet.")
        return "\\n".join(lines)
    ordered = sorted(alerts, key=lambda a: (-a["severity"], a["ip"]))
    for a in ordered:
        lines.append(f"[{a['severity']:>2}] {a['rule']:<15} {a['ip']:<15} {a['detail']}")
    crit = sum(1 for a in alerts if a["severity"] >= 9)
    lines.append(f"{len(alerts)} alerts, {crit} critical (severity 9+)")
    return "\\n".join(lines)

events = [e for e in (parse_line(l) for l in LOG.split("\\n")) if e]
print(report(detect(events)))
'''
   },
   "stretch": {
    "prompt": "**Stretch: make it yours.** Add a fifth rule, `admin_attempt`, that alerts (severity 6) for any IP that **fails** a login as `root` or `admin` at least **2** times. Detail: `\"N privileged login failures\"`.\n\nWrite it as `detect_admin(events)` returning a list of alerts. Then imagine what other rules your SIEM could have!",
    "starterCode": CAP_EVENT + "\n" + CAP_PARSE + "\n" + CAP_LOG + "\nevents = [e for e in (parse_line(l) for l in LOG.split(\"\\n\")) if e]\n\ndef detect_admin(events):\n    pass\n\nprint(detect_admin(events))\n",
    "tests": [
      {"name": "Sample log", "assertCode": "r = detect_admin(events)\nassert r == [{'rule': 'admin_attempt', 'ip': '203.0.113.9', 'severity': 6, 'detail': '4 privileged login failures'}], 'got ' + str(r)"},
      {"name": "Needs 2 failures", "assertCode": "ev = [Event('t', 'sshd', '1.1.1.1', 'fail', user='root')]\nassert detect_admin(ev) == [], 'one failure is not enough'"},
      {"name": "Ignores normal users", "assertCode": "ev = [Event('t', 'sshd', '1.1.1.1', 'fail', user='ana')] * 5\nassert detect_admin(ev) == [], 'ana is not a privileged account'"}
    ],
    "hints": [
      "counts = {}. For each e: if e.action == \"fail\" and e.user in (\"root\", \"admin\"), add 1 for e.ip.",
      "After the loop, build alerts for ips with count >= 2.",
      "{\"rule\": \"admin_attempt\", \"ip\": ip, \"severity\": 6, \"detail\": f\"{n} privileged login failures\"}"
    ],
    "solution": CAP_EVENT + "\n" + CAP_PARSE + "\n" + CAP_LOG + '''
events = [e for e in (parse_line(l) for l in LOG.split("\\n")) if e]

def detect_admin(events):
    counts = {}
    for e in events:
        if e.action == "fail" and e.user in ("root", "admin"):
            counts[e.ip] = counts.get(e.ip, 0) + 1
    return [{"rule": "admin_attempt", "ip": ip, "severity": 6, "detail": f"{n} privileged login failures"}
            for ip, n in counts.items() if n >= 2]

print(detect_admin(events))
'''
   }
  },
 ]
},
]

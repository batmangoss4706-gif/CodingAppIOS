#!/usr/bin/env python3
"""Generates python.json: the CodePath Python course.

Each lesson = short teaching sections (text / runnable code / quiz),
a career connection for each career path, a graded challenge with
tiered hints, and (for many lessons) an optional stretch challenge.
"""
import json, sys, textwrap
from lessons_a import UNITS_A
from lessons_b import UNITS_B
from lessons_c import UNITS_C
from lessons_d import UNITS_D
from lessons_extra import EXTRA_STRETCHES
from explainers_a import EXPLAINERS_A
from explainers_b import EXPLAINERS_B

def d(s):
    return textwrap.dedent(s).strip("\n") + "\n" if s else s

def clean(obj):
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items() if v is not None}
    if isinstance(obj, list):
        return [clean(v) for v in obj]
    return obj

def build():
    units = UNITS_A + UNITS_B + UNITS_C + UNITS_D
    explainers = dict(EXPLAINERS_A, **EXPLAINERS_B)
    for u in units:
        for l in u["lessons"]:
            assert l["id"] in explainers, "missing explainer: " + l["id"]
            l["explainer"] = explainers.pop(l["id"])
    assert not explainers, "explainers for unknown lessons: " + str(list(explainers))
    for u in units:
        for l in u["lessons"]:
            if l["id"] in EXTRA_STRETCHES:
                assert "stretch" not in l, l["id"]
                l["stretch"] = EXTRA_STRETCHES[l["id"]]
    seen = set()
    for u in units:
        for l in u["lessons"]:
            assert l["id"] not in seen, l["id"]
            seen.add(l["id"])
            for s in l["sections"]:
                if s["kind"] == "code":
                    s["code"] = d(s["code"])
            for key in ("challenge", "stretch"):
                ch = l.get(key)
                if ch:
                    ch["starterCode"] = d(ch.get("starterCode", ""))
                    ch["solution"] = d(ch["solution"])
                    for t in ch["tests"]:
                        if "assertCode" in t:
                            t["assertCode"] = d(t["assertCode"])
            for c in ("cyber", "software", "data", "it", "general"):
                assert c in l["career"], (l["id"], c)
    course = {
        "id": "python",
        "language": "Python",
        "title": "Python: Zero to Useful",
        "tagline": "From your first print() to real security tools.",
        "units": units,
    }
    return clean(course)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "python.json"
    with open(out, "w") as f:
        json.dump(build(), f, indent=1, ensure_ascii=False)
    print("wrote", out)

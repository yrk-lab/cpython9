"""Compare regrtest --junit-xml files: every testcase that passed in the
reference run (Linux) has to pass in the other (Plan 9), unless the skip
file names it, its class or its module.  The Plan 9 run may be a
directory of files, one per test file.

    python3 score.py linux.xml plan9.xml|dir [skip]

It exits with status 1 when one of them does not pass.
"""
import os
import sys
import xml.etree.ElementTree as ET


def results(path):
    if os.path.isdir(path):
        r = {}
        for f in sorted(os.listdir(path)):
            if f.endswith(".xml"):
                r.update(results(os.path.join(path, f)))
        return r
    r = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        status = "pass"
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                status = child.tag
        r[case.get("name")] = status
    return r


def skipped(name, skips):
    parts = name.split(".")
    return any(".".join(parts[:i]) in skips for i in range(1, len(parts) + 1))


ref = results(sys.argv[1])
got = results(sys.argv[2])
skips = set()
if len(sys.argv) > 3:
    for line in open(sys.argv[3]):
        line = line.split("#")[0].strip()
        if line:
            skips.add(line)
want = [n for n, s in sorted(ref.items()) if s == "pass" and not skipped(n, skips)]
bad = [(n, got.get(n, "missing")) for n in want if got.get(n) != "pass"]
for n, s in bad:
    print(s, n)
print("%d of %d pass" % (len(want) - len(bad), len(want)))
sys.exit(1 if bad else 0)

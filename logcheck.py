"""After a release: which messages were never written by the old version?

Two log lines are the same message when only the changing parts differ (number,
address, file, identifier). Those parts are replaced by <*>. What remains is
compared with the messages of the old version, word by word.
"""
import re
import sys
from collections import Counter

CLOSE = 0.8      # share of identical words above which two messages are the same

MASKS = [
    r"\b(?:https?|hdfs|file)://\S+",
    r"(?<![\w.])(?:[A-Za-z]:)?[/\\](?:[\w.\-$*@+%~]+[/\\]?)+",    # path
    r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b",                      # IP address
    r"\b(?:[0-9a-fA-F]{2}:){5,}[0-9a-fA-F]{2}\b",
    r"\b0x[0-9a-fA-F]+\b",
    r"\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b",
    r"\S*\d\S*",                                                  # any word with a digit
]
MASK = re.compile("|".join(MASKS))


def pattern(message):
    text = MASK.sub("<*>", message)
    return re.sub(r"<\*>(?:[\s,;:]*<\*>)+", "<*>", re.sub(r"\s+", " ", text)).strip()


def closeness(a, b):
    """Share of words at the same place, from the start and from the end."""
    if abs(len(a) - len(b)) > 2:
        return 0.0
    n = max(len(a), len(b))
    start = 0
    while start < min(len(a), len(b)) and a[start] == b[start]:
        start += 1
    if len(a) == len(b):
        return sum(x == y for x, y in zip(a, b)) / n
    end = 0
    while end < min(len(a), len(b)) - start and a[-1 - end] == b[-1 - end]:
        end += 1
    return (start + end) / n


def new_messages(before, after, close=CLOSE):
    """Messages of `after` that `before` never contains: {pattern: [lines]}."""
    old = {pattern(m) for m in before}
    old_words = [p.split(" ") for p in old]
    groups = {}
    for m in after:
        groups.setdefault(pattern(m), []).append(m)
    new = {}
    for p, lines in groups.items():
        if p in old:
            continue
        words = p.split(" ")
        if any(closeness(words, o) >= close for o in old_words):
            continue
        same = next((k for k in new if closeness(words, k.split(" ")) >= close), p)
        new.setdefault(same, []).extend(lines)
    return dict(sorted(new.items(), key=lambda kv: -len(kv[1])))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python logcheck.py before.log after.log")
    old, now = (open(p, encoding="utf-8", errors="replace").read().splitlines() for p in sys.argv[1:])
    found = new_messages(old, now)
    print(f"{len(now)} lines after the release, {len(found)} message(s) the old version never wrote")
    for p, lines in found.items():
        print(f"{len(lines):6d} x {p[:150]}\n         example: {lines[0][:150]}")

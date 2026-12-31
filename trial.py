"""Real logs of 16 systems, messages labelled by the Loghub authors.

Three kinds of messages are taken out of the "before" file, as if a release had
added them. Are they named? Is anything else named?
"""
import csv
import random
import sys

from logcheck import CLOSE, new_messages

TUNE = ["Apache", "HDFS", "Hadoop", "Linux", "OpenSSH", "Windows", "HPC", "Android"]
TEST = ["BGL", "Mac", "OpenStack", "Spark", "Thunderbird", "Zookeeper", "Proxifier", "HealthApp"]


def load(name):
    with open(f"data/{name}.csv", newline="", encoding="utf-8") as f:
        return [(r["Content"], r["EventId"]) for r in csv.DictReader(f)]


def one(rows, rng, close):
    half = len(rows) // 2
    rows = rng.sample(rows, len(rows))
    before, after = rows[:half], rows[half:]
    kinds = sorted({k for _, k in after})
    hidden = set(rng.sample(kinds, min(3, len(kinds) - 1)))
    before = [r for r in before if r[1] not in hidden]
    known = {k for _, k in before}
    really_new = {k for _, k in after if k not in known}
    kind = {}
    for m, k in after:
        kind.setdefault(m, k)
    named, wrong = set(), 0
    found = new_messages([m for m, _ in before], [m for m, _ in after], close)
    for lines in found.values():
        ks = {kind[m] for m in lines}
        if ks & really_new:
            named |= ks & really_new
        else:
            wrong += 1
    raw = len({m for m, _ in after} - {m for m, _ in before})
    return len(really_new), len(named), wrong, len(found), raw


def score(names, close, runs=20):
    tot = [0] * 5
    for n in names:
        rng = random.Random(n)
        rows = load(n)
        t = [sum(x) for x in zip(*(one(rows, rng, close) for _ in range(runs)))]
        if close == CLOSE and names is TEST:
            print(f"  {n:12s} named {t[1]}/{t[0]} | wrong {t[2]} | list {t[3]/runs:.1f} | unknown lines {t[4]/runs:.0f}")
        tot = [a + b for a, b in zip(tot, t)]
    return tot


if __name__ == "__main__":
    if "tune" in sys.argv:
        for c in (0.5, 0.6, 0.7, 0.8, 0.9, 1.01):
            t = score(TUNE, c)
            print(f"closeness {c}: named {t[1]/t[0]:.1%}, wrong {t[2]} of {t[3]}")
    else:
        t = score(TEST, CLOSE)
        n = 20 * len(TEST)
        print(f"8 systems never used for tuning: named {t[1]}/{t[0]} = {t[1]/t[0]:.1%}; wrong names {t[2]} of {t[3]}; "
              f"to read per release {t[3]/n:.1f} instead of {t[4]/n:.0f} unknown lines")

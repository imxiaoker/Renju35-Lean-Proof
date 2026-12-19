"""Reproduce the numerical examples of the paper with the Python standard library.
Run from any directory. Uses only data/G15.bin, F11.bin, H12.bin and openings.csv.
The finite examples complement, and do not replace, the Lean checker.
Run without -O so that all consistency checks are active.
"""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

if not __debug__:
    raise SystemExit("Run without -O")
data = Path(__file__).resolve().parent / "data"


def sq(s):
    return ord(s[0]) - 65 + (15 - int(s[1:])) * 15


def pt(n):
    return chr(65 + n % 15) + str(15 - n // 15)


def coords(xs):
    return [sq(x) for x in xs.split()]


def show(q):
    return " ".join(map(pt, q))


allpts = set(range(225))
# Explicit small-board rule checks along the displayed paths.
five = [[] for _ in range(225)]
straight = [[] for _ in range(225)]
six = [[] for _ in range(225)]
for y in range(15):
    for x in range(15):
        for dx, dy in [(1, 0), (0, 1), (1, 1), (1, -1)]:

            def index(i):
                a = x + dx * i
                b = y + dy * i
                return a + 15 * b if 0 <= a < 15 and 0 <= b < 15 else -1

            if index(4) < 0:
                continue
            line = tuple(index(i) for i in range(5))
            for p in line:
                five[p].append((line, {index(-1), index(5)}))
            if index(5) < 0:
                continue
            run = line + (index(5),)
            for p in run:
                six[p].append(set(run))
            for p in run[1:-1]:
                straight[p].append(
                    (set(run[1:-1]), {run[0], run[-1]}, {index(-1), index(6)})
                )


def five_at(B, p):
    return next((l for l, flank in five[p] if not flank & B and set(l) <= B), None)


def can_win(B, W):
    free = set()
    for p in B:
        for line, flank in five[p]:
            if not flank & B:
                missing = set(line) - B
                if len(missing) == 1 and not missing & W:
                    free.update(missing)
    return sorted(free)


def judge(B, W, p):
    assert p not in B | W and 0 <= p < 225
    T = B | {p}
    if five_at(T, p):
        return "five"
    if any(l <= T for l in six[p]):
        return "overline"
    fours = {
        frozenset(T & set(l))
        for l, flank in five[p]
        if not flank & T and not set(l) & W and len(set(l) - T) == 1
    }
    if len(fours) > 1:
        return "44"
    possible = defaultdict(set)
    for run, ends, beyond in straight[p]:
        if ends & (T | W) or beyond & T or W & run or len(run - T) != 1:
            continue
        possible[frozenset(run & T)].update(run - T)
    if (
        len(possible) > 1
        and sum(any(judge(T, W, z) == "ok" for z in ext) for ext in possible.values())
        > 1
    ):
        return "33"
    return "ok"


def verify(q):
    B, W = set(), set()
    assert q[0] == 112 and len(q) == len(set(q)) and len(q) <= 35 and len(q) % 2
    for i, p in enumerate(q):
        if i % 2:
            W.add(p)
            assert not any(set(l) <= W for l, _ in five[p])
        else:
            state = judge(B, W, p)
            assert state == ("five" if i + 1 == len(q) else "ok"), (show(q), i, state)
            B.add(p)
    return list(five_at(B, q[-1]))


def linecheck(q):  # no early wins or forbidden moves on this prefix
    B, W = set(), set()
    for i, b in enumerate(q):
        assert b in allpts - B - W
        if i % 2:
            W.add(b)
            assert not any(set(l) <= W for l, _ in five[b])
        else:
            assert judge(B, W, b) == "ok"
            B.add(b)
    return B, W


short = coords("H8 G15 I7 I15 G9 H15 F10 E11 J6")
long = coords(
    "H8 F11 I7 G12 H7 E10 D9 H13 I14 H6 G7 J7 G9 J6 G8 G6 I6 J5 J8 I8 G10 G11 F7 E7 H9 E6 E11 F10 H11 H10 F9 E9 E8 I9 I12"
)
rules = coords("H8 A1 K8 C3 I7 E2 I10 F4 J6 O15 J7 J5 J9")
# Fig. 3: a reachable prefix of twenty plies; Black 21 at I8 is tested.
nested = coords("H8 A15 G8 C15 H9 E15 J7 G15 J6 I15 K9 K15 L10 M15 D6 O15 E7 A1 C5 C1")
# Sec. 3.4: a line of the H12 book whose Black 29 at H7 needs the combined reading.
h12 = coords("H8 H12 I7 L12 I8 I12 G8 J12 K12 F12 G12 F8 G9 F10 G7 F11 F9 F13 F14 G6 H9 D9 I10 J11 I6 I9 K8 J8 H7")


def analysis(q):
    name = pt(q[1])
    book = (data / (name + ".bin")).read_bytes()
    assert (
        hashlib.sha256(book).hexdigest()
        == {
            "G15": "005ec29a6ee8597a4b6b1fedfa4b888e7704c97398775b524fa83d467f94aab8",
            "F11": "5028782ed4e1ebb65feF865bb189cbf230e4ea570e236f9f055e4d5c9a0c7940".lower(),
        }[name]
    )

    def addr(p):
        return int.from_bytes(book[p : p + 3], "little")

    @lru_cache(None)
    def get(p):
        assert 0 < p < len(book)
        b, n = book[p : p + 2]
        extra = {book[j]: addr(j + 1) for j in range(p + 5, p + 5 + 4 * n, 4)}
        assert len(extra) == n
        return b, addr(p + 2), extra

    def children(p, q):
        b, d, e = get(p)
        assert q[-1] == b
        return {w: e.get(w, d) for w in sorted(allpts - set(q))}

    @lru_cache(None)
    def height(p):
        # Relax occupancy: upper bound on the available structural depth.
        if not p:
            return 1
        b, d, e = get(p)
        return 2 + max(map(height, [d, *e.values()]))

    def attain(p, t):  # witness the bound on an actual board
        if not p:
            z = can_win(set(t[::2]), set(t[1::2]))
            assert z
            return t + [z[0]]
        t = t + [get(p)[0]]
        w, x = max(children(p, t).items(), key=lambda kv: height(kv[1]))
        return attain(x, t + [w])

    print(name, "root", pt(get(1)[0]), len(get(1)[2]))
    assert set(get(1)[2]) == allpts - set(q[:3])
    p = children(1, q[:3])[q[3]]
    b, d, e = get(p)
    print("offset", p, "prefix", show(q[:5]), "exceptions", len(e), "default", d)
    if name == "G15":
        print(
            "record",
            book[p : p + 5 + 4 * len(e)].hex(" "),
            "exceptions",
            [(pt(w), x, pt(get(x)[0])) for w, x in e.items()],
        )
    # Check the selected trace against the book including the terminal operation.
    a = 1
    for j in range(2, len(q) - 1, 2):
        assert get(a)[0] == q[j]
        a = children(a, q[: j + 1])[q[j + 1]]
    assert a == 0
    assert verify(q)
    dist = Counter()
    total9 = 0
    out = []
    for w, x in children(p, q[:5]).items():
        t = attain(x, q[:5] + [w])
        assert len(t) == 6 + height(x)
        verify(t)
        dist[len(t)] += 1
        out.append((pt(w), pt(t[6]), len(t)))
        if len(t) == 9:
            r = children(x, t[:7])
            assert len(r) == 218 and set(r.values()) == {0}
            B, W = set(t[:7:2]), set(t[1:7:2])
            for u in r:
                assert len(W | {u}) < 5
                assert can_win(B, W | {u})
                total9 += 1
    print("Ply 6 to terminal", dict(sorted(dist.items())), "9-ply histories", total9)
    assert sum(dist.values()) == 220
    if name == "G15":
        assert dist == {9: 218, 25: 1, 31: 1} and total9 == 47524
        assert len(e) == 3
        assert {pt(w): (pt(get(p)[0]), 6 + height(p)) for w, p in e.items()} == {
            "E11": ("J6", 9),
            "F10": ("H6", 31),
            "J6": ("H10", 25),
        }
        for line, wins in [
            (short[:7], "E11 J6"),
            (short[:5] + coords("E11 J6"), "F10 K5"),
        ]:
            B, W = linecheck(line)
            assert set(can_win(B, W)) == set(coords(wins))
    else:
        assert dist == {19: 207, 23: 5, 25: 1, 27: 1, 29: 1, 31: 3, 33: 1, 35: 1}

        def longest(p, t):
            t = t + [get(p)[0]]
            if len(t) == 33:
                assert t[-1] == sq("E8")
                B, W = linecheck(t)
                assert set(can_win(B, W)) == {sq("D7"), sq("I12")}
                for w, x in children(p, t).items():
                    assert not x and not any(set(l) <= W | {w} for l, _ in five[w])
                    assert can_win(B, W | {w})
                yield t
            else:
                for w, x in children(p, t).items():
                    if height(x) + len(t) + 1 >= 35:
                        yield from longest(x, t + [w])

        paths = list(longest(p, q[:4]))
        unique = {(frozenset(t[::2]), frozenset(t[1::2])) for t in paths}
        print(
            "Longest prefixes",
            len(paths),
            "positions",
            len(unique),
            "White 8",
            Counter(pt(t[7]) for t in paths),
            "total",
            192 * len(paths),
        )
        assert (len(paths), len(unique)) == (17, 9)
        assert Counter(pt(t[7]) for t in paths) == {"I14": 8, "H13": 9}
        assert q[:33] in paths
        # Winning points after each key move in Figs. 9 to 11.
        threats = {
            8: ("", "I14"),
            21: ("G11", ""),
            23: ("E7", ""),
            25: ("", ""),
            27: ("F10", ""),
            29: ("H10", ""),
            31: ("E9", ""),
            32: ("", "E8"),
            33: ("D7 I12", ""),
            34: ("D7 I12", ""),
        }
        for i, (black_targets, white_targets) in threats.items():
            B, W = set(q[:i:2]), set(q[1:i:2])
            ww = sorted(
                {
                    x
                    for x in allpts - B - W
                    if any(set(l) <= W | {x} for l, _ in five[x])
                }
            )
            assert set(can_win(B, W)) == set(coords(black_targets))
            assert set(ww) == set(coords(white_targets))
            if i == 25:
                for ext, ends in [("I10", "J11 E6"), ("E6", "I10 D5")]:
                    z = sq(ext)
                    assert judge(B, W, z) == "ok"
                    assert set(can_win(B | {z}, W)) == set(coords(ends))
            print(i, pt(q[i - 1]), "Black", show(can_win(B, W)), "White", show(ww))
    return out


def main():
    rows = list(
        csv.reader((data / "openings.csv").read_text(encoding="utf-8-sig").splitlines())
    )[1:]
    assert len(rows) == 35 and sum(int(r[2]) for r in rows) == 224
    assert {x for r in rows for x in r[5].split()} == {pt(i) for i in allpts - {112}}
    print(
        "Opening orbits",
        Counter(r[2] for r in rows),
        "bounds",
        Counter(r[4] for r in rows),
    )
    # The comparison board omits White 14 only to test the foul predicate.
    B, W = linecheck(rules)
    assert judge(B, W, sq("I8")) == "ok"
    assert judge(B | {sq("I8")}, W, sq("J8")) == "44"
    assert judge(B | {sq("I8")}, W, sq("I9")) == "ok"
    for w, b, j in [("O1", "ok", "44"), ("J10", "33", "ok")]:
        B, W = linecheck(rules + [sq(w)])
        assert judge(B, W, sq("I8")) == b
        assert judge(B | {sq("I8")}, W, sq("J8")) == j
        assert judge(B | {sq("I8")}, W, sq("I9")) == "ok"
        print("White", w, "I8", b, "J8", j, "I9 ok")
    # Fig. 3: both straight-four points of the three G8 H8 I8 are fouls.
    B, W = linecheck(nested)
    T = B | {sq("I8")}
    assert judge(B, W, sq("I8")) == "ok"
    assert judge(T, W, sq("F8")) == "44" and judge(T, W, sq("J8")) == "33"
    assert all(judge(T, W, z) == "ok" for z in coords("G10 K6"))
    assert all(judge(T | {sq("J8")}, W, z) == "ok" for z in coords("J5 J9 I7 M11"))
    B, W = linecheck(nested[:-2])
    assert judge(B | {sq("I8")}, W, sq("F8")) == "ok"
    assert judge(B, W, sq("I8")) == "33"
    print("Fig. 3: I8 ok, F8 44, J8 33; without C5 and C1, F8 ok and I8 33")
    # Sec. 3.4: Black 29 at H7 in the H12 book.
    book = (data / "H12.bin").read_bytes()
    assert hashlib.sha256(book).hexdigest() == (
        "d0e041d193aba7d3491d64efec45a33b59829e4878a24c2ce970be9d6bb2e6c8"
    )
    x = 1
    for i in range(2, len(h12), 2):
        assert book[x] == h12[i], (i + 1, pt(book[x]))
        if i + 1 < len(h12):
            ex = {book[j]: int.from_bytes(book[j + 1 : j + 4], "little")
                  for j in range(x + 5, x + 5 + 4 * book[x + 1], 4)}
            x = ex.get(h12[i + 1], int.from_bytes(book[x + 2 : x + 5], "little"))
            assert x
    assert x == 6676 and book[x + 1 : x + 5] == bytes(4)
    B, W = linecheck(h12[:-1])
    T = B | {sq("H7")}
    assert judge(B, W, sq("H7")) == "ok"
    assert judge(T, W, sq("F7")) == "44" and judge(T, W, sq("J7")) == "33"
    assert all(judge(T, W, z) == "ok" for z in coords("H10 H6"))
    assert [pt(z) for z in can_win(T, W)] == ["E10", "J5"]
    print("H12: Black 29 at H7 (offset 6676) ok, F7 44, J7 33, then five at E10 or J5")
    for q in [short, long]:
        output = analysis(q)
        if "--csv" in sys.argv:
            with (data / (pt(q[1]) + "-branches.csv")).open(
                "w", encoding="utf8", newline=""
            ) as f:
                writer = csv.writer(f)
                writer.writerow(["White6", "Black7", "last_ply"])
                writer.writerows(output)
    print("PASS")


if __name__ == "__main__":
    main()

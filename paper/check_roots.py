"""Check the opening table, Fig. 6 and the transpositions in the paper.
python check_roots.py [path/to/renju-15x15-proof/data] [--csv]
Python 3.10+ with assertions enabled. The supplied books are acyclic.
"""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from examples import allpts, can_win, data, pt, show, sq, verify


def read_rows(path, header=False):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f) if header else csv.reader(f))


def write_rows(name, headers, rows):
    with (data / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers.split())
        w.writerows(rows)


def orient(i, t):
    y, x = divmod(i, 15)
    if t & 1:
        y, x = x, y
    if t & 2:
        x = 14 - x
    if t & 4:
        y = 14 - y
    return y * 15 + x


def check_orbits(rows, openings):
    seen = set()
    for r in rows:
        w, v, b, t = map(
            int,
            [
                r["white2_index"],
                r["representative_index"],
                r["black3_index"],
                r["turn"],
            ],
        )
        assert w not in seen and (pt(w), pt(v), pt(b)) == (
            r["white2"],
            r["class"],
            r["black3"],
        )
        seen.add(w)
        record = openings[pt(v)]
        assert pt(w) in record[5].split()
        assert t == min(i for i in range(8) if orient(v, i) == w)
        assert orient(sq(record[1]), t) == b and orient(112, t) == 112
        assert {orient(q, t) for q in allpts} == allpts
    assert seen == allpts - {112}


def trace(book, white, reference):
    def addr(p):
        return book[p] + (book[p + 1] << 8) + (book[p + 2] << 16)

    def edges(p):
        end = p + 5 + 4 * book[p + 1]
        assert 0 < p and end <= len(book) and book[p] < 225
        extra = {book[j]: addr(j + 1) for j in range(p + 5, end, 4)}
        assert len(extra) == book[p + 1] and max(extra, default=0) < 225
        # Only default edges can invoke the special finishing rule.
        assert 0 not in extra.values()
        return addr(p + 2), extra

    @cache
    def height(p):
        if p == 0:
            return 1
        d, e = edges(p)
        return 2 + max(height(j) for j in [d, *e.values()])

    def witness(prefix, p):
        q = list(prefix)
        while p:
            q.append(book[p])
            d, e = edges(p)
            w = min(allpts - set(q), key=lambda i: (-height(e.get(i, d)), i))
            q.append(w)
            p = e.get(w, d)
        q.append(can_win(set(q[::2]), set(q[1::2]))[0])
        verify(q)
        return q

    prefix = [112, sq(white), book[1]]
    default, first = edges(1)
    assert default == 0 and set(first) == allpts - set(prefix) and len(first) == 222
    bound = height(1)
    for w, p in sorted(first.items()):
        row = reference[white, pt(w)]
        assert row[:5] == ["H8", white, pt(book[1]), pt(w), pt(book[p])]
        q = witness(prefix + [w], p)
        assert len(q) == 4 + height(p) == int(row[5]) and len(q) <= 2 + bound
        yield bound, p, q
    height.cache_clear()


def main():
    roots = [arg for arg in sys.argv[1:] if arg != "--csv"]
    root = Path(roots[0]).resolve() if roots else data
    index = read_rows(root / "index.csv", True)
    openings = {r[0]: r for r in read_rows(data / "openings.csv")[1:]}
    rows = read_rows(data / "All-v80.csv")[1:]
    reference = {(r[1], r[3]): r for r in rows}
    assert len(index) == len(openings) == len({r["white2"] for r in index}) == 35
    assert len(reference) == len(rows) == 7770
    orientations = read_rows(root / "orientations.csv", True)
    check_orbits(orientations, openings)
    directions = defaultdict(list)
    for row in orientations:
        directions[row["class"]].append(int(row["turn"]))
    pairs = {}
    final_orbits = Counter()
    counts = Counter()
    terminal = Counter()
    weighted = Counter()
    positions = defaultdict(list)
    results = []
    branches = []
    for entry in index:
        white = entry["white2"]
        src = openings[white]
        book = (root / (white + ".bin")).read_bytes()
        assert hashlib.sha256(book).hexdigest() == entry["sha256"]
        assert pt(book[1]) == entry["black3"] == src[1]
        weight = int(src[2])
        assert weight == len(set(src[5].split())) == int(entry["orbit_size"])
        longest = []
        for bound, p, q in trace(book, white, reference):
            if len(q) > len(longest):
                longest = q
            terminal[len(q)] += 1
            weighted[len(q)] += weight
            # The chosen map depends on White 2 alone. Enumerate the resulting
            # ordered pairs to check the weighted totals, independently of the sum.
            assert len(directions[white]) == weight
            for turn in directions[white]:
                a, b, c = (orient(x, turn) for x in q[1:4])
                assert len({112, a, b, c}) == 4 and (a, c) not in pairs
                pairs[a, c] = (b, len(q))
            if len(q) == 35:
                full_size = len({tuple(orient(x, t) for x in q[:4]) for t in range(8)})
                final_orbits[weight, full_size] += 1
            key = (q[2], *sorted([q[1], q[3]]))
            positions[key].append((q[1], q[4], len(q)))
            branches.append(
                [white, pt(q[2]), pt(q[3]), pt(q[4]), p, weight, len(q), show(q)]
            )
        assert len(longest) == bound + 2 == int(src[4])
        counts[bound] += 1
        results.append([white, src[1], weight, bound, len(longest), show(longest)])
    assert counts == {29: 4, 31: 13, 33: 18}
    assert terminal == {23: 4219, 25: 2502, 27: 442, 29: 81, 31: 261, 33: 157, 35: 108}
    assert weighted == {
        23: 27436,
        25: 15344,
        27: 3000,
        29: 488,
        31: 1744,
        33: 1052,
        35: 664,
    }
    assert len(pairs) == 49728 and Counter(n for b, n in pairs.values()) == weighted
    for row in orientations:
        w, b = int(row["white2_index"]), int(row["black3_index"])
        assert all(pairs[w, y][0] == b for y in allpts - {112, w, b})
    assert final_orbits == {(4, 8): 50, (8, 8): 58}
    assert pairs[sq("H9"), sq("K12")] == (sq("I9"), 35)
    assert orient(sq("H9"), 2) == sq("H9") and orient(sq("I9"), 2) == sq("G9")
    assert Counter(map(len, positions.values())) == {1: 7010, 2: 380}
    different = [v for v in positions.values() if len({r[1] for r in v}) > 1]
    assert len(different) == 38
    example = positions[sq("I7"), sq("A15"), sq("E14")]
    assert set(example) == {(sq("A15"), sq("J6"), 27), (sq("E14"), sq("H7"), 23)}
    print("After White 2", dict(sorted(counts.items())))
    print("Total plies by prefix", dict(sorted(terminal.items())))
    print("Weighted by the orbit size of White 2", dict(sorted(weighted.items())))
    print(
        "Orbits at 35 (White 2, entire four-ply history)",
        dict(sorted(final_orbits.items())),
    )
    print(
        "Distinct boards",
        len(positions),
        "repeated",
        380,
        "different Black 5",
        len(different),
    )
    if "--csv" in sys.argv:
        write_rows(
            "root-witnesses.csv",
            "white2 black3 orbit_size remaining_from_ply_3 total_plies witness",
            results,
        )
        write_rows(
            "branch-witnesses.csv",
            "white2 black3 white4 black5 offset5 white2_orbit_size total_plies witness",
            branches,
        )
    print(
        "PASS",
        len(branches),
        "representative histories,",
        sum(weighted.values()),
        "ordered pairs of actual White moves",
    )


if __name__ == "__main__":
    main()

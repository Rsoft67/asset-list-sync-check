"""Invent two lists, hide known differences, count what sync.py finds. python trial.py"""
import random

from sync import compare

TYPES = {"PV": "valve", "TT": "temperature sensor", "PT": "pressure sensor", "CP": "compressor", "HX": "heat exchanger"}


def plant(rng, n, empty):
    rows, used = [], set()
    while len(rows) < n:
        t = rng.choice(list(TYPES))
        code = f"{t}{rng.randint(100, 9999)}"
        if code in used:
            continue
        used.add(code)
        rows.append(dict(code=code, type=TYPES[t], location=f"B{rng.randint(1, 60):02d}",
                         serial="" if rng.random() < empty else f"S{rng.randint(10**6, 10**7)}"))
    return rows, used


def new_code(rng, old, used):
    while True:
        c = f"{old[:2]}{rng.randint(100, 9999)}"
        if c not in used:
            used.add(c)
            return c


def one(seed, empty, n=600, k=15):
    rng = random.Random(seed)
    eng, used = plant(rng, n, empty)
    cmms = [dict(r) for r in eng]
    pick = rng.sample(range(n), 4 * k)
    renamed, replaced = set(), set()
    drop_e, drop_c = set(), set()
    for j, i in enumerate(pick):
        kind = j % 4
        if kind == 0:      # new name in engineering only
            eng[i]["code"] = new_code(rng, cmms[i]["code"], used)
            renamed.add((eng[i]["code"], cmms[i]["code"]))
        elif kind == 1:    # new device at the same place, new name
            eng[i]["code"] = new_code(rng, cmms[i]["code"], used)
            eng[i]["serial"] = "" if rng.random() < empty else f"S{rng.randint(10**6, 10**7)}"
            replaced.add((eng[i]["code"], cmms[i]["code"]))
        elif kind == 2:
            drop_c.add(i)
        else:
            drop_e.add(i)
    res = compare([r for i, r in enumerate(eng) if i not in drop_e], [r for i, r in enumerate(cmms) if i not in drop_c])
    said = set(res["renamed"])
    ask = set(res["to_confirm"])
    return dict(renamed=len(renamed), found=len(said & renamed), wrong=len(said - renamed),
                ask_right=len(ask & renamed), ask_replaced=len(ask & replaced), ask_other=len(ask - renamed - replaced),
                lost=len(renamed - said - ask))


if __name__ == "__main__":
    for empty in (0.0, 0.2, 0.5):
        t = [one(s, empty) for s in range(300)]
        s = {k: sum(x[k] for x in t) for k in t[0]}
        print(f"serial empty {empty:.0%}", s)

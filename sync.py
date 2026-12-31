"""Compare the equipment list of an engineering database with the one of a maintenance system (CMMS).

python sync.py engineering.csv cmms.csv work_orders.csv
"""
import csv
import sqlite3
import sys

COLS = ("code", "type", "serial", "location")


def load(con, table, rows):
    con.execute(f"CREATE TABLE {table} (code TEXT PRIMARY KEY, type TEXT, serial TEXT, location TEXT)")
    con.executemany(f"INSERT INTO {table} VALUES (?,?,?,?)", [tuple(r[c].strip() for c in COLS) for r in rows])


# Equipment whose code is on one side only.
ALONE = """
CREATE VIEW alone_eng  AS SELECT * FROM eng  WHERE code NOT IN (SELECT code FROM cmms);
CREATE VIEW alone_cmms AS SELECT * FROM cmms WHERE code NOT IN (SELECT code FROM eng);
"""
SAME_SERIAL = """
SELECT e.code, c.code FROM alone_eng e JOIN alone_cmms c ON e.serial = c.serial AND e.type = c.type
WHERE e.serial <> ''
  AND (SELECT COUNT(*) FROM alone_eng  x WHERE x.serial = e.serial AND x.type = e.type) = 1
  AND (SELECT COUNT(*) FROM alone_cmms x WHERE x.serial = e.serial AND x.type = e.type) = 1
"""
# Same type, same place, one candidate on each side.
SAME_PLACE = """
SELECT e.code, c.code, e.serial, c.serial FROM alone_eng e
JOIN alone_cmms c ON e.type = c.type AND e.location = c.location
WHERE (SELECT COUNT(*) FROM alone_eng  x WHERE x.type = e.type AND x.location = e.location) = 1
  AND (SELECT COUNT(*) FROM alone_cmms x WHERE x.type = e.type AND x.location = e.location) = 1
"""


def compare(eng, cmms, orders=()):
    con = sqlite3.connect(":memory:")
    load(con, "eng", eng)
    load(con, "cmms", cmms)
    con.executescript(ALONE)
    out = {"renamed": con.execute(SAME_SERIAL).fetchall(), "replaced": [], "to_confirm": []}
    done_e = {e for e, _ in out["renamed"]}
    done_c = {c for _, c in out["renamed"]}
    for e, c, se, sc in con.execute(SAME_PLACE):
        if e in done_e or c in done_c:
            continue
        # Two different serial numbers at the same place: a new device, not a new name.
        out["replaced" if se and sc else "to_confirm"].append((e, c))
        done_e.add(e)
        done_c.add(c)
    out["missing_in_cmms"] = [r[0] for r in con.execute("SELECT code FROM alone_eng") if r[0] not in done_e]
    out["missing_in_engineering"] = [r[0] for r in con.execute("SELECT code FROM alone_cmms") if r[0] not in done_c]
    out["different"] = []
    for col in COLS[1:]:
        out["different"] += [(k, col, a, b) for k, a, b in con.execute(
            f"SELECT e.code, e.{col}, c.{col} FROM eng e JOIN cmms c USING (code) WHERE e.{col} <> c.{col}")]
    known = {r[0] for r in con.execute("SELECT code FROM eng")}
    out["orders_on_unknown"] = [o["order"] for o in orders if o["status"] == "open" and o["code"] not in known]
    return out


def main(paths):
    data = [list(csv.DictReader(open(p, encoding="utf-8"))) for p in paths]
    res = compare(*data)
    for name, items in res.items():
        print(f"\n{name.replace('_', ' ')}: {len(items)}")
        for i in items[:10]:
            print("  ", i if isinstance(i, str) else " | ".join(i))


if __name__ == "__main__":
    main(sys.argv[1:])

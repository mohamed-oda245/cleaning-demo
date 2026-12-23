"""Check the committed before-and-after files against each other.

The README says every intermediate file is committed "so the before and after
can be checked rather than taken on trust", and change_log.csv is "one line per
change, so the page can show its own work". This does that checking on every
push: the counts in change_log have to be the counts the data actually shows.

It does not clean anything. There is no cleaning script in this repo by design;
this only proves the files that are here agree with each other.

Run from the repository root:  python tests/test_cleaning.py
"""
import csv
import datetime
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

FAILS = []


def check(name, got, want):
    ok = got == want
    print(("ok   " if ok else "FAIL ") + name + f": got {got!r}, want {want!r}")
    if not ok:
        FAILS.append(name)


def rows(name):
    with (DATA / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def is_iso(value):
    """A date written YYYY-MM-DD that is also a real calendar date."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value or ""):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def main():
    raw = rows("orders_raw.csv")
    clean = rows("orders_clean.csv")
    orphan = rows("orphan_orders.csv")
    amb = rows("ambiguous_dates.csv")
    log = rows("change_log.csv")
    cust = rows("customers_raw.csv")

    step = {int(r["step"]): r for r in log}

    # 1. The README's promise: every intermediate file is here.
    for name in ("orders_raw.csv", "customers_raw.csv", "orders_clean.csv",
                 "ambiguous_dates.csv", "orphan_orders.csv", "change_log.csv"):
        check(f"committed {name}", (DATA / name).exists(), True)

    # 2. Orphans are exactly the raw orders whose customer is not in the list,
    #    and they are still in the clean file: set aside, not deleted.
    known = {c["customer_id"] for c in cust}
    computed = {r["order_id"] for r in raw if r["customer_id"] not in known}
    check("orphan ids match the data", computed, {o["order_id"] for o in orphan})
    check("orphans still present in the clean file",
          {o["order_id"] for o in orphan} <= {c["order_id"] for c in clean}, True)
    check("change_log step 5 rows", int(step[5]["rows"]), len(orphan))

    # 3. Rows removed: the difference, and the two steps that say they removed them.
    removed = len(raw) - len(clean)
    check("rows removed", removed, int(step[3]["rows"]) + int(step[4]["rows"]))

    raw_ids = [r["order_id"] for r in raw]
    clean_ids = [c["order_id"] for c in clean]
    check("no duplicate order id in the clean file", len(clean_ids), len(set(clean_ids)))
    check("every clean order id was in the raw file", set(clean_ids) <= set(raw_ids), True)

    # 4. Dates: normalised to YYYY-MM-DD or blanked, never left in a second format.
    bad = [c["order_id"] for c in clean if c["order_date"] and not is_iso(c["order_date"])]
    check("dates left in another format", bad, [])
    blank = [c["order_id"] for c in clean if not c["order_date"]]
    check("blank dates", len(blank), int(step[8]["rows"]))
    check("every blank date was a row with an unusable date in the raw file",
          all(not is_iso(r["order_date"]) for r in raw if r["order_id"] in set(blank)), True)

    # 5. Ambiguous dates: the count the log claims, and the reading actually used.
    check("change_log step 7 rows", int(step[7]["rows"]), len(amb))
    clean_by_id = {c["order_id"]: c for c in clean}
    raw_by_id = {r["order_id"]: r for r in raw}
    check("each ambiguous row quotes the raw text",
          all(raw_by_id[a["order_id"]]["order_date"] == a["raw"] for a in amb), True)
    check("each ambiguous row was read the way the clean file shows",
          all(clean_by_id[a["order_id"]]["order_date"] == a["read_as"] for a in amb), True)

    # 6. The whitespace steps.
    check("change_log step 1 rows", int(step[1]["rows"]),
          sum(1 for c in cust if "  " in c["customer_name"]))
    check("change_log step 2 rows", int(step[2]["rows"]),
          sum(1 for r in raw if "  " in r["note"]))

    # 7. The log reads as a sequence, one line per step.
    check("steps are numbered 1..N with no gaps",
          sorted(step) == list(range(1, len(step) + 1)), True)

    # 8. The README keeps saying the two things that make this honest: no script,
    #    and no real data.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("README says there is no cleaning script", "There is no cleaning script here" in readme, True)
    check("README says the data is invented", "All of the data. The customers, orders and dates were written for this demo" in readme, True)

    print()
    if FAILS:
        print(f"{len(FAILS)} check(s) failed: {', '.join(FAILS)}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

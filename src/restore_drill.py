#!/usr/bin/env python3
"""Restore drill for SQLite: backup -> isolated restore -> invariants -> receipt.

Stdlib only. Never writes to the source database; the restored copy lives
in a temp file and is deleted after the drill.

  python3 src/restore_drill.py demo
  python3 src/restore_drill.py drill --db app.db --invariants templates/invariants.json
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys
import tempfile
import time


def table_counts(conn):
    names = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    return {n: conn.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0]
            for n in names}


def run_drill(source_path, invariants=None):
    invariants = invariants or {}
    started = time.time()
    src = sqlite3.connect(f"file:{source_path}?mode=ro", uri=True)
    try:
        expected = table_counts(src)
        fd, restored_path = tempfile.mkstemp(suffix="-restored.db")
        os.close(fd)
        try:
            dst = sqlite3.connect(restored_path)
            try:
                src.backup(dst)  # the "restore" into an isolated copy
                integrity = dst.execute(
                    "PRAGMA integrity_check").fetchone()[0]
                fk_violations = len(dst.execute(
                    "PRAGMA foreign_key_check").fetchall())
                actual = table_counts(dst)
                checks = []
                for table, minimum in invariants.get("min_rows", {}).items():
                    got = actual.get(table, 0)
                    checks.append({"check": f"min_rows:{table}>={minimum}",
                                   "got": got, "pass": got >= minimum})
                for name, sql in invariants.get("sql", {}).items():
                    got = dst.execute(sql).fetchone()[0]
                    checks.append({"check": f"sql:{name}", "got": got,
                                   "pass": bool(got)})
            finally:
                dst.close()
        finally:
            os.unlink(restored_path)
    finally:
        src.close()
    counts_match = expected == actual
    passed = (integrity == "ok" and fk_violations == 0 and counts_match
              and all(c["pass"] for c in checks))
    return {
        "date": datetime.date.today().isoformat(),
        "source": os.path.basename(source_path),
        "integrity_check": integrity,
        "foreign_key_violations": fk_violations,
        "row_counts": actual,
        "row_counts_match_source": counts_match,
        "invariant_checks": checks,
        "duration_seconds": round(time.time() - started, 3),
        "verdict": "PASS" if passed else "FAIL",
    }


def format_receipt(r):
    lines = [
        f"Restore Drill Receipt · {r['date']} · {r['verdict']}",
        f"source={r['source']} integrity={r['integrity_check']} "
        f"fk_violations={r['foreign_key_violations']} "
        f"counts_match={r['row_counts_match_source']} "
        f"duration={r['duration_seconds']}s",
        "row_counts: " + ", ".join(
            f"{k}={v}" for k, v in sorted(r["row_counts"].items())),
    ]
    for c in r["invariant_checks"]:
        lines.append(f"  [{'PASS' if c['pass'] else 'FAIL'}] "
                     f"{c['check']} (got {c['got']})")
    return "\n".join(lines)


def make_demo_db(path):
    conn = sqlite3.connect(path)
    conn.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE users(id INTEGER PRIMARY KEY, email TEXT);
        CREATE TABLE orders(id INTEGER PRIMARY KEY,
                            user_id INTEGER REFERENCES users(id),
                            total_cents INTEGER);
    """)
    conn.executemany("INSERT INTO users VALUES(?,?)",
                     [(i, f"user{i}@example.com") for i in range(1, 51)])
    conn.executemany("INSERT INTO orders VALUES(?,?,?)",
                     [(i, (i % 50) + 1, 1000 + i) for i in range(1, 201)])
    conn.commit()
    conn.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo")
    d = sub.add_parser("drill")
    d.add_argument("--db", required=True)
    d.add_argument("--invariants")
    args = ap.parse_args(argv)

    invariants = {"min_rows": {"users": 1, "orders": 1}}
    if args.cmd == "demo":
        fd, path = tempfile.mkstemp(suffix="-demo.db")
        os.close(fd)
        try:
            make_demo_db(path)
            receipt = run_drill(path, invariants)
            receipt["source"] = "synthetic-demo.db"
        finally:
            os.unlink(path)
    else:
        if args.invariants:
            with open(args.invariants, encoding="utf-8") as fh:
                invariants = json.load(fh)
        receipt = run_drill(args.db, invariants)
    print(format_receipt(receipt))
    print(json.dumps(receipt, indent=2))
    return 0 if receipt["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

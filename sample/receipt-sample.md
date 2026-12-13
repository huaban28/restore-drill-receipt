# Sample receipt

> Actual output of `python3 src/restore_drill.py demo` on a synthetic
> database (50 users, 200 orders). Not a real production restore.

```
Restore Drill Receipt · 2026-12-13 · PASS
source=synthetic-demo.db integrity=ok fk_violations=0 counts_match=True duration=0.001s
row_counts: orders=200, users=50
  [PASS] min_rows:users>=1 (got 50)
  [PASS] min_rows:orders>=1 (got 200)
{
  "date": "2026-12-13",
  "source": "synthetic-demo.db",
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "row_counts": {
    "orders": 200,
    "users": 50
  },
  "row_counts_match_source": true,
  "invariant_checks": [
    {
      "check": "min_rows:users>=1",
      "got": 50,
      "pass": true
    },
    {
      "check": "min_rows:orders>=1",
      "got": 200,
      "pass": true
    }
  ],
  "duration_seconds": 0.001,
  "verdict": "PASS"
}
```

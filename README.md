# Restore Drill Receipt

**A backup you have never restored is a hope, not a backup.**

Managed databases sell you point-in-time restore by the month. What they
don't sell you is proof that *your* data, with *your* schema and *your*
invariants, actually comes back — row counts, foreign keys, auth users,
the table you added last Tuesday. This tool runs the drill: restore into
an isolated copy, check invariants, and emit a dated receipt you can show
a customer, an auditor, or yourself at 3 a.m.

## Free sample in this repo (runnable today)

Zero-dependency Python (stdlib `sqlite3`). The demo builds a synthetic
database, backs it up, restores it into a temp location, verifies
integrity + foreign keys + row-count invariants, and prints a receipt:

```bash
git clone https://github.com/huaban28/restore-drill-receipt.git
cd restore-drill-receipt
python3 src/restore_drill.py demo
python3 src/restore_drill.py drill --db path/to/your.db --invariants templates/invariants.json
python3 -m unittest discover -s tests
```

`drill` mode never writes to your source database: it takes a backup copy
via SQLite's backup API, restores *that* into a temp file, checks it, and
deletes the temp file. Sample output from a real demo run:
[`sample/receipt-sample.md`](sample/receipt-sample.md).

## Paid hypothesis — $59 one-time (not for sale yet)

We are validating before building. If it ships, the paid pack adds:

- **Postgres / Supabase / Neon adapters** — dump → isolated restore →
  invariant checks (row counts, FK integrity, auth-user presence, storage
  reference spot-checks), the drill most indie SaaS actually needs.
- **Invariant pack** — starter checks per stack, plus your own SQL
  assertions with expected ranges.
- **Scheduled drill + receipt history** — weekly/monthly runs, RPO/timing
  trend, and a badge ("last restore verified: 2026-12-12").
- Failure alerting when a drill breaks, before a real disaster does.

**Validation gate:** shown to 12 Supabase/Postgres builders; we build only
if ≥3 request the beta. Open an issue if that's you — honest "my provider
already proves this" answers are useful too.

## Honest boundaries

- The free drill proves a **SQLite** restore end-to-end. It does not prove
  your Postgres/Supabase restore — that's the paid adapter, unbuilt until
  the gate clears. Don't claim otherwise to anyone.
- A passed drill proves the backup restored *that day* with invariants
  intact. It is not a guarantee about tomorrow's backup, your app code,
  or your provider.
- Local only: no credentials, no network, temp files deleted after the
  drill. Your database never leaves your machine.

## Who made this

Petalworks — indie makers of PocketDesk and SolarDesk. We would rather
find a broken restore in a drill than in an incident.

## License

MIT — see [LICENSE](LICENSE).

---
By Petalworks. Not affiliated with Supabase or Neon.


## Waitlist

Want launch/update news? [Join the waitlist](https://petalworks.pages.dev/waitlist/?product=other&source=github-restore-drill-receipt) — one welcome email, then only real news. No spam, unsubscribe anytime.

#!/usr/bin/env python3
"""Small outreach tracker: leads, touches, follow-up queue and message rendering.

Stores everything in one SQLite file and renders messages from plain-text
templates. No network access, no third-party packages.

Demonstration project for portfolio purposes. The sample leads are invented.

Usage:
    python3 outreach.py init
    python3 outreach.py list
    python3 outreach.py due --date 2026-12-23
    python3 outreach.py log --lead 2 --channel email --note "Sent first touch"
    python3 outreach.py render --lead 1 --template templates/first_touch.txt
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

DB_PATH = "data/outreach.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY,
    company TEXT NOT NULL,
    contact_name TEXT,
    email TEXT,
    country TEXT,
    status TEXT NOT NULL DEFAULT 'new',
    next_action TEXT,
    notes TEXT
);
CREATE TABLE IF NOT EXISTS touches (
    id INTEGER PRIMARY KEY,
    lead_id INTEGER NOT NULL REFERENCES leads(id),
    ts TEXT NOT NULL,
    channel TEXT NOT NULL,
    note TEXT
);
"""


def connect() -> sqlite3.Connection:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def cmd_init(args) -> int:
    conn = connect()
    conn.executescript(SCHEMA)
    seed_path = Path(args.seed)
    if seed_path.exists():
        seeds = json.loads(seed_path.read_text(encoding="utf-8"))["leads"]
        for lead in seeds:
            conn.execute(
                "INSERT OR IGNORE INTO leads (id, company, contact_name, email, country, status, next_action, notes) "
                "VALUES (:id, :company, :contact_name, :email, :country, :status, :next_action, :notes)",
                lead,
            )
        conn.commit()
    print(f"database ready: {DB_PATH}")
    return 0


def cmd_list(args) -> int:
    conn = connect()
    rows = conn.execute("SELECT * FROM leads ORDER BY company").fetchall()
    print(f"{'id':>3}  {'company':28} {'status':10} {'next action':12} email")
    for row in rows:
        print(f"{row['id']:>3}  {row['company'][:28]:28} {row['status']:10} {row['next_action'] or '-':12} {row['email'] or '-'}")
    print(f"\n{len(rows)} leads")
    return 0


def cmd_due(args) -> int:
    conn = connect()
    rows = conn.execute(
        "SELECT * FROM leads WHERE next_action IS NOT NULL AND next_action <= ? AND status != 'closed' "
        "ORDER BY next_action",
        (args.date,),
    ).fetchall()
    if not rows:
        print(f"nothing due on or before {args.date}")
        return 0
    for row in rows:
        print(f"{row['next_action']}  {row['company']:28} {row['status']:10} {row['email'] or '-'}")
    print(f"\n{len(rows)} follow-up(s) due")
    return 0


def cmd_log(args) -> int:
    conn = connect()
    lead = conn.execute("SELECT * FROM leads WHERE id = ?", (args.lead,)).fetchone()
    if not lead:
        print(f"no lead with id {args.lead}")
        return 1
    conn.execute(
        "INSERT INTO touches (lead_id, ts, channel, note) VALUES (?, ?, ?, ?)",
        (args.lead, args.date, args.channel, args.note),
    )
    conn.execute("UPDATE leads SET status = ?, next_action = ? WHERE id = ?",
                 (args.status, args.next_action, args.lead))
    conn.commit()
    print(f"logged {args.channel} touch for {lead['company']}, status now {args.status}, next action {args.next_action}")
    return 0


def cmd_render(args) -> int:
    conn = connect()
    lead = conn.execute("SELECT * FROM leads WHERE id = ?", (args.lead,)).fetchone()
    if not lead:
        print(f"no lead with id {args.lead}")
        return 1
    template = Path(args.template).read_text(encoding="utf-8")
    fields = {key: (lead[key] or "") for key in lead.keys()}
    fields.setdefault("sender", args.sender)
    try:
        print(template.format(**fields))
    except KeyError as exc:
        print(f"template needs a field the lead does not have: {exc}")
        return 1
    return 0


def cmd_report(args) -> int:
    conn = connect()
    by_status = conn.execute("SELECT status, COUNT(*) AS n FROM leads GROUP BY status ORDER BY n DESC").fetchall()
    touches = conn.execute("SELECT COUNT(*) AS n FROM touches").fetchone()["n"]
    for row in by_status:
        print(f"{row['status']:10} {row['n']}")
    print(f"\ntouches logged: {touches}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Track outreach in a local SQLite file.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="create the database and load the seed leads")
    p_init.add_argument("--seed", default="data/seed.json")
    p_init.set_defaults(func=cmd_init)

    p_list = sub.add_parser("list", help="list all leads")
    p_list.set_defaults(func=cmd_list)

    p_due = sub.add_parser("due", help="show follow-ups due")
    p_due.add_argument("--date", required=True)
    p_due.set_defaults(func=cmd_due)

    p_log = sub.add_parser("log", help="log a touch and set the next action")
    p_log.add_argument("--lead", type=int, required=True)
    p_log.add_argument("--channel", default="email")
    p_log.add_argument("--note", default="")
    p_log.add_argument("--date", default="2026-12-22")
    p_log.add_argument("--status", default="contacted")
    p_log.add_argument("--next-action", dest="next_action", default="2026-12-29")
    p_log.set_defaults(func=cmd_log)

    p_render = sub.add_parser("render", help="render a message template for one lead")
    p_render.add_argument("--lead", type=int, required=True)
    p_render.add_argument("--template", default="templates/first_touch.txt")
    p_render.add_argument("--sender", default="Yahya Karram")
    p_render.set_defaults(func=cmd_render)

    p_report = sub.add_parser("report", help="count leads by status")
    p_report.set_defaults(func=cmd_report)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

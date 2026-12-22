# outreach-management-demo

A small command-line tracker for cold outreach: leads, logged touches, the
follow-up queue that is due today, and message rendering from plain-text
templates. One SQLite file, no accounts, no network.

> **Demonstration project.** The seed leads in `data/seed.json` are invented.

## Overview

- `init` creates the SQLite database and loads seed leads
- `list` shows every lead with status and next action
- `due --date YYYY-MM-DD` lists the follow-ups that are due, oldest first
- `log` records a touch (channel, note, date) and sets status plus next action
- `render` fills a template with the lead's fields and prints the message
- `report` counts leads by status and total touches

## Installation

Python 3.9 or newer. No third-party packages.

```bash
git clone https://github.com/YahyaKarram/outreach-management-demo.git
cd outreach-management-demo
```

## Usage

```bash
python3 outreach.py init
python3 outreach.py list
python3 outreach.py due --date 2026-12-23
python3 outreach.py log --lead 2 --channel email --note "Sent first touch" \
    --status contacted --next-action 2026-12-29
python3 outreach.py render --lead 1 --template templates/first_touch.txt
python3 outreach.py report
```

Templates use Python's `str.format` placeholders: `{company}`, `{contact_name}`,
`{email}`, `{country}`, `{sender}`.

## Example output

```
$ python3 outreach.py due --date 2026-12-23
2026-12-22  Muller Maschinenbau          new        a.mueller@example.de
2026-12-22  Nordwind Logistik            new        sales@example.de
2026-12-23  Bergmann Umwelttechnik       new        reto@example.ch

3 follow-up(s) due
```

```
$ python3 outreach.py render --lead 1 --template templates/first_touch.txt
Subject: Quick question about Muller Maschinenbau's lead list

Hello Anna Muller,

I work with small industrial teams on one narrow problem: the lead and supplier
lists that get maintained by hand. ...
```

```
$ python3 outreach.py report
new        3
replied    1
contacted  1

touches logged: 0
```

## Dependencies

Python standard library only (`sqlite3`, `json`, `argparse`, `pathlib`).

## License

MIT, see `LICENSE`.

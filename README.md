# Ember

**Keep your flame alive.** Ember is a tiny terminal habit tracker built around one useful signal: daily streaks. It stores habits locally in SQLite, stays dependency-light, and paints a GitHub-style 26-week heatmap directly in your terminal.

```text
Ember — last 26 weeks
M  · · · ░ ▒ ▓ █ ░ · · ▒ ▓ █ ░ · · · ░ ▒ ▓ █ · · · ░
T  · ░ ▒ ▓ █ ░ · · ▒ ▓ █ ░ · · · ░ ▒ ▓ █ · · · ░ · ·
W  · · · ░ ▒ ▓ █ ░ · · ▒ ▓ █ ░ · · · ░ ▒ ▓ █ · · · ░
```

The real output uses ANSI 24-bit green colors, with brighter cells for completed days.

## Install

```bash
pip install -e .
ember add "Read 20 pages" --per-day 1
```

The database defaults to `~/.ember/ember.db`. Use `--db path/to/ember.db` or the `EMBER_DB` environment variable to choose another location.

## Commands

| Command | Example | Purpose |
| --- | --- | --- |
| `add NAME` | `ember add Exercise --per-week 4` | Add a daily or weekly target |
| `done NAME` | `ember done Exercise` | Check in today; add `--date YYYY-MM-DD` for a date |
| `undo NAME` | `ember undo Exercise --date 2025-01-10` | Remove a check-in |
| `list` | `ember list` | Show habits and streaks |
| `stats NAME` | `ember stats Exercise` | Show streak, weekly, 30-day, and 90-day stats |
| `heatmap [NAME]` | `ember heatmap Exercise` | Print the last 26 weeks in ANSI color |
| `export --json` | `ember export --json > backup.json` | Export a portable JSON backup |
| `import FILE` | `ember import backup.json` | Restore or merge a backup |
| `remove NAME` | `ember remove Exercise` | Delete a habit and its check-ins |

## Data model

Ember uses two SQLite tables: `habits` stores the name, either a per-day or per-week target, and creation date; `checkins` stores one ISO-8601 date per habit with a uniqueness constraint. Imports merge safely and repeated check-ins are idempotent.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Roadmap

- Optional reminders and missed-day notes
- More granular intensity levels for the heatmap
- TUI navigation for keyboard-first use
- Encrypted cloud backup (opt-in)

Released under the MIT license.

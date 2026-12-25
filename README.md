# Ember

Ember is a small command-line habit tracker written in Python. It stores habits and dated check-ins in a local SQLite database, calculates streak and rolling-window statistics, and renders a 26-week ANSI-colored heatmap in the terminal.

## Features

- Add habits with either a per-day or per-week target.
- Check in or undo a check-in for today or a specified ISO date.
- List habits with current and best streaks.
- View weekly, 30-day, and 90-day statistics for a habit.
- Render a 26-week terminal heatmap for one or all habits.
- Export data as JSON and import it into another database.
- Remove habits; associated check-ins are deleted through SQLite cascading foreign keys.
- Configure the database path with `--db` or the `EMBER_DB` environment variable.
- Keep repeated check-ins and repeated imports idempotent.

## Tech stack

- Python 3.12 or newer
- Standard-library `sqlite3`, `argparse`, `json`, and date/time utilities
- SQLite for local persistence
- `pytest` for the test suite
- Setuptools via `pyproject.toml` for packaging and the `ember` console script

## Project structure

```text
.
├── ember/
│   ├── __init__.py   # Public package exports
│   ├── cli.py        # Command-line parser and command handlers
│   ├── domain.py     # Streak, completion, and heatmap calculations
│   └── storage.py    # SQLite schema and persistence
├── tests/
│   └── test_ember.py # Domain, storage, and CLI tests
├── pyproject.toml    # Package metadata and console-script entry point
└── requirements-dev.txt
```

## Install

Create an editable install from the repository root:

```bash
python3 -m pip install -e .
```

The application has no runtime dependencies outside the Python standard library. Install the development dependency to run the tests:

```bash
python3 -m pip install -r requirements-dev.txt
```

## Usage

```bash
# Add a habit and record a check-in
ember add "Read 20 pages" --per-day 1
ember done "Read 20 pages"

# Inspect habits and statistics
ember list
ember stats "Read 20 pages"
ember heatmap "Read 20 pages"

# Use a different database for a command or session
ember --db path/to/ember.db list
EMBER_DB=path/to/ember.db ember list
```

Available commands:

| Command | Example | Purpose |
| --- | --- | --- |
| `add NAME` | `ember add Exercise --per-week 4` | Add a habit with a daily or weekly target |
| `done NAME` | `ember done Exercise --date 2025-01-10` | Add a dated check-in |
| `undo NAME` | `ember undo Exercise --date 2025-01-10` | Remove a dated check-in |
| `list` | `ember list` | Show habits and streaks |
| `stats NAME` | `ember stats Exercise` | Show streak and rolling-window statistics |
| `heatmap [NAME]` | `ember heatmap Exercise` | Print the last 26 weeks in ANSI color |
| `export --json` | `ember export --json > backup.json` | Export the local data as JSON |
| `import FILE` | `ember import backup.json` | Import and merge JSON data |
| `remove NAME` | `ember remove Exercise` | Delete a habit and its check-ins |

By default, data is stored at `~/.ember/ember.db`. The database and its parent directory are created automatically when the application starts.

## Tests

Run the test suite with:

```bash
python3 -m pytest
```

The current suite covers domain calculations, SQLite persistence, JSON round trips, environment-based database configuration, and representative CLI commands.

## Screenshots and images

No screenshots or image assets are included in this repository. The `heatmap` command produces terminal output with ANSI true-color escape sequences.

## Status and limitations

This is a small functional local prototype/library, version `0.1.0`, with automated tests for its core behavior. It does not provide reminders, a full-screen TUI, authentication, synchronization, or encrypted/cloud backups. The roadmap for those features is not implemented in the current source.

## License

MIT; see [LICENSE](LICENSE).

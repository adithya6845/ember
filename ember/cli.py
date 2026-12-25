"""Command-line interface for Ember."""
from __future__ import annotations
import argparse, json, sys
from datetime import date
from .domain import calculate_stats, heatmap_levels
from .storage import Store

GREEN = [(30, 30, 30), (14, 68, 35), (25, 120, 55), (40, 180, 75), (80, 220, 100)]

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ember", description="Keep your flame alive with daily habits.")
    p.add_argument("--db", help="SQLite database path (overrides EMBER_DB)")
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add", help="add a habit"); a.add_argument("name"); target = a.add_mutually_exclusive_group(required=True); target.add_argument("--per-day", type=int); target.add_argument("--per-week", type=int)
    for command, help_text in [("done", "check in"), ("undo", "remove a check-in")]:
        q = sub.add_parser(command, help=help_text); q.add_argument("name"); q.add_argument("--date", dest="on")
    sub.add_parser("list", help="list habits")
    s = sub.add_parser("stats", help="show habit analytics"); s.add_argument("name")
    h = sub.add_parser("heatmap", help="show the last 26 weeks"); h.add_argument("name", nargs="?")
    e = sub.add_parser("export", help="export JSON"); e.add_argument("--json", action="store_true", help="write JSON to stdout")
    i = sub.add_parser("import", help="import JSON"); i.add_argument("file")
    r = sub.add_parser("remove", help="remove a habit"); r.add_argument("name")
    return p

def _store(args: argparse.Namespace) -> Store:
    return Store(args.db)

def print_heatmap(name: str, store: Store) -> None:
    levels = heatmap_levels(store.dates(name))
    print(f"{name} — last 26 weeks")
    print("    " + " ".join(f"W{i + 1:02d}"[-2:] for i in range(26)))
    for row in range(7):
        cells = []
        for col in levels:
            r, g, b = GREEN[col[row]]
            cells.append(f"\033[38;2;{r};{g};{b}m█\033[0m")
        print(f"{['M','T','W','T','F','S','S'][row]}  " + " ".join(cells))

def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        with _store(args) as store:
            if args.command == "add":
                store.add_habit(args.name, per_day=args.per_day, per_week=args.per_week); print(f"Added {args.name}")
            elif args.command == "done":
                print(("Checked in" if store.checkin(args.name, args.on) else "Already checked in") + f": {args.name}")
            elif args.command == "undo":
                print(("Undone" if store.uncheck(args.name, args.on) else "No check-in") + f": {args.name}")
            elif args.command == "list":
                for habit in store.habits():
                    target = f"{habit['target_per_day']}/day" if habit['target_per_day'] else f"{habit['target_per_week']}/week"
                    current, best = calculate_stats(store.dates(habit['name']), habit['target_per_day'] or habit['target_per_week']).current_streak, calculate_stats(store.dates(habit['name']), habit['target_per_day'] or habit['target_per_week']).best_streak
                    print(f"{habit['name']}  ({target})  🔥 {current} day streak · best {best}")
            elif args.command == "stats":
                h = store.get_habit(args.name)
                if h is None: raise KeyError(f"habit not found: {args.name}")
                s = calculate_stats(store.dates(args.name), h['target_per_day'] or h['target_per_week'])
                print(f"{args.name}\nCurrent streak: {s.current_streak} days\nBest streak: {s.best_streak} days\nThis week: {s.weekly_percent:.0f}%\nLast 30 days: {s.thirty_day_count} check-ins ({s.thirty_day_percent:.0f}%)\nLast 90 days: {s.ninety_day_count} check-ins ({s.ninety_day_percent:.0f}%)")
            elif args.command == "heatmap":
                names = [args.name] if args.name else [h['name'] for h in store.habits()]
                for idx, name in enumerate(names):
                    if idx: print()
                    print_heatmap(name, store)
            elif args.command == "export":
                print(json.dumps(store.export_data(), indent=2))
            elif args.command == "import":
                with open(args.file, encoding="utf-8") as f: data = json.load(f)
                print(f"Imported {store.import_data(data)} habits")
            elif args.command == "remove":
                if not store.remove(args.name): raise KeyError(f"habit not found: {args.name}")
                print(f"Removed {args.name}")
        return 0
    except (ValueError, KeyError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"ember: {exc}", file=sys.stderr); return 2

if __name__ == "__main__":
    raise SystemExit(main())

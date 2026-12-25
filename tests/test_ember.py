from datetime import date, timedelta
import json
from ember.domain import streaks, weekly_completion, heatmap_levels, calculate_stats
from ember.storage import Store
from ember.cli import main


def days(*nums):
    return {date(2025, 1, n) for n in nums}


def test_empty_streaks():
    assert streaks(set(), date(2025, 1, 10)) == (0, 0)


def test_current_and_best_streak():
    assert streaks(days(1, 2, 3, 5, 8, 9), date(2025, 1, 9)) == (2, 3)


def test_streak_break_resets_current():
    assert streaks(days(1, 2, 4), date(2025, 1, 4))[0] == 1


def test_weekly_target_percentage_caps_at_hundred():
    assert weekly_completion(days(6, 7, 8), 2, date(2025, 1, 8)) == 100


def test_weekly_target_partial():
    assert weekly_completion(days(6), 4, date(2025, 1, 8)) == 25


def test_rolling_stats():
    result = calculate_stats(days(1, 2), 1, date(2025, 1, 10))
    assert result.thirty_day_count == 2 and result.ninety_day_percent > 0


def test_heatmap_levels_dimensions():
    grid = heatmap_levels({date(2025, 1, 6)}, weeks=26, through=date(2025, 1, 12))
    assert len(grid) == 26 and all(len(col) == 7 for col in grid)


def test_heatmap_marks_checkin():
    grid = heatmap_levels({date(2025, 1, 6)}, weeks=1, through=date(2025, 1, 12))
    assert sum(map(sum, grid)) == 1


def test_store_add_and_checkin(tmp_path):
    with Store(tmp_path / "a.db") as store:
        store.add_habit("Read", per_day=1)
        assert store.checkin("Read", "2025-01-01")
        assert not store.checkin("Read", "2025-01-01")
        assert store.dates("Read") == {date(2025, 1, 1)}


def test_environment_database_override(tmp_path, monkeypatch):
    target = tmp_path / "configured.db"
    monkeypatch.setenv("EMBER_DB", str(target))
    with Store() as store:
        store.add_habit("Configured", per_day=1)
    assert target.exists()


def test_store_undo(tmp_path):
    with Store(tmp_path / "a.db") as store:
        store.add_habit("Walk", per_week=3)
        store.checkin("Walk", "2025-01-01")
        assert store.uncheck("Walk", "2025-01-01")
        assert not store.dates("Walk")


def test_store_remove_cascades(tmp_path):
    with Store(tmp_path / "a.db") as store:
        store.add_habit("Meditate", per_day=1)
        store.checkin("Meditate", "2025-01-01")
        assert store.remove("Meditate") and store.habits() == []


def test_export_import_roundtrip(tmp_path):
    first = tmp_path / "first.db"
    with Store(first) as store:
        store.add_habit("Journal", per_week=5)
        store.checkin("Journal", "2025-01-01")
        payload = store.export_data()
    with Store(tmp_path / "second.db") as copy:
        assert copy.import_data(payload) == 1
        assert copy.export_data() == payload


def test_import_is_idempotent(tmp_path):
    with Store(tmp_path / "a.db") as store:
        payload = {"habits": [{"name": "Yoga", "per_day": 1, "per_week": None, "checkins": ["2025-01-01"]}]}
        assert store.import_data(payload) == 1
        assert store.import_data(payload) == 0
        assert len(store.dates("Yoga")) == 1


def test_cli_add_and_done(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    assert main(["--db", db, "add", "Code", "--per-day", "1"]) == 0
    assert main(["--db", db, "done", "Code", "--date", "2025-01-01"]) == 0
    assert "Checked in" in capsys.readouterr().out


def test_cli_export_json(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    main(["--db", db, "add", "Code", "--per-day", "1"])
    capsys.readouterr()
    assert main(["--db", db, "export", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["habits"][0]["name"] == "Code"


def test_cli_heatmap_has_ansi(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    main(["--db", db, "add", "Code", "--per-day", "1"]); capsys.readouterr()
    main(["--db", db, "heatmap", "Code"])
    output = capsys.readouterr().out
    assert "last 26 weeks" in output and "\033[38;2;" in output

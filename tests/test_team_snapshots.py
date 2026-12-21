from datetime import datetime, timezone

import pandas as pd

from transform_team_snapshots import transform_team_snapshots, validate_team_snapshots

TIMESTAMP = datetime(2026, 9, 14, 22, 2, 56, tzinfo=timezone.utc)


def make_team(**changes):
    team = {
        "id": 1, "form": None, "played": 4, "points": 9, "position": 2,
        "win": 3, "draw": 0, "loss": 1, "strength": 4, "unavailable": False,
        "strength_overall_home": 1300, "strength_overall_away": 1350,
        "strength_attack_home": 1300, "strength_attack_away": 1350,
        "strength_defence_home": 1300, "strength_defence_away": 1350
    }
    team.update(changes)
    return team


def transform(*teams):
    return transform_team_snapshots({"teams": list(teams)}, 5, TIMESTAMP)


def test_valid_snapshots_have_no_errors():
    df = transform(make_team(id=1), make_team(id=2))
    assert validate_team_snapshots(df) == []


def test_missing_strength_is_accepted():
    df = transform(make_team(id=1), make_team(id=2, strength=None))
    assert pd.isna(df.loc[1, "strength"])
    assert validate_team_snapshots(df) == []


def test_duplicated_snapshot_is_refused():
    df = transform(make_team(id=1), make_team(id=1))
    assert "team_id, gameweek_id and snapshot_timestamp are not unique" in validate_team_snapshots(df)


def test_missing_gameweek_is_refused():
    df = transform_team_snapshots({"teams": [make_team()]}, None, TIMESTAMP)
    assert "gameweek_id contains NULL" in validate_team_snapshots(df)

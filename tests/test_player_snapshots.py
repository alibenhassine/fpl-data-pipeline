from datetime import datetime, timezone

import pandas as pd
import pytest

from transform_player_snapshots import transform_player_snapshots, validate_player_snapshots

TIMESTAMP = datetime(2026, 9, 14, 22, 2, 56, tzinfo=timezone.utc)


def make_player(**changes):
    player = {
        "id": 1, "chance_of_playing_next_round": 100,
        "chance_of_playing_this_round": 100, "status": "a",
        "form": "5.2", "ep_next": "4.0", "ep_this": "3.5",
        "now_cost": 100, "selected_by_percent": "25.3",
        "transfers_in_event": 10, "transfers_out_event": 5,
        "total_points": 40, "points_per_game": "5.0",
        "value_form": "0.5", "value_season": "4.0"
    }
    player.update(changes)
    return player


def transform(*players):
    # Dans l'API, certains joueurs ont null pour chance_of_playing : on en ajoute toujours un.
    null_player = make_player(id=999, chance_of_playing_next_round=None, chance_of_playing_this_round=None)
    return transform_player_snapshots({"elements": [*players, null_player]}, 5, TIMESTAMP)


def test_valid_snapshots_have_no_errors():
    assert validate_player_snapshots(transform(make_player())) == []


def test_gameweek_and_timestamp_are_added_to_each_row():
    df = transform(make_player(id=1), make_player(id=2))
    assert (df["gameweek_id"] == 5).all()
    assert (df["snapshot_timestamp"] == TIMESTAMP).all()


def test_text_numbers_are_converted():
    df = transform(make_player(form="5.2"))
    assert df.loc[0, "form"] == 5.2


def test_missing_chance_of_playing_stays_missing():
    df = transform(make_player(id=1), make_player(id=2, chance_of_playing_next_round=None))
    assert pd.isna(df.loc[1, "chance_of_playing_next_round"])
    assert validate_player_snapshots(df) == []


@pytest.mark.parametrize("value", [None, 100])
def test_chance_of_playing_can_be_the_same_for_all_players(value):
    player = make_player(chance_of_playing_next_round=value, chance_of_playing_this_round=value)
    df = transform_player_snapshots({"elements": [player]}, 5, TIMESTAMP)
    assert validate_player_snapshots(df) == []


def test_negative_form_and_points_are_accepted():
    df = transform(make_player(form="-0.5", total_points=-1))
    assert validate_player_snapshots(df) == []


def test_percentage_above_100_is_refused():
    df = transform(make_player(selected_by_percent="150"))
    assert "selected_by_percent must be between 0 and 100" in validate_player_snapshots(df)


def test_duplicated_snapshot_is_refused():
    df = transform(make_player(id=1), make_player(id=1))
    assert "player_id, gameweek_id and snapshot_timestamp are not unique" in validate_player_snapshots(df)

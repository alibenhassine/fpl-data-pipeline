import pandas as pd

from transform_gameweeks import transform_gameweeks, validate_gameweeks


def make_gameweek(**changes):
    gameweek = {
        "id": 1, "name": "Gameweek 1",
        "deadline_time": "2026-08-14T17:30:00Z", "release_time": None,
        "average_entry_score": 50, "finished": True, "data_checked": True,
        "highest_scoring_entry": 123, "highest_score": 120,
        "is_previous": False, "is_current": False, "is_next": False,
        "released": True, "ranked_count": 1000, "most_selected": 1,
        "most_transferred_in": 2, "top_element": 3, "transfers_made": 10,
        "most_captained": 4, "most_vice_captained": 5
    }
    gameweek.update(changes)
    return gameweek


def test_valid_gameweeks_have_no_errors():
    df = transform_gameweeks({"events": [make_gameweek(id=1), make_gameweek(id=2)]})
    assert validate_gameweeks(df) == []


def test_deadline_is_converted_to_utc():
    df = transform_gameweeks({"events": [make_gameweek(deadline_time="2026-08-14T17:30:00Z")]})
    assert df.loc[0, "deadline_time"] == pd.Timestamp("2026-08-14 17:30", tz="UTC")


def test_future_gameweek_can_have_missing_statistics():
    future = make_gameweek(id=2, finished=False, highest_score=None, transfers_made=None)
    df = transform_gameweeks({"events": [make_gameweek(id=1), future]})
    assert pd.isna(df.loc[1, "highest_score"])
    assert validate_gameweeks(df) == []


def test_invalid_deadline_is_refused():
    df = transform_gameweeks({"events": [
        make_gameweek(id=1), make_gameweek(id=2, deadline_time="not a date")
    ]})
    assert "deadline_time contains NULL" in validate_gameweeks(df)


def test_gameweek_39_is_refused():
    df = transform_gameweeks({"events": [make_gameweek(id=39)]})
    assert "gameweek_id must be between 1 and 38" in validate_gameweeks(df)


def test_two_next_gameweeks_are_refused():
    df = transform_gameweeks({"events": [
        make_gameweek(id=1, is_next=True), make_gameweek(id=2, is_next=True)
    ]})
    assert "More than one Gameweek is marked as next" in validate_gameweeks(df)

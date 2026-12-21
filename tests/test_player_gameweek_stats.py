import pytest

from transform_player_gameweek_stats import (
    transform_player_gameweek_stats,
    validate_player_gameweek_stats
)


def make_player(player_id=1, **changes):
    stats = {
        "minutes": 90, "goals_scored": 1, "assists": 0, "clean_sheets": 0,
        "goals_conceded": 1, "own_goals": 0, "penalties_saved": 0,
        "penalties_missed": 0, "yellow_cards": 0, "red_cards": 0,
        "saves": 0, "bonus": 3, "bps": 30, "influence": "40.2",
        "creativity": "10.0", "threat": "35.0", "ict_index": "8.5",
        "clearances_blocks_interceptions": 1, "recoveries": 2, "tackles": 1,
        "defensive_contribution": 4, "starts": 1, "expected_goals": "0.45",
        "expected_assists": "0.10", "expected_goal_involvements": "0.55",
        "expected_goals_conceded": "1.20", "total_points": 9,
        "in_dreamteam": False, "played": True
    }
    stats.update(changes)
    return {"id": player_id, "stats": stats}


def transform(*players):
    return transform_player_gameweek_stats({"elements": list(players)}, 7)


def test_valid_stats_have_no_errors():
    df = transform(make_player(1), make_player(2))
    assert validate_player_gameweek_stats(df) == []


def test_one_row_per_player_with_gameweek_id():
    df = transform(make_player(1), make_player(2))
    assert df["player_id"].tolist() == [1, 2]
    assert df["gameweek_id"].tolist() == [7, 7]


def test_text_numbers_are_converted():
    df = transform(make_player(expected_goals="0.45"))
    assert df.loc[0, "expected_goals"] == 0.45


# Le même test est lancé une fois pour chaque colonne de la liste.
@pytest.mark.parametrize("column", ["bps", "total_points"])
def test_negative_value_is_accepted(column):
    df = transform(make_player(**{column: -2}))
    assert validate_player_gameweek_stats(df) == []


def test_negative_minutes_are_refused():
    df = transform(make_player(minutes=-1))
    assert "minutes must be greater than or equal to 0" in validate_player_gameweek_stats(df)


def test_same_player_twice_in_gameweek_is_refused():
    df = transform(make_player(1), make_player(1))
    assert "player_id and gameweek_id are not unique" in validate_player_gameweek_stats(df)

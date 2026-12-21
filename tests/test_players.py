import pandas as pd

from transform_players import transform_players, validate_players


def make_player(**changes):
    """Crée un joueur valide. On ne modifie que le champ utile au test."""
    player = {
        "id": 1, "first_name": "Bukayo", "second_name": "Saka",
        "web_name": "Saka", "known_name": "", "code": 100,
        "opta_code": "p100", "birth_date": "2001-09-05",
        "team_join_date": "2018-07-01", "element_type": 3,
        "region": 241, "team": 1
    }
    player.update(changes)
    return player


def test_valid_players_have_no_errors():
    df = transform_players({"elements": [make_player(id=1), make_player(id=2)]})
    assert validate_players(df) == []


def test_api_fields_are_renamed():
    df = transform_players({"elements": [make_player(id=7, team=12, element_type=4)]})
    assert df.loc[0, "player_id"] == 7
    assert df.loc[0, "team_id"] == 12
    assert df.loc[0, "player_position"] == 4


def test_missing_birth_date_is_kept_as_missing():
    df = transform_players({"elements": [make_player(id=1), make_player(id=2, birth_date=None)]})
    assert pd.isna(df.loc[1, "birth_date"])
    assert validate_players(df) == []


def test_duplicated_player_id_is_refused():
    df = transform_players({"elements": [make_player(id=1), make_player(id=1)]})
    assert "player_id is not unique" in validate_players(df)


def test_unknown_position_is_refused():
    df = transform_players({"elements": [make_player(element_type=9)]})
    assert "invalid player_position" in validate_players(df)

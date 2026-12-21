from transform_teams import transform_teams, validate_teams


def make_team(**changes):
    team = {
        "id": 1, "code": 3, "name": "Arsenal", "short_name": "ARS",
        "team_division": None, "link_url": "", "pulse_id": 1
    }
    team.update(changes)
    return team


def other_team(**changes):
    team = make_team(id=2, code=7, name="Aston Villa", short_name="AVL", pulse_id=2)
    team.update(changes)
    return team


def test_valid_teams_have_no_errors():
    df = transform_teams({"teams": [make_team(), other_team()]})
    assert validate_teams(df) == []


def test_team_division_can_be_entirely_null():
    df = transform_teams({"teams": [make_team(), other_team()]})
    assert df["team_division"].isna().all()
    assert df["team_division"].dtype == "string"


def test_duplicated_team_id_is_refused():
    df = transform_teams({"teams": [make_team(), other_team(id=1)]})
    assert "team_id is not unique" in validate_teams(df)


def test_missing_name_is_refused():
    df = transform_teams({"teams": [make_team(), other_team(name=None)]})
    assert "name contains NULL" in validate_teams(df)

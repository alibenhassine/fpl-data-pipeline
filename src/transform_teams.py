import pandas as pd
import json

def transform_teams(data):

    teams = []

    for team in data["teams"]:
        teams.append({
            "team_id": team["id"],
            "code": team["code"],
            "name": team["name"],
            "short_name": team["short_name"],
            "team_division": team["team_division"],
            "link_url": team["link_url"],
            "pulse_id": team["pulse_id"]
        })

    df_teams = pd.DataFrame(teams)

    string_columns = [
        "name",
        "short_name",
        "team_division",
        "link_url"
    ]

    for col in string_columns:
        df_teams[col] = df_teams[col].astype("string")
    return df_teams

def validate_teams(df_teams):
    errors_list = []
    not_null_columns = [
        "team_id",
        "code",
        "name",
        "short_name",
        "pulse_id"
    ]

    for column in not_null_columns:
        if df_teams[column].isna().any():
            errors_list.append(
                f"{column} contains NULL"
            )

    unique_columns = [
        "team_id",
        "code",
        "name",
        "short_name",
        "pulse_id"
    ]

    for column in unique_columns:
        if df_teams[column].duplicated().any():
            errors_list.append(f"{column} is not unique")

    expected_types = {
        "team_id": "integer",
        "code": "integer",
        "name": "string",
        "short_name": "string",
        "team_division": "string",
        "link_url": "string",
        "pulse_id": "integer"
    }

    for column, expected_type in expected_types.items():

        if expected_type == "integer":
            valid = pd.api.types.is_integer_dtype(df_teams[column])

        elif expected_type == "string":
            valid = pd.api.types.is_string_dtype(df_teams[column])

        else:
            errors_list.append(
                f"Unknown expected type: {expected_type} "
                f"for column {column}")
            continue

        if not valid:
            errors_list.append(f"'{column}' must be of type '{expected_type}'")
    return errors_list


import pandas as pd
import json
from datetime import datetime
def transform_team_snapshots(data, gameweek_id, snapshot_timestamp):

    team_snapshots = []

    for team in data["teams"]:
        team_snapshots.append({
            "team_id": team["id"],
            "gameweek_id": gameweek_id,
            "snapshot_timestamp": snapshot_timestamp,
            "form": team["form"],
            "played": team["played"],
            "points": team["points"],
            "position": team["position"],
            "win": team["win"],
            "draw": team["draw"],
            "loss": team["loss"],
            "strength": team["strength"],
            "unavailable": team["unavailable"],
            "strength_overall_home": team["strength_overall_home"],
            "strength_overall_away": team["strength_overall_away"],
            "strength_attack_home": team["strength_attack_home"],
            "strength_attack_away": team["strength_attack_away"],
            "strength_defence_home": team["strength_defence_home"],
            "strength_defence_away": team["strength_defence_away"]
        })

    df_team_snapshots = pd.DataFrame(team_snapshots)

    df_team_snapshots["form"] = pd.to_numeric(df_team_snapshots["form"], errors="coerce")
    df_team_snapshots["strength"] = pd.to_numeric(df_team_snapshots["strength"],errors="coerce").astype("Int64")
    return df_team_snapshots

def validate_team_snapshots(df):
    errors_list = []
    required_columns = [
        "team_id",
        "gameweek_id",
        "snapshot_timestamp"
    ]

    for column in required_columns:
        if df[column].isna().any():
            errors_list.append(f"{column} contains NULL")

    if df.duplicated(
        subset=[
            "team_id",
            "gameweek_id",
            "snapshot_timestamp"
        ]).any():
        errors_list.append("team_id, gameweek_id and snapshot_timestamp are not unique")

    expected_types = {
        "team_id": "integer",
        "gameweek_id": "integer",
        "snapshot_timestamp": "datetime",
        "form": "float",
        "played": "integer",
        "points": "integer",
        "position": "integer",
        "win": "integer",
        "draw": "integer",
        "loss": "integer",
        "strength": "integer",
        "unavailable": "boolean",
        "strength_overall_home": "integer",
        "strength_overall_away": "integer",
        "strength_attack_home": "integer",
        "strength_attack_away": "integer",
        "strength_defence_home": "integer",
        "strength_defence_away": "integer"
    }

    for column, expected_type in expected_types.items():

        if expected_type == "integer":
            valid = pd.api.types.is_integer_dtype(df[column])

        elif expected_type == "float":
            valid = pd.api.types.is_float_dtype(df[column])

        elif expected_type == "boolean":
            valid = pd.api.types.is_bool_dtype(df[column])

        elif expected_type == "datetime":
            valid = pd.api.types.is_datetime64_any_dtype(df[column])

        else:
            errors_list.append(
                f"Unknown expected type: {expected_type} "
                f"for column {column}"
            )
            continue

        if not valid:
            errors_list.append(f"'{column}' must be of type '{expected_type}'")

    return errors_list




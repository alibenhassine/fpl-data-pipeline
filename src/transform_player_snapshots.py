import pandas as pd
import json
from datetime import datetime


def transform_player_snapshots(data, gameweek_id, snapshot_timestamp):
    player_snapshots = []
    for player in data['elements']:
        player_snapshots.append({
            "player_id": player["id"],
            "gameweek_id" : gameweek_id,
            "snapshot_timestamp" : snapshot_timestamp,
            "chance_of_playing_next_round": player["chance_of_playing_next_round"],
            "chance_of_playing_this_round": player["chance_of_playing_this_round"],
            "status": player["status"],
            "form": player["form"],
            "expected_points_next_gameweek": player["ep_next"],
            "expected_points_current_gameweek": player["ep_this"],
            "now_cost": player["now_cost"],
            "selected_by_percent": player["selected_by_percent"],
            "transfers_in_event": player["transfers_in_event"],
            "transfers_out_event": player["transfers_out_event"],
            "total_points": player["total_points"],
            "points_per_game": player["points_per_game"],
            "value_form": player["value_form"],
            "value_season": player["value_season"]
        })
    df_player_snapshots = pd.DataFrame(player_snapshots)
    numeric_string_columns = ["form", "chance_of_playing_this_round", "chance_of_playing_next_round",
                      "expected_points_next_gameweek", "expected_points_current_gameweek",
                      "selected_by_percent", "points_per_game", "value_form", "value_season"]
    for col in numeric_string_columns:
        df_player_snapshots[col] = pd.to_numeric(df_player_snapshots[col], errors='coerce').astype("float64")

    return df_player_snapshots




def validate_player_snapshots(df_player_snapshots):
    errors_list = []
    if df_player_snapshots["player_id"].isna().any():
        errors_list.append("player_id contains NULL")

    if df_player_snapshots["gameweek_id"].isna().any():
        errors_list.append("gameweek_id contains NULL")

    if df_player_snapshots["snapshot_timestamp"].isna().any():
        errors_list.append("snapshot_timestamp contains NULL")

    if df_player_snapshots.duplicated(
        subset=["player_id", "gameweek_id", "snapshot_timestamp"]).any():
        errors_list.append("player_id, gameweek_id and snapshot_timestamp are not unique")

    expected_types = {
        "player_id": "integer",
        "gameweek_id": "integer",
        "snapshot_timestamp": "datetime",
        "chance_of_playing_next_round": "float",
        "chance_of_playing_this_round": "float",
        "status": "string",
        "form": "float",
        "expected_points_next_gameweek": "float",
        "expected_points_current_gameweek": "float",
        "now_cost": "integer",
        "selected_by_percent": "float",
        "transfers_in_event": "integer",
        "transfers_out_event": "integer",
        "total_points": "integer",
        "points_per_game": "float",
        "value_form": "float",
        "value_season": "float"
    }

    for column, expected_type in expected_types.items():
        if expected_type == "integer":
            valid = pd.api.types.is_integer_dtype(df_player_snapshots[column])
        elif expected_type == "float":
            valid = pd.api.types.is_float_dtype(df_player_snapshots[column])
        elif expected_type == "string":
            valid = pd.api.types.is_string_dtype(df_player_snapshots[column])
        elif expected_type == "datetime":
            valid = pd.api.types.is_datetime64_any_dtype(df_player_snapshots[column])
        else:
            errors_list.append(f"Unknown expected type: {expected_type} "
                f"for column {column}")
            continue
        if not valid:
            errors_list.append(f"'{column}' must be of type '{expected_type}'")

    percentage_columns = [
        "chance_of_playing_next_round",
        "chance_of_playing_this_round",
        "selected_by_percent"
    ]

    for column in percentage_columns:
        if not df_player_snapshots[column].dropna().between(0, 100).all():
            errors_list.append(f"{column} must be between 0 and 100")

    non_negative_columns = [
        "now_cost",
        "transfers_in_event",
        "transfers_out_event"
    ]

    for column in non_negative_columns:
        if not (df_player_snapshots[column].dropna() >= 0).all():
            errors_list.append(f"{column} must be greater than or equal to 0")
    valid_statuses = {"a", "i", "u", "s", "d"}
    if not df_player_snapshots["status"].dropna().isin(valid_statuses).all():
        errors_list.append("status contains invalid values")
    return errors_list



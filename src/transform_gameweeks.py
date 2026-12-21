import pandas as pd
import json


def transform_gameweeks(data):

    gameweeks = []

    for gw in data["events"]:
        gameweeks.append({
            "gameweek_id": gw["id"],
            "name": gw["name"],
            "deadline_time": gw["deadline_time"],
            "release_time": gw["release_time"],
            "average_entry_score": gw["average_entry_score"],
            "finished": gw["finished"],
            "data_checked": gw["data_checked"],
            "highest_scoring_entry": gw["highest_scoring_entry"],
            "highest_score": gw["highest_score"],
            "is_previous": gw["is_previous"],
            "is_current": gw["is_current"],
            "is_next": gw["is_next"],
            "released": gw["released"],
            "ranked_count": gw["ranked_count"],
            "most_selected": gw["most_selected"],
            "most_transferred_in": gw["most_transferred_in"],
            "top_element": gw["top_element"],
            "transfers_made": gw["transfers_made"],
            "most_captained": gw["most_captained"],
            "most_vice_captained": gw["most_vice_captained"]
        })

    df_gameweeks = pd.DataFrame(gameweeks)
    df_gameweeks["deadline_time"] = pd.to_datetime(df_gameweeks["deadline_time"], errors="coerce", utc=True)
    df_gameweeks["release_time"] = pd.to_datetime(df_gameweeks["release_time"], errors="coerce", utc=True)
    nullable_integer_columns = [
        "highest_scoring_entry",
        "highest_score",
        "most_selected",
        "most_transferred_in",
        "top_element",
        "most_captained",
        "most_vice_captained",
        "transfers_made"
    ]

    for col in nullable_integer_columns:
        df_gameweeks[col] = df_gameweeks[col].astype("Int64")
    return df_gameweeks

def validate_gameweeks(df_gameweeks):

    errors_list = []
    if df_gameweeks["gameweek_id"].isna().any():
        errors_list.append("gameweek_id contains NULL")

    if df_gameweeks["name"].isna().any():
        errors_list.append("name contains NULL")

    if df_gameweeks["deadline_time"].isna().any():
        errors_list.append("deadline_time contains NULL")

    if df_gameweeks["gameweek_id"].duplicated().any():
        errors_list.append("gameweek_id is not unique")

    expected_types = {
        "gameweek_id": "integer",
        "name": "string",
        "deadline_time": "datetime",
        "release_time": "datetime",
        "average_entry_score": "integer",
        "finished": "boolean",
        "data_checked": "boolean",
        "highest_scoring_entry": "integer",
        "highest_score": "integer",
        "is_previous": "boolean",
        "is_current": "boolean",
        "is_next": "boolean",
        "released": "boolean",
        "ranked_count": "integer",
        "most_selected": "integer",
        "most_transferred_in": "integer",
        "top_element": "integer",
        "transfers_made": "integer",
        "most_captained": "integer",
        "most_vice_captained": "integer"
    }

    for column, expected_type in expected_types.items():

        if expected_type == "integer":
            valid = pd.api.types.is_integer_dtype(df_gameweeks[column])

        elif expected_type == "string":
            valid = pd.api.types.is_string_dtype(df_gameweeks[column])

        elif expected_type == "datetime":
            valid = pd.api.types.is_datetime64_any_dtype(df_gameweeks[column])

        elif expected_type == "boolean":
            valid = pd.api.types.is_bool_dtype(df_gameweeks[column])

        else:
            errors_list.append(
                f"Unknown expected type: {expected_type} "
                f"for column {column}"
                )
            continue

        if not valid:
            errors_list.append(f"'{column}' must be of type '{expected_type}'")

    # Gameweek IDs must be between 1 and 38
    if not df_gameweeks["gameweek_id"].between(1, 38).all():
        errors_list.append("gameweek_id must be between 1 and 38")

    if df_gameweeks["is_current"].sum() > 1:
        errors_list.append("More than one Gameweek is marked as current")
    if df_gameweeks["is_next"].sum() > 1:
        errors_list.append("More than one Gameweek is marked as next")
    return errors_list

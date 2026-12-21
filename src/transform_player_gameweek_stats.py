import pandas as pd
import json

def transform_player_gameweek_stats(data, gameweek_id):

    player_gameweek_stats = []

    for player in data["elements"]:

        stats = player["stats"]

        player_gameweek_stats.append({
            "player_id": player["id"],
            "gameweek_id": gameweek_id,

            "minutes": stats["minutes"],
            "goals_scored": stats["goals_scored"],
            "assists": stats["assists"],
            "clean_sheets": stats["clean_sheets"],
            "goals_conceded": stats["goals_conceded"],
            "own_goals": stats["own_goals"],
            "penalties_saved": stats["penalties_saved"],
            "penalties_missed": stats["penalties_missed"],
            "yellow_cards": stats["yellow_cards"],
            "red_cards": stats["red_cards"],
            "saves": stats["saves"],
            "bonus": stats["bonus"],
            "bps": stats["bps"],
            "influence": stats["influence"],
            "creativity": stats["creativity"],
            "threat": stats["threat"],
            "ict_index": stats["ict_index"],
            "clearances_blocks_interceptions": stats["clearances_blocks_interceptions"],
            "recoveries": stats["recoveries"],
            "tackles": stats["tackles"],
            "defensive_contribution": stats["defensive_contribution"],
            "starts": stats["starts"],

            "expected_goals": stats["expected_goals"],
            "expected_assists": stats["expected_assists"],
            "expected_goal_involvements": stats["expected_goal_involvements"],
            "expected_goals_conceded": stats["expected_goals_conceded"],

            "total_points": stats["total_points"],
            "in_dreamteam": stats["in_dreamteam"],
            "played": stats["played"]
        })
        df_player_gameweek_stats = pd.DataFrame(player_gameweek_stats)

        numeric_string_columns = [
        "influence",
        "creativity",
        "threat",
        "ict_index",
        "expected_goals",
        "expected_assists",
        "expected_goal_involvements",
        "expected_goals_conceded"
        ]
        for col in numeric_string_columns:
            df_player_gameweek_stats[col] = pd.to_numeric(df_player_gameweek_stats[col],errors="coerce")

    return df_player_gameweek_stats




def validate_player_gameweek_stats(df):

    errors_list = []
    if df["player_id"].isna().any():
        errors_list.append("player_id contains NULL")
    if df["gameweek_id"].isna().any():
        errors_list.append("gameweek_id contains NULL")
    if df.duplicated(
        subset=["player_id", "gameweek_id"]).any():
        errors_list.append("player_id and gameweek_id are not unique")

    expected_types = {
        "player_id": "integer",
        "gameweek_id": "integer",
        "minutes": "integer",
        "goals_scored": "integer",
        "assists": "integer",
        "clean_sheets": "integer",
        "goals_conceded": "integer",
        "own_goals": "integer",
        "penalties_saved": "integer",
        "penalties_missed": "integer",
        "yellow_cards": "integer",
        "red_cards": "integer",
        "saves": "integer",
        "bonus": "integer",
        "bps": "integer",
        "influence": "float",
        "creativity": "float",
        "threat": "float",
        "ict_index": "float",
        "clearances_blocks_interceptions": "integer",
        "recoveries": "integer",
        "tackles": "integer",
        "defensive_contribution": "integer",
        "starts": "integer",
        "expected_goals": "float",
        "expected_assists": "float",
        "expected_goal_involvements": "float",
        "expected_goals_conceded": "float",
        "total_points": "integer",
        "in_dreamteam": "boolean",
        "played": "boolean"
    }

    for column, expected_type in expected_types.items():

        if expected_type == "integer":
            valid = pd.api.types.is_integer_dtype(df[column])
        elif expected_type == "float":
            valid = pd.api.types.is_float_dtype(df[column])
        elif expected_type == "boolean":
            valid = pd.api.types.is_bool_dtype(df[column])
        else:
            valid = False
            errors_list.append(f"Unknown expected type: {expected_type}")
            continue

        if not valid:
            errors_list.append(f"'{column}' must be of type '{expected_type}'")

    non_negative_columns = [
        "minutes",
        "goals_scored",
        "assists",
        "clean_sheets",
        "goals_conceded",
        "own_goals",
        "penalties_saved",
        "penalties_missed",
        "yellow_cards",
        "red_cards",
        "saves",
        "bonus",
        "influence",
        "creativity",
        "threat",
        "ict_index",
        "clearances_blocks_interceptions",
        "recoveries",
        "tackles",
        "defensive_contribution",
        "starts",
        "expected_goals",
        "expected_assists",
        "expected_goal_involvements",
        "expected_goals_conceded"
    ]
    for column in non_negative_columns:
        if not (df[column].dropna() >= 0).all():
            errors_list.append(f"{column} must be greater than or equal to 0")
    return errors_list

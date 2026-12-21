import pandas as pd
import json

def transform_players(data):
    players = []
    for player in data['elements']:
        players.append({
            "player_id": player["id"],
            "first_name": player["first_name"],
            "second_name": player["second_name"],
            "web_name": player["web_name"],
            "known_name": player["known_name"],
            "code": player["code"],
            "opta_code": player["opta_code"],
            "birth_date": player["birth_date"],
            "team_join_date": player["team_join_date"],
            "player_position": player["element_type"],
            "region": player["region"],
            "team_id": player["team"]
        })
    df_players = pd.DataFrame(players)
    df_players['birth_date'] = pd.to_datetime(df_players['birth_date'], errors='coerce')
    df_players['team_join_date'] = pd.to_datetime(df_players["team_join_date"], errors='coerce')
    df_players['region'] = df_players['region'].astype('Int64')
    return df_players





def validate_players(df_players):
    errors_list = []
    if df_players['player_id'].isna().any():
        errors_list.append("player_id contains NULL")
    if df_players['player_id'].duplicated().any():
        errors_list.append("player_id is not unique")
    if df_players['team_id'].isna().any():
        errors_list.append("team_id contains NULL")
    if df_players['player_position'].isna().any():
        errors_list.append("player_position contains NULL")
    if not df_players['player_position'].isin([1,2,3,4]).all():
        errors_list.append("invalid player_position")
    if df_players[['first_name', 'second_name', 'web_name']].isna().all(axis=1).any():
        errors_list.append("player has no name")
    expected_types = {
        "player_id": "integer",
        "first_name": "string",
        "second_name": "string",
        "web_name": "string",
        "known_name": "string",
        "code": "integer",
        "opta_code": "string",
        "birth_date": "datetime",
        "team_join_date": "datetime",
        "player_position": "integer",
        "region": "integer",
        "team_id": "integer"
    }
    for column, expected_type in expected_types.items():
        if expected_type == 'integer':
            valid = pd.api.types.is_integer_dtype(df_players[column])
        elif expected_type == 'string':
            valid = pd.api.types.is_string_dtype(df_players[column])
        elif expected_type == 'datetime':
            valid = pd.api.types.is_datetime64_any_dtype(df_players[column])
        else:
            valid = False
            errors_list.append(f"Uknown expected type : {expected_type} for column {column}")
            continue
        if not valid:
            errors_list.append(f"'{column}' must be of type '{expected_type}'")
    return errors_list

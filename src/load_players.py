import json
from sqlalchemy import Table, MetaData
from sqlalchemy.dialects.postgresql import insert
import pandas as pd
from transform_players import transform_players, validate_players
from database import engine
from project_paths import BOOTSTRAP_DIR

def upsert_players(df_players):
    metadata = MetaData()
    players_table  = Table("players", metadata, autoload_with=engine)
    records = df_players.to_dict(orient="records")
    for record in records:
        if pd.isna(record['birth_date']):
            record['birth_date'] = None
        if pd.isna(record['team_join_date']):
            record['team_join_date'] = None
    stmt = insert(players_table).values(records)
    stmt = stmt.on_conflict_do_update(
        index_elements=['player_id'],
        set_={
            "first_name": stmt.excluded.first_name,
            "second_name": stmt.excluded.second_name,
            "web_name": stmt.excluded.web_name,
            "known_name": stmt.excluded.known_name,
            "code": stmt.excluded.code,
            "opta_code": stmt.excluded.opta_code,
            "birth_date": stmt.excluded.birth_date,
            "team_join_date": stmt.excluded.team_join_date,
            "player_position": stmt.excluded.player_position,
            "region": stmt.excluded.region,
            "team_id": stmt.excluded.team_id
        }
    )
    with engine.begin() as connection:
        connection.execute(stmt)

        

def main():
    RAW_DIR = BOOTSTRAP_DIR
    bootstrap_files = sorted(RAW_DIR.glob('*.json'))
    if not bootstrap_files:
        raise FileNotFoundError(f'No file is found in {RAW_DIR}')
    latest_bootstrap = bootstrap_files[-1]
    print(f"Bootstrap utilisé : {latest_bootstrap.name}")
    with open(latest_bootstrap, 'r', encoding='utf-8') as file:
        data = json.load(file)
    df_players = transform_players(data)
    errors_list = validate_players(df_players)
    if errors_list:
        for error in errors_list:
            print(f"- {error}")
        raise ValueError(f"Validation failed for {latest_bootstrap.name}")
    print('players validation accepted')
    upsert_players(df_players)
if __name__ == "__main__":
    main()
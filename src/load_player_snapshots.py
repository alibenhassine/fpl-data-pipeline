from transform_player_snapshots import transform_player_snapshots, validate_player_snapshots
from bootstrap_utils import get_next_gameweek_id, get_snapshot_timestamp
import json
import pandas as pd
from database import engine
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert
from project_paths import BOOTSTRAP_DIR



def load_bootstrap_files():
    all_snapshots = []
    bootstrap_files = sorted(BOOTSTRAP_DIR.glob("*.json"))
    if not bootstrap_files:
        raise FileNotFoundError(f"file not found in {BOOTSTRAP_DIR}")
    for file_path in bootstrap_files:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        gw_id = get_next_gameweek_id(data)
        timestamp = get_snapshot_timestamp(file_path)
        df_player_snapshots = transform_player_snapshots(data, gw_id, timestamp)
        errors_list = validate_player_snapshots(df_player_snapshots)
        if errors_list:
            for error in errors_list:
                print(f"- {error}")
            raise ValueError(f"Player snapshots validation failed for {file_path.name}")
        all_snapshots.append(df_player_snapshots)
    if not all_snapshots:
         raise ValueError("No valid player snapshots found.")
    df_all_snapshots = pd.concat(all_snapshots, ignore_index=True)
    return df_all_snapshots

def insert_player_snapshots(df):
     metadata = MetaData()
     player_snapshots_table = Table("player_snapshots", metadata, autoload_with=engine)
     records = df.to_dict(orient='records')
     stmt = insert(player_snapshots_table).values(records)
     stmt = stmt.on_conflict_do_nothing(index_elements=['player_id', 'gameweek_id', 'snapshot_timestamp'])
     with engine.begin() as connection:
          connection.execute(stmt)

if __name__ == '__main__':
    df_player_snapshots = load_bootstrap_files()
    insert_player_snapshots(df_player_snapshots)
    
    print("Player snapshots loading completed.")
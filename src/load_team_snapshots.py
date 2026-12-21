from transform_team_snapshots import transform_team_snapshots, validate_team_snapshots
from bootstrap_utils import get_next_gameweek_id, get_snapshot_timestamp
import json
import pandas as pd
from database import engine
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert
from project_paths import BOOTSTRAP_DIR

def get_all_snapshots():
    all_snapshots = []
    bootstrap_files = sorted(BOOTSTRAP_DIR.glob('*.json'))
    if not bootstrap_files:
        raise FileNotFoundError(f"No bootstrap files found in {BOOTSTRAP_DIR}")
    for file_path in bootstrap_files:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        gw_id = get_next_gameweek_id(data)
        timestamp = get_snapshot_timestamp(file_path)
        df_team_snapshots = transform_team_snapshots(data, gw_id, timestamp)
        errors = validate_team_snapshots(df_team_snapshots)
        if errors:
            for error in errors:
                print(f"- {error}")
            raise ValueError(f"Team snapshots validation failed for {file_path.name}")
        all_snapshots.append(df_team_snapshots)
    if not all_snapshots:
             raise ValueError("No valid team snapshots found.")
    df_all_snapshots = pd.concat(all_snapshots, ignore_index=True)
    return df_all_snapshots

def insert_team_snapshots(df_team_snapshots):
    metadata = MetaData()
    team_snapshots_table = Table('team_snapshots', metadata, autoload_with=engine)
    records = df_team_snapshots.to_dict(orient='records')
    stmt = insert(team_snapshots_table).values(records)
    stmt = stmt.on_conflict_do_nothing(index_elements=['team_id', 'gameweek_id', 'snapshot_timestamp'])
    
    with engine.begin() as connection:
        connection.execute(stmt)
    
def main():
    df_team_snapshots = get_all_snapshots()
    print(f"Snapshots prêts à charger : {len(df_team_snapshots)} lignes")
    insert_team_snapshots(df_team_snapshots)
    print("Team snapshots loading completed.")
        
if __name__ == '__main__':
     main()
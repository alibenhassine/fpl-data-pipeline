import json
from sqlalchemy import  Table, MetaData
from sqlalchemy.dialects.postgresql import insert
from transform_teams import transform_teams, validate_teams
from database import engine
from project_paths import BOOTSTRAP_DIR

def upsert_teams(df_teams):
    metadata = MetaData()
    teams_table = Table('teams', metadata, autoload_with=engine)
    records = df_teams.to_dict(orient='records')
    stmt = insert(teams_table).values(records)
    stmt = stmt.on_conflict_do_update(
        index_elements=['team_id'],
        set_={
            "code" : stmt.excluded.code,
            "name": stmt.excluded.name,
            "short_name": stmt.excluded.short_name,
            "team_division": stmt.excluded.team_division,
            "link_url": stmt.excluded.link_url,
            "pulse_id": stmt.excluded.pulse_id
        }
    )
    with engine.begin() as connection:
            connection.execute(stmt)

def main():
    raw_dir = BOOTSTRAP_DIR
    bootstrap_files = sorted(raw_dir.glob("*.json"))
    if not bootstrap_files:
        raise FileNotFoundError(f'no bootstrap file found in {raw_dir}')
    last_file = bootstrap_files[-1]
    print(f"Bootstrap utilisé : {last_file.name}")
    with open(last_file, 'r', encoding='utf-8') as file:
        data = json.load(file)
    df_teams = transform_teams(data)
    errors = validate_teams(df_teams)
    if errors:
        for error in errors:
            print(f"- {error}")
        raise ValueError(f"Teams validation failed for {last_file.name}")
    print('teams validation accepted.')
    upsert_teams(df_teams)
if __name__ == '__main__':
     main()
import json
import pandas as pd
from transform_gameweeks import (
    transform_gameweeks,
    validate_gameweeks
)
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert
from database import engine
from project_paths import BOOTSTRAP_DIR

def upsert_gameweeks(df_gameweeks):

    metadata = MetaData()

    gameweeks_table = Table(
        "gameweeks",
        metadata,
        autoload_with=engine
    )

    records = df_gameweeks.to_dict(orient="records")

    for record in records:
        for column, value in record.items():
            if pd.isna(value):
                record[column] = None
    stmt = insert(gameweeks_table).values(records)

    stmt = stmt.on_conflict_do_update(
        index_elements=["gameweek_id"],
        set_={
            "name": stmt.excluded.name,
            "deadline_time": stmt.excluded.deadline_time,
            "release_time": stmt.excluded.release_time,
            "average_entry_score": stmt.excluded.average_entry_score,
            "finished": stmt.excluded.finished,
            "data_checked": stmt.excluded.data_checked,
            "highest_scoring_entry": stmt.excluded.highest_scoring_entry,
            "highest_score": stmt.excluded.highest_score,
            "is_previous": stmt.excluded.is_previous,
            "is_current": stmt.excluded.is_current,
            "is_next": stmt.excluded.is_next,
            "released": stmt.excluded.released,
            "ranked_count": stmt.excluded.ranked_count,
            "most_selected": stmt.excluded.most_selected,
            "most_transferred_in": stmt.excluded.most_transferred_in,
            "top_element": stmt.excluded.top_element,
            "transfers_made": stmt.excluded.transfers_made,
            "most_captained": stmt.excluded.most_captained,
            "most_vice_captained": stmt.excluded.most_vice_captained
        }
    )

    with engine.begin() as connection:
        connection.execute(stmt)


def main():
    bootstrap_files = sorted(BOOTSTRAP_DIR.glob('*.json'))
    if not bootstrap_files:
        raise FileNotFoundError(f'No file is found in {BOOTSTRAP_DIR}')
    latest_bootstrap = bootstrap_files[-1]
    with open(latest_bootstrap, 'r', encoding='utf-8') as file:
        data = json.load(file)
    df_gameweeks = transform_gameweeks(data)
    errors = validate_gameweeks(df_gameweeks)
    if errors:
        for error in errors:
            print(f"- {error}")
        raise ValueError("Gameweeks validation failed.")

    print("Gameweeks validation accepted.")
    upsert_gameweeks(df_gameweeks)

if __name__ == "__main__":
    main()
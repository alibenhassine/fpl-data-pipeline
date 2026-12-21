from sqlalchemy import create_engine, text, Table, MetaData
from sqlalchemy.dialects.postgresql import insert
import os
from dotenv import load_dotenv

load_dotenv()
DB_PASSWORD=os.getenv("DB_PASSWORD")
if DB_PASSWORD is None:
    raise ValueError("DB_PASSWORD is missing: check your .env file")
DB_USER = "postgres"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "fpl_data_base"

DATABASE_URL = (
    f"postgresql+psycopg2://"
    f"{DB_USER}:{DB_PASSWORD}@"
    f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL)



def upsert_players(df_players, engine):
    metadata = MetaData()
    players_table = Table("players", metadata, autoload_with=engine)
    records = df_players.to_dict(orient="records")
    stmt = insert(players_table).values(records)
    stmt = stmt.on_conflict_do_update(
        index_element=['player_id'],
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
    
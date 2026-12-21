import json
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert
from database import engine
from transform_player_gameweek_stats import (
    transform_player_gameweek_stats,
    validate_player_gameweek_stats
)
from project_paths import GAMEWEEK_DIR


def get_gameweek_id_from_file(file_path):
    return int(file_path.stem.replace("GW", ""))


def insert_player_gameweek_stats(df_stats):
    metadata = MetaData()
    stats_table = Table("player_gameweek_stats",metadata,autoload_with=engine)
    records = df_stats.to_dict(orient="records")
    stmt = insert(stats_table).values(records)
    stmt = stmt.on_conflict_do_nothing(index_elements=["player_id","gameweek_id"])
    with engine.begin() as connection:
        connection.execute(stmt)

def main():
    gameweek_files = sorted(GAMEWEEK_DIR.glob("GW*.json"))
    if not gameweek_files:
        raise FileNotFoundError(f"Aucun fichier GW trouvé dans {GAMEWEEK_DIR}")
    for file_path in gameweek_files:
        print(f"\nTraitement de {file_path.name}")
        gameweek_id = get_gameweek_id_from_file(file_path)
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        df_stats = transform_player_gameweek_stats(data,gameweek_id)
        errors = validate_player_gameweek_stats(df_stats)
        if errors:
            for error in errors:
                print(f"- {error}")
            raise ValueError(f"Validation failed for {file_path.name}")
        print("Validation accepted.")
        print(f"GW {gameweek_id} : {df_stats.shape[0]} joueurs")
        insert_player_gameweek_stats(df_stats)
        print(f"GW {gameweek_id} traité.")


if __name__ == "__main__":
    main()
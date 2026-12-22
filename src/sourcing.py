import requests
import json
from datetime import datetime, timezone
from project_paths import GAMEWEEK_DIR, BOOTSTRAP_DIR

#----------utils_fonctions----------

def get_finished_gameweeks(data):
    finished_gw = []
    for gw in data["events"]:
        if gw['finished']:
            finished_gw.append(gw['id'])
    return finished_gw

def get_ingested_gameweeks():
    raw_path = GAMEWEEK_DIR
    if not raw_path.exists():
        return []
    ingested_gw = []
    for file in raw_path.glob("GW*.json"):
        gw = int(file.stem.replace("GW", ""))
        ingested_gw.append(gw)
    return sorted(ingested_gw)

def get_missing_gameweeks(data):
    finished_gw = get_finished_gameweeks(data)
    ingested_gw = get_ingested_gameweeks()
    return [gw for gw in finished_gw if gw not in ingested_gw]

def extract_gameweek(gw):
    url = f"https://fantasy.premierleague.com/api/event/{gw}/live/"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.Timeout as e:
        raise RuntimeError('Timeout during the extraction of the gameweek') from e
    except requests.RequestException as e:
        raise RuntimeError(f'Gameweek {gw} failed to charge') from e
    data = response.json()
    raw_dir = GAMEWEEK_DIR
    raw_dir.mkdir(parents=True, exist_ok=True)
    file_path = raw_dir / f'GW{gw:02d}.json'
    if not data.get('elements'):
        raise ValueError(f"No data available for Gameweek {gw}")
    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    print(f"Gameweek {gw} data successfully saved!")
    return str(file_path)
    

#----------Workflow----------

def fetch_bootstrap_data():
    url = "https://fantasy.premierleague.com/api/bootstrap-static/"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.Timeout as e:
        raise RuntimeError('Timeout during the extraction of the bootstrap') from e
    except requests.RequestException as e:
        raise RuntimeError('FPL data failed to charge') from e

    data = response.json()
    return data

def extract_missing_gameweeks():
    data = fetch_bootstrap_data()
    missing_gw = get_missing_gameweeks(data)
    print(f"Missing Gameweeks: {missing_gw}")
    for gw in missing_gw:
        extract_gameweek(gw)

def extract_bootstrap_static():
    snapshot_timestamp = datetime.now(timezone.utc)
    data=fetch_bootstrap_data()
    raw_dir = BOOTSTRAP_DIR
    raw_dir.mkdir(parents=True, exist_ok=True)
    filename = snapshot_timestamp.strftime("%Y-%m-%dT%H-%M-%SZ.json")
    file_path = raw_dir / filename
    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    print(f"Bootstrap data successfully saved: {file_path}")
    return str(file_path)

def run_pipeline():
    extract_bootstrap_static()
    extract_missing_gameweeks()
if __name__ == "__main__":
    run_pipeline()
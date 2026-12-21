import json
from datetime import datetime, timezone
from pathlib import Path

def get_next_gameweek_id(data):
    next_gw = [
        event['id'] for event in data['events'] if event['is_next']
    ]
    if len(next_gw)>1:
        raise ValueError(
            f"Plusieurs Gameweeks marqués comme is_next : {next_gw}"
        )
    if len(next_gw) == 0:
        return None
    return next_gw[0]

def get_snapshot_timestamp(file_path):
    filename = file_path.stem
    try:
        return datetime.strptime(filename, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        pass

    try:
        return datetime.strptime(filename, "%Y-%m-%dT%H-%M-%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        raise ValueError(f"Format de fichier bootstrap inconnu : {file_path.name}")
from datetime import datetime, timezone
from pathlib import Path

import pytest

from bootstrap_utils import get_next_gameweek_id, get_snapshot_timestamp


# ---------- get_next_gameweek_id ----------

def test_returns_id_of_next_gameweek():
    data = {"events": [
        {"id": 3, "is_next": False},
        {"id": 4, "is_next": True}
    ]}
    result = get_next_gameweek_id(data)
    assert result == 4


def test_returns_none_when_no_next_gameweek():
    data = {"events": [
        {"id": 1, "is_next": False},
        {"id": 2, "is_next": False}
    ]}
    result = get_next_gameweek_id(data)
    assert result is None


def test_raises_error_when_more_than_one_next_gameweek():
    data = {"events": [
        {"id": 1, "is_next": True},
        {"id": 2, "is_next": True}
    ]}
    with pytest.raises(ValueError):
        get_next_gameweek_id(data)


# ---------- get_snapshot_timestamp ----------

def test_old_filename_is_read_as_midnight_utc():
    result = get_snapshot_timestamp(Path("2026-08-10.json"))
    assert result == datetime(2026, 8, 10, 0, 0, 0, tzinfo=timezone.utc)


def test_new_filename_keeps_exact_time_in_utc():
    result = get_snapshot_timestamp(Path("2026-09-14T22-02-56Z.json"))
    assert result == datetime(2026, 9, 14, 22, 2, 56, tzinfo=timezone.utc)


def test_unknown_filename_raises_error():
    with pytest.raises(ValueError):
        get_snapshot_timestamp(Path("bootstrap.json"))

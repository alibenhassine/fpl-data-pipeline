import json

import pytest
import requests

import sourcing


class FakeResponse:
    """Remplace la réponse de l'API : aucun appel réseau dans les tests."""

    def __init__(self, data, error=None):
        self.data = data
        self.error = error

    def raise_for_status(self):
        if self.error:
            raise self.error

    def json(self):
        return self.data


@pytest.fixture
def gameweek_dir(tmp_path, monkeypatch):
    """Redirige les fichiers GW vers un dossier temporaire."""
    folder = tmp_path / "gameweek-live"
    monkeypatch.setattr(sourcing, "GAMEWEEK_DIR", folder)
    return folder


# ---------- Gameweeks terminés, présents et manquants ----------

def test_returns_only_finished_gameweeks():
    data = {"events": [
        {"id": 1, "finished": True},
        {"id": 2, "finished": False}
    ]}
    assert sourcing.get_finished_gameweeks(data) == [1]


def test_no_ingested_gameweeks_when_folder_does_not_exist(gameweek_dir):
    assert sourcing.get_ingested_gameweeks() == []


def test_ingested_gameweeks_are_read_from_filenames(gameweek_dir):
    gameweek_dir.mkdir()
    (gameweek_dir / "GW10.json").touch()
    (gameweek_dir / "GW02.json").touch()
    assert sourcing.get_ingested_gameweeks() == [2, 10]


def test_missing_gameweeks_are_finished_but_not_ingested(gameweek_dir):
    gameweek_dir.mkdir()
    (gameweek_dir / "GW01.json").touch()
    data = {"events": [
        {"id": 1, "finished": True},
        {"id": 2, "finished": True},
        {"id": 3, "finished": False}
    ]}
    assert sourcing.get_missing_gameweeks(data) == [2]


# ---------- extract_gameweek, avec une API simulée ----------

def test_extract_gameweek_saves_json_file(gameweek_dir, monkeypatch):
    data = {"elements": [{"id": 1}]}
    monkeypatch.setattr(requests, "get", lambda url, timeout: FakeResponse(data))

    sourcing.extract_gameweek(3)

    saved = json.loads((gameweek_dir / "GW03.json").read_text(encoding="utf-8"))
    assert saved == data


def test_extract_gameweek_refuses_empty_data(gameweek_dir, monkeypatch):
    monkeypatch.setattr(requests, "get", lambda url, timeout: FakeResponse({"elements": []}))

    with pytest.raises(ValueError):
        sourcing.extract_gameweek(3)
    assert not (gameweek_dir / "GW03.json").exists()


def test_extract_gameweek_raises_error_on_timeout(gameweek_dir, monkeypatch):
    def fake_get(url, timeout):
        raise requests.Timeout()
    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(RuntimeError, match="Timeout"):
        sourcing.extract_gameweek(3)


def test_extract_gameweek_raises_error_on_http_error(gameweek_dir, monkeypatch):
    response = FakeResponse({}, error=requests.HTTPError("500"))
    monkeypatch.setattr(requests, "get", lambda url, timeout: response)

    with pytest.raises(RuntimeError, match="Gameweek 3"):
        sourcing.extract_gameweek(3)


# ---------- Bootstrap, avec une API simulée ----------

@pytest.fixture
def bootstrap_dir(tmp_path, monkeypatch):
    """Redirige les fichiers bootstrap vers un dossier temporaire."""
    folder = tmp_path / "bootstrap-static"
    monkeypatch.setattr(sourcing, "BOOTSTRAP_DIR", folder)
    return folder


def test_fetch_bootstrap_returns_data_without_saving_file(bootstrap_dir, monkeypatch):
    data = {"events": [{"id": 1}]}
    monkeypatch.setattr(requests, "get", lambda url, timeout: FakeResponse(data))

    assert sourcing.fetch_bootstrap_data() == data
    assert not bootstrap_dir.exists()


def test_fetch_bootstrap_raises_error_on_timeout(monkeypatch):
    def fake_get(url, timeout):
        raise requests.Timeout()
    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(RuntimeError, match="Timeout"):
        sourcing.fetch_bootstrap_data()


def test_extract_bootstrap_saves_one_file(bootstrap_dir, monkeypatch):
    data = {"events": [{"id": 1}]}
    monkeypatch.setattr(sourcing, "fetch_bootstrap_data", lambda: data)

    sourcing.extract_bootstrap_static()

    files = list(bootstrap_dir.glob("*.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text(encoding="utf-8")) == data


def test_extract_missing_gameweeks_downloads_only_missing_ones(gameweek_dir, monkeypatch):
    gameweek_dir.mkdir()
    (gameweek_dir / "GW01.json").touch()
    data = {"events": [
        {"id": 1, "finished": True},
        {"id": 2, "finished": True},
        {"id": 3, "finished": False}
    ]}
    downloaded = []
    monkeypatch.setattr(sourcing, "fetch_bootstrap_data", lambda: data)
    monkeypatch.setattr(sourcing, "extract_gameweek", lambda gw: downloaded.append(gw))

    sourcing.extract_missing_gameweeks()

    assert downloaded == [2]

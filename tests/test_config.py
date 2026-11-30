import logging

from spotipy.cache_handler import CacheFileHandler

from src import config


class TestBuildInteractiveAuth:
    def test_opens_a_browser_and_caches_to_disk_with_the_app_scope(self, monkeypatch):
        monkeypatch.setenv("SPOTIPY_CLIENT_ID", "id")
        monkeypatch.setenv("SPOTIPY_CLIENT_SECRET", "secret")
        monkeypatch.setenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:5000/callback")

        auth = config.build_interactive_auth()

        assert auth.scope == config.SCOPE
        assert auth.open_browser is True
        assert isinstance(auth.cache_handler, CacheFileHandler)
        assert auth.cache_handler.cache_path == ".spotify_cache"


RAILWAY_ENV = {
    "RAILWAY_API_TOKEN": "railway-token",
    "RAILWAY_PROJECT_ID": "proj",
    "RAILWAY_ENVIRONMENT_ID": "env",
    "RAILWAY_SERVICE_ID": "svc",
}


class TestBuildSpotifyClientRailwayWarning:
    def _set_spotify_env(self, monkeypatch):
        monkeypatch.setenv("SPOTIPY_CLIENT_ID", "id")
        monkeypatch.setenv("SPOTIPY_CLIENT_SECRET", "secret")
        monkeypatch.setenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:5000/callback")
        monkeypatch.setenv("SPOTIPY_REFRESH_TOKEN", "rt-secret")
        for name, value in RAILWAY_ENV.items():
            monkeypatch.setenv(name, value)

    def test_warns_once_when_railway_api_token_is_missing(self, monkeypatch, caplog):
        self._set_spotify_env(monkeypatch)
        monkeypatch.delenv("RAILWAY_API_TOKEN")

        with caplog.at_level(logging.WARNING):
            config.build_spotify_client()

        warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert "RAILWAY_API_TOKEN" in warnings[0].getMessage()
        assert "rt-secret" not in caplog.text

    def test_no_warning_when_all_railway_vars_are_set(self, monkeypatch, caplog):
        self._set_spotify_env(monkeypatch)

        with caplog.at_level(logging.WARNING):
            config.build_spotify_client()

        assert not [r for r in caplog.records if r.levelno >= logging.WARNING]

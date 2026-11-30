import logging

from src.services import railway_cache
from src.services.railway_cache import RailwayAwareCacheHandler


class TestRotatedRefreshToken:
    def test_failed_railway_update_does_not_log_the_token(self, monkeypatch, caplog):
        monkeypatch.setattr(railway_cache, "_update_railway_var", lambda name, value: False)
        handler = RailwayAwareCacheHandler(token_info={"refresh_token": "rt-old"})

        with caplog.at_level(logging.DEBUG):
            handler.save_token_to_cache({"access_token": "at", "refresh_token": "rt-rotated-secret"})

        assert "rt-rotated-secret" not in caplog.text
        assert "SPOTIPY_REFRESH_TOKEN" in caplog.text
        assert handler.get_cached_token()["refresh_token"] == "rt-rotated-secret"


class _UpsertOk:
    def raise_for_status(self):
        pass

    def json(self):
        return {"data": {"variableUpsert": True}}


class TestUpdateRailwayVar:
    def test_upsert_skips_the_redeploy(self, monkeypatch):
        for name in ("RAILWAY_API_TOKEN", "RAILWAY_PROJECT_ID", "RAILWAY_ENVIRONMENT_ID", "RAILWAY_SERVICE_ID"):
            monkeypatch.setenv(name, "x")
        posts = []
        monkeypatch.setattr(railway_cache.requests, "post", lambda url, **kw: posts.append(kw) or _UpsertOk())

        assert railway_cache._update_railway_var("SPOTIPY_REFRESH_TOKEN", "rt-new") is True
        assert posts[0]["json"]["variables"]["input"]["skipDeploys"] is True

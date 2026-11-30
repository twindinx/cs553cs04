import threading
from datetime import date
from types import SimpleNamespace

import pytest
from src.models.critique import Critique
from src.services import quota, router


@pytest.fixture(autouse=True)
def small_limits(tmp_path, monkeypatch):
    # use a throwaway database and small limits in every test
    monkeypatch.setattr(quota, "USAGE_DB_PATH", tmp_path / "usage.db")
    monkeypatch.setattr(quota, "REMOTE_LIMIT_PER_IP", 3)
    monkeypatch.setattr(quota, "REMOTE_LIMIT_TOTAL", 5)


def test_limit_per_ip():
    assert [quota.try_use_remote("1.1.1.1") for _ in range(4)] == [
        True,
        True,
        True,
        False,
    ]
    # another visitor still has their own calls
    assert quota.try_use_remote("2.2.2.2")


def test_new_day_resets(monkeypatch):
    for _ in range(3):
        quota.try_use_remote("1.1.1.1")
    assert not quota.try_use_remote("1.1.1.1")
    tomorrow = SimpleNamespace(today=lambda: date(2099, 1, 1))
    monkeypatch.setattr(quota, "date", tomorrow)
    assert quota.try_use_remote("1.1.1.1")


def test_many_request_at_once():
    # 25 threads hit the same IP together and only 3 can pass
    result = []
    threads = [
        threading.Thread(target=lambda: result.append(quota.try_use_remote("1.1.1.1")))
        for _ in range(50)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert result.count(True) == 3


# fake a model so no credits are spent and model loaded when testing
def fake_model(fail=False):
    def critique(*args):
        if fail:
            raise RuntimeError(f"remote broke")
        return Critique(
            score=50, evaluation="- tip", model_name="remote", route="Remote"
        )

    return critique


@pytest.fixture
def fakes(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "photo.jpg").write_bytes(b"x" * 100)
    monkeypatch.setattr(router, "get_token", lambda: "hf_team_token")
    monkeypatch.setattr(router, "remote_critique", fake_model())


def visit(ip, headers=None):
    request = router.gr.Request(client={"host": ip}, headers=headers or {})
    _, status = router.score_artwork("photo.jpg", "Composition", 0.0, 1.0, request)
    return status


def test_router_remote_until_limit(fakes):
    for _ in range(3):
        assert "Remote" in visit("1.1.1.1")
    with pytest.raises(router.gr.Error, match="limit"):
        visit("1.1.1.1")


def test_router_remote_fails_shows_error(fakes, monkeypatch):
    monkeypatch.setattr(router, "remote_critique", fake_model(fail=True))
    with pytest.raises(router.gr.Error, match="could not score"):
        visit("1.1.1.1")


def test_router_no_token_shows_error(fakes, monkeypatch):
    monkeypatch.setattr(router, "get_token", lambda: None)
    with pytest.raises(router.gr.Error, match="HF_TOKEN"):
        visit("1.1.1.1")


def test_router_no_photo(fakes):
    with pytest.raises(router.gr.Error):
        router.score_artwork(None, "Composition", 0.0, 1.0, router.gr.Request())


def test_router_quota_per_visitor_behind_proxy(fakes):
    def via_proxy(visitor):
        return visit("172.16.19.20", {"X-Forwarded-For": f"{visitor}, 172.16.19.20"})

    for _ in range(3):
        via_proxy("203.0.113.7")
    assert "Remote" in via_proxy("198.51.100.4")


def test_router_vertex_needs_no_hf_token(fakes, monkeypatch):
    monkeypatch.setenv("INFERENCE_PROVIDER", "vertex")
    monkeypatch.setattr(router, "get_token", lambda: None)
    monkeypatch.setattr(
        router,
        "vertex_critique",
        lambda image_path, aspect, temperature, top_p: Critique(
            score=70, evaluation="- tip", model_name="gemini", route="Vertex AI"
        ),
    )
    assert "Vertex AI" in visit("1.1.1.1")

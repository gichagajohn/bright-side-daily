"""Regression tests for bounded image-library rotation."""
import pytest

from bsd import pipeline


class FakeContentAgent:
    items = []

    def __init__(self):
        self.state = {"posted": {"motivational_quotes": list(range(len(self.items))) }}

    def _load_category(self, category):
        assert category == "motivational_quotes"
        return self.items

    def _pick_visual_theme(self, category, content):
        return "test theme"


def setup_agent(monkeypatch, items):
    FakeContentAgent.items = items
    monkeypatch.setattr("agents.content_agent.ContentAgent", FakeContentAgent)
    monkeypatch.setattr(pipeline.random, "choice", lambda choices: choices[0])


def test_rotation_reuses_old_item_after_local_inventory_is_exhausted(monkeypatch, tmp_path):
    setup_agent(monkeypatch, ["quote A", "quote B", "quote C"])
    history = [
        {"category": "motivational_quotes", "content": "quote A"},
        {"category": "motivational_quotes", "content": "an older different quote"},
    ]

    post = pipeline.image_post("night_inspiration", history, tmp_path)

    assert post["content"] in {"quote B", "quote C"}
    assert post["category"] == "motivational_quotes"


def test_duplicate_history_from_another_category_does_not_block_item(monkeypatch, tmp_path):
    setup_agent(monkeypatch, ["shared wording"])
    history = [{"category": "gratitude_quotes", "content": "shared wording"}]

    post = pipeline.image_post("night_inspiration", history, tmp_path)

    assert post["content"] == "shared wording"


def test_fails_clearly_when_every_item_is_in_recent_category_history(monkeypatch, tmp_path):
    setup_agent(monkeypatch, ["quote A", "quote B"])
    history = [
        {"category": "motivational_quotes", "content": "quote A"},
        {"category": "motivational_quotes", "content": "quote B"},
    ]

    with pytest.raises(RuntimeError, match="all 2 items appear in the last 2 category posts"):
        pipeline.image_post("night_inspiration", history, tmp_path)


def test_only_last_thirty_category_posts_are_duplicate_blocked(monkeypatch, tmp_path):
    setup_agent(monkeypatch, ["quote A", "quote B"])
    history = [
        {"category": "motivational_quotes", "content": "quote A"},
        *[{"category": "motivational_quotes", "content": f"old {i}"} for i in range(30)],
    ]

    post = pipeline.image_post("night_inspiration", history, tmp_path)

    assert post["content"] in {"quote A", "quote B"}

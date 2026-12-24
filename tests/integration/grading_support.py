"""A test-only answer key for server grading.

``app/data/task_keys.json`` ships empty and client-supplied ``correct`` flags are
ignored (NEW-04), so tests that assert accuracy must provide a key and raw
responses, exactly as a configured deployment would.
"""

from typing import Any

import pytest

from app.services import task_grading

TEST_KEYS: dict[str, dict[str, Any]] = {"stroop": {"answers": {"red-word": "red"}}}


def raw_response(correct: bool) -> dict[str, str]:
    return {"stimulus": "red-word", "response": "red" if correct else "blue"}


@pytest.fixture
def stroop_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(task_grading, "load_task_keys", lambda: TEST_KEYS)

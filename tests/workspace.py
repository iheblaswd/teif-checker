"""Fixture giving each web test its own empty workspace."""

import pytest


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("TEIF_DATA_DIR", str(tmp_path))
    return tmp_path

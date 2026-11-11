"""Shared test client for the web tests (skipped when FastAPI is absent)."""

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from teif_checker.web.app import app  # noqa: E402

client = TestClient(app)

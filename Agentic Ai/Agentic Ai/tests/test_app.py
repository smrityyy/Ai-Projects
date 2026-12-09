"""Tests for the Streamlit screen, run without a browser."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from agentic_ai import main

APP = str(Path(__file__).resolve().parents[1] / "src" / "agentic_ai" / "app.py")


def submit(description):
    app = AppTest.from_file(APP, default_timeout=30).run()
    app.text_area[0].input(description)
    app.button[0].click().run()
    return app


def test_empty_description_shows_error():
    app = submit("   ")
    assert "Enter an incident description" in app.error[0].value


def test_missing_key_shows_error(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = submit("Laptop will not boot")
    assert "OPENAI_API_KEY" in app.error[0].value


def test_resolution_is_displayed(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "analyze_incident", lambda incident: "Check the battery.")
    app = submit("Laptop will not boot")
    assert app.code[0].value == "Check the battery."

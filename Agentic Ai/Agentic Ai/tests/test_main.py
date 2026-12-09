"""Tests for analyze_incident. OpenAI and the database are faked, so no cost."""
import pytest
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

from agentic_ai import main


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace ChatOpenAI and record the prompt it receives."""
    seen = {}

    def reply(prompt_value):
        seen["prompt"] = prompt_value.to_string()
        return "Restart the VPN client."

    monkeypatch.setattr(main, "ChatOpenAI", lambda **kwargs: RunnableLambda(reply))
    return seen


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ValueError):
        main.analyze_incident("VPN is down")


def test_history_is_sent_to_the_model(monkeypatch, fake_llm):
    doc = Document(page_content="VPN drops", metadata={"resolution": "Updated client"})
    monkeypatch.setattr(main, "get_relevant_incidents", lambda incident, k: [doc])

    answer = main.analyze_incident("VPN is down", api_key="test-key")

    assert answer == "Restart the VPN client."
    assert "VPN is down" in fake_llm["prompt"]
    assert "Updated client" in fake_llm["prompt"]


def test_no_history_found(monkeypatch, fake_llm):
    monkeypatch.setattr(main, "get_relevant_incidents", lambda incident, k: [])

    main.analyze_incident("VPN is down", api_key="test-key")

    assert "No relevant historical incidents found." in fake_llm["prompt"]

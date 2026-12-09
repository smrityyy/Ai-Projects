from agentic_ai import retriever


def test_searches_the_incident_collection(monkeypatch):
    calls = {}

    class FakeChroma:
        def __init__(self, **kwargs):
            calls.update(kwargs)

        def similarity_search(self, query, k):
            calls["query"], calls["k"] = query, k
            return ["result"]

    monkeypatch.setattr(retriever, "HuggingFaceEmbeddings", lambda **kwargs: None)
    monkeypatch.setattr(retriever, "Chroma", FakeChroma)

    assert retriever.get_relevant_incidents("printer offline", k=2) == ["result"]
    assert calls["collection_name"] == "incident_tickets"
    assert calls["query"] == "printer offline"
    assert calls["k"] == 2

from agentic_ai import vector_store


def test_rows_become_documents(monkeypatch):
    row = {
        "short_description": "Email down",
        "description": "Cannot send mail",
        "resolution": "Restarted service",
        "category": "Software",
        "assignment_group": "Service Desk",
        "urgency": "High",
        "impact": "Medium",
    }
    saved = {}

    class FakeChroma:
        @staticmethod
        def from_documents(**kwargs):
            saved.update(kwargs)

    monkeypatch.setattr(vector_store, "load_incidents", lambda: [row])
    monkeypatch.setattr(vector_store, "HuggingFaceEmbeddings", lambda **kwargs: None)
    monkeypatch.setattr(vector_store, "Chroma", FakeChroma)

    vector_store.create_vector_store()

    document = saved["documents"][0]
    assert document.page_content == "Email down\nCannot send mail"
    assert document.metadata["resolution"] == "Restarted service"
    assert saved["ids"] == ["0"]

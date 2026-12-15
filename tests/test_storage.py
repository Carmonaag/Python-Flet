import pytest

from storage import NoteStore


def test_crud_note_lifecycle(tmp_path):
    store = NoteStore(tmp_path / "notes.db")
    created = store.create_note("Reunião", "Revisar arquitetura ETL", tag="Trabalho")
    assert created.id > 0
    assert created.title == "Reunião"
    assert created.tag == "Trabalho"

    fetched = store.get_note(created.id)
    assert fetched == created

    updated = store.update_note(created.id, "Reunião Arquitetura", "Airflow + BigQuery", tag="Dados")
    assert updated is not None
    assert updated.title == "Reunião Arquitetura"
    assert updated.tag == "Dados"

    assert store.delete_note(created.id) is True
    assert store.get_note(created.id) is None
    assert store.delete_note(created.id) is False


def test_search_and_tag_filter(tmp_path):
    store = NoteStore(tmp_path / "notes.db")
    store.create_note("FastAPI tips", "Usar Pydantic v2", tag="Backend")
    store.create_note("PySpark notes", "Partitioning e broadcast join", tag="Dados")

    by_query = store.search_notes(query="Pydantic")
    assert len(by_query) == 1
    assert by_query[0].title == "FastAPI tips"

    by_tag = store.search_notes(tag="Dados")
    assert len(by_tag) == 1
    assert by_tag[0].title == "PySpark notes"
    assert store.list_tags() == ["Backend", "Dados"]


def test_rejects_empty_title(tmp_path):
    store = NoteStore(tmp_path / "notes.db")
    with pytest.raises(ValueError):
        store.create_note("   ", "Conteúdo")

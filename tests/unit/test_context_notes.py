import pytest

from src.research.context_notes import ContextNote, ContextNoteStore


def test_context_notes_round_trip_and_search(tmp_path):
    store = ContextNoteStore(tmp_path / "notes.jsonl")
    store.add(ContextNote("n1", "Use ClinicalTrials.gov for current MS registry status", "decision"))
    store.add(ContextNote("n2", "Review the evidence date before synthesis", "question"))

    results = store.search("clinicaltrials current")

    assert [note.note_id for note in results] == ["n1"]


def test_context_notes_keep_only_latest_matches_in_file_order(tmp_path):
    store = ContextNoteStore(tmp_path / "notes.jsonl")
    for number in range(25):
        store.add(ContextNote(str(number), "Calibration", "Decision"))
    store.add(ContextNote("other", "Other topic"))

    assert [note.note_id for note in store.search("CALIBRATION decision", limit=2)] == ["24", "23"]


@pytest.mark.parametrize("record", ['{broken', '{"note_id": "n1", "text": 42}', '[]'])
def test_invalid_record_reports_line_number_without_echoing_content(tmp_path, record):
    path = tmp_path / "notes.jsonl"
    path.write_text("\n" + record + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match=r"^Invalid context note on line 2$"):
        ContextNoteStore(path).search("calibration")

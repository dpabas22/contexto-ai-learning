import lesson_index
import see_also
from pathlib import Path

ROOT = Path(__file__).parent


def test_hand_written_pointers_exist():
    ids = {u.id for u in lesson_index.build_units(ROOT)}
    for uid in see_also.SEE_ALSO:
        assert uid in ids, uid


def test_same_word_in_two_tabs_is_linked_both_ways():
    also = see_also.build_also_in(ROOT)
    assert any("Basics" in x for x in also["vocab:papeleria:rojo"])
    assert any("Papelería" in x for x in also["vocab:basics:rojo"])
    assert any("Basics" in x for x in also["vocab:market:naranja"])  # fruit vs colour


def test_tape_points_to_colours():
    assert "Basics › colours" in see_also.build_also_in(ROOT)["vocab:papeleria:cinta adhesiva"]


def test_no_lesson_links_to_itself():
    for uid, labels in see_also.build_also_in(ROOT).items():
        scenario = uid.split(":")[1]
        assert not any(lbl.startswith(see_also.TAB_NAMES[scenario] + " ›") and lbl.endswith(
            "›") for lbl in labels)

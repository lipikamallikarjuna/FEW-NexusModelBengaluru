"""The Kannada translation keeps every number, slot, link and symbol of the English (tools/check_translation.py)."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import check_translation as ct


def test_kannada_has_no_errors():
    errors, _ = ct.check()
    assert not errors, errors


def test_checker_catches_a_changed_number():
    errors, _ = ct.check({"Published {y}: may be out of date; newer figures may exist": "{y}ರಲ್ಲಿ ಪ್ರಕಟ", "4,655 bus stops": "4,656 ಬಸ್ ನಿಲ್ದಾಣಗಳು"})
    assert any("numbers differ" in e for e in errors)


def test_checker_catches_a_lost_slot_and_link():
    errors, _ = ct.check({"All {n}": "ಎಲ್ಲಾ", "#footer_2": "© 2026 Lipika Mallikarjuna"})
    assert any("slots differ" in e for e in errors) and any("links differ" in e for e in errors)


def test_every_block_key_exists_in_index():
    kn = json.load(open(ct.KN, encoding="utf-8"))
    assert {k for k in kn if k.startswith("#")} <= set(ct.english_blocks())


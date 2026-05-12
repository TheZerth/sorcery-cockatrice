import json
from pathlib import Path

import pytest

from sorcery_cockatrice.transform import (
    SET_CODE_TO_NAME,
    derive_base_slug,
    normalize_cards,
)

FIXTURE = Path(__file__).parent / "fixtures" / "sample_sorcery_cards.json"


def load_fixture():
    return json.loads(FIXTURE.read_text())


def test_derive_base_slug():
    assert derive_base_slug("alp-apprentice_wizard-b-s") == "apprentice_wizard"
    assert derive_base_slug("got-day_of_judgment-b-rf") == "day_of_judgment"


def test_set_code_mapping_contains_known_sets():
    assert SET_CODE_TO_NAME["alp"] == "Alpha"
    assert SET_CODE_TO_NAME["bet"] == "Beta"


def test_normalize_cards_extracts_expected_printing_fields():
    cards = normalize_cards(load_fixture())
    apprentice = next(card for card in cards if card.name == "Apprentice Wizard")
    printing = apprentice.printings[0]

    assert printing.set_code == "ALP"
    assert printing.variant_slug == "alp-apprentice_wizard-b-s"
    assert printing.base_slug == "apprentice_wizard"
    assert printing.image_name == "Apprentice Wizard"
    assert printing.uuid == "alp-apprentice_wizard-b-s"


def test_normalize_cards_maps_rows_and_cipt_for_site_cards():
    cards = normalize_cards(load_fixture())
    cradle = next(card for card in cards if card.name == "Cradle of Air")

    assert cradle.main_type == "Land"
    assert cradle.table_row == 0
    assert cradle.cipt is True


def test_normalize_cards_maps_magic_cards_to_stack_row():
    cards = normalize_cards(load_fixture())
    bolt = next(card for card in cards if card.name == "Lightning Bolt")

    assert bolt.main_type == "Sorcery"
    assert bolt.table_row == 3


def test_normalize_cards_accepts_numeric_cost_values():
    fixture = load_fixture()
    fixture[1]["guardian"]["cost"] = 2
    fixture[1]["sets"][0]["metadata"]["cost"] = 2

    cards = normalize_cards(fixture)
    apprentice = next(card for card in cards if card.name == "Apprentice Wizard")

    assert apprentice.mana_value == "2"
    assert "Cost 2" in apprentice.text


def test_normalize_cards_maps_minions_to_creatures_and_pt():
    cards = normalize_cards(load_fixture())
    apprentice = next(card for card in cards if card.name == "Apprentice Wizard")

    assert apprentice.main_type == "Creature"
    assert apprentice.pt == "1/2"
    assert apprentice.display_type == "Minion — Mage Human"


def test_normalize_cards_accepts_numeric_attack_and_defence_values():
    fixture = load_fixture()
    fixture[1]["guardian"]["attack"] = 1
    fixture[1]["guardian"]["defence"] = 2

    cards = normalize_cards(fixture)
    apprentice = next(card for card in cards if card.name == "Apprentice Wizard")

    assert apprentice.pt == "1/2"

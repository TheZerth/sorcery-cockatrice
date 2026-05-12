import json
from pathlib import Path

from sorcery_cockatrice.export_oracle_json import build_oracle_json
from sorcery_cockatrice.transform import normalize_cards

FIXTURE = Path(__file__).parent / "fixtures" / "sample_sorcery_cards.json"


def load_cards():
    return normalize_cards(json.loads(FIXTURE.read_text()))


def test_build_oracle_json_has_mtgjson_like_top_level_shape():
    payload = build_oracle_json(load_cards())

    assert set(payload) == {"data"}
    assert set(payload["data"]) == {"ALP", "BET"}


def test_build_oracle_json_emits_set_records_and_cards():
    payload = build_oracle_json(load_cards())
    alpha = payload["data"]["ALP"]
    apprentice = next(card for card in alpha["cards"] if card["name"] == "Apprentice Wizard")

    assert alpha["code"] == "ALP"
    assert alpha["name"] == "Alpha"
    assert alpha["type"] == "expansion"
    assert apprentice["layout"] == "normal"
    assert apprentice["number"] == "alp-apprentice_wizard-b-s"
    assert apprentice["rarity"] == "exceptional"
    assert apprentice["identifiers"]["scryfallId"] == "alp-apprentice_wizard-b-s"


def test_build_oracle_json_maps_sorcery_types_into_oracle_fields():
    payload = build_oracle_json(load_cards())
    alpha = payload["data"]["ALP"]
    cradle = next(card for card in alpha["cards"] if card["name"] == "Cradle of Air")

    assert cradle["types"] == ["Land"]
    assert cradle["type"] == "Site — River"
    assert cradle["text"].startswith("Cradle of Air enters tapped.")

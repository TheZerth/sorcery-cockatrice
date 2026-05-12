import json
from pathlib import Path
import xml.etree.ElementTree as ET

from sorcery_cockatrice.export_cockatrice_xml import build_cockatrice_xml
from sorcery_cockatrice.transform import normalize_cards

FIXTURE = Path(__file__).parent / "fixtures" / "sample_sorcery_cards.json"


def load_cards():
    return normalize_cards(json.loads(FIXTURE.read_text()))


def test_build_cockatrice_xml_has_expected_root_and_sections():
    xml_text = build_cockatrice_xml(load_cards(), source_url="fixture", source_version="test")
    root = ET.fromstring(xml_text)

    assert root.tag == "cockatrice_carddatabase"
    assert root.attrib["version"] == "4"
    assert root.find("sets") is not None
    assert root.find("cards") is not None


def test_build_cockatrice_xml_marks_sites_as_cipt_and_land_row():
    xml_text = build_cockatrice_xml(load_cards(), source_url="fixture", source_version="test")
    root = ET.fromstring(xml_text)
    cradle = next(card for card in root.find("cards").findall("card") if card.findtext("name") == "Cradle of Air")

    assert cradle.findtext("tablerow") == "0"
    assert cradle.findtext("cipt") == "1"
    set_el = cradle.findall("set")[0]
    assert set_el.attrib["uuid"] == "alp-cradle_of_air-b-s"
    assert set_el.text == "ALP"


def test_build_cockatrice_xml_maps_magic_cards_to_stack_row():
    xml_text = build_cockatrice_xml(load_cards(), source_url="fixture", source_version="test")
    root = ET.fromstring(xml_text)
    bolt = next(card for card in root.find("cards").findall("card") if card.findtext("name") == "Lightning Bolt")

    assert bolt.findtext("tablerow") == "3"

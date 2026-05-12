from __future__ import annotations

import xml.etree.ElementTree as ET
from xml.dom import minidom

from .models import NormalizedCard


def build_cockatrice_xml(cards: list[NormalizedCard], source_url: str, source_version: str) -> str:
    root = ET.Element("cockatrice_carddatabase", version="4")
    sets_el = ET.SubElement(root, "sets")
    cards_el = ET.SubElement(root, "cards")

    seen_sets = {}
    for card in cards:
        for printing in card.printings:
            seen_sets.setdefault(printing.set_code, printing)

    for set_code in sorted(seen_sets):
        printing = seen_sets[set_code]
        set_el = ET.SubElement(sets_el, "set")
        ET.SubElement(set_el, "name").text = printing.set_code
        ET.SubElement(set_el, "longname").text = printing.set_name
        ET.SubElement(set_el, "settype").text = "Custom"
        ET.SubElement(set_el, "releasedate").text = printing.release_date
    
    for card in cards:
        card_el = ET.SubElement(cards_el, "card")
        ET.SubElement(card_el, "name").text = card.name
        for printing in card.printings:
            set_el = ET.SubElement(card_el, "set", uuid=printing.uuid, num=printing.collector_number, rarity=printing.rarity)
            set_el.text = printing.set_code
        ET.SubElement(card_el, "tablerow").text = str(card.table_row)
        ET.SubElement(card_el, "text").text = card.text
        prop = ET.SubElement(card_el, "prop")
        ET.SubElement(prop, "type").text = card.display_type
        ET.SubElement(prop, "maintype").text = card.main_type
        ET.SubElement(prop, "manavalue").text = card.mana_value
        if card.pt:
            ET.SubElement(prop, "pt").text = card.pt
        if card.cipt:
            ET.SubElement(card_el, "cipt").text = "1"
        if card.landscape_orientation:
            ET.SubElement(card_el, "landscapeOrientation").text = "1"

    meta = ET.SubElement(root, "info")
    ET.SubElement(meta, "sourceUrl").text = source_url
    ET.SubElement(meta, "sourceVersion").text = source_version
    xml_bytes = ET.tostring(root, encoding="utf-8")
    return minidom.parseString(xml_bytes).toprettyxml(indent="  ")

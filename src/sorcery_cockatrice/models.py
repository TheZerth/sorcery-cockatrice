from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class NormalizedPrinting:
    set_code: str
    set_name: str
    release_date: str
    variant_slug: str
    base_slug: str
    uuid: str
    image_name: str
    artist: str = ""
    flavor_text: str = ""
    product: str = ""
    finish: str = ""
    rarity: str = ""
    collector_number: str = ""


@dataclass(slots=True)
class NormalizedCard:
    name: str
    display_type: str
    main_type: str
    raw_type: str
    table_row: int
    cipt: bool
    landscape_orientation: bool
    text: str
    pt: str = ""
    mana_value: str = "0"
    rarity: str = ""
    printings: list[NormalizedPrinting] = field(default_factory=list)

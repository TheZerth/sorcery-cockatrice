from __future__ import annotations

from collections import defaultdict

from .models import NormalizedCard


def build_oracle_json(cards: list[NormalizedCard]) -> dict:
    grouped: dict[str, dict] = {}
    set_cards: dict[str, list[dict]] = defaultdict(list)

    for card in cards:
        for printing in card.printings:
            grouped.setdefault(
                printing.set_code,
                {
                    "code": printing.set_code,
                    "name": printing.set_name,
                    "type": "expansion",
                    "releaseDate": printing.release_date,
                    "cards": set_cards[printing.set_code],
                },
            )
            set_cards[printing.set_code].append(
                {
                    "name": card.name,
                    "layout": "normal",
                    "number": printing.collector_number or printing.variant_slug,
                    "rarity": printing.rarity or card.rarity,
                    "type": card.display_type,
                    "types": [card.main_type],
                    "text": card.text,
                    "manaValue": card.mana_value,
                    "power": card.pt.split("/")[0] if "/" in card.pt else "",
                    "toughness": card.pt.split("/")[1] if "/" in card.pt else "",
                    "identifiers": {"scryfallId": printing.uuid},
                }
            )

    return {"data": dict(sorted(grouped.items()))}

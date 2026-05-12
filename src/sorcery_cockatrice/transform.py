from __future__ import annotations

import re
from collections.abc import Iterable

from .models import NormalizedCard, NormalizedPrinting

SET_CODE_TO_NAME = {
    "alp": "Alpha",
    "bet": "Beta",
    "art": "Arthurian Legends",
    "dra": "Dragonlord",
    "got": "Gateway to the Realms",
    "pro": "Promo",
}

SET_NAME_TO_CODE = {name.lower(): code.upper() for code, name in SET_CODE_TO_NAME.items()}
TYPE_TO_MAIN = {
    "site": "Land",
    "minion": "Creature",
    "magic": "Sorcery",
    "artifact": "Artifact",
    "aura": "Enchantment",
    "avatar": "Planeswalker",
}
TABLE_ROW_BY_MAIN_TYPE = {
    "Land": 0,
    "Artifact": 1,
    "Enchantment": 1,
    "Planeswalker": 1,
    "Creature": 2,
    "Sorcery": 3,
    "Instant": 3,
}


def derive_base_slug(variant_slug: str) -> str:
    parts = variant_slug.split("-")
    if len(parts) >= 4:
        return "-".join(parts[1:-2])
    if len(parts) >= 2:
        return parts[1]
    return variant_slug


def normalize_cards(cards: Iterable[dict]) -> list[NormalizedCard]:
    normalized: list[NormalizedCard] = []
    for card in cards:
        name = (card.get("name") or "").strip()
        guardian = card.get("guardian") or {}
        raw_type = _as_text(guardian.get("type")) or "Card"
        main_type = TYPE_TO_MAIN.get(raw_type.lower(), raw_type)
        subtypes = _as_text(card.get("subTypes"))
        display_type = _display_type(card, raw_type, subtypes)
        rules_text = _clean_text(_as_text(guardian.get("rulesText")))
        cost = _as_text(guardian.get("cost"))
        thresholds = guardian.get("thresholds") or {}
        text = _compose_text(rules_text, cost, thresholds)
        pt = _compose_pt(_as_text(guardian.get("attack")), _as_text(guardian.get("defence")))
        printings = _normalize_printings(card, name)
        cipt = bool(re.search(r"\benters tapped\b", rules_text, flags=re.IGNORECASE))
        landscape_orientation = raw_type.lower() == "site"
        mana_value = cost if cost.isdigit() else "0"
        rarity = (guardian.get("rarity") or "").strip().lower()
        normalized.append(
            NormalizedCard(
                name=name,
                display_type=display_type,
                main_type=main_type,
                raw_type=raw_type,
                table_row=TABLE_ROW_BY_MAIN_TYPE.get(main_type, 1),
                cipt=cipt,
                landscape_orientation=landscape_orientation,
                text=text,
                pt=pt,
                mana_value=mana_value,
                rarity=rarity,
                printings=printings,
            )
        )
    return normalized


def _display_type(card: dict, raw_type: str, subtypes: str) -> str:
    for set_info in card.get("sets") or []:
        variants = set_info.get("variants") or []
        if variants and variants[0].get("typeText"):
            return variants[0]["typeText"]
    return f"{raw_type} — {subtypes}" if subtypes else raw_type


def _normalize_printings(card: dict, name: str) -> list[NormalizedPrinting]:
    printings: list[NormalizedPrinting] = []
    for set_info in card.get("sets") or []:
        set_name = (set_info.get("name") or "").strip()
        release_date = (set_info.get("releasedAt") or "").strip()
        for variant in set_info.get("variants") or []:
            variant_slug = (variant.get("slug") or "").strip()
            set_code = _infer_set_code(variant_slug, set_name)
            base_slug = derive_base_slug(variant_slug)
            metadata = set_info.get("metadata") or {}
            printings.append(
                NormalizedPrinting(
                    set_code=set_code,
                    set_name=set_name or SET_CODE_TO_NAME.get(set_code.lower(), set_code),
                    release_date=release_date,
                    variant_slug=variant_slug,
                    base_slug=base_slug,
                    uuid=variant_slug,
                    image_name=name,
                    artist=_as_text(variant.get("artist")),
                    flavor_text=_as_text(variant.get("flavorText")),
                    product=_as_text(variant.get("product")),
                    finish=_as_text(variant.get("finish")),
                    rarity=_as_text(metadata.get("rarity")).lower(),
                    collector_number=variant_slug,
                )
            )
    return printings


def _infer_set_code(variant_slug: str, set_name: str) -> str:
    prefix = variant_slug.split("-", 1)[0].lower() if variant_slug else ""
    if prefix in SET_CODE_TO_NAME:
        return prefix.upper()
    if set_name.lower() in SET_NAME_TO_CODE:
        return SET_NAME_TO_CODE[set_name.lower()]
    return (set_name[:3] or "SOR").upper()


def _compose_pt(attack: str, defence: str) -> str:
    if attack and defence:
        return f"{attack}/{defence}"
    if attack:
        return attack
    if defence:
        return f"/{defence}"
    return ""


def _compose_text(rules_text: str, cost: str, thresholds: dict) -> str:
    extras: list[str] = []
    if cost:
        extras.append(f"Cost {cost}")
    threshold_parts = []
    for key in ("air", "earth", "fire", "water"):
        value = thresholds.get(key, 0)
        if value:
            threshold_parts.append(f"{key.title()} {value}")
    if threshold_parts:
        extras.append("Thresholds " + ", ".join(threshold_parts))
    if not extras:
        return rules_text
    if rules_text:
        return f"{rules_text}\n\n[{' | '.join(extras)}]"
    return f"[{' | '.join(extras)}]"


def _clean_text(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", text.strip())


def _as_text(value) -> str:
    if value is None:
        return ""
    return str(value).strip()

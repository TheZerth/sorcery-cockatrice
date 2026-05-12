from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .models import NormalizedCard

JOLLYGRIN_PREFIX = "https://raw.githubusercontent.com/JollyGrin/sorcery-cards/main/public/cards"


def build_jollygrin_filename(variant_slug: str, base_slug: str) -> str:
    parts = variant_slug.split("-")
    if len(parts) >= 3:
        return f"{base_slug}_{parts[-2]}_{parts[-1]}.webp"
    return f"{base_slug}.webp"


@dataclass(slots=True)
class ImageJob:
    card_name: str
    source_url: str
    fallback_source_url: str
    primary_target: Path
    printing_target: Path


def plan_image_jobs(
    cards: list[NormalizedCard],
    image_source: str,
    image_extension: str,
    pics_root: str | Path = "pics",
) -> list[ImageJob]:
    if image_source != "jollygrin-webp":
        raise ValueError(f"Unsupported image source: {image_source}")
    pics_root = Path(pics_root)
    jobs: list[ImageJob] = []
    for card in cards:
        for printing in card.printings:
            folder = pics_root / printing.set_code
            jobs.append(
                ImageJob(
                    card_name=card.name,
                    source_url=f"{JOLLYGRIN_PREFIX}/{build_jollygrin_filename(printing.variant_slug, printing.base_slug)}",
                    fallback_source_url=f"{JOLLYGRIN_PREFIX}/{printing.base_slug}.webp",
                    primary_target=folder / f"{printing.image_name}.{image_extension}",
                    printing_target=folder / f"{printing.image_name}_{printing.variant_slug}.{image_extension}",
                )
            )
    return jobs

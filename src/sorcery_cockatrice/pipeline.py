from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image

from .export_cockatrice_xml import build_cockatrice_xml
from .export_oracle_json import build_oracle_json
from .images import plan_image_jobs
from .transform import normalize_cards

DEFAULT_API_URL = "https://api.sorcerytcg.com/api/cards"


def fetch_sorcery_cards(api_url: str = DEFAULT_API_URL, timeout: int = 60) -> list[dict]:
    response = requests.get(api_url, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise ValueError("Sorcery API did not return a top-level card list")
    return data


def generate_all_artifacts(
    source_cards: list[dict],
    output_root: str | Path,
    download_images: bool = False,
    image_source: str = "jollygrin-webp",
    image_extension: str = "png",
) -> dict[str, Path]:
    output_root = Path(output_root)
    normalized = normalize_cards(source_cards)
    oracle_payload = build_oracle_json(normalized)
    xml_text = build_cockatrice_xml(normalized, source_url=DEFAULT_API_URL, source_version="generated")
    pics_root = output_root / "pics"
    jobs = plan_image_jobs(
        normalized,
        image_source=image_source,
        image_extension=image_extension,
        pics_root=pics_root,
    )

    source_path = output_root / "source" / "sorcery_cards.json"
    oracle_path = output_root / "oracle" / "sorcery-allprintings.json"
    xml_path = output_root / "cockatrice" / "sorcery.xml"
    manifest_path = output_root / "manifests" / "image-manifest.json"

    _write_json(source_path, source_cards)
    _write_json(oracle_path, oracle_payload)
    _write_text(xml_path, xml_text)
    _write_json(
        manifest_path,
        [
            {
                "card_name": job.card_name,
                "source_url": job.source_url,
                "fallback_source_url": job.fallback_source_url,
                "primary_target": str(job.primary_target),
                "printing_target": str(job.printing_target),
            }
            for job in jobs
        ],
    )

    if download_images:
        download_image_jobs(jobs, output_root=output_root)

    return {
        "source_json": source_path,
        "oracle_json": oracle_path,
        "cockatrice_xml": xml_path,
        "image_manifest": manifest_path,
        "pics_root": pics_root,
    }


def download_image_jobs(jobs, output_root: str | Path, timeout: int = 60, max_workers: int = 6) -> None:
    _ = output_root
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        list(executor.map(lambda job: _download_and_save_job(job, timeout=timeout), jobs))


def _download_and_save_job(job, timeout: int) -> None:
    response = _download_with_fallback([job.source_url, job.fallback_source_url], timeout=timeout)
    try:
        payload = response.content
    finally:
        response.close()

    primary_target = Path(job.primary_target)
    printing_target = Path(job.printing_target)
    primary_target.parent.mkdir(parents=True, exist_ok=True)

    if primary_target.suffix.lower() == ".webp" and printing_target.suffix.lower() == ".webp":
        primary_target.write_bytes(payload)
        if printing_target != primary_target:
            printing_target.write_bytes(payload)
        return

    with Image.open(BytesIO(payload)) as image:
        image.load()
        image.save(primary_target)
        if printing_target != primary_target:
            image.save(printing_target)


def _download_with_fallback(urls: list[str], timeout: int):
    last_error = None
    seen = set()
    for url in urls:
        if not url or url in seen:
            continue
        seen.add(url)
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.HTTPError as exc:
            last_error = exc
            continue
    if last_error is not None:
        raise last_error
    raise RuntimeError("No image URLs were available to download")


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)

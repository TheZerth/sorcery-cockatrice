from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import fetch_sorcery_cards, generate_all_artifacts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sorcery-cockatrice")
    parser.add_argument("command", nargs="?", default="all", choices=["all", "fetch"])
    parser.add_argument("--output-root", default="generated")
    parser.add_argument("--download-images", action="store_true")
    parser.add_argument("--image-source", default="jollygrin-webp")
    parser.add_argument("--image-extension", default="png")
    parser.add_argument("--version", action="store_true", help="Show version and exit")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.version:
        print("0.1.0")
        return 0
    if args.command == "fetch":
        cards = fetch_sorcery_cards()
        out = Path(args.output_root) / "source" / "sorcery_cards.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(__import__("json").dumps(cards, indent=2, ensure_ascii=False) + "\n")
        print(out)
        return 0

    cards = fetch_sorcery_cards()
    paths = generate_all_artifacts(
        cards,
        output_root=args.output_root,
        download_images=args.download_images,
        image_source=args.image_source,
        image_extension=args.image_extension,
    )
    for key, path in paths.items():
        print(f"{key}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

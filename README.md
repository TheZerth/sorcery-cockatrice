# Sorcery Cockatrice

Python tooling to prepare Sorcery: Contested Realm for Cockatrice.

What it does:
- fetches the live Sorcery API card JSON
- normalizes the data into a Cockatrice-friendly model
- exports an Oracle-importable MTGJSON-like JSON file
- exports a direct Cockatrice XML database as a fallback/verification output
- plans local image filenames so Cockatrice can resolve them by set and card name
- optionally downloads images from the JollyGrin WEBP mirror

Current outputs:
- `generated/source/sorcery_cards.json`
- `generated/oracle/sorcery-allprintings.json`
- `generated/cockatrice/sorcery.xml`
- `generated/manifests/image-manifest.json`
- `generated/pics/<SET>/<Card Name>.<ext>`
- `generated/pics/<SET>/<Card Name>_<variant-slug>.<ext>`

## Why both Oracle JSON and Cockatrice XML?

Oracle accepts local JSON or XML. The JSON path keeps the workflow close to normal Cockatrice imports. The XML path gives you a ready fallback if Oracle import is inconvenient.

## Research conclusions

- Sorcery API endpoint: `https://api.sorcerytcg.com/api/cards`
- Cockatrice Oracle accepts local `.json`, `.xml`, `.zip`, and `.xz` files.
- Cockatrice local image lookup searches inside `picsPath/<SET>/` using corrected card names plus optional provider/UUID suffixes.
- Your Cockatrice build/system Qt has WEBP support available through Qt image plugins, so WEBP should work locally.
- Cockatrice uses the `cipt` flag to auto-play cards tapped. This project maps Site cards that say they enter tapped onto that behavior.

## Install

```bash
cd /home/zerth/sorcery-cockatrice
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Run

Generate data only:

```bash
source .venv/bin/activate
python -m sorcery_cockatrice.cli all --output-root generated
```

Generate data and download images as WEBP:

```bash
source .venv/bin/activate
python -m sorcery_cockatrice.cli all \
  --output-root generated \
  --download-images \
  --image-extension webp
```

Generate data and transcode images to PNG:

```bash
source .venv/bin/activate
python -m sorcery_cockatrice.cli all \
  --output-root generated \
  --download-images \
  --image-extension png
```

Fetch the raw Sorcery API only:

```bash
source .venv/bin/activate
python -m sorcery_cockatrice.cli fetch --output-root generated
```

## Test

```bash
source .venv/bin/activate
python -m pytest -q
```

## Sorcery-to-Cockatrice mapping

This is a pragmatic playability mapping, not a perfect semantic one:
- `Site` -> main type `Land`, table row `0`
- `Minion` -> main type `Creature`, table row `2`
- `Magic` -> main type `Sorcery`, table row `3`
- `Artifact` -> main type `Artifact`, table row `1`
- `Aura` -> main type `Enchantment`, table row `1`
- `Avatar` -> main type `Planeswalker`, table row `1`

Additional Sorcery-specific metadata such as cost and thresholds is appended into card text because Oracle/Cockatrice do not have native Sorcery fields.

## Image source strategy

The current downloader targets the JollyGrin mirror:
- primary attempt: variant-specific WEBP filename, e.g. `apprentice_wizard_b_s.webp`
- fallback attempt: base slug WEBP filename, e.g. `apprentice_wizard.webp`

Downloaded local filenames are rewritten into the layout Cockatrice expects, so the source filename does not need to match the final local filename.

## Import into Cockatrice

See `docs/importing-into-cockatrice.md`.

## Limitations

- Oracle background mode is not sufficient for a fully unattended local-file import; the normal expectation is to open Oracle and choose the generated file.
- Sorcery rules are not implemented by Cockatrice; this project only prepares card data, rows, images, and some auto-tapped behavior.
- The current downloader uses the JollyGrin mirror, not the official Google Drive folder.

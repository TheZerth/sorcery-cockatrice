# Importing Sorcery into Cockatrice

## Artifacts produced by this project

After running the generator, the important files are:
- Oracle JSON: `/home/zerth/sorcery-cockatrice/generated/oracle/sorcery-allprintings.json`
- Cockatrice XML fallback: `/home/zerth/sorcery-cockatrice/generated/cockatrice/sorcery.xml`
- Images root: `/home/zerth/sorcery-cockatrice/generated/pics`

If you generated into a different output root, substitute that path.

## Recommended workflow

### 1) Generate files

```bash
cd /home/zerth/sorcery-cockatrice
source .venv/bin/activate
python -m sorcery_cockatrice.cli all \
  --output-root generated \
  --download-images \
  --image-extension webp
```

Use `--image-extension png` if you want maximum portability across other systems.

### 2) Import the generated JSON with Oracle

Launch your existing Oracle build, for example:

```bash
/home/zerth/Cockatrice/build/oracle/oracle
```

Then:
- choose `Load sets from a file`
- select `generated/oracle/sorcery-allprintings.json`
- continue through the wizard
- save the resulting card database where you want Cockatrice to read it

Notes:
- Oracle accepts this local JSON directly.
- Oracle also accepts XML, so `generated/cockatrice/sorcery.xml` is a fallback if you prefer or if the JSON path gives trouble.

### 3) Point Cockatrice at the Sorcery images folder

In Cockatrice, open the card source/path settings and set the card pictures path (`paths/pics`) to:

`/home/zerth/sorcery-cockatrice/generated/pics`

Cockatrice searches images by set subfolder, so the generated structure looks like:

- `generated/pics/ALP/Apprentice Wizard.webp`
- `generated/pics/ALP/Apprentice Wizard_alp-apprentice_wizard-b-s.webp`
- `generated/pics/BET/Lightning Bolt.webp`

The provider-specific filename helps Cockatrice resolve printing-specific art when UUID/provider IDs are present.

## Autotap behavior

Cockatrice does not know Sorcery rules, but it does support a `cipt` flag that causes a card to enter the table tapped when played.

This project currently sets `cipt` when the generated card text includes `enters tapped`.

For Sites specifically:
- Sites are mapped onto Cockatrice `Land` row behavior so they land in the back row
- Site cards are marked `landscapeOrientation=1`
- If a Site also has `cipt=1`, Cockatrice marks it tapped on entry and also sets the internal `doesntUntap` UI flag used for landscape CIPT cards

Important limitation:
- There is no general Sorcery gameplay engine here. Only the display/layout/autotap hints are automated.

## If Oracle import is inconvenient

You can instead use the generated XML directly as your Cockatrice card database, subject to however your local Cockatrice build is configured to load custom databases.

The generator already writes:

`/home/zerth/sorcery-cockatrice/generated/cockatrice/sorcery.xml`

## Verification checklist

After import, verify:
- the Sorcery sets appear in Cockatrice
- opening a card shows rules text and type line
- images resolve from the generated pics folder
- a Site marked `enters tapped` plays to the table tapped

## Known limitations

- The image downloader currently uses the JollyGrin mirror rather than the official Drive folder.
- Sorcery elemental thresholds/costs are appended into rules text instead of getting native symbols.
- `Magic` is pragmatically mapped to Cockatrice `Sorcery` for play-to-stack behavior.

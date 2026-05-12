# Sorcery Cockatrice Importer Implementation Plan

> For Hermes: Use subagent-driven-development skill to implement this plan task-by-task.

Goal: Build a small Python project that fetches Sorcery: Contested Realm card data and images, transforms the data into a Cockatrice-compatible workflow, and documents how to import the result into Cockatrice.

Architecture: The project will download the official Sorcery API payload, normalize it into two outputs: (1) an Oracle-compatible MTGJSON-like JSON file that Cockatrice Oracle can ingest, and (2) a directly usable Cockatrice XML database for validation and fallback. Images will be downloaded into a Cockatrice-friendly folder structure using deterministic filenames that match Cockatrice’s local image lookup rules.

Tech Stack: Python 3.11+, requests, stdlib xml/json/pathlib/argparse, pytest.

---

## Research summary

- Sorcery card API: https://api.sorcerytcg.com/api/cards
- Sorcery API payload is a top-level array of cards.
- Official images are named by variant slug as `{variant_slug}.png` in the public Drive folder linked from the API docs.
- Cockatrice Oracle accepts local `.json`, `.xml`, `.zip`, `.xz` sets files.
- Oracle does not accept a bespoke “Oracle JSON” schema; it expects MTGJSON-like JSON or plain Cockatrice XML.
- Cockatrice local image loading matches by corrected card name and searches files in `picsPath/<SET>/` with any extension readable by Qt.
- Cockatrice currently uses `QImageReader` with content sniffing and the local system has `libqwebp.so`, so WEBP should load on this machine.
- Cockatrice uses the `cipt` attribute to auto-play cards tapped when moved to the table; this can be generated from card text or written directly into XML.

---

### Task 1: Create project skeleton

Objective: Establish the repository structure for code, tests, generated data, and docs.

Files:
- Create: `README.md`
- Create: `pyproject.toml`
- Create: `src/sorcery_cockatrice/__init__.py`
- Create: `src/sorcery_cockatrice/cli.py`
- Create: `src/sorcery_cockatrice/models.py`
- Create: `tests/test_transform.py`
- Create: `docs/importing-into-cockatrice.md`

Step 1: Create package/test directories.
Step 2: Add a minimal pytest configuration.
Step 3: Add a CLI entrypoint placeholder.
Step 4: Run `pytest -q` and verify the empty/minimal suite passes.

### Task 2: Write failing normalization tests

Objective: Lock down the Sorcery-to-Cockatrice mapping before implementation.

Files:
- Modify: `tests/test_transform.py`
- Create: `tests/fixtures/sample_sorcery_cards.json`

Step 1: Add tests for derived base slug extraction from Sorcery variant slugs.
Step 2: Add tests for set code mapping and per-printing extraction.
Step 3: Add tests for Cockatrice corrected image names and expected image folder layout.
Step 4: Add tests for site cards generating `cipt` when rules text says they enter tapped.
Step 5: Run `pytest tests/test_transform.py -q` and confirm failure.

### Task 3: Implement Sorcery normalization layer

Objective: Convert Sorcery API cards into an internal normalized model with card-level and printing-level records.

Files:
- Create: `src/sorcery_cockatrice/transform.py`
- Modify: `src/sorcery_cockatrice/models.py`
- Modify: `tests/test_transform.py`

Step 1: Implement `derive_base_slug()`.
Step 2: Implement set code/product/finish parsing.
Step 3: Implement normalized card + printing objects.
Step 4: Make the normalization tests pass.
Step 5: Run `pytest tests/test_transform.py -q`.

### Task 4: Add Oracle JSON exporter

Objective: Emit MTGJSON-like JSON that Oracle will accept as a local file.

Files:
- Create: `src/sorcery_cockatrice/export_oracle_json.py`
- Create: `tests/test_oracle_json.py`

Step 1: Write failing tests for top-level `data` map shape.
Step 2: Test required set fields: `code`, `name`, `type`, `releaseDate`, `cards`.
Step 3: Test required card fields: `name`, `number`, `rarity`, `type`, `layout`, `manaValue`, `identifiers`.
Step 4: Implement exporter with minimal fields Oracle actually reads.
Step 5: Run `pytest tests/test_oracle_json.py -q` then `pytest -q`.

### Task 5: Add direct Cockatrice XML exporter

Objective: Emit a ready-to-use Cockatrice XML database for verification and fallback import.

Files:
- Create: `src/sorcery_cockatrice/export_cockatrice_xml.py`
- Create: `tests/test_cockatrice_xml.py`

Step 1: Write failing tests asserting root tag/version and card/set structure.
Step 2: Test `tablerow`, `cipt`, `landscapeOrientation`, and per-printing `<set ...>` attributes.
Step 3: Implement XML writer.
Step 4: Run targeted tests, then full suite.

### Task 6: Add image downloader and layout writer

Objective: Download card images and place them where Cockatrice can find them.

Files:
- Create: `src/sorcery_cockatrice/images.py`
- Create: `tests/test_images.py`

Step 1: Write failing tests for image filename planning.
Step 2: Support at least two sources: `jollygrin-webp` and `official-png`.
Step 3: Lay images out under `generated/pics/<SET>/<corrected-name>.<ext>`.
Step 4: Also emit a manifest mapping each card/printing to source URLs and target files.
Step 5: Run tests.

### Task 7: Build the CLI workflow

Objective: Provide a one-command workflow for fetching data, exporting artifacts, and optionally downloading images.

Files:
- Modify: `src/sorcery_cockatrice/cli.py`
- Create: `tests/test_cli_smoke.py`

Step 1: Add subcommands or flags for `fetch`, `export`, and `all`.
Step 2: Default outputs to `generated/`.
Step 3: Make image download optional and source-selectable.
Step 4: Run CLI smoke tests and a real dry run.

### Task 8: Run end-to-end generation against live Sorcery data

Objective: Produce real artifacts for the current card pool.

Files:
- Create/overwrite under: `generated/`
  - `generated/source/sorcery_cards.json`
  - `generated/oracle/sorcery-allprintings.json`
  - `generated/cockatrice/sorcery.xml`
  - `generated/pics/...`
  - `generated/manifests/image-manifest.json`

Step 1: Fetch the live Sorcery API.
Step 2: Generate Oracle JSON and Cockatrice XML.
Step 3: Download a representative or full image set.
Step 4: Validate output sizes/counts and spot-check cards.

### Task 9: Document the exact Cockatrice import workflow

Objective: Make the project usable without source diving.

Files:
- Modify: `README.md`
- Modify: `docs/importing-into-cockatrice.md`

Step 1: Document prerequisites.
Step 2: Document how to run the script.
Step 3: Document how to import the Oracle JSON manually in Oracle.
Step 4: Document how to point Cockatrice `picsPath` at `generated/pics`.
Step 5: Document limitations: Oracle background mode cannot automate a local-file import; WEBP depends on Qt image plugins; custom gameplay rules are limited.

### Task 10: Create the initial GitHub repo and push

Objective: Publish the work as a reusable repo.

Files:
- All project files

Step 1: Commit the working tree.
Step 2: Create a public GitHub repo.
Step 3: Push `main`.
Step 4: Verify the remote exists.

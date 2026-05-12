import json
from pathlib import Path

from sorcery_cockatrice.pipeline import generate_all_artifacts

FIXTURE = Path(__file__).parent / "fixtures" / "sample_sorcery_cards.json"


def test_generate_all_artifacts_writes_expected_files(tmp_path):
    cards = json.loads(FIXTURE.read_text())

    result = generate_all_artifacts(cards, output_root=tmp_path, download_images=False)

    assert result["source_json"].exists()
    assert result["oracle_json"].exists()
    assert result["cockatrice_xml"].exists()
    assert result["image_manifest"].exists()
    assert result["pics_root"] == tmp_path / "pics"

    manifest = json.loads(result["image_manifest"].read_text())
    assert manifest
    assert manifest[0]["primary_target"].startswith(str(tmp_path / "pics"))

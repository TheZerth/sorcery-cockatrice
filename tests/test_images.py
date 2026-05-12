import json
from pathlib import Path

from sorcery_cockatrice.images import build_jollygrin_filename, plan_image_jobs
from sorcery_cockatrice.transform import normalize_cards

FIXTURE = Path(__file__).parent / "fixtures" / "sample_sorcery_cards.json"


def load_cards():
    return normalize_cards(json.loads(FIXTURE.read_text()))


def test_build_jollygrin_filename_uses_variant_suffix():
    assert build_jollygrin_filename("alp-apprentice_wizard-b-s", "apprentice_wizard") == "apprentice_wizard_b_s.webp"


def test_plan_image_jobs_includes_base_fallback_url():
    jobs = plan_image_jobs(load_cards(), image_source="jollygrin-webp", image_extension="png")
    apprentice = next(job for job in jobs if job.card_name == "Apprentice Wizard")

    assert apprentice.fallback_source_url.endswith("/apprentice_wizard.webp")


def test_plan_image_jobs_creates_cockatrice_friendly_targets():
    jobs = plan_image_jobs(load_cards(), image_source="jollygrin-webp", image_extension="png")
    apprentice = next(job for job in jobs if job.card_name == "Apprentice Wizard")

    assert apprentice.source_url.endswith("/apprentice_wizard_b_s.webp")
    assert apprentice.primary_target.as_posix().endswith("ALP/Apprentice Wizard.png")
    assert apprentice.printing_target.as_posix().endswith("ALP/Apprentice Wizard_alp-apprentice_wizard-b-s.png")


def test_plan_image_jobs_respects_custom_pics_root(tmp_path):
    jobs = plan_image_jobs(
        load_cards(),
        image_source="jollygrin-webp",
        image_extension="webp",
        pics_root=tmp_path / "custom-pics",
    )
    apprentice = next(job for job in jobs if job.card_name == "Apprentice Wizard")

    assert apprentice.primary_target == tmp_path / "custom-pics" / "ALP" / "Apprentice Wizard.webp"
    assert apprentice.printing_target == (
        tmp_path / "custom-pics" / "ALP" / "Apprentice Wizard_alp-apprentice_wizard-b-s.webp"
    )
